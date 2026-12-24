"""Supplied custom gifts through native preparation, all patch consumers and the final writer."""

import pytest
from test_hint_dungeon_names import shown

from clawshot.census import definitions
from clawshot.census.gifts import scan_gifts
from clawshot.formats import byml, evfl, msbt, sarc, zsdic
from clawshot.generate import Settings
from clawshot.patch import PatchError, custom_items, event_lines, gifts, make_seed, scene_gifts, text, write_seed
from clawshot.world.load import load_spec

pytestmark = pytest.mark.dump
COLLECTOR = "Market 10 Big Poes"
CHECKS = (COLLECTOR, *gifts.SKULLTULA_HINTS, scene_gifts.SARIA, scene_gifts.MOAT)
GIVER_CHECKS = ("ZR Frogs Ocarina Game", "Song from Malon")
REWARDS = (None, custom_items.Foreign("Alice", "Morph Ball"), custom_items.Foreign("Bob", "Power Beam"))
NAMES = ("Nothing", "Alice's Morph Ball", "Bob's Power Beam")


def visible(parts):
    return " ".join(msbt.plain(parts).split())


@pytest.fixture(scope="module")
def base_placements(romfs):
    settings = Settings(shuffle=("Chest", "Gift"))
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), settings)
    output = make_seed(romfs, 274501, settings, spec, extra_steps=[step])
    assert set((*CHECKS, *GIVER_CHECKS)) <= set(output.seed.shuffled)
    return {name: output.seed.placements[name] for name in output.seed.shuffled}


def test_an_earlier_foreign_chest_cannot_renumber_a_prepared_gift(romfs, base_placements):
    anju = "Kak Anju as Child"
    foreign = {anju: custom_items.Foreign("Alice", "Morph Ball")}
    settings = Settings(shuffle=("Chest", "Gift"))
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), settings, foreign=foreign)
    # Mutate the very mapping passed to setup: Anju's old actor would now give Bob's chest instead.
    foreign["Deku Tree Map Chest"] = custom_items.Foreign("Bob", "Power Beam")
    placements = {**base_placements, **dict.fromkeys(foreign, custom_items.FOREIGN_ITEM)}
    with pytest.raises(PatchError, match="Foreign rewards changed since gifts.seed_setup"):
        make_seed(romfs, 330052, settings, spec, extra_steps=[step], placements=placements, foreign=foreign)


@pytest.mark.parametrize("rotation", range(3), ids=["nothing-first", "alice-first", "bob-first"])
def test_custom_gifts_prepare_and_write_grants_story_displays_and_final_names(
    romfs, tmp_path, base_placements, rotation
):
    placements = dict(base_placements)
    foreign, expected = {}, {}
    checks = (*CHECKS, *GIVER_CHECKS) if rotation else (*CHECKS, GIVER_CHECKS[0])
    for index, check in enumerate(checks):
        choice = (index + rotation) % len(REWARDS)
        reward = REWARDS[choice]
        placements[check] = custom_items.NOTHING_ITEM if reward is None else custom_items.FOREIGN_ITEM
        expected[check] = NAMES[choice]
        if reward is not None:
            foreign[check] = reward
    settings = Settings(
        shuffle=("Chest", "Gift"), songs="anywhere" if rotation else "song", event_item_models=rotation != 0
    )
    spec, settings, step = gifts.seed_setup(romfs, load_spec(), settings, foreign=foreign)
    output = make_seed(romfs, 274501, settings, spec, extra_steps=[step], placements=placements, foreign=foreign)
    out = tmp_path / "seed"
    write_seed(output, romfs, out)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    actors = custom_items.foreign_actors(foreign)
    actors.update({check: custom_items.NOTHING for check in checks if check not in foreign})

    def read(path):
        return dictionaries.decompress(path, (out / "romfs" / path).read_bytes())

    charts = {}

    def chart(path):
        if path not in charts:
            charts[path] = evfl.read(read(path)).flowchart
        return charts[path]

    steps = gifts.check_steps(scan_gifts(romfs), definitions.load())
    rules = gifts.load()
    for check in checks:
        for source in steps[check]:
            event = next(event for event in chart(source.file).events if event.name == source.event)
            assert event.params[source.param] == actors[check], (check, source.id, event)
        for reference in rules[check].display:
            flow, name = reference.split("/")
            fc = chart(scene_gifts.path(flow))
            event = next(event for event in fc.events if event.name == name)
            if isinstance(event, evfl.SubFlowEvent):
                assert (event.flowchart, event.entry_point) == ("GetPouchContent", "DisplayGetByActorName")
                assert event.params["ActorName"] == actors[check], (check, reference, event)
            else:
                assert isinstance(event, evfl.ActionEvent), (check, reference, event)
                assert (fc.actors[event.actor].name, fc.actors[event.actor].actions[event.action]) == (
                    "GameSystemActor",
                    "EventTriggerZeldaNotesRequestSendDailyScreenShot",
                )
                assert event.params["TargetID"] == actors[check], (check, reference, event)
    for check, (flow, _, _, _, _) in scene_gifts.SOURCES.items():
        heal = next(event for event in chart(scene_gifts.path(flow)).events if event.name == scene_gifts.HEAL)
        assert (heal.flowchart, heal.entry_point, heal.params) == (
            "Dm_SY_Get",
            "CheckHeart",
            {"ActorName": actors[check]},
        )

    rows = {row["__RowId"]: row for row in byml.read(read(custom_items.POUCH_ACTOR_INFO))}
    archive = sarc.read(read(text.archive_path("USen")))
    pouch = msbt.read(archive[text.POUCH_TEXT])
    dad = msbt.read(archive["EventFlowMsg/Npc_SkullDad.msbt"])
    for check in checks:
        actor = actors[check]
        assert rows[actor]["PouchSpecialDeal"] == "NotPushToPouch"
        assert visible(pouch.messages[actor + "_Name"]) == expected[check], check
        assert expected[check] in visible(pouch.messages[actor + "_GetMessage"]), check
        if check in gifts.SKULLTULA_HINTS:
            count, label = gifts.SKULLTULA_HINTS[check]
            last = f"For all 100, the reward is {expected['Kak 100 Gold Skulltula Reward']}."
            if count == 100:
                assert shown(dad.messages[label]) == last
                continue
            first = f"For {count} tokens, the reward is {expected[check]}."
            assert shown(dad.messages[label]) == f"{first} {last}"
            child, labels = gifts.SKULLTULA_CHILDREN[count]
            child_messages = msbt.read(archive[f"EventFlowMsg/{child}.msbt"]).messages
            for label in labels:
                assert f"{count}-token reward: {expected[check]}." in visible(child_messages[label]), (check, label)
    assert f"Our first game prize is {expected[GIVER_CHECKS[0]]}." == visible(
        msbt.read(archive[text.FROG_MESSAGES]).messages[text.FROG_LABEL]
    )
    if GIVER_CHECKS[1] in checks:
        for label in text.MALON_LABELS:
            assert expected[GIVER_CHECKS[1]] in visible(msbt.read(archive[text.MALON_MESSAGES]).messages[label])

    # Reconstruct every language's marked collector line from native spans, independently of the editor.
    (line,) = [line for line in event_lines.load() if line.check == COLLECTOR]
    for language, marks in line.marks.items():
        path = text.archive_path(language)
        native = sarc.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        parts = msbt.read(native[line.file]).messages[line.label]
        assert event_lines.fingerprint(parts) == marks.fingerprint
        written = sarc.read(read(path))
        reward = msbt.read(written[text.POUCH_TEXT]).messages[actors[COLLECTOR] + "_Name"]
        name = event_lines.raw_text(reward)
        expected_line = event_lines.raw_text(parts)
        for start, length in reversed(marks.spans):
            expected_line = expected_line[:start] + name + expected_line[start + length :]
        actual = msbt.read(written[line.file]).messages[line.label]
        assert event_lines.raw_text(actual) == expected_line, language
