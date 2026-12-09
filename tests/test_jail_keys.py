"""Synthetic key pack composition and native guard-source inverse diffs; no extracted fixtures."""

import copy
from itertools import permutations, product

import pytest

from clawshot.formats import byml, evfl, rstb, sarc, zsdic
from clawshot.generate.key_families import HIDEOUT_SOURCES
from clawshot.patch import actor_packs, jail_keys
from clawshot.patch.actor_packs import actor_member, component_ref, reference, work_path
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.tokens import ACTOR_INFO, POUCH_ACTOR_INFO, POUCH_DEFAULT, canonical
from clawshot.patch.write import write
from clawshot.save import murmur3_32

KEY_IDENTITY = "ActorSystem/ActorName/Item_Dungeon_SmallKey.engine__actor__ActorName.bgyml"
REWARD_IDENTITY = "ActorSystem/ActorName/Obj_Rupee_Red.engine__actor__ActorName.bgyml"
KEY_POUCH = "Component/PouchContentParam/NativeKey.game__component__PouchContentParam.bgyml"
REWARD_POUCH = "Component/PouchContentParam/NativeReward.game__component__PouchContentParam.bgyml"


def synthetic_pack(actor, *, reward=False):
    identity = REWARD_IDENTITY if reward else KEY_IDENTITY
    pouch = REWARD_POUCH if reward else KEY_POUCH
    fields = (
        {
            "IsBundle": True,
            "BundleActorNum": byml.I32(20),
            "GetType": byml.U32(murmur3_32(b"Small")),
            "DefaultAutoGet": True,
            "PlayGetEventManyTimes": False,
            "IsPlayGetEventPouchMax": False,
        }
        if reward
        else {
            "PouchActor": work_path(actor_member("Item_Dungeon_SmallKey")),
            "SpecialDeal": byml.U32(17),
            "GetType": byml.U32(murmur3_32(b"Large")),
            "PlayGetEventManyTimes": True,
        }
    )
    return {
        actor_member(actor): byml.write(
            {
                "Components": {
                    "ActorNameRef": component_ref(identity),
                    "PouchContentRef": component_ref(pouch),
                    "AIInfoRef": "?AI/Native.ainb",
                    "ASRef": "?AS/Native.asb",
                    "ActorGameDataSetting": "?AlwaysRespawn.bgyml",
                }
            }
        ),
        identity: byml.write({"Name": "synthetic identity"}),
        pouch: byml.write({"$parent": work_path(POUCH_DEFAULT), **fields}),
        "AI/Native.ainb": b"synthetic pickup callback, not game bytes",
        "AS/Native.asb": b"synthetic key animation, not game bytes",
    }


@pytest.mark.parametrize("actor", sorted(jail_keys.SOURCE_IDS))
def test_reward_keeps_native_pickup_completion_for_every_jail_identity(actor):
    source = synthetic_pack(actor)
    donor = synthetic_pack(jail_keys.DONOR, reward=True)
    changed = sarc.read(jail_keys.retarget_pack(sarc.write(source), actor, jail_keys.DONOR, donor))
    components = actor_packs.resolve([changed], actor_member(actor))[0]["Components"]
    assert canonical(components) == jail_keys.DONOR
    assert components["AIInfoRef"] == "?AI/Native.ainb"
    assert components["ASRef"] == "?AS/Native.asb"
    assert components["ActorGameDataSetting"] == "?AlwaysRespawn.bgyml"
    for path, data in source.items():
        if path != actor_member(actor):
            assert changed[path] == data
    pouch = actor_packs.resolve_node([changed], reference(components["PouchContentRef"]), builtin=POUCH_DEFAULT)
    assert pouch["IsBundle"] is True and pouch["BundleActorNum"] == 20
    # Small/silent pickup skips the native reason-10 collected write, so the
    # resting reward reappears; repeated and full-wallet gets must complete too.
    assert pouch["GetType"] == murmur3_32(b"Large")
    assert all(pouch[name] is True for name in ("DefaultAutoGet", "PlayGetEventManyTimes", "IsPlayGetEventPouchMax"))
    assert "SpecialDeal" not in pouch and "PouchActor" not in pouch
    assert KEY_POUCH in changed and changed[KEY_POUCH] == source[KEY_POUCH]
    with pytest.raises(PatchError, match="native small-key identity"):
        jail_keys.retarget_pack(sarc.write(changed), actor, jail_keys.DONOR, donor)


def source_contract():
    actors, groups, events = [], [], []
    for actor, (resting, event_id, group) in jail_keys.SOURCE_IDS.items():
        instance = f"SmallKeyForEvent_{actor[-2:]}"
        actors.extend(
            [
                {"Hash": byml.U64(resting), "Gyaml": actor},
                {"Hash": byml.U64(event_id), "Gyaml": actor, "Name": instance},
            ]
        )
        groups.append({"Hash": byml.U64(group), "References": [{"Reference": byml.U64(resting)}]})
        events.append(
            evfl.SubFlowEvent(
                f"drop_{actor}",
                "",
                "GerudoThiefDropKey",
                evfl.NONE,
                {"Obj_SmallKey": evfl.ActorIdentifier(actor, instance)},
            )
        )
    return {"Actors": actors, "AiGroups": groups}, evfl.Flowchart("synthetic", events=events)


@pytest.mark.parametrize("stale", ["resting", "event", "restoration", "drop_binding"])
def test_each_jail_reward_requires_both_placed_forms_and_its_drop_binding(stale):
    tree, chart = source_contract()
    jail_keys.check_sources(tree, chart)
    if stale == "resting":
        tree["Actors"].pop(0)
    elif stale == "event":
        tree["Actors"][1]["Name"] = "another instance"
    elif stale == "restoration":
        tree["AiGroups"][0]["References"] = []
    else:
        chart.events[0].params["Obj_SmallKey"] = evfl.ActorIdentifier("another actor")
    with pytest.raises(PatchError):
        jail_keys.check_sources(tree, chart)


def test_unadmitted_jail_reward_is_refused_before_any_source_is_read(tmp_path):
    with pytest.raises(PatchError, match="not an admitted jail-key pickup reward"):
        jail_keys.build(tmp_path / "absent", {next(iter(HIDEOUT_SOURCES)): "Bow"})


@pytest.fixture
def shared_parent_romfs(tmp_path, zsdic_pack):
    root = tmp_path / "romfs"
    (root / "Pack").mkdir(parents=True)
    (root / zsdic.PACK_PATH).write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def put(path, data):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(dictionaries.compress(path, data, level=1))

    tree, chart = source_contract()
    put(jail_keys.BANC, byml.write(tree))
    put(jail_keys.RESCUE, evfl.write(evfl.EventFlowFile(chart.name, flowchart=chart)))
    base = "Obj_Dungeon_SmallKey"
    common = synthetic_pack(base)
    parent = actor_member(jail_keys.SHARED_PARENT)
    common[parent] = byml.write(
        {
            "$parent": work_path(actor_member(base)),
            "Components": {"ASRef": "?AS/Jail.asb", "AIInfoRef": "?AI/Jail01.bgyml"},
        }
    )
    for actor in jail_keys.SOURCE_IDS:
        pack = dict(common)
        if actor != jail_keys.SHARED_PARENT:
            pack[actor_member(actor)] = byml.write(
                {
                    "$parent": work_path(parent),
                    "Components": {"AIInfoRef": f"?AI/Jail{actor[-2:]}.bgyml"},
                }
            )
        put(f"Pack/Actor/{actor}.pack.zs", sarc.write(pack))
    put(f"Pack/Actor/{jail_keys.DONOR}.pack.zs", sarc.write(synthetic_pack(jail_keys.DONOR, reward=True)))
    for path in (ACTOR_INFO, POUCH_ACTOR_INFO):
        rows = [
            {
                "__RowId": actor,
                "ActorName": "Item_Dungeon_SmallKey",
                "InstanceHeapSize": byml.U32(100),
                "PouchGetType": 1,
            }
            for actor in jail_keys.SOURCE_IDS
        ]
        rows.append(
            {
                "__RowId": jail_keys.DONOR,
                "ActorName": jail_keys.DONOR,
                "InstanceHeapSize": byml.U32(20),
                "PouchGetType": 0,
            }
        )
        put(path, byml.write(rows))
    return root, dictionaries


@pytest.mark.parametrize("rewards", tuple(product((jail_keys.KEY, jail_keys.REWARD), repeat=4)))
def test_every_mixed_key_reward_recipe_has_one_grant_per_resource_in_every_load_order(shared_parent_romfs, rewards):
    root, dictionaries = shared_parent_romfs
    names = list(HIDEOUT_SOURCES)
    placements = dict(zip(names, rewards, strict=True))
    assigned = {HIDEOUT_SOURCES[name] for name, reward in placements.items() if reward == jail_keys.REWARD}
    delivery = jail_keys.build(root, placements)
    originals, written = {}, {}
    for actor in jail_keys.SOURCE_IDS:
        path = f"Pack/Actor/{actor}.pack.zs"
        data = dictionaries.decompress(path, (root / path).read_bytes())
        originals[actor] = sarc.read(data)
        written[actor] = sarc.read(delivery.changes[path](data)) if path in delivery.changes else originals[actor]
    native = {
        actor: actor_packs.resolve([pack], actor_member(actor))[0]["Components"] for actor, pack in originals.items()
    }
    # Resolve the emitted family TOGETHER: separate-pack resolution misses a
    # modified 01 leaf conflicting with the native 01 ancestor in siblings.
    for order in permutations(written):
        sources = [written[actor] for actor in order]
        for name, reward in placements.items():
            actor = HIDEOUT_SOURCES[name]
            after = actor_packs.resolve(sources, actor_member(actor))[0]["Components"]
            before = native[actor]
            if reward == jail_keys.KEY:
                assert after == before
            else:
                assert canonical(after) == jail_keys.DONOR
                pouch = actor_packs.resolve_node(sources, reference(after["PouchContentRef"]), builtin=POUCH_DEFAULT)
                assert pouch["IsBundle"] is True and pouch["BundleActorNum"] == 20
                assert pouch["GetType"] == murmur3_32(b"Large")
                assert {k: v for k, v in after.items() if k not in ("ActorNameRef", "PouchContentRef")} == {
                    k: v for k, v in before.items() if k not in ("ActorNameRef", "PouchContentRef")
                }
            if jail_keys.SHARED_PARENT not in assigned and reward == jail_keys.KEY:
                assert written[actor] == originals[actor]
    assert jail_keys.BANC not in delivery.changes and jail_keys.RESCUE not in delivery.changes
    if all(reward == jail_keys.KEY for reward in rewards):
        assert not delivery.changes


@pytest.mark.dump
def test_native_jail_adapters_only_change_reward_packs_and_identity_tables(romfs, tmp_path):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)

    def read(path):
        return dictionaries.decompress(path, (romfs / path).read_bytes())

    placements = {name: jail_keys.REWARD for name in HIDEOUT_SOURCES}
    native = jail_keys.build(romfs, {name: jail_keys.KEY for name in HIDEOUT_SOURCES})
    assert not native.changes
    delivery = jail_keys.build(romfs, placements)
    packs = {f"Pack/Actor/{actor}.pack.zs" for actor in jail_keys.SOURCE_IDS}
    assert set(delivery.changes) == packs | {ACTOR_INFO, POUCH_ACTOR_INFO}
    original_rows = {path: byml.read(read(path)) for path in (ACTOR_INFO, POUCH_ACTOR_INFO)}
    for path in packs:
        actor = path.rsplit("/", 1)[1].removesuffix(".pack.zs")
        original = sarc.read(read(path))
        changed = sarc.read(delivery.changes[path](read(path)))
        before = actor_packs.resolve([original], actor_member(actor))[0]["Components"]
        after = actor_packs.resolve([changed], actor_member(actor))[0]["Components"]
        assert canonical(after) == jail_keys.DONOR
        pouch = actor_packs.resolve_node([changed], reference(after["PouchContentRef"]), builtin=POUCH_DEFAULT)
        assert pouch["GetType"] == murmur3_32(b"Large")
        assert pouch["BundleActorNum"] == 20
        assert all(pouch[name] is True for name in ("PlayGetEventManyTimes", "IsPlayGetEventPouchMax"))
        shared = actor_member(jail_keys.SHARED_PARENT)
        detached = actor != jail_keys.SHARED_PARENT
        assert all(
            changed[name] == data
            for name, data in original.items()
            if name != actor_member(actor) and not (detached and name == shared)
        )
        if detached:
            assert shared not in changed
        for component in set(before) - {"ActorNameRef", "PouchContentRef"}:
            assert after[component] == before[component]
        old_root = byml.read(original[actor_member(actor)])
        if detached:
            parent = byml.read(original[shared])
            old_root = {
                **parent,
                **old_root,
                "$parent": parent["$parent"],
                "Components": {**parent["Components"], **old_root["Components"]},
            }
        new_root = byml.read(changed[actor_member(actor)])
        for field in ("ActorNameRef", "PouchContentRef"):
            new_root["Components"].pop(field)
            old_root["Components"].pop(field, None)
        assert byml.same(new_root, old_root)
    for path, original in original_rows.items():
        changed = byml.read(delivery.changes[path](read(path)))
        donor = next(row for row in original if row["__RowId"] == jail_keys.DONOR)
        for before, after in zip(original, changed, strict=True):
            if before["__RowId"] not in jail_keys.SOURCE_IDS:
                assert byml.same(before, after)
            elif path == ACTOR_INFO:
                assert after["ActorName"] == jail_keys.DONOR
                assert after["InstanceHeapSize"] >= before["InstanceHeapSize"]
                inverse = copy.deepcopy(after)
                inverse["ActorName"] = before["ActorName"]
                inverse["InstanceHeapSize"] = before["InstanceHeapSize"]
                assert byml.same(inverse, before)
            else:
                assert byml.same(after, {**donor, "__RowId": before["__RowId"], "PouchGetType": before["PouchGetType"]})
    out = tmp_path / "key-mod"
    write(Plan([], [], []), romfs, out, extra_changes=(delivery.changes,))
    table = rstb.read(dictionaries.decompress(rstb.TABLE_PATH, (out / "romfs" / rstb.TABLE_PATH).read_bytes()))
    for path in packs:
        changed = sarc.read(dictionaries.decompress(path, (out / "romfs" / path).read_bytes()))
        for name, data in changed.items():
            if "/Clawshot_" in name:
                assert table.get(name) >= rstb.required_size(name, len(data))
            if name.endswith(rstb.ACTOR_PARAM):
                node = byml.read(data)
                assert table.get(name) >= rstb.required_size(name, len(data), len(node.get("Components", {})))


@pytest.mark.dump
@pytest.mark.parametrize("rewards", tuple(product((jail_keys.KEY, jail_keys.REWARD), repeat=4)))
def test_native_mixed_jail_packs_resolve_jointly_without_changing_real_key_grants(romfs, rewards):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    placements = dict(zip(HIDEOUT_SOURCES, rewards, strict=True))
    delivery = jail_keys.build(romfs, placements)
    original, changed = {}, {}
    for actor in jail_keys.SOURCE_IDS:
        path = f"Pack/Actor/{actor}.pack.zs"
        data = dictionaries.decompress(path, (romfs / path).read_bytes())
        original[actor] = sarc.read(data)
        changed[actor] = sarc.read(delivery.changes[path](data)) if path in delivery.changes else original[actor]
    native = {
        actor: actor_packs.resolve([pack], actor_member(actor))[0]["Components"] for actor, pack in original.items()
    }
    native_pouches = {
        actor: actor_packs.resolve_node(
            [original[actor]], reference(components["PouchContentRef"]), builtin=POUCH_DEFAULT
        )
        for actor, components in native.items()
    }
    path = ACTOR_INFO
    data = dictionaries.decompress(path, (romfs / path).read_bytes())
    rows = byml.read(delivery.changes[path](data) if path in delivery.changes else data)
    registry = {row["__RowId"]: row for row in rows}
    for order in permutations(changed):
        sources = [changed[actor] for actor in order]
        for name, reward in placements.items():
            actor = HIDEOUT_SOURCES[name]
            components = actor_packs.resolve(sources, actor_member(actor))[0]["Components"]
            assert registry[actor]["ActorName"] == canonical(components)
            pouch = actor_packs.resolve_node(sources, reference(components["PouchContentRef"]), builtin=POUCH_DEFAULT)
            if reward == jail_keys.KEY:
                assert components == native[actor]
                assert pouch == native_pouches[actor]
            else:
                assert canonical(components) == jail_keys.DONOR
                assert pouch["IsBundle"] is True and pouch["BundleActorNum"] == 20
    assigned = {HIDEOUT_SOURCES[name] for name, reward in placements.items() if reward == jail_keys.REWARD}
    expected = set(jail_keys.SOURCE_IDS) if jail_keys.SHARED_PARENT in assigned else assigned
    tables = {ACTOR_INFO, POUCH_ACTOR_INFO} if assigned else set()
    assert set(delivery.changes) == {f"Pack/Actor/{actor}.pack.zs" for actor in expected} | tables
