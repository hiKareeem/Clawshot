import copy
import hashlib

import pytest

from clawshot.census import definitions
from clawshot.census.definitions import Definition
from clawshot.census.gifts import Gift
from clawshot.formats import byml, evfl
from clawshot.formats.byml import I32, U32
from clawshot.formats.evfl import (
    ActionEvent,
    Actor,
    EntryPoint,
    EventFlowFile,
    Flowchart,
    SubFlowEvent,
    SwitchEvent,
)
from clawshot.generate import Settings, prepare
from clawshot.generate.fill import allowed, shuffled_locations
from clawshot.patch import gifts
from clawshot.patch import items as item_actors
from clawshot.patch.gifts import GiftChange, GiftPatchError, Rule
from clawshot.save import murmur3_32
from clawshot.settings import CATALOG
from clawshot.world import build_world
from clawshot.world.load import load_spec

FLOW = "Npc_Test"


def flowchart() -> Flowchart:
    """A made-up NPC flow: a query on IsGet.Item_Old picks a tier step or another, both handing over Item_Old; a
    melody switch leads to a direct add that the song rules skip."""
    game_data = Actor("GameDataActor", actions=["EventTriggerSetGameDataBool"], queries=["EventQueryIsGameDataBool"])
    pouch = Actor("PouchSystemActor", actions=["EventTriggerAddOrRemovePouchContent"], queries=["Melody"])
    events = [
        SwitchEvent("Event0", 0, 0, [(0, 4), (1, 1)], {"GameDataName": "IsGet.Item_Old", "Index": -1}),
        SubFlowEvent("Event1", "Wrap", "Give", next=2, params={"ActorName": "Item_Old"}),
        ActionEvent("Event2", 0, 0, params={"GameDataName": "Npc_Test_Done", "Index": -1, "Value": True}),
        SwitchEvent("Event3", 1, 0, [(0, 5), (1, 6)]),
        SubFlowEvent("Event4", "Wrap", "Give", next=2, params={"ActorName": "Item_Old_Large"}),
        ActionEvent("Event5", 1, 0, next=7, params={"Actor": "Item_Song", "Num": 1}),
        ActionEvent("Event6", 1, 0, next=7, params={"Actor": "Item_Other", "Num": 1}),
        ActionEvent("Event7", 0, 0, params={"GameDataName": "Sung", "Index": -1, "Value": True}),
    ]
    entries = [EntryPoint("Talk", 0), EntryPoint("Sing", 3), EntryPoint("Direct", 5)]
    return Flowchart(FLOW, [game_data, pouch], events, entries)


def gift(event: str, item: str) -> Gift:
    return Gift(f"{FLOW}/{event}", "npc_gift", FLOW, "f", ("Talk",), event, "Wrap:Give", "ActorName", item, "")


STEPS = (gift("Event1", "Item_Old"), gift("Event4", "Item_Old_Large"))


def change(item: str = "Item_New", **rule) -> GiftChange:
    return GiftChange(Rule("Test Check", rule.pop("cls", "swap"), **rule), STEPS, item)


def patched(*changes: GiftChange) -> Flowchart:
    fc = flowchart()
    gifts.patch_flowchart(fc, FLOW, changes)
    return fc


def test_swap_sets_every_step_and_nothing_else():
    fc = patched(change())
    before = flowchart()
    assert [e.params["ActorName"] for e in (fc.events[1], fc.events[4])] == ["Item_New", "Item_New"]
    fc.events[1].params["ActorName"], fc.events[4].params["ActorName"] = "Item_Old", "Item_Old_Large"
    assert fc == before


def test_new_flag_is_set_after_each_step_and_replaces_the_given_read():
    c = change(cls="rewrite", given=(f"{FLOW}/Event0",))
    assert c.flag == c.new_flag == "Clawshot.Gift.Npc_Test.Event1"
    fc = patched(c)
    assert len(fc.events) == 10
    for step in (1, 4):
        added = fc.events[fc.events[step].next]
        assert added.name.startswith("ClawshotGift")
        assert (added.actor, added.action, added.next) == (0, 0, 2)
        assert added.params == {"GameDataName": c.flag, "Index": -1, "Value": True}
    assert fc.events[0].params == {"GameDataName": c.flag, "Index": -1}
    assert len({e.name for e in fc.events}) == 10
    # what the file holds reads back the same
    file = EventFlowFile(FLOW, flowchart=fc)
    assert evfl.read(evfl.write(file)) == file


def test_an_existing_flag_is_read_and_nothing_is_set():
    c = change(cls="rewrite", given=(f"{FLOW}/Event0",), flag="HavePlayedEvent.Dm_Test")
    assert (c.flag, c.new_flag) == ("HavePlayedEvent.Dm_Test", None)
    fc = patched(c)
    assert len(fc.events) == 8
    assert fc.events[0].params["GameDataName"] == "HavePlayedEvent.Dm_Test"
    assert fc.events[1].next == 2


def test_skip_points_cases_next_and_entry_points_past_the_step():
    fc = patched(change(cls="rewrite", skip=(f"{FLOW}/Event5",)))
    assert fc.events[3].cases == [(0, 7), (1, 6)]
    assert fc.entry_points[2].main_event == 7
    assert fc.events[6].next == 7


def test_refusals():
    with pytest.raises(GiftPatchError, match="the census said"):
        patched(change(), change())  # the second change finds the item already changed
    with pytest.raises(GiftPatchError, match="not a read of IsGet"):
        patched(change(cls="rewrite", given=(f"{FLOW}/Event3",)))
    with pytest.raises(GiftPatchError, match="not a query"):
        patched(change(cls="rewrite", given=(f"{FLOW}/Event1",)))
    with pytest.raises(GiftPatchError, match="only a step with a next event"):
        patched(change(cls="rewrite", skip=(f"{FLOW}/Event2",)))
    skip_only = GiftChange(Rule("Song", "rewrite", skip=(f"{FLOW}/Event5",)), (), "Item_New")
    with pytest.raises(GiftPatchError, match="nothing leads to it"):
        patched(skip_only, skip_only)
    with pytest.raises(GiftPatchError, match="no event"):
        patched(change(cls="rewrite", skip=(f"{FLOW}/Event99",)))


def test_flow_transform_round_trips_bytes():
    data = evfl.write(EventFlowFile(FLOW, flowchart=flowchart()))
    out = gifts.flow_transform(FLOW, [change(cls="rewrite", given=(f"{FLOW}/Event0",))])(data)
    assert evfl.read(out).flowchart == patched(change(cls="rewrite", given=(f"{FLOW}/Event0",)))
    with pytest.raises(GiftPatchError, match="no flowchart of that name"):
        gifts.flow_transform("Other", [change()])(data)


RULES = """
[check."A"]
class = "swap"
gate = "a flag"

[check."B"]
class = "rewrite"
given = ["Flow/Event1"]
flag = "HavePlayedEvent.Dm_B"
skip = ["Other/Event2"]

[check."C"]
class = "more"
reason = "needs more"
"""


def test_rules_load_and_refuse_bad_entries():
    rules = gifts.loads(RULES)
    assert rules["B"] == Rule("B", "rewrite", "", ("Flow/Event1",), "HavePlayedEvent.Dm_B", ("Other/Event2",))
    bad = {
        'class = "maybe"': "class",
        'class = "swap"\ngiven = ["F/E"]': "belong to class",
        'class = "rewrite"': "nothing to rewrite",
        'class = "rewrite"\nskip = ["F/E"]\nflag = "X"': "a flag without reads",
        'class = "more"': "needs a reason",
        'class = "rewrite"\nskip = ["FE"]': "is not",
        'class = "swap"\ncolour = 1': "unknown fields",
    }
    for body, message in bad.items():
        with pytest.raises(GiftPatchError, match=message):
            gifts.loads(f'[check."X"]\n{body}\n')


TRACK_RULES = """
[check."Bool"]
class = "swap"
track = [{ bool = "Npc_Test_IsGetHeartPiece", source = "Npc_Test/Event2; audit A1", accepted = false }]

[check."Played"]
class = "rewrite"
skip = ["Flow/Event2"]
track = [
  { played = "Dm_Test", source = "EventSetting Dm_Test; A2", accepted = true, played_by = "BB, 1.1.1, 2026-11-22" },
]

[check."Quest"]
class = "swap"
track = [
  { quest = "SubEvent_Test", step = "Complete", source = "Npc_Quest/Event9; audit A3", accepted = false },
  { bool = "Other_Flag", source = "Npc_Quest/Event10; audit A3", accepted = false },
]
"""


def test_track_entries_load_as_immutable_tuples_of_each_kind():
    rules = gifts.loads(TRACK_RULES)
    assert rules["Bool"].track == (
        gifts.TrackEntry("bool", "Npc_Test_IsGetHeartPiece", None, "Npc_Test/Event2; audit A1", False, None),
    )
    assert rules["Played"].track == (
        gifts.TrackEntry("played", "Dm_Test", None, "EventSetting Dm_Test; A2", True, "BB, 1.1.1, 2026-11-22"),
    )
    assert [(e.kind, e.name, e.step) for e in rules["Quest"].track] == [
        ("quest", "SubEvent_Test", "Complete"),
        ("bool", "Other_Flag", None),
    ]
    assert isinstance(rules["Quest"].track, tuple)
    assert gifts.loads(RULES)["A"].track == ()
    with pytest.raises(AttributeError):
        rules["Bool"].track[0].accepted = True  # frozen


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ('class = "swap"\ntrack = { bool = "F", source = "s", accepted = false }', "track must be a list"),
        ('class = "swap"\ntrack = []', "track must be a list"),
        ('class = "swap"\ntrack = [{ source = "s", accepted = false }]', "exactly one of"),
        ('class = "swap"\ntrack = [{ bool = "F", played = "D", source = "s", accepted = false }]', "exactly one of"),
        ('class = "swap"\ntrack = [{ bool = "", source = "s", accepted = false }]', "non-empty"),
        ('class = "swap"\ntrack = [{ quest = "Q", source = "s", accepted = false }]', "needs a step"),
        ('class = "swap"\ntrack = [{ bool = "F", step = "S", source = "s", accepted = false }]', "only to a quest"),
        ('class = "swap"\ntrack = [{ bool = "F", accepted = false }]', "non-empty source"),
        ('class = "swap"\ntrack = [{ bool = "F", source = " ", accepted = false }]', "non-empty source"),
        ('class = "swap"\ntrack = [{ bool = "F", source = "s" }]', "accepted must be a Bool"),
        ('class = "swap"\ntrack = [{ bool = "F", source = "s", accepted = "yes" }]', "accepted must be a Bool"),
        ('class = "swap"\ntrack = [{ bool = "F", source = "s", accepted = true }]', "played_by"),
        (
            'class = "swap"\ntrack = [{ bool = "F", source = "s", accepted = false, colour = 1 }]',
            "unknown track fields",
        ),
        (
            'class = "rewrite"\ngiven = ["F/E"]\nflag = "HavePlayedEvent.Dm_X"\n'
            'track = [{ played = "Dm_X", source = "s", accepted = false }]',
            "beside a flag",
        ),
        (
            'class = "rewrite"\ngiven = ["F/E"]\ntrack = [{ bool = "F", source = "s", accepted = false }]',
            "added Clawshot.Gift",
        ),
        (
            'class = "rewrite"\nonce = ["F/E"]\ntrack = [{ bool = "F", source = "s", accepted = false }]',
            "added Clawshot.Gift",
        ),
        ('class = "more"\nreason = "r"\ntrack = [{ bool = "F", source = "s", accepted = false }]', "class 'more'"),
    ],
)
def test_bad_track_entries_fail_naming_the_check(body, message):
    with pytest.raises(GiftPatchError, match=rf"^X: .*{message}"):
        gifts.loads(f'[check."X"]\n{body}\n')


def test_a_gallery_expert_reward_has_an_added_flag_so_no_track():
    name = gifts.GALLERY_EXPERT_CHECKS["Event202"]
    body = 'class = "swap"\ntrack = [{ bool = "F", source = "s", accepted = false }]'
    with pytest.raises(GiftPatchError, match="added Clawshot.Gift"):
        gifts.loads(f'[check."{name}"]\n{body}\n')


def test_track_changes_no_gift_change_or_patched_flow():
    """D1: the patch ignores track; a rule with track patches a flow exactly as the same rule without it."""
    entry = gifts.TrackEntry("bool", "Npc_Test_Done", None, "Npc_Test/Event2", False, None)
    for rule in ({}, {"cls": "rewrite", "skip": (f"{FLOW}/Event5",)}):
        with_track = change(**dict(rule), track=(entry,))
        without = change(**dict(rule))
        assert (with_track.flag, with_track.new_flag) == (without.flag, without.new_flag)
        assert patched(with_track) == patched(without)


AUDIT_RECORD = "plans/tracker-auto-checks-audit.md"
FAILED_AUDIT = (  # spec tracker-auto-checks "Stays manual": failed the D2 audit
    "GC Rolling Goron as Adult",
    "Kak Anju as Adult",
    "Market 10 Big Poes",
    "Kak 100 Gold Skulltula Reward",
    "HC Malon Egg",
)


# Entries accepted from a recorded maintainer run (spec D2, 7.2): plans/tracker-auto-checks-play.md "Results".
PLAYED = {
    "HF Ocarina of Time Item",
    "Kak Man on Roof",
    "Kak Shooting Gallery Reward",
    "LLR Talons Chickens",
    "Sheik at Temple",
    "Song from Malon",
    "Song from Ocarina of Time",
    "ZR Frogs Sarias Song",
    "ZR Frogs Suns Song",
    "ZR Frogs Zeldas Lullaby",
}


def test_real_track_entries_are_accepted_only_where_played_cite_the_audit_and_sit_on_shuffled_world_checks():
    rules = gifts.load()
    tracked = {name: rule for name, rule in rules.items() if rule.track}
    assert len(tracked) == 51
    world = build_world(load_spec())
    for name, rule in tracked.items():
        assert name in world.locations, name
        assert rule.cls != gifts.MORE, name
        for entry in rule.track:
            assert entry.accepted is (name in PLAYED), name
            assert (entry.played_by is not None) is entry.accepted, name
            assert entry.source.endswith(AUDIT_RECORD), name
    assert not set(FAILED_AUDIT) & set(tracked)


def test_each_check_of_a_shared_cutscene_carries_its_own_track_entry():
    rules = gifts.load()
    for name in ("HF Ocarina of Time Item", "Song from Ocarina of Time"):
        assert [(e.kind, e.name) for e in rules[name].track] == [("played", "Dm_MelodyGet_Time")]


def test_plan_groups_steps_by_check_and_refuses():
    defs = [
        Definition(f"{FLOW}/Event1", "npc_gift", "", "a", "Item_Old", "Test Check"),
        Definition(f"{FLOW}/Event4", "npc_gift", "", "b", "Item_Old_Large", "Test Check"),
        Definition(f"{FLOW}/Event9", "npc_gift", "", "c", "Obj_Rupee_Red", ""),
    ]
    rules = {"Test Check": Rule("Test Check", "swap"), "More": Rule("More", "more", reason="r")}
    [c] = gifts.plan({"Test Check": "Item_New"}, STEPS, defs, rules)
    assert (c.check, c.steps, c.item) == ("Test Check", STEPS, "Item_New")
    with pytest.raises(GiftPatchError, match="no census gift step"):
        gifts.plan({"Nobody": "Item_New"}, STEPS, defs, rules)
    with pytest.raises(GiftPatchError, match="no rule"):
        gifts.plan({"Test Check": "Item_New"}, STEPS, defs, {})
    defs.append(Definition(f"{FLOW}/Event5", "npc_gift", "", "d", "Item_Song", "More"))
    with pytest.raises(GiftPatchError, match="cannot be changed yet"):
        gifts.plan({"More": "Item_New"}, [*STEPS, gift("Event5", "Item_Song")], defs, rules)


def test_file_changes_cover_every_flow_the_rules_touch():
    c = change(cls="rewrite", given=("Reader/Event0",), skip=("Song/Event5",))
    out = gifts.file_changes([c], {FLOW: "a", "Reader": "b", "Song": "c"})
    assert sorted(out) == ["GameData/GameDataList.Product.110.byml.zs", "a", "b", "c"]
    with pytest.raises(GiftPatchError, match="no flow file"):
        gifts.file_changes([c], {FLOW: "a"})


def game_data_list() -> dict:
    """A small GameDataList whose MetaData agrees with its entries as the game's does."""

    def entry(name: str, sfi: int) -> dict:
        return {
            "DefaultValue": False,
            "Hash": U32(murmur3_32(name.encode())),
            "ResetTypeValue": I32(8),
            "SaveFileIndex": I32(sfi),
        }

    data = {
        "Bool": [entry("A", 0), entry("B", 0), entry("C", -1), entry("D", 1)],
        "Int": [entry("E", 0) | {"DefaultValue": I32(0)}],
        "Bool64bitKey": [{"Hash": byml.U64(5), "ResetTypeValue": I32(24), "SaveFileIndex": I32(0)}],
        "BoolExp": [{"Hash": U32(9), "ResetTypeValue": I32(0), "SaveFileIndex": I32(-1), "Values": []}],
    }
    file0 = 0x20 + 8 * (3 + 1 + 33)  # A, B, E; the Bool64bitKey pair; the section headers
    every = 0x20 + 8 * (5 + 1 + 33)  # all but Bool64bitKey and BoolExp
    meta = {
        "AllDataSaveOffset": I32(every),
        "AllDataSaveSize": I32(every + 100),
        "SaveDataOffsetPos": [I32(file0), I32(40)],
        "SaveDataSize": [I32(file0 + 64), I32(80)],
    }
    return {"Data": data, "MetaData": meta}


def test_add_flags_appends_saved_bools_and_grows_the_save_layout():
    tree = game_data_list()
    before = copy.deepcopy(tree)
    gifts.add_flags(tree, ["Clawshot.Gift.X.Event1", "Clawshot.Gift.Y.Event2"])
    assert tree["Data"]["Bool"][:4] == before["Data"]["Bool"]
    assert tree["Data"]["Bool"][4:] == [
        {"DefaultValue": False, "Hash": murmur3_32(n.encode()), "ResetTypeValue": 8, "SaveFileIndex": 0}
        for n in ("Clawshot.Gift.X.Event1", "Clawshot.Gift.Y.Event2")
    ]
    meta, old = tree["MetaData"], before["MetaData"]
    assert meta["SaveDataOffsetPos"] == [old["SaveDataOffsetPos"][0] + 16, 40]
    assert meta["SaveDataSize"] == [old["SaveDataSize"][0] + 16, 80]
    assert (meta["AllDataSaveOffset"], meta["AllDataSaveSize"]) == (
        old["AllDataSaveOffset"] + 16,
        old["AllDataSaveSize"] + 16,
    )
    assert all(type(v) is I32 for v in (*meta["SaveDataOffsetPos"], *meta["SaveDataSize"]))
    # the formula holds again, so a second step could add more
    gifts.add_flags(tree, ["Clawshot.Gift.Z.Event3"])


def test_add_flags_refuses_a_taken_hash_and_a_layout_it_cannot_explain():
    with pytest.raises(GiftPatchError, match="already has an entry"):
        gifts.add_flags(game_data_list(), ["A"])
    with pytest.raises(GiftPatchError, match="already has an entry"):
        gifts.add_flags(game_data_list(), ["N", "N"])
    tree = game_data_list()
    tree["MetaData"]["AllDataSaveOffset"] = I32(0)
    with pytest.raises(GiftPatchError, match="MetaData table ends"):
        gifts.add_flags(tree, ["N"])


def test_game_data_transform_keeps_the_byte_order():
    data = byml.write(game_data_list(), "big")
    out = gifts.game_data_transform(["N"])(data)
    assert byml.byte_order(out) == "big"
    assert len(byml.read(out)["Data"]["Bool"]) == 5


@pytest.mark.parametrize(
    "names,order,expected",
    [
        ((), "little", "ff622f3bd8a1e90c999fb7446f9b4d577cc2f57689fc41bba38ae694080db3c1"),
        ((), "big", "9999014cd9beca45cc9f8accecdc183af41128beb342059379543bae343d55aa"),
        (
            ("Clawshot.Gift.X.Event1", "Clawshot.Gift.Y.Event2"),
            "little",
            "e4a21b1d78b77e74680b6c84994b592b825214d05f31c16354d000357836d539",
        ),
        (
            ("Clawshot.Gift.X.Event1", "Clawshot.Gift.Y.Event2"),
            "big",
            "342a12262413b00dc114b3160bec679cc04f4330ec6509fc56a386d57c611cb4",
        ),
        (("Clawshot.Gift.Z.Event3",), "little", "e32bbe4f54affa01f6abf4a7b01d40013f2dcf20045cc045b215aa34917ec831"),
        (("Clawshot.Gift.Z.Event3",), "big", "78614abaa3749f236b4b6bdcd11f604615f6afa96be062df859e849bfde71243"),
        pytest.param(
            (
                "Clawshot.Gift.Dm_FairyFountain_Courage.Event144",
                "Clawshot.Gift.Dm_FairyFountain_Din.Event212",
                "Clawshot.Gift.Dm_FairyFountain_Frore.Event174",
                "Clawshot.Gift.Dm_FairyFountain_Nayru.Event163",
                "Clawshot.Gift.Dm_FairyFountain_Power.Event141",
                "Clawshot.Gift.Dm_FairyFountain_Wisdom.Event144",
                "Clawshot.Gift.Npc_Goron_Medigoron_Adult.Event11",
                "Clawshot.Gift.Npc_Hylia_044_Adult.Event3",
                "Clawshot.Gift.Npc_Hylia_053_Adult.Event12",
            ),
            "little",
            "b85eab8310d5d54a25de69272a36a25514b4d9467f46a5ea0c82baa95f29fd64",
            id="main-production-gifts",
        ),
    ],
)
def test_add_flags_binary_matches_main_109d8cbc(names, order, expected):
    # Captured with main109d8cbc's actual add_flags and this authored fixture;
    # no historical checkout or game-derived fixture is needed when the test runs.
    tree = game_data_list()
    gifts.add_flags(tree, names)
    assert hashlib.sha256(byml.write(tree, order)).hexdigest() == expected


def test_saved_float_rows_keep_fractional_type_and_share_bool_save_layout():
    tree = game_data_list()
    tree["Data"]["Float"] = []
    old = copy.deepcopy(tree)
    names = ("Test.Clock.Mushroom", "Test.Clock.Frog", "Test.Clock.Eyedrops")
    gifts._add_saved_scalars(tree, names, "Float")
    gifts.add_flags(tree, ["Test.Claim.Started"])
    written = byml.read(byml.write(tree))
    assert written["Data"]["Float"] == [
        {
            "DefaultValue": byml.F32(0.0),
            "Hash": U32(murmur3_32(name.encode())),
            "ResetTypeValue": I32(8),
            "SaveFileIndex": I32(0),
        }
        for name in names
    ]
    assert all(type(row["DefaultValue"]) is byml.F32 for row in written["Data"]["Float"])
    assert written["Data"]["Bool"][:-1] == old["Data"]["Bool"]
    assert written["MetaData"] == {
        "AllDataSaveOffset": old["MetaData"]["AllDataSaveOffset"] + 32,
        "AllDataSaveSize": old["MetaData"]["AllDataSaveSize"] + 32,
        "SaveDataOffsetPos": [old["MetaData"]["SaveDataOffsetPos"][0] + 32, I32(40)],
        "SaveDataSize": [old["MetaData"]["SaveDataSize"][0] + 32, I32(80)],
    }


def test_saved_scalar_rejects_cross_type_collision_without_changing_layout():
    tree = game_data_list()
    tree["Data"]["Float"] = []
    before = copy.deepcopy(tree)
    with pytest.raises(GiftPatchError, match="already has an entry"):
        gifts._add_saved_scalars(tree, ["A"], "Float")
    assert tree == before


def test_saved_scalar_does_not_admit_unapproved_uint():
    tree = game_data_list()
    before = copy.deepcopy(tree)
    with pytest.raises(GiftPatchError, match="unsupported saved scalar type"):
        gifts._add_saved_scalars(tree, ["Test.Claim.Stamp"], "UInt")
    assert tree == before


def test_every_linked_gift_check_has_a_rule():
    linked = {d.oot_randomizer_name for d in definitions.load() if isinstance(d.id, str) and d.oot_randomizer_name}
    rules = gifts.load()
    assert set(rules) == linked | {
        gifts.SHOPKEEPER_CHECK,
        gifts.MARKET_BOTTLE_CHECK,
        *gifts.GALLERY_EXPERT_CHECKS.values(),
    }
    for rule in rules.values():
        for ref in (*rule.given, *rule.skip):
            assert ref.split("/")[1].startswith("Event"), ref


class _Loc:
    def __init__(self, type, vanilla, n64_only=None, keep_vanilla=None):
        self.type, self.vanilla, self.n64_only, self.keep_vanilla = type, vanilla, n64_only, keep_vanilla


class _World:
    def __init__(self, locations, settings=None, progressive_copies_only=False):
        self.locations = locations
        self.settings = settings or {}
        self.progressive_copies_only = progressive_copies_only


def test_seed_checks_take_changeable_gifts_whose_pool_item_is_what_they_give():
    def step(flow: str, item: str) -> Gift:
        return Gift(f"{flow}/Event1", "npc_gift", flow, "f", (), "Event1", "W:G", "ActorName", item, "")

    gs = [step("A", "Item_A"), step("B", "Item_B"), step("C", "Item_C"), step("D", "Item_D"), step("E", "Item_E")]
    defs = [Definition(g.id, "npc_gift", "", g.flow, g.vanilla_item, f"Check {g.flow}") for g in gs]
    rules = {
        "Check A": Rule("Check A", "swap"),
        "Check B": Rule("Check B", "more", reason="r"),
        "Check C": Rule("Check C", "rewrite", given=("C/Event0",)),  # needs a new flag
        "Check D": Rule("Check D", "swap"),
        "Check E": Rule("Check E", "rewrite", given=("E/Event0",), flag="HavePlayedEvent.E"),
    }
    actors = item_actors.loads(
        '[items]\nA = { actor = "Item_A" }\nB = { actor = "Item_B" }\nC = { actor = "Item_C" }\n'
        'D = { actor = "Item_Other" }\nE = { actor = "Item_E" }\n'
    )
    world = _World(
        {
            "Check A": _Loc("NPC", "A"),
            "Check B": _Loc("Boss", "B"),
            "Check C": _Loc("NPC", "C"),
            "Check D": _Loc("NPC", "D"),  # its pool item's actor is not what it gives
            "Check E": _Loc("Song", "E"),
            "Chest X": _Loc("Chest", "A"),
        }
    )
    # Check C has no existing given flag: it moves with a new GameDataList flag, as the Great Fairies do
    assert gifts.seed_checks(world, gs, defs, rules, actors) == ["Check A", "Check C", "Check E"]
    world.locations["Check A"].keep_vanilla = "D17"
    assert gifts.seed_checks(world, gs, defs, rules, actors) == ["Check C", "Check E"]


def test_restrict_spec_holds_the_other_gift_locations_vanilla():
    spec = {
        "start": "Root",
        "locations": {
            "Moves": {"type": "NPC", "vanilla": "A"},
            "Stays": {"type": "Song", "vanilla": "B"},
            "Kept": {"type": "Boss", "vanilla": "C", "keep_vanilla": "own reason"},
            "Chest": {"type": "Chest", "vanilla": "D"},
        },
    }
    out = gifts.restrict_spec(spec, ["Moves"])
    assert "keep_vanilla" not in out["locations"]["Moves"]
    assert out["locations"]["Stays"]["keep_vanilla"].startswith("gift shuffle")
    assert out["locations"]["Kept"]["keep_vanilla"] == "own reason"
    assert out["locations"]["Chest"] == spec["locations"]["Chest"]
    assert "keep_vanilla" not in spec["locations"]["Stays"]  # the spec given is not changed


def test_seed_step_changes_only_moved_gifts():
    defs = [Definition(s.id, "npc_gift", "", "n", s.vanilla_item, "Test Check") for s in STEPS]
    actors = item_actors.loads('[items]\nOld = { actor = "Item_Old" }\nNew = { actor = "Item_New" }\n')
    rules = {"Test Check": Rule("Test Check", "swap")}
    step = gifts.seed_step(["Test Check"], STEPS, defs, rules, actors, {"Test Check": "Old"}, {FLOW: "flow.bfevfl"})
    assert step({"Test Check": "Old"}) == {}
    out = step({"Test Check": "New"})
    data = evfl.write(EventFlowFile(FLOW, flowchart=flowchart()))
    fc = evfl.read(out["flow.bfevfl"](data)).flowchart
    assert fc.events[1].params["ActorName"] == fc.events[4].params["ActorName"] == "Item_New"


def test_chestless_actors_and_songs_respect_destination_and_missable_policies():
    world = build_world(
        {
            "start": "Root",
            "goal": "True",
            "items": {"Lullaby": {"type": "Song"}, "Letter": {}, "Heart": {"class": "normal"}},
            "regions": [
                {
                    "name": "Root",
                    "locations": {
                        "Chest": {"rule": "True", "type": "Chest", "vanilla": "Heart"},
                        "Gift": {"rule": "True", "type": "NPC", "vanilla": "Letter"},
                        "Song": {"rule": "True", "type": "Song", "vanilla": "Lullaby"},
                        "Missable": {"rule": "True", "type": "Missable", "vanilla": "Heart"},
                    },
                }
            ],
        }
    )
    actors = item_actors.loads(
        '[items]\nLullaby = { actor = "Item_Melody_Z" }\nLetter = { actor = "Item_Letter" }\n'
        'Heart = { actor = "Obj_Heart_Piece" }\n'
    )
    held = gifts.held_items(world, ["Letter", "Lullaby", "Heart"], actors, {"Obj_Heart_Piece"}, songs="song")
    settings = Settings(item_location_types=held)
    assert allowed(world, settings, "Gift", "Letter")
    assert not allowed(world, settings, "Chest", "Letter")
    assert not allowed(world, settings, "Song", "Letter")
    assert not allowed(world, settings, "Missable", "Letter")
    assert allowed(world, settings, "Song", "Lullaby")
    assert not allowed(world, settings, "Chest", "Lullaby")
    assert not allowed(world, settings, "Gift", "Lullaby")
    assert not allowed(world, settings, "Missable", "Lullaby")
    assert allowed(world, settings, "Chest", "Heart")
    assert allowed(world, settings, "Gift", "Heart")
    assert allowed(world, settings, "Missable", "Heart")


@pytest.mark.parametrize("copies_only", [False, True])
@pytest.mark.parametrize("free", [False, True])
def test_darunia_child_source_stays_anchored_in_copy_only_worlds(copies_only, free):
    s = Gift("Dm_Goron/Event1", "event_gift", "Dm_Goron", "f", (), "Event1", "W:G", "ActorName", "Item_Bracelet", "")
    defs = [Definition(s.id, "event_gift", "", "n", s.vanilla_item, "GC Darunias Joy")]
    rules = {"GC Darunias Joy": Rule("GC Darunias Joy", "swap")}
    actors = item_actors.loads('[items]\nBracelet = { actor = "Item_Bracelet" }\n')
    locations = {"GC Darunias Joy": _Loc("Cutscene", "Bracelet")}
    world = _World(locations, {"free_time_travel": free}, progressive_copies_only=copies_only)
    expected = ["GC Darunias Joy"] if free and not copies_only else []
    assert gifts.seed_checks(world, [s], defs, rules, actors) == expected


@pytest.mark.parametrize(
    "check,item",
    [("HC Malon Egg", "Weird Egg"), ("HC Zeldas Letter", "Zeldas Letter")],
)
def test_child_trade_gifts_stay_vanilla_and_out_of_the_pool_and_chest_allowlist(check, item):
    settings, world = prepare(load_spec(), Settings(shuffle=("Chest", *gifts.GIFT_TYPES)))
    shuffled = shuffled_locations(world, settings)
    pool = [world.locations[name].vanilla for name in shuffled]
    assert world.locations[check].vanilla == item
    assert check not in shuffled
    assert item not in pool
    assert item_actors.load().actor(item) not in CATALOG["chest_verified"]


# R13: every adult trade hand-in is a ShowItemReplaceEvent of the item the previous trade gave (build e0f3ccfa,
# SubEvent_GetSwordBigGoron Step03..Step11 and Anju's Pocket Cucco event), and the trade cell Pa_ItemIcon_23 shows
# one owned variant, adult items first (native 0xa6ef20). Hand-in check -> (item it shows, the native source of
# that item: a check, or the item it hatches from).
ADULT_TRADE_HANDINS = {
    "Kak Anju Trade Pocket Cucco": ("Pocket Cucco", "Kak Anju as Adult"),  # hatched natively from the Pocket Egg
    "LW Trade Cojiro": ("Cojiro", "Kak Anju Trade Pocket Cucco"),
    "Kak Granny Trade Odd Mushroom": ("Odd Mushroom", "LW Trade Cojiro"),
    "LW Trade Odd Potion": ("Odd Potion", "Kak Granny Trade Odd Mushroom"),
    "GV Trade Poachers Saw": ("Poachers Saw", "LW Trade Odd Potion"),
    "DMT Trade Broken Sword": ("Broken Sword", "GV Trade Poachers Saw"),
    "ZD Trade Prescription": ("Prescription", "DMT Trade Broken Sword"),
    "LH Trade Eyeball Frog": ("Eyeball Frog", "ZD Trade Prescription"),
    "DMT Trade Eyedrops": ("Eyedrops", "LH Trade Eyeball Frog"),
    "DMT Biggoron": ("Claim Check", "DMT Trade Eyedrops"),
}
TRADE_ITEMS = (
    "Weird Egg",
    "Chicken",
    "Zeldas Letter",
    "Pocket Egg",
    "Pocket Cucco",
    "Cojiro",
    "Odd Mushroom",
    "Odd Potion",
    "Poachers Saw",
    "Broken Sword",
    "Prescription",
    "Eyeball Frog",
    "Eyedrops",
    "Claim Check",
)


@pytest.fixture(scope="module")
def gift_world():
    # Without the dump, let every gift whose rule is changeable move (an upper bound on a real seed's selection);
    # the "more" checks stay held exactly as gifts.seed_setup holds them.
    rules = gifts.load()
    spec = load_spec()
    movable = [name for name in spec["locations"] if name in rules and rules[name].cls != gifts.MORE]
    settings, world = prepare(gifts.restrict_spec(spec, movable), Settings(shuffle=("Chest", *gifts.GIFT_TYPES)))
    return world, shuffled_locations(world, settings)


def test_no_trade_item_joins_the_gift_pool(gift_world):
    # A child gift holding any adult trade item would take the shared cell from the Cucco Talon must be shown.
    world, shuffled = gift_world
    pool = {world.locations[name].vanilla for name in shuffled}
    assert sorted(pool.intersection(TRADE_ITEMS)) == []


@pytest.mark.parametrize("check", sorted(ADULT_TRADE_HANDINS))
def test_each_adult_trade_hand_in_gets_its_shown_item_from_the_native_previous_trade(gift_world, check):
    # The world keeps adult_trade_shuffle = false: its Access events assume the native chain, as the game does.
    world, shuffled = gift_world
    item, source = ADULT_TRADE_HANDINS[check]
    assert world.settings["adult_trade_shuffle"] is False
    assert source not in shuffled, source
    assert world.locations[source].keep_vanilla, source
    if item != "Pocket Cucco":
        assert world.locations[source].vanilla == item


def test_biggoron_reward_stays_shuffled_behind_the_native_claim_check(gift_world):
    world, shuffled = gift_world
    assert "DMT Biggoron" in shuffled
    assert "Claim_Check" in world.locations["DMT Biggoron"].rule.text
