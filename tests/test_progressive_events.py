"""Tier choice precedes the native window/grant; native callers and keys stay fixed."""

from itertools import combinations
from pathlib import Path

import pytest
from test_key_bindings import KeyRun, key_analysis, key_sources

from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import keys, progressive, progressive_bonus
from clawshot.patch.events import load as chest_events
from clawshot.patch.plan import ChestChange, Plan
from clawshot.progressive import CHAINS


def source_receipt_actors(documents, settings, event_name, family, owned, mp_max=0):
    """Select at the registered chest; inspect the fixed actor in its reachable receipts."""
    rows = {row["__RowId"]: row for row in settings}
    row = rows[event_name]
    flow = Path(row["FlowchartFileName"]).stem
    chart = documents[flow].flowchart
    index = chart.entry_point(row["EntryPointName"]).main_event
    seen = set()
    while isinstance(event := chart.events[index], evfl.SwitchEvent):
        assert index not in seen, (flow, index)
        seen.add(index)
        operation = chart.actors[event.actor].queries[event.query]
        if operation == "EventQueryIsGameDataInt":
            assert event.params["GameDataName"] == "PlayerStatus.MPMax"
            value = event.params["Value"]
            result = 0 if mp_max < value else 1 if mp_max == value else 2
        else:
            assert operation == "EventQueryIsGameDataBool"
            result = 0 if event.params["GameDataName"] in owned else 1
        index = dict(event.cases)[result]
    assert isinstance(event, evfl.SubFlowEvent), event
    pending = [(event.flowchart or flow, event.entry_point)]
    visited, actors = set(), set()
    prefix = f"Clawshot_Content_{family.replace(' ', '')}_"
    while pending:
        flow, entry = pending.pop()
        if (flow, entry) in visited:
            continue
        visited.add((flow, entry))
        chart = documents[flow].flowchart
        for index in keys._reachable(chart, chart.entry_point(entry).main_event):
            node = chart.events[index]
            if isinstance(node, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
                called = node.flowchart or flow
                if called == keys.POUCH and node.entry_point.startswith(prefix):
                    actor = (node.params or {}).get("ActorName")
                    assert isinstance(actor, str) and not isinstance(actor, evfl.Argument), node
                    actors.add(actor)
                elif called in documents:
                    pending.append((called, node.entry_point))
            elif isinstance(node, evfl.ActionEvent):
                actor = chart.actors[node.actor]
                if actor.name == "EventSystemActor" and actor.actions[node.action] == "EventTransition":
                    child = rows.get((node.params or {}).get("EventName"))
                    if child is not None and str(child.get("EntryPointName", "")).startswith(prefix):
                        pending.append((Path(child["FlowchartFileName"]).stem, child["EntryPointName"]))
    return actors


def compile_synthetic(requests):
    documents, rows = key_sources()
    analysis = key_analysis(rows)
    originals = {keys.flow_path(name): evfl.write(document) for name, document in documents.items()}
    originals.update({keys.SETTINGS: byml.write(rows), keys.ANALYZED: byml.write(analysis)})
    bindings, transforms = progressive.compile_bindings(documents, rows, analysis, requests)
    written = {path: transform(originals[path]) for path, transform in transforms.items()}
    return bindings, written, documents, rows, analysis


def compiled_small_chest(family):
    request = keys.SMALL, family
    bindings, written, originals, _, _ = compile_synthetic([request])
    documents = {
        name: evfl.read(written[keys.flow_path(name)]) if keys.flow_path(name) in written else original
        for name, original in originals.items()
    }
    return bindings[request].event, documents, byml.read(written[keys.SETTINGS])


@pytest.mark.parametrize("family", CHAINS)
def test_every_ownership_subset_selects_next_tier_without_downgrade(family):
    event, documents, rows = compiled_small_chest(family)
    tiers = CHAINS[family]
    for size in range(len(tiers) + 1):
        for held in combinations(range(len(tiers)), size):
            expected = min(max(held, default=-1) + 1, len(tiers) - 1)
            if family in {"Progressive Strength", "Progressive Quiver", "Progressive Slingshot"} and 0 not in held:
                expected = 0
            owned = {f"IsGet.{tiers[index].owned}" for index in held}
            actual = source_receipt_actors(documents, rows, event, family, owned)
            assert actual == {tiers[expected].actor}, (family, held)


@pytest.mark.parametrize("mp_max", [0, 24, 48])
def test_existing_native_magic_capacity_advances_without_requiring_the_fairy_item_flag(mp_max):
    family = "Progressive Magic"
    event, documents, rows = compiled_small_chest(family)
    expected = "Item_FairyBless_MP" if mp_max == 0 else "Item_FairyBless_MPDouble"
    assert source_receipt_actors(documents, rows, event, family, set(), mp_max) == {expected}


def test_compilation_preserves_native_callers_and_request_order():
    requests = [(source, family) for source in (keys.SMALL, keys.BIG) for family in CHAINS]
    bindings, written, documents, rows, analysis = compile_synthetic(requests)
    other, reversed_written, _, _, _ = compile_synthetic(list(reversed(requests)))
    assert bindings == other
    assert written == reversed_written
    for name, original in documents.items():
        path = keys.flow_path(name)
        if path not in written:
            continue
        parsed = evfl.read(written[path]).flowchart
        native = original.flowchart
        assert parsed.events[: len(native.events)] == native.events
        assert parsed.entry_points[: len(native.entry_points)] == native.entry_points
    assert max(len(binding.event.encode()) for binding in bindings.values()) < 64
    assert {row["__RowId"] for row in rows} <= {row["__RowId"] for row in byml.read(written[keys.SETTINGS])}
    assert {row["__RowId"] for row in analysis} <= {row["__RowId"] for row in byml.read(written[keys.ANALYZED])}


@pytest.mark.parametrize("order", [(keys.SMALL, keys.BIG), (keys.BIG, keys.SMALL)])
def test_owned_base_actor_never_turns_a_second_copy_into_a_display_only_reward(order):
    documents, rows = key_sources()
    # Authored capacity refusal, matching the native big/small Event25/Event17:
    # a full base item displays without giving. Progressive source clones must
    # preserve that behavior for native callers, but not apply it to the next tier.
    for flow, entry in ((keys.SMALL, "Success_"), (keys.BIG, "Success")):
        chart = documents[flow].flowchart
        if flow == keys.BIG:
            # The base key fixture omits the ordinary item's popup continuation.
            # Native big Event83 -> Event21 has it (real-dump proof above).
            grant = next(event for event in chart.events if event.name == "Event90")
            grant.next = next(index for index, event in enumerate(chart.events) if event.name == "Event21")
        ai = len(chart.actors)
        chart.actors.append(evfl.Actor("PouchSystemActor", queries=["EventQueryCanAddToPorch"]))
        old_start = chart.entry_point(entry).main_event
        display = len(chart.events)
        chart.events.append(
            evfl.SubFlowEvent(
                "FullDisplayOnly",
                keys.POUCH,
                "DisplayGetByActorName",
                params={"ActorName": evfl.Argument("ContentName")},
            )
        )
        gate = len(chart.events)
        chart.events.append(
            evfl.SwitchEvent(
                "CapacityGate",
                ai,
                0,
                [(0, old_start), (1, old_start), (2, display)],
                {"Actor": evfl.Argument("ContentName")},
            )
        )
        chart.entry_point(entry).main_event = gate
        chart.entry_point(entry).sub_flow_events = sorted(
            index for index in keys._reachable(chart, gate) if isinstance(chart.events[index], evfl.SubFlowEvent)
        )
    analysis = key_analysis(rows)
    requests = [(source, "Progressive Hookshot") for source in order]
    bindings, transforms = progressive.compile_bindings(documents, rows, analysis, requests)
    written = {
        name: evfl.read(transforms[keys.flow_path(name)](evfl.write(document)))
        if keys.flow_path(name) in transforms
        else document
        for name, document in documents.items()
    }
    new_rows = byml.read(transforms[keys.SETTINGS](byml.write(rows)))
    new_analysis = byml.read(transforms[keys.ANALYZED](byml.write(analysis)))
    run = KeyRun(written, new_rows, new_analysis, "Item_Hookshot")
    for source in order:
        run.event(bindings[(source, "Progressive Hookshot")].event)
    assert run.pouch == ["Item_Hookshot", "Item_Longshot"]
    assert run.windows == ["Item_Hookshot", "Item_Longshot"]
    assert run.stock == {"Item_Hookshot": 1, "Item_Longshot": 1}
    assert run.pickups == ["Item_Hookshot", "Item_Longshot"]
    # A native caller still follows its original capacity-refusal path.
    run.event(order[-1])
    assert run.pouch == ["Item_Hookshot", "Item_Longshot"]
    assert run.windows[-1] == "Item_Hookshot"


@pytest.mark.dump
def test_real_dump_production_chest_patch_selects_every_native_tier_before_window(romfs):
    """Production changes(), source bindings, persistent field validation and serialized native flows."""
    from clawshot.census.scan import CHEST, scan

    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    sources = [loc for loc in scan(romfs) if loc.kind == CHEST and keys.source_for(loc.actor, progressive=True)]
    classifications = chest_events()
    changes = []
    for (family, tiers), chest in zip(CHAINS.items(), sources, strict=False):
        event = classifications.get(chest.event)
        kept = event if event is not None and event.patch != "remove" else None
        changes.append(
            ChestChange(
                family,
                chest.id,
                family,
                chest.files,
                chest.actor,
                family,
                chest.vanilla_item,
                tiers[0].actor,
                event if kept is None else None,
                kept_event=kept,
            )
        )
    plan, transforms = progressive.changes(romfs, Plan(changes, [], []))
    assert len(plan.changes) == len(CHAINS)
    actual = {}
    for path, transform in transforms.items():
        native = dictionaries.decompress(path, (romfs / path).read_bytes())
        actual[path] = transform(native)
    documents = {
        Path(path).name.removesuffix(".bfevfl.zs"): evfl.read(data)
        for path, data in actual.items()
        if path.startswith("Event/EventFlow/")
    }
    settings = byml.read(actual[keys.SETTINGS])
    analyzed = byml.read(actual[keys.ANALYZED])
    assert {change.key_event for change in plan.changes} <= {row["__RowId"] for row in settings}
    assert {change.key_event for change in plan.changes} <= {row["__RowId"] for row in analyzed}
    for family, tiers in CHAINS.items():
        event_name = next(change.key_event for change in plan.changes if change.item == family)
        owned = set()
        for tier in tiers:
            assert source_receipt_actors(documents, settings, event_name, family, owned) == {tier.actor}
            owned.add(f"IsGet.{tier.owned}")
        assert source_receipt_actors(documents, settings, event_name, family, owned) == {tiers[-1].actor}


@pytest.mark.parametrize(
    ("family", "native_index"),
    [("Progressive Strength", 0), ("Progressive Scale", 0), ("Progressive Scale", 1)],
)
def test_late_native_bonus_skips_unsafe_regrant_without_losing_quest_or_once_progress(family, native_index):
    documents, _ = key_sources()
    content = CHAINS[family][native_index].actor
    source = evfl.Flowchart(
        "NativeBonus",
        [evfl.Actor("GameSystemActor")],
        [
            evfl.SubFlowEvent(
                "Gift", keys.POUCH, "GetPouchContentByActorNameForTreasureBox", 1, {"ActorName": content}
            ),
            evfl.SubFlowEvent("FinishQuest", "NativeQuest", "Finish"),
        ],
        [evfl.EntryPoint("Give", 0, [0, 1])],
    )
    quest = evfl.Flowchart(
        "NativeQuest",
        [
            evfl.Actor(
                "GameDataActor",
                actions=["EventTriggerAddOrSubGameDataInt", "EventTriggerSetGameDataBool"],
                queries=["EventQueryIsGameDataBool"],
            )
        ],
        [
            evfl.SwitchEvent("Once", 0, 0, [(0, evfl.NONE), (1, 1)], {"GameDataName": "NativeOnce"}),
            evfl.SubFlowEvent("Source", "NativeBonus", "Give"),
            evfl.ActionEvent("Advance", 0, 0, 3, {"GameDataName": "NativeQuestStep", "Value": 1}),
            evfl.ActionEvent("MarkOnce", 0, 1, params={"GameDataName": "NativeOnce", "Value": True}),
        ],
        [evfl.EntryPoint("Start", 0, [1]), evfl.EntryPoint("Finish", 2)],
    )
    progressive_bonus.guard_grants(source, documents[keys.POUCH].flowchart, {"Gift": content})
    for chart in (source, quest):
        documents[chart.name] = evfl.EventFlowFile(chart.name, chart)
    documents = {name: evfl.read(evfl.write(document)) for name, document in documents.items()}
    tiers = CHAINS[family]
    for size in range(len(tiers) + 1):
        for held in combinations(range(len(tiers)), size):
            run = KeyRun(documents, [], [])
            run.state.update({"NativeOnce": False, "NativeQuestStep": 0})
            run.state.update({f"IsGet.{tiers[index].owned}": True for index in held})
            # Child Bracelet is separate from adult gauntlets. Other native
            # lower/equal tiers must never enter their unsafe native add handler.
            blocked = 0 in held if family == "Progressive Strength" else any(index >= native_index for index in held)
            run.entry("NativeQuest", "Start", {})
            assert run.pouch == ([] if blocked else [content]), (family, native_index, held)
            assert run.state["NativeQuestStep"] == 1
            assert run.state["NativeOnce"] is True
            # Repeating the native interaction does not re-grant or repeat its quest step.
            run.entry("NativeQuest", "Start", {})
            assert run.pouch == ([] if blocked else [content])
            assert run.state["NativeQuestStep"] == 1


# ---------------------------------------------------------------------------------------------------------------
# The chest an event of its own opens (world-pickups W24, plan 15.6)


def test_an_event_opened_chest_keeps_its_hold_until_its_binding_is_played(monkeypatch):
    from clawshot import chest_openings

    chest, event = "Obj_TBox_A_01_memo11", "HrlField_Note_11_Treaurebox_D_T"
    assert dict(chest_openings.EVENT_OPENED) == {chest: event}
    assert chest_openings.source_for(chest) == event  # G1/H1: dungeon credit, not the new progressive path
    assert chest_openings.source_for(chest, progressive=True) is None
    monkeypatch.setattr(chest_openings, "PLAYED_PROGRESSIVE_EVENT_OPENED", frozenset({chest}))
    monkeypatch.setattr(chest_openings, "PLAYED_EVENT_OPENED", frozenset())
    assert chest_openings.source_for(chest) is None
    assert chest_openings.source_for(chest, progressive=True) == event
    assert chest_openings.source_for(chest, "Kept_Event") == "Kept_Event"
    assert chest_openings.source_for("Obj_TBox_A_01") == "Dm_SY_TreasureboxSmall"


@pytest.mark.dump
def test_dump_the_event_opened_chest_binds_every_chain_through_its_own_event(romfs, monkeypatch):
    from clawshot import chest_openings
    from clawshot.census.scan import CHEST, scan

    ((actor, source),) = chest_openings.EVENT_OPENED.items()
    unbound = [
        location
        for location in scan(romfs)
        if location.kind == CHEST
        and location.actor.removesuffix("_NoBake") not in (chest_openings.SMALL_CHESTS | chest_openings.BIG_CHESTS)
    ]
    assert {location.actor for location in unbound} == {actor}  # the dump's only chest without a default opening
    assert {location.event for location in unbound} == {None}  # no placement names the event: the actor's pack does
    monkeypatch.setattr(chest_openings, "PLAYED_PROGRESSIVE_EVENT_OPENED", frozenset({actor}))
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    chest = unbound[0]
    report = []
    for family, tiers in CHAINS.items():
        change = ChestChange(
            family, chest.id, family, chest.files, chest.actor, family, chest.vanilla_item, tiers[0].actor, None
        )
        plan, transforms = progressive.changes(romfs, Plan([change], [], []))
        bound = plan.changes[0].key_event
        assert bound and bound != source
        written = {
            path: transform(dictionaries.decompress(path, (romfs / path).read_bytes()))
            for path, transform in transforms.items()
        }
        rows = {row["__RowId"]: row for row in byml.read(written[keys.SETTINGS])}
        assert bound in rows and bound in {row["__RowId"] for row in byml.read(written[keys.ANALYZED])}
        flow = Path(rows[bound]["FlowchartFileName"]).stem
        assert flow == Path(rows[source]["FlowchartFileName"]).stem
        chart = evfl.read(written[keys.flow_path(flow)]).flowchart
        assert rows[bound]["EntryPointName"] in {entry.name for entry in chart.entry_points}
        prefix = f"Clawshot_Content_{family.replace(' ', '')}_"
        pouch = evfl.read(written[keys.flow_path(keys.POUCH)]).flowchart
        assert any(entry.name.startswith(prefix) for entry in pouch.entry_points), family
        report.append((family, bound, rows[bound]["EntryPointName"]))
    print("event-opened chest bindings:", *report, sep="\n  ")


@pytest.mark.dump
def test_dump_the_event_opened_chest_binds_every_dungeon_item_family_through_its_own_event(romfs, monkeypatch):
    """Releasing the chest also lifts its dungeon-item hold (W73): every family a seed can put there compiles."""
    from clawshot import chest_openings
    from clawshot.census.scan import CHEST, scan
    from clawshot.patch.key_targets import HIDEOUT, DungeonGrant

    ((actor, source),) = chest_openings.EVENT_OPENED.items()
    (chest,) = [location for location in scan(romfs) if location.kind == CHEST and location.actor == actor]
    monkeypatch.setattr(chest_openings, "PLAYED_EVENT_OPENED", frozenset({actor}))
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    cases = {
        "small key": {"named_key": "ForestTemple"},
        "hideout key": {"named_key": HIDEOUT.id},
        **{
            family: {"dungeon_item": DungeonGrant("ForestTemple", family, named=True)}
            for family in ("BossKey", "Map", "Compass")
        },
    }
    report = []
    for label, grant in cases.items():
        change = ChestChange(
            label, chest.id, label, chest.files, chest.actor, label, chest.vanilla_item, "Synthetic_Key", None, **grant
        )
        plan, transforms = keys.changes(romfs, Plan([change], [], []))
        bound = plan.changes[0].key_event
        assert bound and bound != source, label
        written = {
            path: transform(dictionaries.decompress(path, (romfs / path).read_bytes()))
            for path, transform in transforms.items()
        }
        rows = {row["__RowId"]: row for row in byml.read(written[keys.SETTINGS])}
        assert bound in rows and bound in {row["__RowId"] for row in byml.read(written[keys.ANALYZED])}, label
        flow = Path(rows[bound]["FlowchartFileName"]).stem
        assert flow == Path(rows[source]["FlowchartFileName"]).stem, label
        chart = evfl.read(written[keys.flow_path(flow)]).flowchart
        assert rows[bound]["EntryPointName"] in {entry.name for entry in chart.entry_points}, label
        report.append((label, bound, rows[bound]["EntryPointName"]))
    print("event-opened chest dungeon-item bindings:", *report, sep="\n  ")
