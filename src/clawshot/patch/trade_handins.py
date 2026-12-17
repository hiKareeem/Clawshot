"""Native trade caller transactions, separate from availability, receipts and delivery clocks.

These transforms are not a public anywhere option. Admission uses the assigned native actor,
never output ownership/IsGet as acknowledgement. Existing source/destination capability rules
still exclude progressive chest-only grants from NPC destinations.
"""

import tomllib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from clawshot.census.gifts import FLOW_VERSIONS, flow_files
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import door_stage, gifts
from clawshot.patch.gamedata import GAME_DATA_LIST
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.save import key

QUEST = "SubEvent_GetSwordBigGoron"
ALL_CHECKS_DONE = "Clawshot.Trade.AllChecksDone"


@dataclass(frozen=True)
class Check:
    name: str
    flow: str
    grant: str
    param: str
    vanilla: str
    wrapper_flow: str
    wrapper_entry: str
    choices: tuple[str, ...]
    input_actor: str | None = None
    take: str | None = None
    keep_input: bool = False
    skip: tuple[str, ...] = ()

    @property
    def flag(self) -> str:
        return f"Clawshot.Trade.CheckDone.{self.flow}.{self.grant}"


def load() -> tuple[dict[str, Check], dict[str, dict[str, str]]]:
    data = tomllib.loads(Path(__file__).with_name("trade_checks.toml").read_text(encoding="utf-8"))
    checks = {}
    for name, original in data["check"].items():
        row = {**original, "choices": tuple(original["choices"]), "skip": tuple(original.get("skip", ()))}
        check = Check(name=name, **row)
        if bool(check.take) != bool(check.input_actor and not check.keep_input):
            raise PatchError(f"{name}: input consumption does not match the check contract")
        checks[name] = check
    if len({check.flag for check in checks.values()}) != len(checks):
        raise PatchError("trade checks share a source identity")
    return checks, data["stage_writes"]


def _actor(chart: evfl.Flowchart, name: str) -> int:
    found = [i for i, actor in enumerate(chart.actors) if actor.name == name and not actor.secondary_name]
    if len(found) != 1:
        raise PatchError(f"{chart.name}: expected one {name}, found {len(found)}")
    return found[0]


def _slot(names: list[str], name: str) -> int:
    if name not in names:
        names.append(name)
    return names.index(name)


def _redirect(chart: evfl.Flowchart, before: int, after: int, *, limit: int | None = None) -> None:
    # Exclude newly appended guards: their success edge must still point to the guarded node.
    for event in chart.events[:limit]:
        for field in ("next", "join"):
            if getattr(event, field, None) == before:
                setattr(event, field, after)
        if hasattr(event, "cases"):
            event.cases = [(value, after if target == before else target) for value, target in event.cases]
        if hasattr(event, "forks"):
            event.forks = [after if target == before else target for target in event.forks]
    for entry in chart.entry_points:
        if entry.main_event == before:
            entry.main_event = after


def _query(chart: evfl.Flowchart, actor: str, command: str, params: dict, cases: list[tuple[int, int]]) -> int:
    index = _actor(chart, actor)
    target = len(chart.events)
    chart.events.append(
        evfl.SwitchEvent(f"ClawshotTrade{target}", index, _slot(chart.actors[index].queries, command), cases, params)
    )
    return target


def _stock(chart: evfl.Flowchart, actor: str, accepted: int, rejected: int) -> int:
    return _query(
        chart,
        "PouchSystemActor",
        "EventQueryIsExistInPouch",
        {"Actor": actor, "Num": 1},
        [(0, accepted), (1, rejected)],
    )


def _admission(chart: evfl.Flowchart, check: Check, reward: str, accepted: int, rejected: int) -> int:
    # Native chest oracle: cases0/1 admit (including ordinary partial overflow), case2 rejects.
    tail = _query(
        chart,
        "PouchSystemActor",
        "EventQueryCanAddToPorch",
        {"Actor": reward},
        [(0, accepted), (1, accepted), (2, rejected)],
    )
    if check.input_actor:
        tail = _stock(chart, check.input_actor, tail, rejected)
    return _query(
        chart,
        "GameDataActor",
        "EventQueryIsGameDataBool",
        {"GameDataName": check.flag, "Index": -1},
        [(0, rejected), (1, tail)],
    )


def _complete_after(chart: evfl.Flowchart, event: evfl.ActionEvent | evfl.SubFlowEvent, flag: str) -> None:
    continuation = event.next
    challenge = _actor(chart, "ChallengeSystemActor")
    completed = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            f"ClawshotTrade{completed}",
            challenge,
            _slot(chart.actors[challenge].actions, "EventExecuteProgressChallengeStep"),
            continuation,
            {
                "ChallengeName": QUEST,
                "StepName": "Complete",
                "IsIgnoreCompletedChallenge": True,
                "IsWaitEnd": True,
                "IsIgnoreChallengeProgressUI": False,
            },
        )
    )
    journal = _query(
        chart,
        "GameDataActor",
        "EventQueryIsGameDataBoolExp",
        {"GameDataName": ALL_CHECKS_DONE},
        [(0, completed), (1, continuation)],
    )
    actor = _actor(chart, "GameDataActor")
    target = len(chart.events)
    chart.events.append(
        evfl.ActionEvent(
            f"ClawshotTrade{target}",
            actor,
            _slot(chart.actors[actor].actions, "EventTriggerSetGameDataBool"),
            journal,
            {"GameDataName": flag, "Index": -1, "Value": True},
        )
    )
    event.next = target


def caller_transform(
    checks: Sequence[Check], rewards: Mapping[str, str], stages: Mapping[str, str]
) -> Callable[[bytes], bytes]:
    """Pin native sites, guard acceptance, commit after the real take, and remove scalar progress writes."""
    flow = checks[0].flow

    def transform(data: bytes) -> bytes:
        document = evfl.read(data)
        chart = document.flowchart
        if chart is None or chart.name != flow or any(check.flow != flow for check in checks):
            raise PatchError(f"{flow}: unexpected trade flowchart")
        indices = {event.name: i for i, event in enumerate(chart.events)}
        if len(indices) != len(chart.events) or any(name.startswith("ClawshotTrade") for name in indices):
            raise PatchError(f"{flow}: duplicate or already patched events")
        observed = {}
        for event in chart.events:
            if isinstance(event, evfl.ActionEvent) and (event.params or {}).get("ChallengeName") == QUEST:
                actor = chart.actors[event.actor]
                if (
                    actor.name != "ChallengeSystemActor"
                    or actor.actions[event.action] != "EventExecuteProgressChallengeStep"
                ):
                    raise PatchError(f"{flow}/{event.name}: unmeasured challenge action {event}")
                observed[event.name] = event.params.get("StepName")
        if observed != dict(stages):
            raise PatchError(f"{flow}: native stage writes differ: {observed}; expected {dict(stages)}")

        def index(name: str) -> int:
            if name not in indices:
                raise PatchError(f"{flow}: missing event {name}")
            return indices[name]

        for check in checks:
            reward = rewards.get(check.name, check.vanilla)
            grant_index = index(check.grant)
            grant = chart.events[grant_index]
            if (
                not isinstance(grant, evfl.SubFlowEvent)
                or (grant.flowchart, grant.entry_point) != (check.wrapper_flow, check.wrapper_entry)
                or (grant.params or {}).get(check.param) != check.vanilla
            ):
                raise PatchError(f"{check.name}: grant site differs: {grant}")
            grant.params[check.param] = reward
            completion = grant
            if check.take:
                take_index = index(check.take)
                take = chart.events[take_index]
                if (
                    not isinstance(take, evfl.ActionEvent)
                    or chart.actors[take.actor].name != "PouchSystemActor"
                    or chart.actors[take.actor].actions[take.action] != "EventTriggerAddOrRemovePouchContent"
                    or (take.params or {}).get("Actor") != check.input_actor
                    or take.params.get("Num") != -1
                ):
                    raise PatchError(f"{check.name}: input take differs: {take}")
                completion = take
                start = len(chart.events)
                stock = _stock(chart, check.input_actor, take_index, evfl.NONE)
                _redirect(chart, take_index, stock, limit=start)
            _complete_after(chart, completion, check.flag)
            start = len(chart.events)
            guarded = _admission(chart, check, reward, grant_index, evfl.NONE)
            _redirect(chart, grant_index, guarded, limit=start)
            for name in check.choices:
                choice = chart.events[index(name)]
                if (
                    not isinstance(choice, evfl.SwitchEvent)
                    or chart.actors[choice.actor].name != "GameSystemActor"
                    or chart.actors[choice.actor].queries[choice.query] != "EventQueryTalkChoice2"
                    or {value for value, _ in choice.cases} != {0, 1}
                ):
                    raise PatchError(f"{check.name}: acceptance choice differs: {choice}")
                cases = dict(choice.cases)
                admitted = _admission(chart, check, reward, cases[0], cases[1])
                choice.cases = [(value, admitted if value == 0 else target) for value, target in choice.cases]
            for name in check.skip:
                skipped = chart.events[index(name)]
                if not isinstance(skipped, evfl.ActionEvent) or (skipped.params or {}).get("Num") != -1:
                    raise PatchError(f"{check.name}: unexpected knife-take skip {skipped}")
                _redirect(chart, index(name), skipped.next)
        for name in stages:
            event = chart.events[index(name)]
            _redirect(chart, index(name), event.next)
        encoded = evfl.write(document)
        if evfl.read(encoded) != document:
            raise PatchError(f"{flow}: independent caller does not round-trip")
        return encoded

    return transform


def build_transactions(romfs: str | Path, rewards: Mapping[str, str]) -> FileChanges:
    """Build only caller/once-state edits; callers must also compose availability and receipt controllers."""
    checks, stages = load()
    if unknown := sorted(set(rewards) - set(checks)):
        raise PatchError(f"unknown trade checks: {unknown}")
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)
    versions = byml.read(dictionaries.decompress(FLOW_VERSIONS, (root / FLOW_VERSIONS).read_bytes()))["Versions"]
    paths = flow_files(root, versions)
    changes = {}
    for flow, writes in stages.items():
        group = tuple(check for check in checks.values() if check.flow == flow)
        changes[paths[flow]] = caller_transform(group, rewards, writes)
    changes[GAME_DATA_LIST] = check_data_transform(tuple(check.flag for check in checks.values()))
    return changes


def check_data_transform(flags: Sequence[str]) -> Callable[[bytes], bytes]:
    add_saved = gifts.game_data_transform(flags)

    def transform(data: bytes) -> bytes:
        document = byml.load(add_saved(data))
        tree = document.root["Data"]
        if any(row.get("Hash") == key(ALL_CHECKS_DONE) for rows in tree.values() for row in rows):
            raise PatchError("trade checks: journal expression already exists")
        tree["BoolExp"].append(
            {
                "Hash": byml.U32(key(ALL_CHECKS_DONE)),
                "ResetTypeValue": byml.I32(0),
                "SaveFileIndex": byml.I32(-1),
                "Values": door_stage._postfix(tuple((0, flag, False) for flag in flags)),
            }
        )
        encoded = byml.dump(document)
        if not byml.same(byml.read(encoded), document.root):
            raise PatchError("trade checks: journal expression does not round-trip")
        return encoded

    return transform
