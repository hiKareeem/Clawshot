"""Synthetic event execution: source lifecycle, target attribution, native controls."""

import copy

import pytest
from test_fire_cells import game_data as fire_cell_game_data
from test_mido_schedule import game_data as mido_game_data
from test_mido_schedule import schedule as mido_schedule
from test_richard import module_fixture, native_shaped_quest

from clawshot import patch as patch_api
from clawshot.census.gifts import FLOW_VERSIONS
from clawshot.formats import byml, evfl, msbt, rstb, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import getitem, key_text, keys, ocarina, richard, scene_handoff, story_gates, text
from clawshot.patch.key_targets import DungeonGrant
from clawshot.patch.key_text import labels
from clawshot.patch.plan import ChestChange, Plan
from clawshot.progressive import CHAINS
from clawshot.save import key as save_key

GET_TEXT = ["EventFlowMsg/Dm_SY_Get:GetMessage", "EventFlowMsg/Dm_SY_Get:GetCaption"]
# The four shared dungeon-item actors, in the big chest's dispatch order (cases 0-3; r13-dungeon-items.md).
ITEMS = {
    "Map": "Item_Dungeon_Map",
    "Compass": "Item_Dungeon_Compass",
    "BossKey": "Item_Dungeon_BossKey",
    "SmallKey": "Item_Dungeon_SmallKey",
}
FIXTURE_TARGETS = ("ForestTemple", "FireTemple", "InsideTheDekuTree")
DUNGEON_FIELDS = {
    "SmallKeyNum": 0,
    "SmallKeyTotalNum": 0,
    "IsGetSmallKeyOnce": False,
    "IsGetBossKey": False,
    "IsGetMap": False,
    "IsGetCompass": False,
}
FLAGS = ("UI_RequestSmallKeyCountUpDemo", "MidoStart", "MapFollowUp", "StoryAfter")
PRESENTATION = {
    "EventTriggerParticipateEvent",
    "EventTriggerSetDisplayBossKey",
    "EventTriggerRequestOpenPickUpWindow",
    "EventTriggerRequestAutoSave",
    "EventWait",
}


def native_small_key(state, target, delta=1):
    """The native counter routine (r11-keys.md): first-key flag at zero, total on grants, refused underflow."""
    remaining = f"DungeonInfo.{target}.SmallKeyNum"
    if state[remaining] + delta < 0:
        return False
    if delta > 0:
        if state[remaining] == 0:
            state[f"DungeonInfo.{target}.IsGetSmallKeyOnce"] = True
        state[f"DungeonInfo.{target}.SmallKeyTotalNum"] += delta
    state[remaining] += delta
    return True


def _document(name, actors, events, entries):
    return evfl.EventFlowFile(name, evfl.Flowchart(name, actors, events, entries))


def _content(name="ContentName"):
    return {"ActorName": evfl.Argument(name)}


def _success_arguments():
    return {"ContentName": evfl.Argument("ContentName"), "IsMiniGame": False}


def key_sources():
    """Native-shaped chest paths: the big chest's four explicit dungeon-item actions, the small chest's pouch grant."""
    pouch = _document(
        keys.POUCH,
        [
            evfl.Actor(
                "PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent", "EventTriggerSetForGetWindow"]
            ),
            evfl.Actor("GameDataActor"),
            evfl.Actor("SystemTextNPC", actions=["EventTalk"]),
            evfl.Actor("GameSystemActor", actions=["EventTriggerRequestAutoSave"]),
        ],
        [
            # Native Event0 stores the grant; the display entry still sets the
            # get window and text before returning to that grant.
            evfl.ActionEvent(
                "Grant", 0, 0, 5, {"Num": 1, "IsSetMessageTargetActorName": True, "Actor": evfl.Argument("ActorName")}
            ),
            evfl.ActionEvent("Message", 2, 0, 2, {"MessageId": GET_TEXT[0]}),
            evfl.ActionEvent("Caption", 2, 0, evfl.NONE, {"MessageId": GET_TEXT[1]}),
            evfl.SubFlowEvent("Display", "", "DisplayGetByActorName", 0, _content("ActorName")),
            evfl.ActionEvent("Window", 0, 1, 1, {"Actor": evfl.Argument("ActorName")}),
            evfl.ActionEvent("AutoSave", 3, 0),
        ],
        [
            evfl.EntryPoint("GetPouchContentByActorNameForTreasureBox", 3, [3]),
            evfl.EntryPoint("DisplayGetByActorName", 4),
        ],
    )
    big = _document(
        keys.BIG,
        [
            evfl.Actor("GameSystemActor", actions=[f"EventGetDungeon{family}" for family in ITEMS]),
            evfl.Actor("TreasureBox_EventStarter", queries=["EventQueryTreasureBoxIsDungeonCommonItemInside"]),
            evfl.Actor(
                "UISystemActor", actions=["EventTriggerSetDisplayBossKey", "EventTriggerRequestOpenPickUpWindow"]
            ),
            evfl.Actor("GameDataActor"),
        ],
        [
            evfl.SwitchEvent("Event19", 1, 0, [(0, 1), (1, 1), (2, 1), (3, 1), (4, 8)], _content()),
            evfl.SubFlowEvent("Event34", keys.POUCH, "DisplayGetByActorName", 2, _content()),
            evfl.SwitchEvent("Event32", 1, 0, [(0, 3), (1, 4), (2, 5), (3, 6), (4, 8)], _content()),
            evfl.ActionEvent("Event23", 0, 0, 9, {"IsWaitEnd": True}),
            evfl.ActionEvent("Event26", 0, 1, 9, {"IsWaitEnd": True}),
            evfl.ActionEvent("Event27", 0, 2, 7, {"IsWaitEnd": True}),
            evfl.ActionEvent("Event30", 0, 3, 9, {"IsWaitEnd": True}),
            evfl.ActionEvent("Event82", 2, 0, 9, {"IsDisplayBossKey": True}),
            evfl.SubFlowEvent("Event90", keys.POUCH, "GetPouchContentByActorNameForTreasureBox", params=_content()),
            evfl.ActionEvent("Event21", 2, 1, params=_content()),
        ],
        [evfl.EntryPoint("Success", 0, [1, 8])],
    )
    small = _document(
        keys.SMALL,
        [
            evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"]),
            evfl.Actor("GameSystemActor", actions=["EventWait"]),
            evfl.Actor("UISystemActor", actions=["EventTriggerRequestOpenPickUpWindow"]),
        ],
        [
            evfl.SubFlowEvent(
                "Grant",
                keys.POUCH,
                "GetPouchContentByActorNameForTreasureBox",
                next=5,
                params={"ActorName": evfl.Argument("ContentName"), "IsMiniGame": evfl.Argument("IsMiniGame")},
            ),
            evfl.ActionEvent("MidoStart", 0, 0, 2, {"GameDataName": "MidoStart", "Value": True}),
            evfl.SubFlowEvent("MidoContent", "", "Success_", params=_success_arguments()),
            evfl.ActionEvent("DefaultStart", 0, 0, 4, {"GameDataName": "MidoStart", "Value": False}),
            evfl.SubFlowEvent("DefaultContent", "", "Success_", params=_success_arguments()),
            evfl.ActionEvent("SmallPickUpWindow", 2, 0, params=_content()),
        ],
        [
            evfl.EntryPoint("Success", 3, [4]),
            evfl.EntryPoint("Success_", 0, [0]),
            evfl.EntryPoint("Success_MidoHouse", 1, [2]),
        ],
    )
    navi = _document(
        "NaviChat",
        [
            evfl.Actor("Player_Event", actions=["EventTriggerParticipateEvent"]),
            evfl.Actor("EventSystemActor", actions=["EventTransition"]),
            evfl.Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"]),
            evfl.Actor("Npc_Navi", actions=["EventNaviRequestBallonMessage"]),
        ],
        [
            evfl.ActionEvent("Participate", 0, 0, 1),
            evfl.ActionEvent("Transition", 1, 0, evfl.NONE, {"EventName": keys.BIG, "SpecialEventActionType": 1}),
            evfl.SubFlowEvent("MapDemo", "", "PlayDemo", 3),
            evfl.ActionEvent("MapFollowUp", 2, 0, 4, {"GameDataName": "MapFollowUp", "Value": True}),
            evfl.ActionEvent("ItemBalloon", 3, 0, 5, {"Index": 354}),
            evfl.ActionEvent("StoryAfter", 2, 0, 6, {"GameDataName": "StoryAfter", "Value": True}),
            evfl.ActionEvent("StoryBalloon", 3, 0, evfl.NONE, {"Index": 197}),
        ],
        [evfl.EntryPoint("PlayDemo", 0), evfl.EntryPoint("Map", 2, [2])],
    )
    documents = {doc.flowchart.name: doc for doc in (pouch, big, small, navi)}
    rows = [
        {
            "__RowId": name,
            "FlowchartFileName": f"Work/Event/EventFlow/{flow}.evfc",
            "EntryPointName": entry,
            "Camera": camera,
        }
        for name, flow, entry, camera in [
            (keys.BIG, keys.BIG, "Success", "BigCamera"),
            (keys.SMALL, keys.SMALL, "Success", ""),
            ("InsideTheDekuTree_GetMap", "NaviChat", "Map", ""),
            ("KokiriForest_TreasureBox_NaviChatOff", keys.SMALL, "Success_MidoHouse", ""),
        ]
    ]
    return documents, sorted(rows, key=lambda row: row["__RowId"])


def key_analysis(rows):
    return [
        {
            "__RowId": row["__RowId"],
            "SubFlowList": [] if row["__RowId"] == "InsideTheDekuTree_GetMap" else [keys.POUCH],
            "ChildEventList": [keys.BIG] if row["__RowId"] == "InsideTheDekuTree_GetMap" else [],
        }
        for row in rows
    ]


class KeyRun:
    """Executes the flows. Native dungeon-item handlers credit the dungeon Link stands in, as in the game."""

    def __init__(self, documents, rows, analyzed, content=ITEMS["SmallKey"], standing="InsideTheDekuTree"):
        self.documents = documents
        self.rows = {row["__RowId"]: row for row in rows}
        self.analyzed = {row["__RowId"]: row for row in analyzed}
        self.content = content
        self.standing = standing
        self.active = None
        self.state = {
            f"DungeonInfo.{target}.{field}": value
            for target in FIXTURE_TARGETS
            for field, value in DUNGEON_FIELDS.items()
        }
        self.state.update(dict.fromkeys(FLAGS, False))
        self.messages = []
        self.balloons = []
        self.trace = []
        self.windows = []  # the actors the get window was set for: its text names that item
        self.pickups = []
        self.pouch = []  # generic pouch grants (their IsGet bit), never dungeon ownership for the three Bools
        self.stock = {}
        self.writes = []
        self.boss_display = False

    def observed(self):
        return copy.deepcopy(
            (
                self.state,
                self.messages,
                self.balloons,
                self.trace,
                self.windows,
                self.pouch,
                self.stock,
                self.writes,
                self.boss_display,
            )
        )

    def event(self, name):
        row = self.rows[name]
        flow = row["FlowchartFileName"].split("/")[-1].removesuffix(".evfc")
        analyzed = self.analyzed[name]
        if self.active:
            assert name in self.active[1]["ChildEventList"]
        prior = self.active
        self.active = (flow, analyzed)
        # A chest event's arguments come from the chest, not from the event that transitioned to it.
        self.entry(flow, row["EntryPointName"], {"ContentName": self.content, "IsMiniGame": False})
        self.active = prior

    def entry(self, flow, name, arguments):
        if self.active and flow != self.active[0]:
            assert flow in self.active[1]["SubFlowList"]
        chart = self.documents[flow].flowchart
        index = chart.entry_point(name).main_event
        while index != evfl.NONE:
            event = chart.events[index]
            params = {
                key: arguments[str(value)] if isinstance(value, evfl.Argument) else value
                for key, value in (event.params or {}).items()
            }
            if isinstance(event, evfl.SubFlowEvent):
                self.entry(event.flowchart or flow, event.entry_point, params)
                index = event.next
                continue
            actor = chart.actors[event.actor]
            if isinstance(event, evfl.SwitchEvent):
                operation = actor.queries[event.query]
                if operation == "EventQueryTreasureBoxIsDungeonCommonItemInside":
                    items = list(ITEMS.values())
                    result = items.index(params["ActorName"]) if params["ActorName"] in items else len(items)
                elif operation == "EventQueryIsGameDataString64":
                    result = 0 if self.state[params["GameDataName"]] == params["Value"] else 1
                elif operation == "EventQueryIsExistInPouch":
                    result = 0 if self.stock.get(params["Actor"], 0) >= params["Num"] else 1
                elif operation == "EventQueryCanAddToPorch":
                    result = 2 if self.stock.get(params["Actor"], 0) else 0
                elif operation == "EventQueryIsGameDataBool":
                    result = 0 if self.state.get(params["GameDataName"], False) else 1
                else:
                    assert operation == "EventQueryIsGameDataInt"
                    current = self.state[params["GameDataName"]]
                    result = 0 if current < params["Value"] else 1 if current == params["Value"] else 2
                index = dict(event.cases)[result]
                continue
            operation = actor.actions[event.action]
            self.trace.append(operation)
            if operation == "EventTransition":
                self.event(params["EventName"])
            elif operation == "EventTalk":
                self.messages.append(params["MessageId"])
            elif operation == "EventNaviRequestBallonMessage":
                self.balloons.append(params["Index"])
            elif operation == "EventTriggerSetGameDataBool":
                assert params["GameDataName"] in self.state, params
                self.state[params["GameDataName"]] = params["Value"]
                self.writes.append((params["GameDataName"], params["Value"]))
            elif operation == "EventTriggerAddOrSubGameDataInt":
                self.state[params["GameDataName"]] += params["Value"]
                self.writes.append((params["GameDataName"], params["Value"]))
            elif operation == "EventTriggerSetGameDataString64":
                self.state[params["GameDataName"]] = params["Value"]
            elif operation == "EventTriggerSetForGetWindow":
                self.windows.append(params["Actor"])
                if any(params["Actor"] in (tier.actor, tier.owned) for tiers in CHAINS.values() for tier in tiers):
                    self.state["UI_MessageTargetActorName"] = params["Actor"]
            elif operation == "EventTriggerRequestOpenPickUpWindow":
                self.pickups.append(params["ActorName"])
            elif operation == "EventTriggerAddOrRemovePouchContent":
                content = params["Actor"]
                self.pouch.append(content)
                self.stock[content] = self.stock.get(content, 0) + params["Num"]
                canonical = next(
                    (tier.owned for tiers in CHAINS.values() for tier in tiers if tier.actor == content), None
                )
                if canonical is not None and params["Num"] > 0:
                    self.state[f"IsGet.{canonical}"] = True
                # Only the small key has a pouch special deal; the other three are NotPushToPouch (r11-keys.md).
                if content == ITEMS["SmallKey"]:
                    native_small_key(self.state, self.standing)
            elif operation.startswith("EventGetDungeon"):
                family = operation.removeprefix("EventGetDungeon")
                if family == "SmallKey":
                    native_small_key(self.state, self.standing)
                else:
                    self.state[f"DungeonInfo.{self.standing}.IsGet{family}"] = True
            elif operation == "EventTriggerSetDisplayBossKey":
                self.boss_display = params["IsDisplayBossKey"]
            else:
                assert operation in PRESENTATION, operation
            index = event.next


def compile_grants(requests):
    """Compile ``(source, DungeonGrant)`` requests; every written flow and table is read back from its transform."""
    documents, rows = key_sources()
    analyzed = key_analysis(rows)
    bindings, transforms = keys.compile_bindings(documents, rows, analyzed, requests)
    written = {
        name: evfl.read(transforms[keys.flow_path(name)](evfl.write(document)))
        if keys.flow_path(name) in transforms
        else document
        for name, document in documents.items()
    }
    new_rows = byml.read(transforms[keys.SETTINGS](byml.write(rows)))
    new_analyzed = byml.read(transforms[keys.ANALYZED](byml.write(analyzed)))
    return bindings, written, new_rows, new_analyzed, transforms


def _compile(requests):
    """Off-dungeon small keys, requested and looked up as ``(source, target)``."""
    named = [(source, DungeonGrant(target, "SmallKey", named=True)) for source, target in requests]
    bindings, *outputs = compile_grants(named)
    return {(source, grant.target): binding for (source, grant), binding in bindings.items()}, *outputs


@pytest.mark.parametrize("order", [(0, 1, 2, 3), (3, 0, 2, 1)])
def test_two_targets_both_sizes_do_not_cross_credit_or_replace_native_controls(order):
    requests = [
        (keys.SMALL, "ForestTemple"),
        (keys.BIG, "FireTemple"),
        (keys.SMALL, "FireTemple"),
        (keys.BIG, "ForestTemple"),
    ]
    bindings, documents, rows, analyzed, _ = _compile(requests)
    run = KeyRun(documents, rows, analyzed)
    for i in order:
        source, target = requests[i]
        before = run.state.copy()
        run.messages.clear()
        run.trace.clear()
        run.event(bindings[(source, target)].event)
        expected = before.copy()
        expected[f"DungeonInfo.{target}.SmallKeyNum"] += 1
        expected[f"DungeonInfo.{target}.SmallKeyTotalNum"] += 1
        expected[f"DungeonInfo.{target}.IsGetSmallKeyOnce"] = True
        assert run.state == expected
        assert run.messages == list(labels(target))
        assert run.trace.index("EventTriggerParticipateEvent") < run.trace.index("EventTransition")
        assert "EventGetDungeonSmallKey" not in run.trace
        assert "EventTriggerAddOrRemovePouchContent" not in run.trace
    run.event(keys.BIG)
    assert run.state["DungeonInfo.InsideTheDekuTree.SmallKeyNum"] == 1
    assert run.messages[-2:] == GET_TEXT


def test_source_specific_before_and_after_behavior_survives_named_handoffs():
    requests = [("InsideTheDekuTree_GetMap", "ForestTemple"), ("KokiriForest_TreasureBox_NaviChatOff", "FireTemple")]
    bindings, documents, rows, analyzed, _ = _compile(requests)
    run = KeyRun(documents, rows, analyzed)
    for request in requests:
        run.event(bindings[request].event)
    assert run.state["MapFollowUp"] is True
    assert run.state["MidoStart"] is True
    assert run.state["DungeonInfo.ForestTemple.SmallKeyNum"] == 1
    assert run.state["DungeonInfo.FireTemple.SmallKeyNum"] == 1
    assert run.state["DungeonInfo.InsideTheDekuTree.SmallKeyNum"] == 0


def test_native_non_key_pouch_path_does_not_call_named_helper():
    request = (keys.SMALL, "ForestTemple")
    _, documents, rows, analyzed, _ = _compile([request])
    run = KeyRun(documents, rows, analyzed)
    run.entry(keys.POUCH, "GetPouchContentByActorNameForTreasureBox", {"ActorName": "Rupee"})
    assert "EventTriggerAddOrRemovePouchContent" in run.trace
    assert run.messages == GET_TEXT
    assert run.state["DungeonInfo.ForestTemple.SmallKeyNum"] == 0


def test_equivalent_sources_share_binding_and_request_order_is_deterministic():
    requests = [(keys.BIG, "FireTemple"), (keys.SMALL, "ForestTemple")]
    a, _, _, _, transforms_a = _compile(requests)
    b, _, _, _, transforms_b = _compile([*reversed(requests), requests[0]])
    assert a == b
    docs, rows = key_sources()
    originals = {keys.flow_path(name): evfl.write(document) for name, document in docs.items()}
    originals[keys.SETTINGS] = byml.write(rows)
    originals[keys.ANALYZED] = byml.write(key_analysis(rows))
    assert {path: transform(originals[path]) for path, transform in transforms_a.items()} == {
        path: transform(originals[path]) for path, transform in transforms_b.items()
    }


def test_existing_presentation_or_helper_collision_is_not_overwritten():
    documents, rows = key_sources()
    documents[keys.POUCH].flowchart.entry_points.append(evfl.EntryPoint(keys.HELPER))
    before = copy.deepcopy(documents)
    request = (keys.BIG, DungeonGrant("ForestTemple", "SmallKey", named=True))
    with pytest.raises(ValueError, match="already exists"):
        keys.compile_bindings(documents, rows, key_analysis(rows), [request])
    assert documents == before


def test_source_without_analyzed_registration_is_refused():
    documents, rows = key_sources()
    analyzed = [row for row in key_analysis(rows) if row["__RowId"] != "KokiriForest_TreasureBox_NaviChatOff"]
    request = ("KokiriForest_TreasureBox_NaviChatOff", DungeonGrant("ForestTemple", "SmallKey", named=True))
    with pytest.raises(ValueError, match="no analyzed-event registration"):
        keys.compile_bindings(documents, rows, analyzed, [request])


def test_long_source_names_keep_distinct_bindings_inside_the_actor_string64_limit():
    documents, rows = key_sources()
    native = next(row for row in rows if row["__RowId"] == "KokiriForest_TreasureBox_NaviChatOff")
    sources = ["Long_Source_" + "x" * 41 + suffix for suffix in ("A", "B")]
    rows.extend({**native, "__RowId": source} for source in sources)
    grant = DungeonGrant("GerudoTrainingGround", "SmallKey", named=True)
    bindings, _ = keys.compile_bindings(documents, rows, key_analysis(rows), [(source, grant) for source in sources])
    names = [bindings[(source, grant)].event for source in sources]
    assert names[0] != names[1]
    assert all(len(name.encode("utf-8")) < 64 for name in names)


def test_default_small_source_keeps_its_reset_and_argument_bootstrap():
    bindings, documents, rows, analyzed, _ = _compile([(keys.SMALL, "FireTemple")])
    run = KeyRun(documents, rows, analyzed)
    run.state["MidoStart"] = True
    run.event(bindings[(keys.SMALL, "FireTemple")].event)
    assert run.state["MidoStart"] is False
    assert run.state["DungeonInfo.FireTemple.SmallKeyNum"] == 1
    assert run.state["DungeonInfo.InsideTheDekuTree.SmallKeyNum"] == 0


def test_named_reward_omits_old_item_comment_but_preserves_story_and_native_comments():
    request = ("InsideTheDekuTree_GetMap", "ForestTemple")
    bindings, documents, rows, analyzed, _ = _compile([request])
    run = KeyRun(documents, rows, analyzed)
    run.event(bindings[request].event)
    assert run.balloons == [197]
    assert run.state["MapFollowUp"] is True
    assert run.state["StoryAfter"] is True
    assert run.state["DungeonInfo.ForestTemple.SmallKeyNum"] == 1
    assert run.messages == list(labels("ForestTemple"))
    run.balloons.clear()
    run.event(request[0])
    assert run.balloons == [354, 197]


@pytest.mark.parametrize("bomb", [False, True], ids=["named-key", "named-key-and-progressive-bag"])
@pytest.mark.parametrize("chest", ["Obj_TBox_A_01", "Obj_TBox_A_02"])
def test_public_seed_preserves_named_key_credit_and_first_weapon_bag(tmp_path, zsdic_pack, monkeypatch, chest, bomb):
    """Compose scene, key, first-weapon and progressive-bag receipts through the public factory."""
    documents, rows = key_sources()
    handover = patch_api.bags.HANDOVER_FLOW
    documents[handover] = evfl.EventFlowFile(handover, flowchart=evfl.Flowchart(handover))
    documents[keys.POUCH].flowchart.actors.append(evfl.Actor("UISystemActor"))
    for name in ("Dm_SY_GetInEvent", "Dm_Kokiri_0155", "Dm_MelodyGet_Time"):
        documents[name] = evfl.EventFlowFile(name, flowchart=evfl.Flowchart(name))
    documents["DoorOfTime"] = _document(
        "DoorOfTime",
        [
            evfl.Actor(
                "Player_Event",
                actions=["EventTriggerHealLifeMax"],
                params={"BindTargetActorNameComponent": "Player"},
            )
        ],
        [evfl.ActionEvent("InventedFullHeal", 0, 0)],
        [evfl.EntryPoint("FullHeal", 0)],
    )
    # This world has one invented scene, not the native game's story resources.
    # Compile it for real so the shared pouch sees scene, key and bag additions.
    scene = scene_handoff.Scene(
        name="synthetic_lesson",
        check="Invented lesson",
        flow="SyntheticLesson",
        entry="Main",
        cut="Gift",
        resume="",
        condition="no_ocarina",
        grants=("SyntheticLesson/Gift",),
        before=(),
        after=(),
        histories=("SyntheticLesson",),
        once="HavePlayedEvent.SyntheticLesson",
    )
    documents[scene.flow] = _document(
        scene.flow,
        [evfl.Actor("EventSystemActor", actions=["EventTransition"])],
        [
            evfl.SubFlowEvent(
                "Gift", keys.POUCH, "GetPouchContentByActorName", params={"ActorName": "Item_Range_SlingShot"}
            )
        ],
        [evfl.EntryPoint("Main", 0, [0])],
    )
    documents[keys.POUCH].flowchart.entry_points.append(evfl.EntryPoint("GetPouchContentByActorName", 3, [3]))
    rows.append(
        {
            "__RowId": scene_handoff.DONOR,
            "FlowchartFileName": "Work/Event/EventFlow/SyntheticLesson.evfc",
            "EntryPointName": "Main",
        }
    )
    monkeypatch.setattr(scene_handoff, "load", lambda: (scene,))
    originals = {keys.flow_path(name): evfl.write(document) for name, document in documents.items()}
    originals[keys.SETTINGS] = byml.write(rows)
    originals[keys.ANALYZED] = byml.write(key_analysis(rows))
    originals[FLOW_VERSIONS] = byml.write({"Versions": {}})
    game_data = {
        "Data": {
            "Bool64bitKey": [],
            "Enum": [],
            **{
                kind: [
                    {"Hash": byml.U32(save_key(name)), "ResetTypeValue": 8, "SaveFileIndex": 0}
                    for argument, name in keys._arguments("ForestTemple").items()
                    if (argument == "Once") == (kind == "Bool")
                ]
                for kind in ("Int", "Bool")
            },
        }
    }
    for name in ("ActionGuide_IsEnd.Navi", scene.once):
        game_data["Data"]["Bool"].append(
            {
                "Hash": byml.U32(save_key(name)),
                "DefaultValue": False,
                "ResetTypeValue": 8,
                "SaveFileIndex": 0,
            }
        )
    if bomb:
        game_data["Data"]["Bool"].extend(
            {
                "Hash": byml.U32(save_key(f"IsGet.Item_BombBag_{tier}")),
                "DefaultValue": False,
                "ResetTypeValue": 8,
                "SaveFileIndex": 0,
            }
            for tier in ("Small", "Medium", "Large")
        )
    # The public factory also composes the always-on Fire repair, even in this key-only invented world.
    # Supply its native-shaped inputs rather than weakening or bypassing its GameData validation.
    for fixture in (mido_game_data(), fire_cell_game_data()):
        for kind, entries in fixture["Data"].items():
            game_data["Data"].setdefault(kind, []).extend(entries)
    file_end = patch_api.gifts._table_end(game_data["Data"], lambda _, row: row["SaveFileIndex"] == 0)
    all_end = patch_api.gifts._table_end(game_data["Data"], lambda kind, _: kind not in patch_api.gifts.UNSAVED_TYPES)
    game_data["MetaData"] = {
        "SaveDataOffsetPos": [byml.I32(file_end)],
        "SaveDataSize": [byml.I32(file_end)],
        "AllDataSaveOffset": byml.I32(all_end),
        "AllDataSaveSize": byml.I32(all_end),
    }
    originals["GameData/GameDataList.Product.110.byml.zs"] = byml.write(game_data)
    originals["Banc/Synthetic/Synthetic_Static.bcett.byml.zs"] = byml.write({"Actors": []})
    schedule_path = tmp_path / patch_api.mido_schedule.SCHEDULE
    schedule_path.parent.mkdir(parents=True, exist_ok=True)
    schedule_path.write_bytes(byml.write(mido_schedule()))
    table = rstb.ResourceSizeTable()
    table.set(patch_api.mido_schedule.SCHEDULE, 1 << 20)
    # Richard's population and shop refusal text are part of the public factory even in a key-only world.
    modules = []
    for native in richard.MODULES:
        module, content, _, _ = module_fixture(native)
        destination = tmp_path / module.path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        table.set(module.path, len(content))
        modules.append(module)
    monkeypatch.setattr(richard, "MODULES", tuple(modules))
    originals[richard.CHALLENGES] = byml.write([native_shaped_quest()])
    table.set(richard.CHALLENGES, 1 << 20)
    originals[rstb.TABLE_PATH] = rstb.write(table)
    originals[text.archive_path("USen")] = sarc.write(
        {
            key_text.GET_TEXT: msbt.write(msbt.Msbt({}, buckets=2)),
            key_text.LOCATION_TEXT: msbt.write(
                msbt.Msbt({keys.TARGETS["Forest Temple"].location_label: ["Invented Grove"]}, buckets=2)
            ),
            text.POUCH_TEXT: msbt.write(msbt.Msbt({key_text.KEY_NOUN: ["Invented Key"]}, buckets=2)),
            # The refusal writer runs for every seed, including this invented world.
            **{
                member: msbt.write(msbt.Msbt({"Shop_03": ["Invented shop line."]}, buckets=2))
                for member in (story_gates.MESSAGE_FILE, *story_gates.STOCK_MESSAGE_FILES)
            },
            "EventFlowMsg/Npc_Hylia_Dampe_002.msbt": msbt.write(
                msbt.Msbt({"Talk_37": ["Invented gravedigger line."]}, buckets=2)
            ),
        }
    )
    if bomb:
        from test_progressive_carriers import DONOR_PACK, _archive, _pack, _registry_rows

        from clawshot.patch import pickup_builder

        originals[DONOR_PACK] = sarc.write(_pack())
        registries = _registry_rows()
        registries[pickup_builder.POUCH_ACTOR_INFO].extend(
            {"__RowId": actor, "PouchGetType": "Small"} for actor in pickup_builder.large_get_actors()
        )
        registries[pickup_builder.POUCH_ACTOR_INFO].sort(key=lambda row: row["__RowId"])
        originals.update({path: byml.write(rows) for path, rows in registries.items()})
        path = text.archive_path("USen")
        members = sarc.read(originals[path])
        pouch = msbt.read(members[text.POUCH_TEXT])
        pouch.messages.update(msbt.read(_archive("USen")[text.POUCH_TEXT]).messages)
        members[text.POUCH_TEXT] = msbt.write(pouch)
        originals[path] = sarc.write(members)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    for path, data in {zsdic.PACK_PATH: zsdic_pack, **originals}.items():
        destination = tmp_path / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data if path == zsdic.PACK_PATH else dictionaries.compress(path, data))
    plan = Plan(
        [
            ChestChange(
                "Foreign Key",
                1,
                "Foreign Key",
                ("Banc/Synthetic/Synthetic_Static.bcett.byml.zs",),
                chest,
                "Small Key (Forest Temple)",
                "TBox_Rupee_Blue",
                "Item_Dungeon_SmallKey",
                None,
                named_key="ForestTemple",
            )
        ],
        [],
        [],
    )
    if bomb:
        plan.changes.append(
            ChestChange(
                "Invented bomb chest",
                2,
                "Invented bomb chest",
                ("Banc/Synthetic/Synthetic_Static.bcett.byml.zs",),
                chest,
                "Progressive Bomb Bag",
                "TBox_Rupee_Blue",
                "Item_BombBag_Small",
                None,
            )
        )
    # The placement plan is invented; unrelated Sheik localization does not participate in this grant.
    # Keep the shared loader intact: lazy imports must not retain this world's empty table.
    empty_actors = patch_api.item_actors.loads("")
    monkeypatch.setattr(patch_api.trade, "actor_table", lambda mode: empty_actors)
    monkeypatch.setattr(patch_api, "make_plan", lambda *args, overrides=None: plan)
    monkeypatch.setattr(text, "sheik_hint_changes", lambda *args: {})

    # Giver hints (diary, ranch, frogs, altar) edit native message files this invented romfs does not hold;
    # test_giver_hints covers them.
    def synthetic_giver_hints(romfs, seed, table, *, custom_names=None):
        # This key-only world has neither custom Malon nor frog rewards.
        assert custom_names == {}, custom_names
        return {}

    monkeypatch.setattr(text, "giver_hint_changes", synthetic_giver_hints)
    # The ocarina get model (ActorInfo rows, ocarina packs) is presentation only; test_getitem covers it.
    monkeypatch.setattr(getitem, "ocarina_changes", lambda romfs: {})
    # The invented HP binding donor is not a native temple/Darunia quest graph.
    monkeypatch.setattr(patch_api.door, "changes", lambda *args, **kwargs: {})
    monkeypatch.setattr(patch_api.darunia, "changes", lambda: {})
    # Saria's farewell actor (every seed, event-items Q2) reads her native pack, which this invented romfs does not
    # hold; test_saria_farewell covers it.
    from clawshot.patch import rolling_goron, saria_farewell

    monkeypatch.setattr(saria_farewell, "changes", lambda romfs: ({}, {}))
    # Nor does it hold Goron City's arrival; test_rolling_goron covers it.
    monkeypatch.setattr(rolling_goron, "changes", lambda: {})
    # The real receipt compiler sees the same resource set this invented world's
    # writer applies below; unrelated native quest scenes are not part of it.
    compile_receipts = ocarina.changes

    def chest_receipts(romfs, *, prior_changes):
        present = tuple({path: change for path, change in step.items() if path in originals} for step in prior_changes)
        return compile_receipts(romfs, prior_changes=present)

    monkeypatch.setattr(ocarina, "changes", chest_receipts)
    output = patch_api.make_seed(
        tmp_path,
        0,
        Settings(dungeon_items="anywhere", fast_start=(), cheap_deku_shield=False),
        {"start": "Root", "goal": "True", "items": {}, "regions": [{"name": "Root"}]},
    )
    written = originals.copy()
    for changes in output.extra_changes:
        for path in written.keys() & changes.keys():
            written[path] = changes[path](written[path])
    initial = byml.read(written["GameData/GameDataList.Product.110.byml.zs"])
    navi = next(entry for entry in initial["Data"]["Bool"] if entry["Hash"] == save_key("ActionGuide_IsEnd.Navi"))
    assert navi["DefaultValue"] is True
    run = KeyRun(
        {name: evfl.read(written[keys.flow_path(name)]) for name in documents},
        byml.read(written[keys.SETTINGS]),
        byml.read(written[keys.ANALYZED]),
    )
    run.entry(keys.POUCH, "GetPouchContentByActorNameForTreasureBox", {"ActorName": "Item_Range_SlingShot"})
    assert run.stock == {"Item_BulletBag_Small": 1, "Item_Range_SlingShot": 1}
    run.event(output.plan.changes[0].key_event)
    assert run.state["DungeonInfo.ForestTemple.SmallKeyNum"] == 1
    assert run.state["DungeonInfo.ForestTemple.SmallKeyTotalNum"] == 1
    assert run.state["DungeonInfo.InsideTheDekuTree.SmallKeyNum"] == 0
    if bomb:
        from clawshot.patch.progressive_carriers import CARRIER, CARRIER_PACK

        bag = output.plan.changes[1]
        assert bag.new_actor == CARRIER
        assert CARRIER_PACK in output.new_files
        assert {save_key(f"{kind}.{CARRIER}") for kind in ("IsGet", "HavePlayedGetEvent")} <= {
            int(row["Hash"]) for row in initial["Data"]["Bool"]
        }
        run.content = bag.new_actor
        run.event(bag.key_event)
        assert {actor: count for actor, count in run.stock.items() if actor.startswith("Item_BombBag_")} == {
            "Item_BombBag_Small": 1
        }


@pytest.mark.parametrize("remaining,total,once", [(0, 0, False), (2, 5, True), (0, 5, True)])
def test_fortress_named_grants_only_credit_inventory_not_guard_or_rescue_state(remaining, total, once):
    request = (keys.SMALL, "GerudoFortress")
    bindings, documents, rows, analyzed, _ = _compile([request])
    run = KeyRun(documents, rows, analyzed)
    run.state.update(
        {
            "DungeonInfo.GerudoFortress.SmallKeyNum": remaining,
            "DungeonInfo.GerudoFortress.SmallKeyTotalNum": total,
            "DungeonInfo.GerudoFortress.IsGetSmallKeyOnce": once,
            "GerudoFortress_Meet_FourCarpenter_NumOfCarpenterHelped": 0,
            "Step_SageOfSpirit": "Step01",
            **{f"IsGet_SmallKey_GerudoFortress.SmallKey0{i}": False for i in range(1, 5)},
        }
    )
    before = run.state.copy()
    for granted in range(1, 5):
        run.event(bindings[request].event)
        expected = {
            **before,
            "DungeonInfo.GerudoFortress.SmallKeyNum": remaining + granted,
            "DungeonInfo.GerudoFortress.SmallKeyTotalNum": total + granted,
            "DungeonInfo.GerudoFortress.IsGetSmallKeyOnce": True,
        }
        assert run.state == expected
    assert run.messages[-2:] == list(labels("GerudoFortress"))
    assert "EventGetDungeonSmallKey" not in run.trace


def test_jabu_room12_wrapper_preloads_its_generated_compass_event_and_that_events_big_chest():
    """Room 12's wrapper plays the Compass event, which plays the big chest: the outer row declares both (#48)."""
    documents, rows = key_sources()
    analyzed = key_analysis(rows)
    room12, compass_source = "InsideJabuJabuBelly_TreasureBoxWithRuto12", "InsideJabuJabuBelly_GetCompass"
    gimmick = "InsideJabuJabuBelly_FocusGimmick"
    documents[gimmick] = _document(
        gimmick,
        [evfl.Actor("EventSystemActor", actions=["EventTransition"])],
        [evfl.ActionEvent("Compass", 0, 0, evfl.NONE, {"EventName": compass_source})],
        [evfl.EntryPoint("TreasureBox_WithRuto_Room12", 0)],
    )
    for name, flow, entry in (
        (room12, gimmick, "TreasureBox_WithRuto_Room12"),
        (compass_source, "NaviChat", "PlayDemo"),
    ):
        rows.append(
            {"__RowId": name, "FlowchartFileName": f"Work/Event/EventFlow/{flow}.evfc", "EntryPointName": entry}
        )
    # Native three-level chains declare their grandchild: room 12 names the big chest as well.
    analyzed += [
        {"__RowId": room12, "SubFlowList": [], "ChildEventList": sorted([keys.BIG, compass_source])},
        {"__RowId": compass_source, "SubFlowList": [], "ChildEventList": [keys.BIG]},
    ]
    rows.sort(key=lambda row: row["__RowId"])
    analyzed.sort(key=lambda row: row["__RowId"])
    grant = DungeonGrant("ProgressiveWallet", "Content")
    bindings, changes = keys.compile_bindings(documents, rows, analyzed, [(room12, grant)])
    new_rows = byml.read(changes[keys.SETTINGS](byml.write(rows)))
    new_analyzed = byml.read(changes[keys.ANALYZED](byml.write(analyzed)))
    native_ids = {row["__RowId"] for row in rows}
    added = {
        row["FlowchartFileName"].split("/")[-1].removesuffix(".evfc"): row["__RowId"]
        for row in new_rows
        if row["__RowId"] not in native_ids
    }
    outer = bindings[(room12, grant)].event
    compass, chest = added["NaviChat"], added[keys.BIG]
    declared = {row["__RowId"]: row for row in new_analyzed}
    assert declared[compass]["ChildEventList"] == [chest]
    assert declared[outer]["ChildEventList"] == sorted([compass, chest])
    assert declared[outer]["SubFlowList"] == []  # the big chest's subflows are not outer subflow calls
