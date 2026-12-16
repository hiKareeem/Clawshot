"""Compare the common writer with and without a catalog entry, on synthetic token and message resources."""

import json
from functools import partial

import pytest
from test_hint_dungeon_names import shown
from test_tokens import ADULT, CHILD, SEED_REWARDS, TREE, census, put, raw
from test_tokens import world as world

from clawshot.census.hints import GOSSIP_MESSAGES
from clawshot.formats import msbt, rstb, sarc
from clawshot.generate import Seed, Settings, hints, names
from clawshot.patch import SeedOutput, hint_step, items, text, tokens, write_seed
from clawshot.patch.plan import Links, Plan
from clawshot.tracker import load_seed
from clawshot.world import build_world

KEY = "DMC GS Crate"
ARCHIVE = text.archive_path(text.NAME_LANGUAGE)


def write_case(root, dest, kind):
    location = {"type": "Token", "rule": "True", "vanilla": "Boomerang"}
    spec = {
        "start": "Test",
        "goal": "True",
        "items": {"Boomerang": {"type": "Item"}},
        "regions": [{"name": "Test", "area": "Test", "locations": {KEY: location}}],
    }
    settings = Settings(shuffle=("Chest", "Token"), hints="mask")
    selected = (hints.Hint("Stone", "GS", kind, "Death Mountain Crater", KEY, "Boomerang"),) if kind else ()
    seed = Seed(build_world(spec), 29, settings, {KEY: "Boomerang"}, [KEY], [[KEY]], selected)
    delivery, rows = tokens.seed_delivery(
        root, seed.placements, {KEY: census(TREE)[0]}, {TREE: KEY}, census(), rewards=SEED_REWARDS
    )
    display, changes = hint_step(root, seed, items.load())
    output = SeedOutput(
        seed,
        Links({}, {TREE: KEY}, []),
        Plan([], [], []),
        extra_changes=(delivery.changes, changes),
        item_names=display,
        new_files=delivery.new_files,
        token_sources=rows,
    )
    write_seed(output, root, dest)
    # The synthetic patch owns this hash, even if the current catalog knows a different physical source.
    assert load_seed(dest).checks[0].hashes == (TREE,)
    return {p.relative_to(dest).as_posix(): p.read_bytes() for p in dest.rglob("*") if p.is_file()}


@pytest.mark.parametrize("kind", [None, "item", "random"])
def test_only_location_text_and_its_archive_size_can_change(world, tmp_path, monkeypatch, kind):
    actor = text.read_text_key(world, "Item_Boomerang")
    archive = sarc.write(
        {
            GOSSIP_MESSAGES: msbt.write(msbt.Msbt({"GS": ["Rumor"], "Other": ["Another line"]}, buckets=3)),
            text.POUCH_TEXT: msbt.write(msbt.Msbt({actor + "_Name": ["Boomerang"]}, buckets=3)),
        }
    )
    put(world, ARCHIVE, archive)
    table = rstb.read(raw(world, rstb.TABLE_PATH))
    table.set(ARCHIVE, rstb.required_size(ARCHIVE, len(archive)))
    put(world, rstb.TABLE_PATH, rstb.write(table))
    old_catalog = tmp_path / "unnamed.toml"
    old_catalog.write_text("location = []", encoding="utf-8")
    with monkeypatch.context() as context:
        context.setattr(names, "load", partial(names.load, old_catalog))
        before = write_case(world, tmp_path / "before", kind)
    after = write_case(world, tmp_path / "after", kind)
    assert before.keys() == after.keys() and {"romfs/" + ADULT, "romfs/" + CHILD} <= after.keys()
    changed = {path for path in after if before[path] != after[path]}
    docs = {"spoiler.json", "play-note.md"}
    old, new = (json.loads(files["spoiler.json"]) for files in (before, after))
    assert old["locations"][KEY]["name"] == KEY and new["locations"][KEY]["name"] == names.load()[KEY].name
    new["locations"][KEY] = old["locations"][KEY]
    if kind == "random":
        assert changed - {"romfs/" + rstb.TABLE_PATH} == docs | {"romfs/" + ARCHIVE}
        roots = [tmp_path / side / "romfs" for side in ("before", "after")]
        a, b = (sarc.read(raw(root, ARCHIVE, world)) for root in roots)
        first, second = (msbt.read(files.pop(GOSSIP_MESSAGES)) for files in (a, b))
        assert a == b
        for messages, log in ((first, old), (second, new)):
            assert shown(messages.messages.pop("GS")) == log["hints"][0].pop("text")
        assert first == second
        left, right = (rstb.read(raw(root, rstb.TABLE_PATH, world)) for root in roots)
        right.set(ARCHIVE, left.get(ARCHIVE))
        assert rstb.write(left) == rstb.write(right)
    else:
        assert changed == docs
    assert old == new
