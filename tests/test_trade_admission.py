"""Private packets bypass admission only, not validation, pools or native writers."""

from collections import Counter
from dataclasses import replace

import pytest
from held_trade import HeldTradeSettings

from clawshot.formats import zsdic
from clawshot.generate import Settings, prepare
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import bags, gifts, trade
from clawshot.world import load_spec


@pytest.mark.parametrize("shuffle", ((), ("Chest",), ("Gift",)))
def test_private_child_admission_still_requires_both_delivery_families(shuffle):
    with pytest.raises(ValueError, match="Chest and Gift"):
        HeldTradeSettings(shuffle=shuffle, shuffle_trade_items="child")


def admission_paths(monkeypatch):
    # Model the future lift by changing only the admission hook. All public
    # constructor checks and all downstream consumers remain production code.
    monkeypatch.setattr(Settings, "_validate_trade_admission", HeldTradeSettings._validate_trade_admission)
    values = {"shuffle": ("Chest", "Gift"), "shuffle_trade_items": "child", "forest": "open"}
    return HeldTradeSettings(**values), Settings(**values)


def test_private_child_and_admission_only_public_path_have_the_same_effective_pool(monkeypatch):
    spec = load_spec()
    pools = []
    selected = []
    for requested in admission_paths(monkeypatch):
        effective, world = prepare(spec, replace(requested, shuffle=("Chest", *gifts.GIFT_TYPES)))
        shuffled = shuffled_locations(world, effective)
        pools.append(Counter(world.locations[name].vanilla for name in shuffled))
        selected.append((effective.as_dict(), shuffled))
    assert selected[0] == selected[1]
    assert pools[0] == pools[1]
    assert pools[0]["Chicken"] == pools[0]["Zeldas Letter"] == 1
    assert pools[0]["Weird Egg"] == 0


@pytest.mark.dump
def test_private_child_and_admission_only_public_path_write_identical_native_grants_and_text(romfs, monkeypatch):
    variants = []
    for requested in admission_paths(monkeypatch):
        spec, settings, gift_step = gifts.seed_setup(romfs, load_spec(), requested)
        effective, world = prepare(spec, settings)
        shuffled = shuffled_locations(world, effective)
        built = trade.build(
            romfs, dict.fromkeys(trade.flags("child"), "Item_Boomerang"), mode=effective.shuffle_trade_items
        )
        steps = (*built.changes, bags.changes(romfs), *built.receipts, gift_step(dict.fromkeys(shuffled, "Boomerang")))
        variants.append((built, steps))
    (private, private_steps), (public, public_steps) = variants
    assert private.files == public.files
    assert private.new_files.keys() == public.new_files.keys()
    for path in private.new_files:
        assert private.new_files[path].data == public.new_files[path].data, path
    paths = {path for changes in private_steps for path in changes}
    assert paths == {path for changes in public_steps for path in changes}
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    for path in sorted(paths):
        native = (romfs / path).read_bytes()
        if path.endswith(".zs"):
            native = dictionaries.decompress(path, native)
        private_bytes = public_bytes = native
        for changes in private_steps:
            if path in changes:
                private_bytes = changes[path](private_bytes)
        for changes in public_steps:
            if path in changes:
                public_bytes = changes[path](public_bytes)
        assert private_bytes == public_bytes, path
