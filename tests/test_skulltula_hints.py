"""The five cursed sons and Dad's next / final rewards in synthetic language archives."""

import shutil

import pytest
from test_digging_text_composition import LANGUAGES
from test_digging_text_composition import text_fixture as text_fixture
from test_hint_dungeon_names import shown

from clawshot.census import gifts as census
from clawshot.formats import byml, evfl, msbt, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import custom_items, get_text, gifts, text
from clawshot.world import load_spec

DAD = "EventFlowMsg/Npc_SkullDad.msbt"
# Independent native pairs from Kakariko 18ce and GatheringTokenGold:NextGoal.
SONS = ((10, 5, 28), (20, 4, 23), (30, 3, 24), (40, 2, 25), (50, 1, 26))
FINAL = {"Talk_27", "Talk_201", "Talk_202"}


def check(count):
    return f"Kak {count} Gold Skulltula Reward"


def preview(parts, sentence, *names):
    assert shown(parts) == sentence
    assert parts[0] == msbt.Tag(3, 0, b"\x0f\x00\x00")
    pages = [""]
    highlighted = []
    active = False
    for part in parts:
        if part == text.PAGE_BREAK:
            assert not active
            pages.append("")
        elif isinstance(part, str):
            pages[-1] += part
            if active:
                highlighted[-1] += part.replace("\n", " ")
        elif part == msbt.Tag(*text.COLOUR, text.HIGHLIGHT):
            assert not active
            active = True
            highlighted.append("")
        elif part == msbt.Tag(*text.COLOUR, text.RESET):
            assert active
            active = False
        else:
            assert (part.group, part.type) != (0, 0)  # No ruby for the replaced words.
    assert not active and highlighted == list(names)
    for page in pages:
        rows = page.split("\n")
        assert 1 <= len(rows) <= 2 and all(0 < get_text.cells(row) <= 40 for row in rows), rows


def test_every_son_names_his_own_prize_and_only_dad_adds_the_hundredth(text_fixture):
    romfs, archives, _, table, _ = text_fixture
    foreign = {
        check(100): custom_items.Foreign("A" * 16, "星" * 16),
        check(30): custom_items.Foreign("Alex", "Crystal"),
        check(40): custom_items.Foreign("Bea", "Gem"),
    }
    prizes = {
        **custom_items.foreign_actors(foreign),  # 100 before 20 in the input must not affect either preview.
        check(10): custom_items.NOTHING,
        check(20): table.actor("Boomerang"),
        check(50): table.actor("Megaton Hammer"),
    }
    names = {10: "Nothing", 20: "Returning Disc USen", 30: "Alex's Crystal", 40: "Bea's Gem", 50: "Silver Mallet USen"}
    final = "A" * 16 + "'s " + "星" * 16
    last = f"For all 100, the reward is {final}."
    changes = gifts.skulltula_hint_changes(romfs, prizes, foreign=foreign)
    assert changes.keys() == {text.archive_path(lang) for lang in LANGUAGES}
    for lang in LANGUAGES:
        before = sarc.read(archives[lang])
        after = sarc.read(changes[text.archive_path(lang)](archives[lang]))
        dad = msbt.read(after[DAD]).messages
        for count, son, label in SONS:
            file = f"EventFlowMsg/Npc_SkullChild_{son:03}.msbt"
            child = msbt.read(after[file])
            original = msbt.read(before[file])
            first = f"For {count} tokens, the reward is {names[count]}."
            preview(child.messages["Talk_00"], first, names[count])
            child.messages["Talk_00"] = original.messages["Talk_00"]
            assert child == original
            preview(dad[f"Talk_{label}"], f"{first} {last}", names[count], final)
        for label in FINAL:
            preview(dad[label], last, final)


@pytest.mark.parametrize("selected", [(10,), (100,), (10, 100)])
def test_only_shuffled_tiers_change_and_short_rewards_share_one_page(text_fixture, selected):
    romfs, archives, _, _, _ = text_fixture
    prizes = {check(n): custom_items.NOTHING for n in selected}
    source = archives["USen"]
    before = sarc.read(source)
    after = sarc.read(gifts.skulltula_hint_changes(romfs, prizes)[text.archive_path("USen")](source))
    changed = {name for name in before if before[name] != after[name]}
    expected = {DAD}
    labels = set()
    if 10 in selected:
        expected.update(("EventFlowMsg/Npc_SkullChild_005.msbt", "EventFlowMsg/Npc_Hylia_029.msbt"))
        labels.add("Talk_28")
        first = "For 10 tokens, the reward is Nothing."
        parts = msbt.read(after[DAD]).messages["Talk_28"]
        assert text.PAGE_BREAK not in parts
        assert shown(parts) == first + (" For all 100, the reward is Nothing." if 100 in selected else "")
    if 100 in selected:
        labels.update(FINAL)
    assert changed == expected
    old = msbt.read(before[DAD]).messages
    new = msbt.read(after[DAD]).messages
    assert {label for label in old if old[label] != new[label]} == labels


def test_no_house_shuffle_writes_no_archives(tmp_path):
    assert gifts.skulltula_hint_changes(tmp_path, {"Unrelated gift": "Item_Boomerang"}) == {}


@pytest.fixture(scope="module")
def house_romfs(text_fixture, tmp_path_factory, zsdic_pack):
    source, archives, _, _, _ = text_fixture
    root = tmp_path_factory.mktemp("house") / "romfs"
    shutil.copytree(source, root)
    codec = zsdic.Dictionaries.from_pack(zsdic_pack)

    def store(path, data):
        file = root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(codec.compress(path, data))

    store(census.EVENT_SETTING, byml.write([]))
    store(gifts.GAME_DATA_LIST, byml.write({"Data": {"Bool64bitKey": []}}))
    store("Banc/House/House_Static.bcett.byml.zs", byml.write({"Actors": []}))
    awards = {75: "Item_AgonyStone", 215: "Obj_Rupee_Gold", 471: "Obj_Rupee_Gold"}
    chart = evfl.Flowchart(
        "GatheringTokenGold",
        [evfl.Actor(census.GIVE_ACTOR, actions=[census.GIVE_ACTION])],
        [evfl.ActionEvent(f"Event{i}", 0, 0, params={"Actor": actor, "Num": 1}) for i, actor in awards.items()],
        [evfl.EntryPoint(f"Reward{i}", i) for i in range(len(awards))],
    )
    store("Event/EventFlow/GatheringTokenGold.bfevfl.zs", evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart)))
    files = sarc.read(archives["USen"])
    pouch = msbt.read(files[text.POUCH_TEXT])
    for actor in sorted(set(awards.values())):
        params = byml.write({"Components": {"ActorNameRef": custom_items.ACTOR_NAME_REF.format(actor=actor)}})
        store(text.ACTOR_PACK.format(actor=actor), sarc.write({custom_items.PARAM.format(actor=actor): params}))
        pouch.messages[f"{actor}_Name"] = [f"Synthetic {actor}"]
    files[text.POUCH_TEXT] = msbt.write(pouch)
    store(text.archive_path("USen"), sarc.write(files))
    return root, archives


@pytest.mark.parametrize("kind", ["Song", "Boss", "Cutscene", "Gift", "NPC"])
def test_partial_cs1_keeps_legacy_house_text_unless_npcs_shuffle(house_romfs, kind):
    root, archives = house_romfs
    settings = Settings.from_string(Settings(shuffle=("Chest", kind)).to_string())
    _, _, step = gifts.seed_setup(root, load_spec(), settings)
    changes = step({check(20): "Stone of Agony", check(100): "Rupees (200)"})
    son = "EventFlowMsg/Npc_SkullChild_004.msbt"
    freed = "EventFlowMsg/Npc_Hylia_028.msbt"
    first = "For 20 tokens, the reward is Synthetic Item_AgonyStone."
    for lang, raw in archives.items():
        before = sarc.read(raw)
        after = sarc.read(changes[text.archive_path(lang)](raw))
        dad = msbt.read(after[DAD]).messages
        assert after[freed] != before[freed]
        if kind in ("Gift", "NPC"):
            assert shown(msbt.read(after[son]).messages["Talk_00"]) == first
            assert shown(dad["Talk_23"]) == first + " For all 100, the reward is Synthetic Obj_Rupee_Gold."
        else:
            assert {file for file in after if after[file] != before[file]} == {DAD, freed}
            expected = msbt.read(before[DAD]).messages
            marked = f"{text.FIELD_START}Synthetic Item_AgonyStone{text.FIELD_END}"
            expected["Talk_23"] = text.stone_line(expected["Talk_23"], f"For 20 tokens, the reward is {marked}.")
            assert dad == expected
