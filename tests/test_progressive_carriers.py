"""The Bomb Bag carrier's pack, registries, localized text and size-table entries, over a synthetic RomFS."""

import pytest

from clawshot.formats import byml, msbt, rstb, sarc, zsdic
from clawshot.patch import actor_packs, custom_items, progressive_carriers, progressive_models, text
from clawshot.patch.actor_packs import actor_member, component_ref, work_path
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.songs import pouch_member
from clawshot.patch.tokens import POUCH_DEFAULT
from clawshot.patch.write import NewFile, write
from clawshot.save import key

CARRIER = "Item_Clawshot_ProgressiveBombBag"
DONOR = "Item_BombBag_Small"
DONOR_PACK = f"Pack/Actor/{DONOR}.pack.zs"
CARRIER_PACK = f"Pack/Actor/{CARRIER}.pack.zs"
DONOR_KEY = "Synthetic_BagName"
DONOR_ACTOR = actor_member(DONOR)
DONOR_PARENT = actor_member("Synthetic_BagBase")
DONOR_POUCH = pouch_member("Synthetic_BagBase")
POUCH_PARENT = pouch_member("Synthetic_InheritedPouch")
CARRIER_ACTOR = actor_member(CARRIER)
CARRIER_POUCH = pouch_member(CARRIER)
MODEL = "Component/ModelInfo/Synthetic.engine__component__ModelInfo.bgyml"
ANIMATION = "Component/AnimationParam/Synthetic.engine__component__AnimationParam.bgyml"
OTHER_MSBT = "EventFlowMsg/Synthetic.msbt"
LOCALES = ("JPja", "USen")
ROLES = ("_Name", "_Caption", "_GetMessage", "_GetCaption")


def _pack():
    members = {
        DONOR_ACTOR: {"$parent": work_path(DONOR_PARENT), "Components": {}},
        DONOR_PARENT: {
            "Components": {
                "ActorNameRef": custom_items.ACTOR_NAME_REF.format(actor=DONOR_KEY),
                "ModelInfoRef": component_ref(MODEL),
                "AnimationRef": component_ref(ANIMATION),
                "PouchContentRef": component_ref(DONOR_POUCH),
            },
        },
        MODEL: {"FmdbName": "SyntheticModel", "ModelProjectName": "SyntheticProject"},
        ANIMATION: {"AnimationResources": []},
        DONOR_POUCH: {"$parent": work_path(POUCH_PARENT), "IsPlayGetEventPouchMax": True},
        POUCH_PARENT: {
            "$parent": work_path(POUCH_DEFAULT),
            "GetType": byml.U32(key("Small")),
            "PouchActor": work_path(DONOR_ACTOR),
        },
    }
    return {name: byml.write(node) for name, node in members.items()}


def _registry_rows():
    donors = {
        custom_items.ACTOR_INFO: {
            "ActorName": DONOR_KEY,
            "FmdbName": "SyntheticModel",
            "ModelProjectName": "SyntheticProject",
            "InstanceHeapSize": byml.U32(4100),
        },
        custom_items.GAME_ACTOR_INFO: {"SLinkUserName": "SyntheticSound"},
        custom_items.POUCH_ACTOR_INFO: {"AfterExpansionMaxNum": byml.I32(19), "IsItemStockMaxIfGet": True},
    }
    return {
        path: [{"__RowId": "Before", "Tag": -1}, {"__RowId": DONOR, **donor}, {"__RowId": "Z_After", "Tag": 1}]
        for path, donor in donors.items()
    }


def _archive(language):
    name = "Synthetic bag" if language == "USen" else "架空の袋"
    messages = {
        "Before": ["Before the bag"],
        DONOR_KEY + "_Name": [msbt.Tag(201, 0, b"\x01\x00\x00\x00"), name],
        DONOR_KEY + "_Caption": [],
        DONOR_KEY + "_GetMessage": [msbt.Tag(0, 3, b"\x00\x00"), name, msbt.TagEnd(0, 3)],
        DONOR_KEY + "_GetCaption": [f"Synthetic get caption ({language})"],
        "After": ["After the bag"],
    }
    return {
        text.POUCH_TEXT: msbt.write(msbt.Msbt(messages, 17)),
        OTHER_MSBT: msbt.write(msbt.Msbt({"Unrelated": ["Unchanged"]}, 7)),
    }


def _store(root, dictionaries, path, data):
    file = root / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(dictionaries.compress(path, data))


def _load(root, dictionaries, path):
    return dictionaries.decompress(path, (root / path).read_bytes())


@pytest.fixture
def source(tmp_path, zsdic_pack):
    root = tmp_path / "romfs"
    (root / "Pack").mkdir(parents=True)
    (root / zsdic.PACK_PATH).write_bytes(zsdic_pack)
    dictionaries = zsdic.Dictionaries.from_pack(zsdic_pack)
    native = _pack()
    inputs = {DONOR_PACK: sarc.write(native)}
    inputs.update({path: byml.write(rows) for path, rows in _registry_rows().items()})
    inputs.update({text.archive_path(language): sarc.write(_archive(language)) for language in LOCALES})
    sizes = rstb.ResourceSizeTable()
    for path, data in inputs.items():
        _store(root, dictionaries, path, data)
        sizes.set(path, rstb.required_size(path, len(data)))
    for index, member in enumerate(native):
        sizes.set(member, 7100 + 32 * index)
    _store(root, dictionaries, rstb.TABLE_PATH, rstb.write(sizes))
    return root, dictionaries


def test_writer_delivers_an_independent_chest_carrier_without_changing_native_inputs(source, tmp_path):
    root, dictionaries = source
    original = {path: path.read_bytes() for path in root.rglob("*") if path.is_file()}
    result = progressive_carriers.build(root)
    out = tmp_path / "output"
    write(Plan([], [], []), root, out, extra_changes=(result.changes,), new_files=result.new_files)
    output = out / "romfs"

    assert result.actors == {"Progressive Bomb Bag": CARRIER}
    assert result.flags == [f"HavePlayedGetEvent.{CARRIER}", f"IsGet.{CARRIER}"]
    assert not (output / DONOR_PACK).exists()
    assert {path: path.read_bytes() for path in original} == original
    native = sarc.read(_load(root, dictionaries, DONOR_PACK))
    data = _load(output, dictionaries, CARRIER_PACK)
    members = sarc.read(data)
    assert {name: content for name, content in members.items() if name not in (CARRIER_ACTOR, CARRIER_POUCH)} == native

    body = actor_packs.closure([native], DONOR)
    carrier = actor_packs.closure([members], CARRIER)
    name_ref = custom_items.ACTOR_NAME_REF.format(actor=CARRIER)
    assert text.text_key(members, CARRIER) == CARRIER
    assert carrier.components == {
        **body.components,
        "ActorNameRef": name_ref,
        "PouchContentRef": component_ref(CARRIER_POUCH),
    }
    assert carrier.external - body.external == {actor_packs.reference(name_ref)}
    own_pouch = byml.read(members[CARRIER_POUCH])
    assert own_pouch["PouchActor"] == work_path(CARRIER_ACTOR)
    assert byml.same(own_pouch["GetType"], byml.U32(key("Large")))
    native_pouch = actor_packs.resolve_node([native], DONOR_POUCH, builtin=POUCH_DEFAULT)
    assert native_pouch["PouchActor"] == work_path(DONOR_ACTOR)
    assert byml.same(
        actor_packs.resolve_node([members], CARRIER_POUCH, builtin=POUCH_DEFAULT),
        {"PouchActor": work_path(CARRIER_ACTOR), "GetType": byml.U32(key("Large")), "IsPlayGetEventPouchMax": True},
    )

    for path in custom_items.TABLES:
        before = byml.read(_load(root, dictionaries, path))
        after = byml.read(_load(output, dictionaries, path))
        assert byml.same([row for row in after if row["__RowId"] != CARRIER], before)
        assert [row["__RowId"] for row in after] == ["Before", DONOR, CARRIER, "Z_After"]
        row = after[2]
        if path == custom_items.ACTOR_INFO:
            assert byml.same(row, {**before[1], "__RowId": CARRIER, "ActorName": CARRIER})
        elif path == custom_items.GAME_ACTOR_INFO:
            assert byml.same(row, {**before[1], "__RowId": CARRIER})
        else:
            assert byml.same(
                row,
                {
                    "__RowId": CARRIER,
                    "BundleActorNum": byml.I32(1),
                    "PouchCategory": "KeyItem",
                    "PouchGetType": "Large",
                    "PouchSpecialDeal": "NotPushToPouch",
                    "PouchTabCategory": "KeyItem",
                },
            )

    for language in LOCALES:
        path = text.archive_path(language)
        before = sarc.read(_load(root, dictionaries, path))
        after = sarc.read(_load(output, dictionaries, path))
        assert after[OTHER_MSBT] == before[OTHER_MSBT]
        donor_text = msbt.read(before[text.POUCH_TEXT])
        messages = msbt.read(after[text.POUCH_TEXT])
        assert list(messages.messages)[: len(donor_text.messages)] == list(donor_text.messages)
        assert messages == msbt.Msbt(
            {
                **donor_text.messages,
                **{CARRIER + role: donor_text.messages[DONOR_KEY + role] for role in ROLES},
            },
            donor_text.buckets,
        )

    before = rstb.read(_load(root, dictionaries, rstb.TABLE_PATH))
    after = rstb.read(_load(output, dictionaries, rstb.TABLE_PATH))
    assert after.get(CARRIER_PACK) == rstb.required_size(CARRIER_PACK, len(data))
    assert after.get(CARRIER_ACTOR) == rstb.required_size(CARRIER_ACTOR, len(members[CARRIER_ACTOR]), components=2)
    assert after.get(CARRIER_POUCH) == rstb.required_size(CARRIER_POUCH, len(members[CARRIER_POUCH]))
    assert {name: after.get(name) for name in native} == {name: before.get(name) for name in native}


def test_common_writer_preserves_carrier_and_selected_model_allocations(source, tmp_path):
    from test_key_bindings import key_analysis
    from test_progressive_models import REQUESTS, compile_receipts, model_requests, model_sources, present

    root, dictionaries = source
    documents, rows = model_sources()
    plain = compile_receipts(documents, rows, key_analysis(rows), REQUESTS)
    models = present(plain, model_requests(plain, REQUESTS), enabled=True)
    model_data = models.data[progressive_models.FLOW_PATH]
    carrier = progressive_carriers.build(root)
    before = rstb.read(_load(root, dictionaries, rstb.TABLE_PATH))
    out = tmp_path / "with-model"
    write(
        Plan([], [], []),
        root,
        out,
        extra_changes=(carrier.changes,),
        new_files=carrier.new_files | {progressive_models.FLOW_PATH: NewFile(model_data)},
    )
    written = out / "romfs"
    assert _load(written, dictionaries, progressive_models.FLOW_PATH) == model_data
    after = rstb.read(_load(written, dictionaries, rstb.TABLE_PATH))
    for path in (CARRIER_PACK, progressive_models.FLOW_PATH):
        data = _load(written, dictionaries, path)
        assert after.get(path) == rstb.required_size(path, len(data))
    for path in carrier.changes:
        required = rstb.required_size(path, len(_load(written, dictionaries, path)))
        assert after.get(path) == max(before.get(path), required)
    changed_hashes = {rstb.path_hash(path) for path in carrier.changes}
    assert all(
        after.get(path) == size for path, size in before.names.items() if rstb.path_hash(path) not in changed_hashes
    )
    assert all(after.hashes[key] == size for key, size in before.hashes.items() if key not in changed_hashes)


@pytest.mark.parametrize(
    ("member", "node", "error"),
    [
        (CARRIER_POUCH, {}, "carrier paths already taken"),
        (DONOR_ACTOR, {"Components": []}, "Components is not a map"),
        (DONOR_PARENT, None, "missing from the source pack"),
        (MODEL, None, "ModelInfoRef does not name a packed model"),
        (DONOR_POUCH, {"$parent": work_path(DONOR_POUCH)}, r"\$parent chain loops"),
        (POUCH_PARENT, {"IsBundle": True}, "inherited pouch names a bundle"),
    ],
)
def test_broken_or_colliding_donor_members_are_refused(source, member, node, error):
    root, dictionaries = source
    members = _pack()
    if node is None:
        del members[member]
    else:
        members[member] = byml.write(node)
    _store(root, dictionaries, DONOR_PACK, sarc.write(members))
    with pytest.raises(PatchError, match=error):
        progressive_carriers.build(root)


def test_existing_carrier_pack_is_refused(source):
    root, dictionaries = source
    _store(root, dictionaries, CARRIER_PACK, sarc.write(_pack()))
    with pytest.raises(PatchError, match="dump already has the carrier pack"):
        progressive_carriers.build(root)


def test_allocation_collision_does_not_overwrite_an_existing_resource(source, tmp_path):
    root, dictionaries = source
    table = rstb.read(_load(root, dictionaries, rstb.TABLE_PATH))
    table.set(CARRIER_POUCH, 8888)
    _store(root, dictionaries, rstb.TABLE_PATH, rstb.write(table))
    result = progressive_carriers.build(root)
    out = tmp_path / "output"
    with pytest.raises(PatchError, match="size table already has entry 8888"):
        write(Plan([], [], []), root, out, extra_changes=(result.changes,), new_files=result.new_files)
    assert not out.exists()


@pytest.mark.parametrize("path", custom_items.TABLES)
def test_existing_registry_row_is_not_replaced(source, path):
    root, _ = source
    result = progressive_carriers.build(root)
    before = _registry_rows()[path]
    before.insert(2, {"__RowId": CARRIER})
    with pytest.raises(PatchError, match=f"already has a row {CARRIER}"):
        result.changes[path](byml.write(before))


def test_existing_actor_name_alias_is_not_reused(source):
    root, _ = source
    result = progressive_carriers.build(root)
    path = custom_items.ACTOR_INFO
    rows = _registry_rows()[path]
    rows[0]["ActorName"] = CARRIER
    with pytest.raises(PatchError, match=f"already has an ActorName {CARRIER}"):
        result.changes[path](byml.write(rows))


@pytest.mark.parametrize("broken", ["member", "label", "collision"])
def test_incomplete_or_colliding_translated_text_is_refused(source, broken):
    root, _ = source
    result = progressive_carriers.build(root)
    files = _archive("JPja")
    if broken == "member":
        del files[text.POUCH_TEXT]
        error = "JPja: no message file"
    else:
        messages = msbt.read(files[text.POUCH_TEXT])
        if broken == "label":
            del messages.messages[DONOR_KEY + "_GetCaption"]
            error = f"JPja .* no message labelled {DONOR_KEY}_GetCaption"
        else:
            messages.messages[CARRIER + "_Name"] = ["Another writer's label"]
            error = "already there"
        files[text.POUCH_TEXT] = msbt.write(messages)
    with pytest.raises(PatchError, match=error):
        result.changes[text.archive_path("JPja")](sarc.write(files))
