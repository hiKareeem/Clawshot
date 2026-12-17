"""Source-local text must not move, repeat or replace either native receipt."""

import copy
import json
from types import SimpleNamespace

import pytest

from clawshot.formats import byml, evfl, msbt, rstb, sarc, zsdic
from clawshot.generate import Settings
from clawshot.generate.fill import FillError, validate_generation_settings
from clawshot.patch import age, get_text, items, keys, master_sword, text
from clawshot.patch import pedestal_window as window
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import write


class Chart:
    def __init__(self, name):
        self.name, self.actors, self.events, self.entries = name, [], [], []

    def op(self, actor, operation, query=False):
        found = next((i for i, a in enumerate(self.actors) if a.name == actor), None)
        if found is None:
            found = len(self.actors)
            self.actors.append(evfl.Actor(actor))
        names = self.actors[found].queries if query else self.actors[found].actions
        if operation not in names:
            names.append(operation)
        return found, names.index(operation)

    def action(self, name, actor, operation, next=None, **params):
        a, op = self.op(actor, operation)
        self.events.append(evfl.ActionEvent(name, a, op, next, params))

    def call(self, name, flow, entry, next=None, **params):
        self.events.append(evfl.SubFlowEvent(name, flow, entry, next, params))

    def switch(self, name, actor, operation, cases, **params):
        a, op = self.op(actor, operation, True)
        self.events.append(evfl.SwitchEvent(name, a, op, cases, params))

    def entry(self, name, first):
        self.entries.append((name, first))

    def document(self):
        chart = evfl.Flowchart(self.name, copy.deepcopy(self.actors), copy.deepcopy(self.events))
        indices = {event.name: index for index, event in enumerate(chart.events)}
        for event in chart.events:
            if hasattr(event, "next"):
                event.next = evfl.NONE if event.next is None else indices[event.next]
            if hasattr(event, "cases"):
                event.cases = [(pin, evfl.NONE if at is None else indices[at]) for pin, at in event.cases]
        for name, first in self.entries:
            start = indices[first]
            calls = [i for i in sorted(keys._reachable(chart, start)) if isinstance(chart.events[i], evfl.SubFlowEvent)]
            chart.entry_points.append(evfl.EntryPoint(name, start, calls))
        return evfl.EventFlowFile(self.name, flowchart=chart)


def authored_sources(actor):
    door = Chart("DoorOfTime")
    door.switch(
        "Event23",
        "GameDataActor",
        "EventQueryHavePlayedEvent",
        [(0, "Repeat"), (1, "Event97")],
        EventName="Dm_TimeTemple_0040",
    )
    door.action("Repeat", "GameDataActor", "EventTriggerSetGameDataBool", GameDataName="Synthetic.Repeat", Value=True)
    door.action(
        "Event97",
        "GameSystemActor",
        "EventReserveBancChange",
        NextBanc="SageRoom",
        BootEventName="SageRoom_MeetGanondorf",
    )
    door.action(
        "Event115",
        "PouchSystemActor",
        "EventTriggerAddOrRemovePouchContent",
        "Event98",
        Actor=actor,
        Num=1,
        IsGetEvent=False,
        IsEquipDIrect=False,
        IsSetMessageTargetActorName=True,
    )
    door.call("Event98", "ReplaceEquipmentForEraChange", "EntryPoint0", "Event103")
    door.action(
        "Event103",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        "Event144",
        GameDataName="Sequence_IsChildhood",
        Value=False,
    )
    door.action(
        "Event144", "GameSystemActor", "EventReserveBancChange", NextBanc="SageRoom", BootEventName="SageRoom_MeetRauru"
    )
    door.action("Event142", "GameSystemActor", "EventPreloadBanc", "Event95", BancPath="synthetic adult map")
    door.action("Event95", "EventSystemActor", "EventTransition", "Event101", EventName="Dm_SageRoom_0000")
    door.action("Event101", "EventSystemActor", "EventTransition", "Event96", EventName=window.SOURCE)
    door.action(
        "Event96",
        "GameSystemActor",
        "EventReserveBancChange",
        NextBanc="Market_Adult",
        BootEventName="Market_Adult_AllSage_Start",
    )
    door.entry("DoorOfTime_Draw", "Event23")
    door.entry("SageRoom_MeetGanondorf", "Event115")
    door.entry("SageRoom_MeetRauru", "Event142")
    rauru = Chart(window.SOURCE)
    rauru.call("Event48", keys.POUCH, window.GET, "History", ActorName="Item_Medal_Light")
    rauru.action(
        "History",
        "GameDataActor",
        "EventTriggerSetGameDataBool",
        GameDataName="HavePlayedEvent." + window.SOURCE,
        Value=True,
    )
    rauru.entry("Shine_Get_C18", "Event48")
    pouch = Chart(keys.POUCH)
    pouch.call("ByName", "", "GetPouchContent", ActorName=evfl.Argument("ActorName"))
    pouch.action(
        "Target", "PouchSystemActor", "EventTriggerSetForGetWindow", "Window", Actor=evfl.Argument("ActorName")
    )
    pouch.call("Window", "", "OpenGetWindow", "Add")
    pouch.action(
        "Add",
        "PouchSystemActor",
        "EventTriggerAddOrRemovePouchContent",
        Actor=evfl.Argument("ActorName"),
        Num=1,
        IsGetEvent=False,
    )
    pouch.call("Open", "", "DispatchGetWindow")
    pouch.switch(
        "Dispatch",
        "PouchSystemActor",
        "EventQueryCheckUIMessageTargetActorName",
        [(0, "DefaultCall"), (7, "FireGet"), (8, "WaterGet")],
    )
    pouch.call("DefaultCall", "", "DefaultGetMessage")
    pouch.call("FireGet", "", "DefaultGetMessage", "FireHistory")
    pouch.switch(
        "FireHistory",
        "GameDataActor",
        "EventQueryIsGameDataBoolExp",
        [(0, "FireWithOther"), (1, "FireWithoutOther")],
        GameDataName="Synthetic.OtherWater",
    )
    pouch.action("FireWithOther", "SystemTextNPC", "EventTalk", MessageId="Synthetic:FireWithOther", IsWaitEnd=True)
    pouch.action(
        "FireWithoutOther", "SystemTextNPC", "EventTalk", MessageId="Synthetic:FireWithoutOther", IsWaitEnd=True
    )
    pouch.call("WaterGet", "", "DefaultGetMessage", "WaterHistory")
    pouch.switch(
        "WaterHistory",
        "GameDataActor",
        "EventQueryIsGameDataBoolExp",
        [(0, "WaterWithOther"), (1, "WaterWithoutOther")],
        GameDataName="Synthetic.OtherFire",
    )
    pouch.action("WaterWithOther", "SystemTextNPC", "EventTalk", MessageId="Synthetic:WaterWithOther", IsWaitEnd=True)
    pouch.action(
        "WaterWithoutOther", "SystemTextNPC", "EventTalk", MessageId="Synthetic:WaterWithoutOther", IsWaitEnd=True
    )
    pouch.action("Message", "SystemTextNPC", "EventTalk", "Caption", MessageId=window.NATIVE_MESSAGE, IsWaitEnd=True)
    pouch.action("Caption", "SystemTextNPC", "EventTalk", MessageId="EventFlowMsg/Dm_SY_Get:GetCaption", IsWaitEnd=True)
    for name, first in (
        (window.GET, "ByName"),
        ("GetPouchContent", "Target"),
        ("OpenGetWindow", "Open"),
        ("DispatchGetWindow", "Dispatch"),
        ("DefaultGetMessage", "Message"),
    ):
        pouch.entry(name, first)
    return {chart.name: chart.document() for chart in (door, rauru, pouch)}


@pytest.fixture
def source(tmp_path, monkeypatch):
    table = items.load()
    actor = table.actor("Deku Shield")
    documents = authored_sources(actor)
    for name, document in documents.items():
        path = tmp_path / keys.flow_path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(evfl.write(document))
    pack = tmp_path / text.ACTOR_PACK.format(actor=actor)
    pack.parent.mkdir(parents=True)
    member = f"Actor/{actor}.engine__actor__ActorParam.bgyml"
    pack.write_bytes(
        sarc.write(
            {
                member: byml.write(
                    {"Components": {"ActorNameRef": "Work/Name/FixtureShield.engine__actor__ActorNameRef.gyml"}}
                )
            }
        )
    )
    for language in get_text.LANGUAGES:
        path = tmp_path / text.archive_path(language)
        path.parent.mkdir(parents=True, exist_ok=True)
        files = {
            window.MESSAGES: msbt.write(
                msbt.Msbt(
                    {
                        "GetMessage": [msbt.Tag(2, 23, b"")],
                        "GetCaption": ["synthetic caption"],
                        "Unrelated": [language + " untouched"],
                    },
                    7,
                )
            ),
            text.POUCH_TEXT: msbt.write(msbt.Msbt({"FixtureShield_Name": [language + " synthetic child shield"]}, 7)),
        }
        path.write_bytes(sarc.write(files))
    monkeypatch.setattr(
        window.zsdic.Dictionaries, "from_romfs", lambda _: SimpleNamespace(decompress=lambda p, data: data)
    )
    return tmp_path, table, documents, actor


def compiled(source, prior=()):
    root, table, original, actor = source
    changes = window.changes(root, {master_sword.PEDESTAL: "Deku Shield"}, table, prior_changes=prior)
    charts = {}
    for name in original:
        path = keys.flow_path(name)
        data = (root / path).read_bytes()
        for step in (*prior, changes):
            if path in step:
                data = step[path](data)
        charts[name] = evfl.read(data).flowchart
    return changes, charts, actor


def play(charts, flow, entry, current, args=None):
    chart = charts[flow]
    args = args or {}
    visited = 0

    def run(index, stop=evfl.NONE):
        nonlocal visited
        while index not in (evfl.NONE, stop):
            visited += 1
            assert visited < 200
            event = chart.events[index]
            params = {
                key: args[str(value)] if isinstance(value, evfl.Argument) else value
                for key, value in (getattr(event, "params", None) or {}).items()
            }
            if isinstance(event, evfl.ForkEvent):
                for branch in event.forks:
                    run(branch, event.join)
                index = event.join
                continue
            if isinstance(event, evfl.JoinEvent):
                index = event.next
                continue
            if isinstance(event, evfl.SubFlowEvent):
                if event.flowchart == "ReplaceEquipmentForEraChange":
                    current["equipment_calls"] = current.get("equipment_calls", 0) + 1
                else:
                    play(charts, event.flowchart or flow, event.entry_point, current, params)
            elif isinstance(event, evfl.SwitchEvent):
                operation = chart.actors[event.actor].queries[event.query]
                if operation == "EventQueryHavePlayedEvent":
                    pin = 0 if current.get("HavePlayedEvent." + params["EventName"], False) else 1
                elif operation == "EventQueryIsGameDataBoolExp":
                    pin = 0 if current.get(params["GameDataName"], False) else 1
                else:
                    assert operation == "EventQueryCheckUIMessageTargetActorName"
                    pin = {"Item_Stone_Fire": 7, "Item_Stone_Water": 8}.get(current["window_actor"], 0)
                index = dict(event.cases).get(pin, evfl.NONE)
                continue
            else:
                actor = chart.actors[event.actor]
                operation = actor.actions[event.action]
                current.setdefault("operations", []).append((actor.name, operation))
                if operation == "EventTriggerAddOrRemovePouchContent":
                    item = params["Actor"]
                    current.setdefault("grants", []).append(item)
                    current.setdefault("stock", {})[item] = current.get("stock", {}).get(item, 0) + params["Num"]
                elif operation == "EventTriggerSetForGetWindow":
                    current["window_actor"] = params["Actor"]
                elif operation == "EventTalk":
                    current.setdefault("messages", []).append((params["MessageId"], current["window_actor"]))
                elif operation == "EventTriggerSetGameDataBool":
                    current[params["GameDataName"]] = params["Value"]
                elif operation == "EventReserveBancChange":
                    current["reserved"] = params["BootEventName"]
                elif operation == "EventTransition" and params["EventName"] == window.SOURCE:
                    play(charts, window.SOURCE, "Shine_Get_C18", current)
                else:
                    assert operation in (
                        "EventPreloadBanc",
                        "EventTransition",
                        "EventEventFadeIn",
                        "EventEventFadeOut",
                        "EventTriggerZeldaNotesSimpleAddNPCTalkCount",
                        "EventTriggerZeldaNotesRequestSendDailyScreenShot",
                    )
            index = event.next

    run(chart.entry_point(entry).main_event)


def test_receipt_does_not_move_the_pedestal_grant_or_name_it_as_raurus_item(source):
    changes, charts, actor = compiled(source)
    root, _, original, _ = source
    assert master_sword.DOOR not in changes
    assert charts["DoorOfTime"] == original["DoorOfTime"].flowchart
    current = {}
    play(charts, "DoorOfTime", "DoorOfTime_Draw", current)
    play(charts, "DoorOfTime", current.pop("reserved"), current)
    assert current["stock"] == {actor: 1}
    assert not current.get("messages")
    assert current["Sequence_IsChildhood"] is False
    play(charts, "DoorOfTime", current.pop("reserved"), current)
    assert current["grants"] == [actor, "Item_Medal_Light"]
    assert current["messages"][0] == (window.MESSAGE, "Item_Medal_Light")
    assert current["stock"][actor] == 1
    assert current["equipment_calls"] == 1
    archive_path = text.archive_path("USen")
    written = sarc.read(changes[archive_path]((root / archive_path).read_bytes()))
    parts = msbt.read(written[window.MESSAGES]).messages[window.LABEL]
    assert "Pedestal of Time" in msbt.plain(parts)
    assert "USen synthetic child shield" in msbt.plain(parts)


def test_other_gets_keep_their_original_text_and_grant(source):
    _, charts, _ = compiled(source)
    current = {}
    play(charts, keys.POUCH, window.GET, current, {"ActorName": "Item_Medal_Forest"})
    assert current["grants"] == ["Item_Medal_Forest"]
    assert current["messages"][0] == (window.NATIVE_MESSAGE, "Item_Medal_Forest")


@pytest.mark.parametrize("rauru_done", [False, True])
def test_resumed_rauru_get_still_names_credited_item_once_then_repeat_pull_has_no_grant(source, rauru_done):
    _, charts, actor = compiled(source)
    before = {
        "stock": {actor: 1},
        "Sequence_IsChildhood": False,
        "HavePlayedEvent.Dm_TimeTemple_0040": True,
        "HavePlayedEvent." + window.SOURCE: rauru_done,
    }
    # Replay the native pending Rauru entry with only its persisted item/history
    # values. No custom pending field or receipt bit is introduced by this change.
    resumed = json.loads(json.dumps(before))
    play(charts, "DoorOfTime", "SageRoom_MeetRauru", resumed)
    assert [message for message, _ in resumed["messages"]].count(window.MESSAGE) == 1
    assert resumed["stock"][actor] == 1
    assert actor not in resumed["grants"]
    after = json.loads(json.dumps(resumed))
    old_grants, old_messages = list(after["grants"]), list(after["messages"])
    play(charts, "DoorOfTime", "DoorOfTime_Draw", after)
    assert after["grants"] == old_grants
    assert after["messages"] == old_messages


def test_vanilla_master_sword_is_byte_inert_and_needs_no_resources():
    class NoResources:
        def __fspath__(self):
            raise AssertionError("vanilla pedestal must not read a resource")

    assert window.changes(NoResources(), {master_sword.PEDESTAL: "Master Sword"}, items.load()) == {}


@pytest.mark.parametrize("language", list(get_text.LANGUAGES))
def test_every_locale_preserves_native_messages_and_fits_receipt_box(source, language):
    root, _, _, _ = source
    changes, _, _ = compiled(source)
    path = text.archive_path(language)
    original = sarc.read((root / path).read_bytes())
    written = sarc.read(changes[path]((root / path).read_bytes()))
    before, after = msbt.read(original[window.MESSAGES]), msbt.read(written[window.MESSAGES])
    assert {key: after.messages[key] for key in before.messages} == before.messages
    assert written[text.POUCH_TEXT] == original[text.POUCH_TEXT]
    extra = after.messages[window.LABEL][len(before.messages["GetMessage"]) :]
    assert extra[0] == text.PAGE_BREAK
    for part in extra[1:]:
        if isinstance(part, str):
            assert len(part.split("\n")) <= window.ROWS
            assert all(window.get_text.cells(row) <= window.WIDTH for row in part.split("\n"))
    assert language + " synthetic child shield" in msbt.plain(extra)


def test_declined_reward_names_use_the_rendered_form_without_losing_the_name():
    form = "synthetic declined reward"
    tagged = [
        msbt.Tag(201, 0, b"\x01\x00"),
        msbt.Tag(201, 10, len(form.encode()).to_bytes(2, "little") + form.encode()),
    ]
    assert form in msbt.plain(window.receipt("EUpl", tagged))


@pytest.mark.parametrize(
    "mutation,reason",
    [
        ("bypass_rauru", "bypassed"),
        ("short_compiled_first", "compile before"),
        ("grant_does_not_reach_rauru", "grant does not reach"),
        ("wrong_reward", "qualified native reward window"),
        ("missing_message", "no guaranteed"),
    ],
)
def test_a_configuration_without_the_same_pull_rauru_message_is_refused(source, mutation, reason):
    def changed(data):
        document = evfl.read(data)
        chart = document.flowchart
        if mutation == "bypass_rauru":
            window._event(chart, "Event95").next = chart.events.index(window._event(chart, "Event96"))
        elif mutation == "short_compiled_first":
            window._event(chart, "Event101").params["EventName"] = "Clawshot_FirstPull_Rauru"
        elif mutation == "grant_does_not_reach_rauru":
            window._event(chart, "Event115").next = evfl.NONE
        elif mutation == "wrong_reward":
            window._event(chart, "Event48").params["ActorName"] = "Item_Boomerang"
        else:
            chart.events[chart.entry_point("DefaultGetMessage").main_event].params["MessageId"] = "Other:Message"
        return evfl.write(document)

    flow = (
        "DoorOfTime"
        if mutation in ("bypass_rauru", "short_compiled_first", "grant_does_not_reach_rauru")
        else window.SOURCE
        if mutation == "wrong_reward"
        else keys.POUCH
    )
    with pytest.raises(PatchError, match=reason):
        compiled(source, ({keys.flow_path(flow): changed},))


@pytest.mark.parametrize("free_travel", [False, True])
@pytest.mark.parametrize("rauru_actor", ["Item_Medal_Light", "Item_Stone_Water"])
def test_native_and_shuffled_rauru_with_either_free_travel_state_keep_the_receipt(source, free_travel, rauru_actor):
    def reward(data):
        document = evfl.read(data)
        window._event(document.flowchart, "Event48").params["ActorName"] = rauru_actor
        return evfl.write(document)

    prior = (
        age.changes({}, free_time_travel=free_travel),
        {keys.flow_path(window.SOURCE): reward},
    )
    _, charts, _ = compiled(source, prior)
    current = {}
    play(charts, window.SOURCE, "Shine_Get_C18", current)
    assert current["grants"] == [rauru_actor]
    assert current["messages"][0] == (window.MESSAGE, rauru_actor)


def test_adult_start_is_not_a_silently_supported_native_seed_configuration():
    with pytest.raises(FillError, match="fast_start.*adult.*not a supported"):
        validate_generation_settings(Settings(fast_start=("adult",)))


def test_common_writer_preserves_pedestal_messages_and_every_existing_allocation(
    source, zsdic_pack, monkeypatch, tmp_path_factory
):
    root, _, _, _ = source
    changes, _, _ = compiled(source)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    original = {path: (root / path).read_bytes() for path in changes}
    table = rstb.ResourceSizeTable(names={"UnrelatedNamedEntry": 7654})
    table.set("Unrelated.bin", 1 << 20)
    table.set(keys.flow_path(keys.POUCH), 1 << 20)
    for path, content in original.items():
        if not table.get(path):
            table.set(path, rstb.required_size(path, len(content)))
        (root / path).write_bytes(dictionaries.compress(path, content))
    table_path = root / rstb.TABLE_PATH
    table_path.parent.mkdir(parents=True)
    table_path.write_bytes(dictionaries.compress(rstb.TABLE_PATH, rstb.write(table)))
    monkeypatch.setattr(zsdic.Dictionaries, "from_romfs", lambda _: dictionaries)
    out = tmp_path_factory.mktemp("pedestal-output")
    write(Plan([], [], []), root, out, extra_changes=(changes,))
    final = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    assert final.names == table.names
    assert final.get("Unrelated.bin") == table.get("Unrelated.bin")
    for path, content in original.items():
        output = dictionaries.decompress(path, (out / "romfs" / path).read_bytes())
        assert output == changes[path](content)
        assert final.get(path) == max(table.get(path), rstb.required_size(path, len(output)))
    assert final.get(keys.flow_path(keys.POUCH)) == 1 << 20
