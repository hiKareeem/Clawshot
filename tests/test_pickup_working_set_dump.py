"""All generated pickup size-owner dependencies, using native file names only.

The native file payloads, dictionaries and size table are never opened. Code-built
packs let the actual shared builder enumerate its new members; templates avoid
rebuilding identical member layouts for every foreign-item location number.
"""

from collections import defaultdict
from functools import cache
from itertools import product

import pytest
from test_pickup_builder import arrow_members, item_pack
from test_songs import catch_pack

from clawshot.formats import byml, rstb, sarc
from clawshot.pack.source import FolderRomfs, record_source_names
from clawshot.patch import actor_packs, custom_items, getitem, pickup_builder, pickup_table
from clawshot.patch.write import _CrcOwners

PROBE = "Obj_Clawshot_WorkingSetProbe"


@cache
def member_templates(own_animation, keep_bundle, contract):
    """Enumerate new paths through the production builder, not a second list of component types."""
    actor = "Item_Boomerang"
    native = item_pack(actor)
    components = byml.read(native[actor_packs.actor_member(actor)])["Components"]
    animation = getitem.animation_member(PROBE) if own_animation else actor_packs.reference(components["AnimationRef"])
    file = pickup_builder.arrow_pickup_pack(
        sarc.write(arrow_members()),
        pickup=PROBE,
        item=actor,
        item_members=native,
        item_pack=getitem.pack_path(actor),
        model=actor_packs.reference(components["ModelInfoRef"]),
        pouch_parent=actor_packs.reference(components["PouchContentRef"]),
        animation=animation,
        animation_data=getitem.animation_param(getitem.FAIRY) if own_animation else None,
        user="synthetic-pickup",
        fetch=contract.fetch,
        catch=pickup_builder.catch_client(sarc.write(catch_pack())) if contract.collect == pickup_table.TOUCH else None,
        grant=not keep_bundle,
    )
    return tuple(sorted(set(sarc.read(file.data)) - set(file.copied)))


def generated_paths():
    table = pickup_table.table()
    # All supported per-location names, not just numbers exercised by one seed.
    # ItemEntry.grants accepts the prototype and its three-decimal-digit members.
    foreign = table.items[custom_items.FOREIGN_ITEM]
    actors = [
        *pickup_builder.generated_actors(),
        *pickup_builder.variant_actors(),
        custom_items.NOTHING,
        foreign.actor,
        *(foreign.actor + "_" + "".join(digits) for digits in product("0123456789", repeat=3)),
    ]
    contracts = pickup_builder.seed_contracts(actors, (*table.location_types, pickup_builder.TOKEN))
    for actor in actors:
        options = pickup_builder.options(actor)
        for contract in contracts[actor]:
            pickup = pickup_builder.pickup_name(actor, contract)
            yield getitem.pack_path(pickup)
            for template in member_templates(
                options.animation == "ocarina", options.bundle == pickup_table.KEEP, contract
            ):
                yield template.replace(PROBE, pickup)


@pytest.mark.dump
def test_dump_all_generated_pickup_crc_owners_are_selected(romfs, tmp_path):
    source = FolderRomfs(romfs)
    cache = tmp_path / "names-only-cache"
    record_source_names(source, cache)
    cached = _CrcOwners(cache)._romfs_files()
    generated = defaultdict(list)
    for path in sorted(set(generated_paths())):
        generated[rstb.path_hash(path)].append(path)
    expected = defaultdict(set)
    for native in source.files:  # Only native filenames, never payloads/dictionaries/the native size table.
        crc = rstb.path_hash(native)
        if crc in generated:
            expected[crc].add(rstb.resource_path(native))
    differences = [
        (f"0x{crc:08x}", sorted(expected.get(crc, set())), sorted(cached.get(crc, [])), generated[crc])
        for crc in generated
        if expected.get(crc, set()) != set(cached.get(crc, []))
    ]
    assert not differences, (
        f"Working-set name provenance differs (CRC, full owners, cached owners, generated): {differences}"
    )
