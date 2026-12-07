"""Guidance-only shop strings cannot change a generated seed's complete written output."""

import copy
import hashlib

import pytest

from clawshot.generate import Settings
from clawshot.patch import make_seed, write_seed
from clawshot.world import load as world_load

pytestmark = pytest.mark.dump


def tree_hashes(root):
    result = {}
    for path in root.rglob("*"):
        if path.is_file():
            with path.open("rb") as stream:
                result[path.relative_to(root).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def test_same_seed_with_and_without_stock_guidance_writes_identical_trees(romfs, tmp_path, monkeypatch):
    settings = Settings(
        shuffle=("Chest", "Shop"),
        areas=("KokiriForest", "LostWood", "InsideTheDekuTree"),
        goal="'Defeat Queen Gohma'",
    )
    read = world_load._read

    def without_words(path):
        data = read(path)
        if path.name == "shops.toml":
            data = copy.deepcopy(data)
            for row in data["availability"].values():
                row.pop("after", None)
        return data

    trees, placements, rules = [], [], []
    # Serial, bounded Kokiri/Deku seed; no game and no parallel seed generation.
    for words in (True, False):
        with monkeypatch.context() as patch:
            if not words:
                patch.setattr(world_load, "_read", without_words)
            output = make_seed(romfs, 22, settings)
            target = tmp_path / ("with-guidance" if words else "without-guidance")
            write_seed(output, romfs, target)
            placements.append(output.seed.placements)
            rules.append({name: location.rule.text for name, location in output.seed.world.locations.items()})
            trees.append(tree_hashes(target))
    assert placements[0] == placements[1]
    assert rules[0] == rules[1]
    assert trees[0] == trees[1]
