"""Synthetic bowling previews, completion sequence and fixed upgrade contracts."""

from copy import deepcopy
from dataclasses import replace

import pytest

from clawshot.census import gifts as gift_census
from clawshot.census.definitions import Definition
from clawshot.census.gifts import Gift
from clawshot.formats import byml, evfl, zsdic
from clawshot.generate import Settings, prepare
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import event_lines, gifts
from clawshot.patch.items import load as actors
from clawshot.progressive import TIERED_GIFTS
from clawshot.world.load import load_spec

FLOW = gifts.BOWLING_FLOW
FIRST = "MiniGame_BombchuBowling_ClearFirstTime"
SECOND = "MiniGame_BombchuBowling_ClearSecondTime"
THIRD = "MiniGame_BombchuBowling_ClearThirdTime"
PRIZE = "MiniGame_BombchuBowling_Prize"
PROGRESS = "MiniGame_BombchuBowling_Progress"
OPERATOR = "Npc_Hylia_067_Shop_Child"
MESSAGE = f"EventFlowMsg/{OPERATOR}:Talk_"
FIRST_ITEM, SECOND_ITEM, FILLER = "Item_Boomerang", "Item_Hookshot", "Obj_Rupee_Red"
FINISH = "MiniGame_BombchuBowling_BulletsNoneFinish"
END = "MiniGame_BombchuBowling_End"
ROLLBACK = "MiniGame_BombchuBowling_WeaponRollback"


def chart():
    # Author the prize decisions and the failure actions exercised here; stop at the other native continuations.
    nodes = []

    def add(event, *targets):
        nodes.append((event, targets))

    def switch(number, flag, yes, no):
        add(evfl.SwitchEvent(f"Event{number}", 0, 0, params={"GameDataName": flag, "Index": -1}), yes, no)

    def pouch(number, yes, no):
        add(evfl.SwitchEvent(f"Event{number}", 1, 0, params={"Actor": "Item_BombBag_Medium", "Num": 1}), yes, no)

    def action(number, actor, slot, params, continuation):
        add(evfl.ActionEvent(f"Event{number}", actor, slot, params=params), continuation)

    def flag_write(number, flag, value, continuation):
        action(number, 0, 0, {"GameDataName": flag, "Index": -1, "Value": value}, continuation)

    def talk(number, label, continuation, *, speaker=2):
        action(number, speaker, 0, {"MessageId": MESSAGE + label}, continuation)

    def call(number, entry, continuation):
        add(evfl.SubFlowEvent(f"Event{number}", "", entry), continuation)

    switch(4, SECOND, 241, 5)
    switch(5, FIRST, 250, 342)
    switch(241, THIRD, 30, 110)
    pouch(3, 373, 371)
    talk(342, "37", 341)
    talk(250, "33", 3, speaker=3)
    talk(371, "06", 341)
    talk(373, "22", 341)
    talk(110, "33", 376, speaker=3)
    talk(376, "05", 85)
    talk(30, "12", 41)

    switch(209, PRIZE, 210, 58)
    switch(210, SECOND, 248, 211)
    switch(211, FIRST, 212, 213)
    switch(248, THIRD, 214, 244)
    talk(213, "36", 242, speaker=3)
    talk(212, "31", 331, speaker=3)
    talk(244, "30", 332, speaker=3)
    talk(214, "32", 333, speaker=3)

    flag_write(314, PRIZE, True, 300)
    switch(300, SECOND, 307, 305)
    switch(305, FIRST, 310, 311)
    switch(307, THIRD, 256, 308)
    talk(311, "73", 299)
    talk(310, "74", 299)
    talk(308, "72", 299)
    talk(256, "71", 299)

    switch(73, FIRST, 72, 309)
    switch(72, SECOND, 260, 76)
    pouch(76, 306, 304)
    switch(260, THIRD, 81, 143)
    for number, item in (
        (143, "Obj_Heart_Piece"),
        (304, "Item_BombBag_Medium"),
        (306, "Item_BombBag_Large"),
        (309, "Item_BombchuBundle_Medium"),
        (81, FILLER),
    ):
        add(evfl.SubFlowEvent(f"Event{number}", "NpcCommon", "Give", params={"ReveiveItem": item}), 93)
    call(93, "MiniGameClearCount", 98)
    switch(87, SECOND, 273, 88)
    switch(88, FIRST, 90, 89)
    flag_write(89, FIRST, True, 92)
    flag_write(90, SECOND, True, 91)

    action(164, 4, 0, {"Type": 1}, 280)
    action(280, 2, 1, {"Bool": True}, 114)
    talk(114, "34", 121)
    action(18, 5, 0, {"ChallengeStep": "Ready"}, 20)
    action(20, 0, 1, {"GameDataName": PROGRESS, "Index": -1, "Value": 0}, 9)
    action(9, 5, 1, None, 107)
    call(107, ROLLBACK, 142)
    flag_write(142, PRIZE, False, 188)

    for number in (341, 85, 41, 58, 242, 331, 332, 333, 299, 98, 273, 92, 91, 121, 28, 188):
        add(evfl.JoinEvent(f"Event{number}"))
    index = {event.name: i for i, (event, _) in enumerate(nodes)}
    for event, targets in nodes:
        if isinstance(event, evfl.SwitchEvent):
            event.cases = [(case, index[f"Event{n}"]) for case, n in enumerate(targets)]
        elif targets:
            (target,) = targets
            event.next = index[f"Event{target}"]
    entries = {
        "Initial": 4,
        "Counter": 209,
        "PostWin": 314,
        "Win": 73,
        "MiniGameClearCount": 87,
        FINISH: 164,
        END: 18,
        ROLLBACK: 28,
    }
    return evfl.Flowchart(
        FLOW,
        [
            evfl.Actor(
                "GameDataActor",
                actions=[gifts.SET_ACTION, "EventTriggerSetGameDataInt"],
                queries=[gifts.READ_QUERY],
            ),
            evfl.Actor("PouchSystemActor", queries=["EventQueryIsExistInPouch"]),
            evfl.Actor(OPERATOR, actions=["EventTalk", "EventTriggerAIScheduleSetAwaken"]),
            evfl.Actor("Npc_EventStarter", actions=["EventTalk"]),
            evfl.Actor("UISystemActor", actions=["EventShowFinish"]),
            evfl.Actor(
                "ChallengeSystemActor",
                actions=["EventExecuteRollbackChallengeStep", "EventClosePlayerStatusMiniGame"],
            ),
        ],
        [event for event, _ in nodes],
        [evfl.EntryPoint(entry, index[f"Event{root}"]) for entry, root in entries.items()],
    )


def changes():
    out = []
    for check, events, item in [
        (
            gifts.BOWLING_FIRST,
            [("Event304", "Item_BombBag_Medium"), ("Event306", "Item_BombBag_Large")],
            FIRST_ITEM,
        ),
        (gifts.BOWLING_SECOND, [("Event143", "Obj_Heart_Piece")], SECOND_ITEM),
    ]:
        steps = tuple(
            Gift(f"{FLOW}/{e}", "npc_gift", FLOW, "f", (), e, "NpcCommon:Give", "ReveiveItem", old, "Market")
            for e, old in events
        )
        out.append(gifts.GiftChange(gifts.Rule(check, "swap"), steps, item))
    return out


def run(fc, state, entry="Win", owns_upgrade=False):
    trace = []

    def visit(root):
        i = fc.entry_point(root).main_event
        while i != evfl.NONE:
            event = fc.events[i]
            if isinstance(event, evfl.SwitchEvent):
                query = fc.actors[event.actor].queries[event.query]
                if query == gifts.READ_QUERY:
                    yes = state.get(event.params["GameDataName"], False)
                else:
                    assert query == "EventQueryIsExistInPouch"
                    yes = owns_upgrade
                i = dict(event.cases)[0 if yes else 1]
                continue
            if isinstance(event, evfl.SubFlowEvent):
                if event.flowchart == "NpcCommon":
                    trace.append(event.params["ReveiveItem"])
                else:
                    if event.entry_point == ROLLBACK:
                        trace.append(ROLLBACK)
                    visit(event.entry_point)
            elif isinstance(event, evfl.ActionEvent):
                action = fc.actors[event.actor].actions[event.action]
                if action in (gifts.SET_ACTION, "EventTriggerSetGameDataInt"):
                    state[event.params["GameDataName"]] = event.params["Value"]
                elif action == "EventTalk":
                    trace.append(event.params["MessageId"])
                else:
                    trace.append(action)
            i = event.next

    visit(entry)
    return trace


@pytest.mark.parametrize("owns_upgrade", [False, True])
@pytest.mark.parametrize(
    ("state", "initial", "counter", "postwin", "payout"),
    [
        ({}, ["06"], "31", "74", FIRST_ITEM),
        ({FIRST: True}, ["33", "05"], "30", "72", SECOND_ITEM),
        ({FIRST: True, SECOND: True, THIRD: False}, ["12"], "32", "71", FILLER),
        ({FIRST: True, SECOND: True, THIRD: True}, ["12"], "32", "71", FILLER),
    ],
)
def test_previews_follow_the_next_win_not_prize_history_or_owned_bag(
    state, initial, counter, postwin, payout, owns_upgrade
):
    data = evfl.write(evfl.EventFlowFile(FLOW, flowchart=chart()))
    fc = evfl.read(gifts.flow_transform(FLOW, changes())(data)).flowchart
    assert run(fc, dict(state), "Initial", owns_upgrade) == [MESSAGE + label for label in initial]
    assert run(fc, {**state, PRIZE: True}, "Counter", owns_upgrade) == [MESSAGE + counter]
    assert run(fc, dict(state), "PostWin", owns_upgrade) == [MESSAGE + postwin]
    assert run(fc, dict(state), owns_upgrade=owns_upgrade) == [payout]


@pytest.mark.parametrize("owns_upgrade", [False, True])
def test_first_second_then_native_filler_survive_save_and_failed_round(owns_upgrade):
    fc = chart()
    gifts.patch_flowchart(fc, FLOW, changes())
    fc = evfl.read(evfl.write(evfl.EventFlowFile(FLOW, flowchart=fc))).flowchart
    reset = {PROGRESS: 0, PRIZE: False}

    def lose(state):
        state.update({PROGRESS: 2, PRIZE: True})
        assert run(fc, state, FINISH) == ["EventShowFinish", "EventTriggerAIScheduleSetAwaken", MESSAGE + "34"]
        assert run(fc, state, END) == [
            "EventExecuteRollbackChallengeStep",
            "EventClosePlayerStatusMiniGame",
            ROLLBACK,
        ]
        assert run(fc, state, "Counter") == []

    state = {}
    lose(state)
    assert state == reset
    assert run(fc, state, owns_upgrade=owns_upgrade) == [FIRST_ITEM]
    assert state == {**reset, FIRST: True}
    state = dict(state)  # Saved clears survive between visits.
    lose(state)
    assert state == {**reset, FIRST: True}
    assert run(fc, state, owns_upgrade=owns_upgrade) == [SECOND_ITEM]
    assert state == {**reset, FIRST: True, SECOND: True, THIRD: True}
    assert run(fc, state, owns_upgrade=owns_upgrade) == [FILLER]
    assert state == {**reset, FIRST: True, SECOND: True, THIRD: True}


def test_fixed_tier_selection_does_not_require_an_owned_rental_weapon():
    from clawshot.generate import Settings, prepare
    from clawshot.world.load import load_spec

    _, world = prepare(load_spec(), Settings(shuffle=gifts.GIFT_TYPES))
    census, definitions = [], []
    for check, (_, native) in TIERED_GIFTS.items():
        for n, actor in enumerate(sorted(native)):
            step = Gift(
                f"Synthetic{check}/Event{n}",
                "npc_gift",
                "Synthetic",
                "f",
                (),
                f"Event{n}",
                "W:G",
                "ActorName",
                actor,
                "",
            )
            census.append(step)
            definitions.append(Definition(step.id, step.kind, "", step.id, actor, check))
    assert set(gifts.seed_checks(world, census, definitions, gifts.load(), actors())) == set(TIERED_GIFTS)


def test_stale_bowling_order_refuses():
    fc = chart()
    next(event for event in fc.events if event.name == "Event73").cases.reverse()
    with pytest.raises(gifts.GiftPatchError, match="stale bowling prize order"):
        gifts.patch_flowchart(fc, FLOW, changes())


def test_stale_bowling_preview_refuses_before_touching_payout_or_earlier_previews():
    fc = chart()
    next(event for event in fc.events if event.name == "Event308").params["MessageId"] = MESSAGE + "73"
    original = deepcopy(fc)
    with pytest.raises(gifts.GiftPatchError, match="stale bowling prize preview: .*Event308"):
        gifts.patch_flowchart(fc, FLOW, changes())
    assert fc == original


def test_bowling_without_gifts_keeps_the_serialized_native_order():
    data = evfl.write(evfl.EventFlowFile(FLOW, flowchart=chart()))
    assert gifts.flow_transform(FLOW, [])(data) == data


@pytest.mark.parametrize("owned", [False, True])
def test_unchanged_pool_assignment_still_fixes_order_and_ownership_dependent_tier(owned):
    from clawshot.census.definitions import load

    census = [s for c in changes() for s in c.steps]
    vanilla = {gifts.BOWLING_FIRST: "Bomb Bag (30)", gifts.BOWLING_SECOND: "Piece of Heart"}
    step = gifts.seed_step(list(vanilla), census, load(), gifts.load(), actors(), vanilla, {FLOW: "f"})
    data = evfl.write(evfl.EventFlowFile(FLOW, flowchart=chart()))
    fc = evfl.read(step(vanilla)["f"](data)).flowchart
    state = {}
    assert run(fc, state, owns_upgrade=owned) == ["Item_BombBag_Medium"]
    assert run(fc, state, owns_upgrade=owned) == ["Obj_Heart_Piece"]
    assert run(fc, state, owns_upgrade=owned) == [FILLER]


@pytest.fixture
def bowling_romfs(tmp_path, zsdic_pack):
    """A synthetic dump with only Bowling's two grants and the common grant wrapper."""
    codec = zsdic.Dictionaries.from_pack(zsdic_pack)
    raw = evfl.write(evfl.EventFlowFile(FLOW, flowchart=chart()))
    common = evfl.Flowchart(
        "NpcCommon",
        [evfl.Actor(gift_census.GIVE_ACTOR, actions=[gift_census.GIVE_ACTION])],
        [evfl.ActionEvent("GiveItem", 0, 0, params={"Actor": evfl.Argument("ReveiveItem"), "Num": 1})],
        [evfl.EntryPoint("Give", 0)],
    )
    flow_path = f"Event/EventFlow/{FLOW}.bfevfl.zs"
    for name, data in {
        flow_path: raw,
        "Event/EventFlow/NpcCommon.bfevfl.zs": evfl.write(evfl.EventFlowFile("NpcCommon", flowchart=common)),
        gift_census.EVENT_SETTING: byml.write([]),
        gift_census.FLOW_VERSIONS: byml.write({"Versions": {}}),
        "Banc/Synthetic/Synthetic_Static.bcett.byml.zs": byml.write({"Actors": []}),
        gifts.GAME_DATA_LIST: byml.write({"Data": {"Bool64bitKey": []}}),
    }.items():
        file = tmp_path / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(codec.compress(name, data))
    dictionary_file = tmp_path / zsdic.PACK_PATH
    dictionary_file.parent.mkdir(parents=True, exist_ok=True)
    dictionary_file.write_bytes(zsdic_pack)
    return tmp_path, flow_path, raw


@pytest.mark.parametrize("kind", ["Song", "Gift", "NPC"])
def test_setup_limits_new_previews_to_shuffled_bowling_prizes(kind, bowling_romfs):
    romfs, flow_path, raw = bowling_romfs
    settings = Settings.from_string(Settings(shuffle=("Chest", kind)).to_string())
    spec, effective, step = gifts.seed_setup(romfs, load_spec(), settings)
    _, world = prepare(spec, effective)
    enabled = kind != "Song"
    selected = set(shuffled_locations(world, effective))
    assert selected.intersection(gifts.BOWLING_CHECKS) == (set(gifts.BOWLING_CHECKS) if enabled else set())
    vanilla = {name: world.locations[name].vanilla for name in gifts.BOWLING_CHECKS}
    transforms = step(vanilla)
    assert set(transforms) == {flow_path}
    output = transforms[flow_path](raw)
    after = evfl.read(output).flowchart
    expected = chart()
    index = {event.name: i for i, event in enumerate(expected.events)}

    # Independent legacy normalization: bag, heart, repeat filler and the native third-clear marker.
    expected.events[index["Event73"]].cases[1] = (1, index["Event76"])
    expected.events[index["Event72"]].cases = [(0, index["Event81"]), (1, index["Event143"])]
    expected.events[index["Event306"]].params["ReveiveItem"] = "Item_BombBag_Medium"
    heart = expected.events[index["Event143"]]
    (added,) = after.events[len(expected.events) :]
    expected.events[index["Event143"]] = replace(heart, next=len(expected.events))
    expected.events.append(
        evfl.ActionEvent(added.name, 0, 0, heart.next, {"GameDataName": THIRD, "Index": -1, "Value": True})
    )
    if enabled:
        for number, yes, no in ((4, 30, 5), (210, 214, 211), (300, 256, 305)):
            expected.events[index[f"Event{number}"]].cases = [(0, index[f"Event{yes}"]), (1, index[f"Event{no}"])]
        expected.events[index["Event250"]].next = index["Event371"]
        for number, label in ((342, "06"), (371, "05"), (213, "31"), (212, "30"), (311, "74"), (310, "72")):
            expected.events[index[f"Event{number}"]].params["MessageId"] = MESSAGE + label
    assert after == expected
    assert output == evfl.write(evfl.EventFlowFile(FLOW, flowchart=expected))
    state = {}
    assert [run(after, state) for _ in range(3)] == [
        ["Item_BombBag_Medium"],
        ["Obj_Heart_Piece"],
        [FILLER],
    ]
    # An unshuffled prize cannot request either new template or an old name replacement.
    assert event_lines.moved_lines(event_lines.load(), vanilla, vanilla, actors().actor) == {}
