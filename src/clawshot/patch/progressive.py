"""Chest-only progressive acquisitions with one frozen content-entry selection.

Fixed wrapper identities carry that tier through native transitions; the receipt,
guide and popup never consult later ownership or global message state. Bomb Bag
carriers keep canonical ownership unchanged before this selection. Unshuffled
native callers keep their original paths.
"""

import copy
import hashlib
from collections.abc import Callable, Sequence
from dataclasses import replace
from pathlib import Path

from clawshot.chest_openings import source_for
from clawshot.formats import byml, evfl, zsdic
from clawshot.patch import keys
from clawshot.patch.key_targets import DungeonGrant
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.write import FileChanges
from clawshot.progressive import CHAINS
from clawshot.save import key as save_key

_RECEIPTS = frozenset(
    {
        "GetPouchContentByActorNameForTreasureBox",
        "GetPouchContentByActorNameForShowPickUpWindow",
        "DisplayGetByActorName",
    }
)


def _grant(family: str, tier: int | None = None) -> DungeonGrant:
    name = family.replace(" ", "")
    return DungeonGrant(name if tier is None else f"{name}_Tier{tier}", "Content")


FIRST = frozenset({"Progressive Strength", "Progressive Quiver", "Progressive Slingshot"})
"""The chains whose first tier is owned apart from the later ones (``[native_progressive] first``)."""


def tier_selector(
    chart: evfl.Flowchart,
    family: str,
    grants: Sequence[int],
    append: Callable[[evfl.Event], int],
    operation: Callable[[str], tuple[int, int]] | None = None,
) -> int:
    """Add the switches that pick ``family``'s next tier and return the first one's index: ``grants[n]`` is the event
    that gives tier n, ``append`` names and adds an event to ``chart``. ``operation`` gives the actor and query index
    of a ``GameDataActor`` query by name; left out, the chart's own ``GameDataActor`` is used. The chest's snapshot,
    a world pickup's get (``patch.progressive_pickup``) and a gift (``patch.progressive_gift``) share it, so all pick
    the same tier from the same saved state."""
    tiers = CHAINS[family]
    if operation is None:

        def operation(name):
            return keys._operation(chart, "GameDataActor", "queries", name)

    actor, owned = operation("EventQueryIsGameDataBool")
    # Keep the canonical highest-owned, capped policy. IsGet survives upgrades and age changes,
    # unlike the current equipment/stock view. Never re-grant a lower shared tier.
    first = grants[0]
    for index, tier in enumerate(tiers):
        first = append(
            evfl.SwitchEvent(
                "",
                actor,
                owned,
                [(0, grants[min(index + 1, len(tiers) - 1)]), (1, first)],
                {"GameDataName": f"IsGet.{tier.owned}", "Index": -1},
            )
        )
    if family == "Progressive Magic":
        first = append(
            evfl.SwitchEvent(
                "",
                actor,
                operation("EventQueryIsGameDataInt")[1],
                [(0, first), (1, first), (2, grants[-1])],
                {"GameDataName": "PlayerStatus.MPMax", "Index": -1, "Value": 0},
            )
        )
    if family in FIRST:
        # Child Bracelet and weapon acquisition are independent of adult strength
        # and ammunition capacity. Owning those upgrades must not skip either.
        first = append(
            evfl.SwitchEvent(
                "",
                actor,
                owned,
                [(0, first), (1, grants[0])],
                {"GameDataName": f"IsGet.{tiers[0].owned}", "Index": -1},
            )
        )
    return first


class _Compiler(keys._Compiler):
    """Select at source entry, then compile fixed native lifecycle/receipt paths."""

    def __init__(self, documents, rows, analyzed_rows, families):
        self.families = {}
        self.tiers = {}
        self.receipts = {}
        grants = []
        for family in sorted(families):
            self.families[_grant(family).id] = family
            for index in range(len(CHAINS[family])):
                grant = _grant(family, index)
                self.tiers[grant.id] = family, index
                grants.append(grant)
        super().__init__(documents, rows, analyzed_rows, grants)

    def _selector_actor(self, chart: evfl.Flowchart) -> int:
        actors = [
            index
            for index, actor in enumerate(chart.actors)
            if actor.name == "GameDataActor" and not actor.secondary_name and actor.entry_point == evfl.NONE
        ]
        if not actors:
            donors = [
                actor
                for actor in self.old_chart(keys.POUCH).actors
                if actor.name == "GameDataActor" and not actor.secondary_name and actor.entry_point == evfl.NONE
            ]
            if len(donors) != 1:
                raise PatchError(f"{keys.POUCH}: expected one global GameDataActor donor, got {donors!r}")
            actor = copy.deepcopy(donors[0])
            actor.actions = []
            actor.queries = []
            actors = [len(chart.actors)]
            chart.actors.append(actor)
        if len(actors) != 1:
            raise PatchError(f"{chart.name}: expected one global snapshot GameDataActor, got {actors!r}")
        return actors[0]

    def _select(self, chart: evfl.Flowchart, family: str, leaves: list[int]) -> int:
        target = _grant(family).id
        actor = self._selector_actor(chart)
        names = chart.actors[actor].queries

        def operation(name):
            if name not in names:
                names.append(name)
            return actor, names.index(name)

        def append(event):
            index = len(chart.events)
            event.name = f"Clawshot_{target}_Snapshot_{index}"
            chart.events.append(event)
            return index

        # The shared policy; only its timing differs here (picked once, at the source's entry).
        return tier_selector(chart, family, leaves, append, operation)

    def bind(self, source: str, target: str) -> keys.Binding:
        if target in self.tiers:
            return super().bind(source, target)
        key = source, target
        if key in self.bindings:
            return self.bindings[key]
        family = self.families[target]
        bindings = [self.bind(source, f"{target}_Tier{tier}") for tier in range(len(CHAINS[family]))]
        rows = [self.row(binding.event) for binding in bindings]
        root = Path(rows[0]["FlowchartFileName"]).stem
        chart = self.chart(root)
        source_id = hashlib.sha256(f"{source}\0snapshot".encode()).hexdigest()[:12]
        event_name = f"Clawshot_Key_{target}_{source_id}"
        if len(event_name.encode("utf-8")) >= 64:
            raise PatchError(f"{source}: progressive binding exceeds String64: {event_name!r}")
        entry_name = f"Clawshot_{target}_Snapshot_{source_id}"
        leaves = []
        for row in rows:
            flow = Path(row["FlowchartFileName"]).stem
            entry = row["EntryPointName"]
            child = self.chart(flow)
            arguments = {
                str(value)
                for index in keys._reachable(child, child.entry_point(entry).main_event)
                for value in (getattr(child.events[index], "params", None) or {}).values()
                if isinstance(value, evfl.Argument)
            }
            index = len(chart.events)
            chart.events.append(
                evfl.SubFlowEvent(
                    f"Clawshot_{target}_Frozen_{index}",
                    "" if flow == root else flow,
                    entry,
                    params={name: evfl.Argument(name) for name in sorted(arguments)},
                )
            )
            leaves.append(index)
        first = self._select(chart, family, leaves)
        chart.entry_points.append(
            evfl.EntryPoint(
                entry_name,
                first,
                leaves,
                variables=copy.deepcopy(chart.entry_point(rows[0]["EntryPointName"]).variables),
            )
        )
        self.touched.add(root)
        self.add_row(self.row_sources[bindings[0].event], event_name, root, entry_name)
        binding = keys.Binding(source, target, event_name)
        self.bindings[key] = binding
        return binding

    def clone_entry(self, flow: str, name: str, target: str, mode: str) -> str:
        if flow != keys.POUCH or name not in _RECEIPTS:
            return super().clone_entry(flow, name, target, mode)
        family, _ = self.tiers[target]
        key = family, name
        if key in self.receipts:
            return self.receipts[key]
        chart = self.chart(flow)
        chart.entry_point(name)
        base = _grant(family).id
        entry_name = f"Clawshot_{base}_{name}"
        if any(entry.name == entry_name for entry in chart.entry_points):
            raise PatchError(f"{flow}: frozen receipt collision: {entry_name}")
        index = len(chart.events)
        chart.events.append(
            evfl.SubFlowEvent(
                f"Clawshot_{base}_Receipt_{index}",
                "",
                name,
                params={"ActorName": evfl.Argument("ActorName")},
            )
        )
        chart.entry_points.append(evfl.EntryPoint(entry_name, index, [index]))
        self.receipts[key] = entry_name
        self.touched.add(flow)
        return entry_name

    def clone_node(self, flow: str, index: int, target: str, mode: str) -> int:
        if index == evfl.NONE:
            return index
        old = self.old_chart(flow).events[index]
        if flow in (keys.SMALL, keys.BIG) and isinstance(old, evfl.SwitchEvent):
            actor = self.old_chart(flow).actors[old.actor]
            if actor.name == "PouchSystemActor" and actor.queries[old.query] == "EventQueryCanAddToPorch":
                if (old.params or {}).get("Actor") != evfl.Argument("ContentName"):
                    raise PatchError(f"{flow}/{old.name}: unexpected capacity gate {old.params}")
                return self.clone_node(flow, dict(old.cases)[0], target, mode)
        result = super().clone_node(flow, index, target, mode)
        if isinstance(old, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
            event = self.chart(flow).events[result]
            family, tier = self.tiers[target]
            chosen = CHAINS[family][tier].actor
            called = old.flowchart or flow
            if called == keys.POUCH and old.entry_point in _RECEIPTS:
                event.params = dict(event.params or {}, ActorName=chosen)
            elif called == "ActionGuide" and (old.params or {}).get("ActorName") == evfl.Argument("ContentName"):
                event.params["ActorName"] = chosen
        return result

    def rewrite_action(self, flow, original_index, index, event, target, mode):
        super().rewrite_action(flow, original_index, index, event, target, mode)
        actor = self.chart(flow).actors[event.actor]
        if (
            flow in (keys.SMALL, keys.BIG)
            and actor.name == "UISystemActor"
            and actor.actions[event.action] == "EventTriggerRequestOpenPickUpWindow"
            and (event.params or {}).get("ActorName") == evfl.Argument("ContentName")
        ):
            family, tier = self.tiers[target]
            event.params["ActorName"] = CHAINS[family][tier].actor


def compile_bindings(documents, rows, analyzed_rows, requests):
    """Source event/family requests; additions only, with both native registries."""
    if not requests:
        return {}, {}
    compiler = _Compiler(documents, rows, analyzed_rows, sorted({family for _, family in requests}))
    for source, family in sorted(set(requests)):
        compiler.bind(source, DungeonGrant(family.replace(" ", ""), "Content").id)
    bindings = {
        (source, family): compiler.bindings[(source, DungeonGrant(family.replace(" ", ""), "Content").id)]
        for source, family in requests
    }
    return bindings, compiler.finish()


def changes(romfs: str | Path, plan: Plan, *, prior_changes: Sequence[FileChanges] = ()) -> tuple[Plan, FileChanges]:
    """Bind progressive chest contents; no global rewrite of fixed native rewards."""
    routed = [change for change in plan.changes if change.item in CHAINS]
    if not routed:
        return plan, {}
    root = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path):
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for transforms in prior_changes:
            if transform := transforms.get(path):
                data = transform(data)
        return data

    rows = byml.read(read(keys.SETTINGS))
    analyzed_rows = byml.read(read(keys.ANALYZED))
    game_data = byml.read(read("GameData/GameDataList.Product.110.byml.zs"))["Data"]
    families = sorted({change.item for change in routed})
    for family in families:
        for tier in CHAINS[family]:
            found = [row for row in game_data["Bool"] if row["Hash"] == save_key(f"IsGet.{tier.owned}")]
            if len(found) != 1 or found[0].get("SaveFileIndex") != 0 or found[0].get("ResetTypeValue") != 8:
                raise PatchError(f"{tier.owned}: expected a persistent canonical IsGet Bool, got {found}")
    if "Progressive Magic" in families:
        found = [row for row in game_data["Int"] if row["Hash"] == save_key("PlayerStatus.MPMax")]
        if len(found) != 1 or found[0].get("SaveFileIndex") != 0:
            raise PatchError(f"PlayerStatus.MPMax: expected one native saved capacity field, got {found}")
    needed = {keys.BIG, keys.SMALL, keys.POUCH, "NaviChat"}
    requests = []
    for change in routed:
        source = source_for(change.chest, change.kept_event.name if change.kept_event else None, progressive=True)
        row = next((row for row in rows if row["__RowId"] == source), None)
        if row is None:
            raise PatchError(f"{change.location}: no supported progressive chest source {source}")
        needed.add(Path(row["FlowchartFileName"]).stem)
        requests.append((source, change.item))
    documents = {name: evfl.read(read(keys.flow_path(name))) for name in sorted(needed)}
    bindings, transforms = compile_bindings(documents, rows, analyzed_rows, requests)
    replacements = {
        (change.id, change.files): bindings[request].event for change, request in zip(routed, requests, strict=True)
    }
    return replace(
        plan,
        changes=[
            replace(change, key_event=replacements[(change.id, change.files)])
            if (change.id, change.files) in replacements
            else change
            for change in plan.changes
        ],
    ), transforms
