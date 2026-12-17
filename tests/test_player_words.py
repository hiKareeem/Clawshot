"""Keep named play reports in the evidence, not in the text shipped to players."""

import ast
import re
import tomllib
from pathlib import Path

from test_rupee_labels import SPOT, rupee_case
from test_tracker_name_wording import named_seed

from clawshot.app import schema
from clawshot.generate import Settings, hints, names, play_note, spoiler
from clawshot.generate.prepare import prepare
from clawshot.patch import gamedata, gifts
from clawshot.tracker.seeds import location_index
from clawshot.world import load_spec

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "clawshot"
TESTER = re.compile(r"\b(?:Kareem|BBender)\b", re.IGNORECASE)


def _named_aliases():
    tables = names.rupee_labels(), names.item_names()
    return {label for table in tables for label in table.values() if TESTER.search(label)}


def test_hint_scan_catches_tester_names_in_rendered_location_and_item_aliases(monkeypatch):
    spot = "Kareem's Rupee"
    item = "BBender's Boomerang"
    monkeypatch.setitem(names.rupee_labels(), SPOT, spot)
    monkeypatch.setattr(names, "item_names", lambda *args, **kwargs: {"Boomerang": item})

    [hint] = spoiler(rupee_case("random"))["hints"]
    assert spot in hint["text"] and item in hint["text"]
    assert _named_aliases() == {spot, item}


def test_player_words_do_not_name_testers():
    def check(surface, text):
        match = TESTER.search(str(text))
        assert not match, (surface, match and match.group())

    check("app", schema())
    for path in (PACKAGE / "app").glob("*.toml"):
        check(path, tomllib.loads(path.read_text(encoding="utf-8")))
    check("play note", play_note(named_seed()))
    check("hint wording", hints.load())
    assert not _named_aliases()
    for key, entry in names.load().items():
        check(key, (entry.name, entry.where))
    for setting in gamedata.load().values():
        check(setting.name, setting.skips)

    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
        prose = re.sub(r"\]\([^)]+\)", "]", path.read_text(encoding="utf-8"))
        check(path, prose.replace("contributed by BBender in PR #36", ""))
    for path in (PACKAGE / "pack/templates").glob("*"):
        check(path, path.read_text(encoding="utf-8"))
    for path in (PACKAGE / "ui/static").glob("*"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.lstrip().startswith("//"):
                check(path, line)

    # Include conditional copy (e.g. a tracker warning) without depending on a particular seed or save.
    # Ignore comments and docstrings, and don't scan research tables such as census.hints.STONE_LINKS.
    for folder in ("app", "ui", "tracker", "pack", "generate"):
        for path in (PACKAGE / folder).rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            if TESTER.search(text):
                tree = ast.parse(text)
                notes = {node.value for node in ast.walk(tree) if isinstance(node, ast.Expr)}
                for node in ast.walk(tree):
                    if isinstance(node, ast.Constant) and node not in notes:
                        check((path, node.lineno), node.value)


def test_tracker_knows_all_current_world_checks_including_injected_locations():
    settings = Settings(
        shuffle=("Chest", "Token", "NPC", "Shop", "Rupee", "Freestanding", "BossHeart"),
        shuffle_hideout_keys=True,
        shuffle_master_sword=True,
        shuffle_100_token_reward=True,
        dungeon_items="all_anywhere",
        dungeon_rewards=True,
        logic={"free_time_travel": True},
    )
    _, world = prepare(gifts.shopkeeper_spec(load_spec()), settings)
    assert {"Master Sword Pedestal", "KF Shopkeeper Gift"} <= world.locations.keys()
    assert not world.locations.keys() - location_index().keys()
