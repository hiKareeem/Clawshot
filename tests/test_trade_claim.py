"""Synthetic grants and conversations catch early/reset waits and repeated final rewards."""

import pytest
from test_trade_claim_dump import assert_receipt_contract

from clawshot.formats import evfl
from clawshot.patch import bags, trade_claim, trade_handins, trade_no_spoil

CHECKS, _ = trade_handins.load()
FINAL = CHECKS["DMT Biggoron"]


def test_disabled_claim_adapter_needs_no_dump_and_returns_no_changes(tmp_path):
    assert trade_claim.build(tmp_path / "absent-dump", enabled=False) == {}


def receipt_graph(count=1):
    chart = evfl.Flowchart(
        "SyntheticClaimReceipt",
        [
            evfl.Actor(
                "PouchSystemActor",
                actions=["EventTriggerAddOrRemovePouchContent"],
                params={"EventMemberCreateMethod": 0},
            ),
            evfl.Actor("Synthetic", actions=["Continue"]),
        ],
        [
            *[
                evfl.ActionEvent(f"Commit{i}", 0, 0, i + 1, {"Actor": evfl.Argument("ActorName"), "Num": 1})
                for i in range(count)
            ],
            evfl.ActionEvent("Tail", 1, 0),
        ],
        [evfl.EntryPoint("Give", 0)],
    )
    commits = tuple(event.name for event in chart.events[:-1])
    return evfl.EventFlowFile(chart.name, flowchart=chart), commits


def receipt(count=1):
    document, commits = receipt_graph(count)
    data = evfl.write(document)
    return evfl.read(trade_claim.receipt_transform(document.name, commits)(data))


def run(
    document,
    *,
    entry="Give",
    reward=trade_claim.CLAIM,
    stock=None,
    fields=None,
    now=0,
    succeeds=(True,),
    trace=None,
    start=None,
    stop=evfl.NONE,
):
    chart = document.flowchart
    stock, fields = dict(stock or {}), dict(fields or {})
    outcomes = iter(succeeds)
    effects = []
    index = chart.entry_point(entry).main_event if start is None else start
    for _ in range(1000):
        if index == evfl.NONE or index == stop:
            if trace is not None and stop != evfl.NONE and index == stop:
                trace.append(("continue",))
            return stock, fields, effects
        event = chart.events[index]
        if isinstance(event, evfl.SubFlowEvent):
            if event.flowchart == "Dm_SY_GetInEvent":
                assert event.entry_point == "GetInEventItemSwordBiggoron"
                if next(outcomes):
                    stock[event.params["ActorName"]] = 1
                    effects.append("final_reward")
            else:
                assert not event.flowchart
                effects.append(event.entry_point)
            index = event.next
            continue
        actor = chart.actors[event.actor]
        params = event.params or {}
        if isinstance(event, evfl.SwitchEvent):
            command = actor.queries[event.query]
            if command == "EventQueryIsExistInPouch":
                answer = stock.get(params["Actor"], 0) >= params["Num"]
                if trace is not None and params["Actor"] == trade_claim.CLAIM:
                    trace.append(("claim_guard", stock.get(trade_claim.CLAIM, 0)))
            elif command == "EventQueryIsGameDataBool":
                answer = fields.get(params["GameDataName"], False)
            elif command == "EventQueryIsGameDataBoolExp":
                name = params["GameDataName"]
                if name == trade_handins.ALL_CHECKS_DONE:
                    answer = all(fields.get(check.flag, False) for check in CHECKS.values())
                else:
                    answer = fields.get(name, False)
            elif command == "EventQueryCheckElapsedTime":
                answer = now - fields.get(params["GameDataName"], 0) >= params["ElapsedHour"]
            elif command == "EventQueryIsGameDataString64":
                answer = fields[params["GameDataName"]] == params["Value"]
            elif command == "EventQueryCanAddToPorch":
                answer = True
            else:
                raise AssertionError(command)
            index = dict(event.cases)[0 if answer else 1]
            continue
        command = actor.actions[event.action]
        if command == "EventTriggerAddOrRemovePouchContent":
            name = reward if isinstance(params["Actor"], evfl.Argument) else params["Actor"]
            if next(outcomes):
                stock[name] = min(1, max(0, stock.get(name, 0) + params["Num"]))
                if trace is not None:
                    trace.append(("grant", name))
        elif command == "EventTriggerSetGameDataString64":
            value = params["Value"]
            fields[params["GameDataName"]] = reward if isinstance(value, evfl.Argument) else value
        elif command == "EventTriggerSetDayTimeStruct":
            assert params == {"GameDataName": trade_claim.TIMESTAMP}
            fields[trade_claim.TIMESTAMP] = now
            effects.append("stamp")
        elif command in ("EventTriggerSetGameDataBool", "EventTriggerSetGameDataFloat"):
            fields[params["GameDataName"]] = params["Value"]
            effects.append(params["GameDataName"])
        elif command == "EventExecuteProgressChallengeStep":
            effects.append((params["ChallengeName"], params["StepName"]))
        else:
            effects.append(command)
            if trace is not None and command == "Continue":
                trace.append(("continue",))
        index = event.next
    raise AssertionError("Claim flow lost its continuation or cycles")


def test_first_successful_claim_receipt_preserves_coowned_items_and_minigame_clock():
    fields = {"MiniGame_TimerValue": 8012.125, "MiniGame_TimerValueLimit": 0.0}
    held = dict.fromkeys(trade_no_spoil.ITEMS, 1)
    stock, actual, effects = run(receipt(2), stock=held, fields=fields, now=0, succeeds=(False, True))
    assert stock == held | {trade_claim.CLAIM: 1}
    assert actual == fields | {trade_claim.TIMESTAMP: 0, trade_claim.STARTED: True}
    assert effects == ["stamp", trade_claim.STARTED, "Continue"]


@pytest.mark.parametrize(
    "reward,stock,succeeds",
    [(trade_claim.CLAIM, {}, (False,)), ("SyntheticOther", {trade_claim.CLAIM: 1}, (True,))],
)
def test_failed_or_unrelated_grant_cannot_start_wait_from_already_owned_output(reward, stock, succeeds):
    _, actual, effects = run(receipt(), reward=reward, stock=stock, now=100, succeeds=succeeds)
    assert actual == {}
    assert effects == ["Continue"]


@pytest.mark.parametrize("stock", [{trade_claim.CLAIM: 1}, {}])
def test_duplicate_or_later_reacquisition_cannot_restart_first_wait(stock):
    fields = {trade_claim.STARTED: True, trade_claim.TIMESTAMP: 17}
    _, actual, effects = run(receipt(), stock=stock, fields=fields, now=200)
    assert actual == fields
    assert effects == ["Continue"]


def bag_receipt(flow=bags.FLOW, commit="Event0"):
    document, _ = receipt_graph()
    chart = document.flowchart
    document.name = chart.name = flow
    chart.events[0].name = commit
    chart.actors.append(evfl.Actor("GameDataActor", params={"EventMemberCreateMethod": 0}))
    native = evfl.read(evfl.write(document))
    compiler = bags.transform if flow == bags.FLOW else bags.handover_transform
    before = evfl.read(compiler(evfl.write(document)))
    after = evfl.read(trade_claim.receipt_transform(flow, (commit,))(evfl.write(before)))
    return before, after, native.flowchart


@pytest.mark.parametrize(
    "flow,commit",
    [
        (bags.FLOW, "Event0"),
        (bags.HANDOVER_FLOW, "Event124"),
        (bags.HANDOVER_FLOW, "Event442"),
        (bags.HANDOVER_FLOW, "Event430"),
    ],
)
@pytest.mark.parametrize(
    "reward,held,companion",
    [(content[0], {}, tiers[0]) for content, tiers in bags.FAMILIES.values()]
    + [(content[0], {tiers[-1]: 1}, None) for content, tiers in bags.FAMILIES.values()]
    + [
        (trade_claim.CLAIM, {}, None),
        (trade_claim.CLAIM, {trade_claim.CLAIM: 1}, None),
        ("Item_Boomerang", {trade_claim.CLAIM: 1}, None),
    ],
)
def test_first_capture_after_bags_keeps_capacity_original_reward_and_continuation(
    flow, commit, reward, held, companion
):
    before, after, native = bag_receipt(flow, commit)
    assert_receipt_contract(before.flowchart, after.flowchart, native)
    trace = []
    stock, fields, effects = run(after, reward=reward, stock=held, now=77, succeeds=(True, True), trace=trace)
    expected_stock = held | {reward: 1}
    if companion is not None:
        expected_stock[companion] = 1
    assert stock == expected_stock
    expected_fields = {bags.MESSAGE_TARGET: reward}
    expected_effects = ["Continue"]
    if reward == trade_claim.CLAIM and not held:
        expected_fields |= {trade_claim.TIMESTAMP: 77, trade_claim.STARTED: True}
        expected_effects = ["stamp", trade_claim.STARTED, "Continue"]
    assert fields == expected_fields
    assert effects == expected_effects
    expected_trace = [] if companion is None else [("grant", companion)]
    expected_trace += [("claim_guard", held.get(trade_claim.CLAIM, 0)), ("grant", reward)]
    if not held.get(trade_claim.CLAIM):
        expected_trace.append(("claim_guard", int(reward == trade_claim.CLAIM)))
    expected_trace.append(("continue",))
    assert trace == expected_trace


def test_receipt_contract_rejects_a_bag_continuation_that_loses_the_original_reward():
    before, after, native = bag_receipt()
    lost = next(
        (index, node)
        for index, node in enumerate(before.flowchart.events)
        if isinstance(node, evfl.ActionEvent) and node.name.startswith(bags.PREFIX)
    )
    after.flowchart.events[lost[0]].next = before.flowchart.events[lost[1].next].next
    with pytest.raises(AssertionError):
        assert_receipt_contract(before.flowchart, after.flowchart, native)


@pytest.mark.parametrize("field", ("actor", "action", "next"))
def test_receipt_contract_rejects_changes_to_a_native_event_by_identity(field):
    before, after, native = bag_receipt()
    grant = next(node for node in after.flowchart.events if node.name == "Event0")
    if field == "action":
        after.flowchart.actors[grant.actor].actions.append("SyntheticWrongAction")
    setattr(grant, field, evfl.NONE if field == "next" else 1)
    with pytest.raises(AssertionError):
        assert_receipt_contract(before.flowchart, after.flowchart, native)


def conversation():
    actors = [
        evfl.Actor("GameDataActor", queries=["EventQueryIsGameDataBoolExp", "EventQueryCheckElapsedTime"]),
        evfl.Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"]),
        evfl.Actor("ChallengeSystemActor", actions=["EventExecuteProgressChallengeStep"]),
        evfl.Actor("Synthetic", actions=["NativeOtherTalk", "Init", "Waiting", "ReadyTalk", "DoneTalk"]),
    ]
    events = []

    def add(node):
        events.append(node)
        return len(events) - 1

    other = add(evfl.ActionEvent("Other", 3, 0))
    waiting = add(evfl.ActionEvent("Waiting", 3, 2))
    ready = add(evfl.ActionEvent("ReadyTalk", 3, 3))
    done_talk = add(evfl.ActionEvent("DoneTalk", 3, 4))
    completed = {"GameDataName": "SubEvent_GetSwordBigGoron_IsCompleted_Exp"}
    grant = add(
        evfl.SubFlowEvent(
            "Event123", "Dm_SY_GetInEvent", "GetInEventItemSwordBiggoron", params={"ActorName": FINAL.vanilla}
        )
    )
    readers = {}
    for name, hours in trade_claim._ELAPSED.items():
        readers[name] = add(
            evfl.SwitchEvent(
                name,
                0,
                1,
                [(0, grant if name != "Event82" else ready), (1, waiting)],
                {"GameDataName": trade_claim.TIMESTAMP, "ElapsedHour": hours, "ElapsedMinute": 0},
            )
        )
    shown = add(evfl.SwitchEvent("Event49", 0, 0, [(0, done_talk), (1, readers["Event71"])], completed))
    talk = add(evfl.SwitchEvent("Event238", 0, 0, [(0, done_talk), (1, readers["Event82"])], completed))
    init = add(evfl.ActionEvent("Event0", 3, 1, shown))
    for name in FINAL.skip:
        add(evfl.ActionEvent(name, 1, 0, params={"Actor": "SyntheticKnife", "Num": -1}))
    stage = add(
        evfl.ActionEvent("Event89", 2, 0, params={"ChallengeName": trade_handins.QUEST, "StepName": "Complete"})
    )
    events[grant].next = stage
    chart = evfl.Flowchart(
        trade_claim.BIGGORON,
        actors,
        events,
        [
            evfl.EntryPoint("Talk", other),
            evfl.EntryPoint("SubEvent_GetSwordBigGoron_Step11", init),
            evfl.EntryPoint("DirectGrant", grant),
            evfl.EntryPoint("NativeClaimTalk", talk),
        ],
    )
    data = evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart))
    data = trade_handins.caller_transform([FINAL], {FINAL.name: "SyntheticReward"}, {"Event89": "Complete"})(data)
    return evfl.read(trade_claim.wait_transform(data))


@pytest.mark.parametrize("entry", ["SubEvent_GetSwordBigGoron_Step11", "DirectGrant"])
@pytest.mark.parametrize("started,stock,hours", [(False, 1, 100), (True, 0, 100), (True, 1, 71)])
def test_final_reward_requires_current_claim_explicit_start_and_full_wait(entry, started, stock, hours):
    fields = {trade_claim.STARTED: started, trade_claim.TIMESTAMP: 10}
    inventory, actual, effects = run(
        conversation(), entry=entry, stock={trade_claim.CLAIM: stock}, fields=fields, now=10 + hours
    )
    assert "SyntheticReward" not in inventory
    assert FINAL.flag not in actual
    assert "final_reward" not in effects


def test_mature_remote_claim_gives_assigned_reward_once_without_eyedrops_and_keeps_claim():
    document = conversation()
    fields = {trade_claim.STARTED: True, trade_claim.TIMESTAMP: 10}
    stock, fields, effects = run(
        document,
        entry="SubEvent_GetSwordBigGoron_Step11",
        stock={trade_claim.CLAIM: 1},
        fields=fields,
        now=82,
    )
    assert stock == {trade_claim.CLAIM: 1, "SyntheticReward": 1}
    assert fields[FINAL.flag] is True
    assert fields[trade_claim.TIMESTAMP] == 10
    assert effects.count("final_reward") == 1
    assert (trade_handins.QUEST, "Complete") not in effects
    _, actual, repeated = run(document, entry="SubEvent_GetSwordBigGoron_Step11", stock=stock, fields=fields, now=100)
    assert actual == fields
    assert "final_reward" not in repeated
    assert "DoneTalk" in repeated


def test_remote_claim_normal_talk_uses_wait_and_done_routes_without_other_trade_progress():
    document = conversation()
    fields = {trade_claim.STARTED: True, trade_claim.TIMESTAMP: 10}
    for hours, expected in [(60, "Waiting"), (72, "ReadyTalk")]:
        _, actual, effects = run(document, entry="Talk", stock={trade_claim.CLAIM: 1}, fields=fields, now=10 + hours)
        assert actual == fields
        assert effects == [expected]
    _, _, effects = run(document, entry="Talk", fields=fields | {FINAL.flag: True}, now=100)
    assert effects == ["DoneTalk"]
    _, _, effects = run(document, entry="Talk", now=100)
    assert effects == ["NativeOtherTalk"]


def test_later_eyedrops_scene_neither_starts_nor_resets_claim_wait():
    chart = evfl.Flowchart(
        trade_claim.PRODUCER,
        [
            evfl.Actor("GameDataActor", actions=["EventTriggerSetDayTimeStruct"]),
            evfl.Actor("Synthetic", actions=["Continue"]),
        ],
        [
            evfl.ActionEvent("Event63", 0, 0, 1, {"GameDataName": trade_claim.TIMESTAMP}),
            evfl.ActionEvent("Tail", 1, 0),
        ],
        [evfl.EntryPoint("C09", 0)],
    )
    document = evfl.EventFlowFile(chart.name, flowchart=chart)
    patched = evfl.read(trade_claim.timestamp_cutover(evfl.write(document)))
    for fields in ({}, {trade_claim.STARTED: True, trade_claim.TIMESTAMP: 10}):
        _, actual, effects = run(patched, entry="C09", fields=fields, now=200)
        assert actual == fields
        assert effects == ["Continue"]
    assert document.flowchart.events == patched.flowchart.events
