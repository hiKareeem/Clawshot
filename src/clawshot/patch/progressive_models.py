"""Development-only progressive chest model experiment; no public setting.

The progressive compiler freezes the acquisition actor at source entry. A private copy of the finalized receipt's
call closure adds Player-managed presentation for that actor. Source/transition clones isolate the experiment
from other callers sharing a destination. Native loading, guest visibility and the Player model's
pose are not established for every family and source.
"""

from __future__ import annotations

import copy
import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path

from clawshot.chest_openings import source_for
from clawshot.formats import byml, evfl, rstb, sarc, zsdic
from clawshot.patch import keys
from clawshot.patch.key_targets import DungeonGrant
from clawshot.patch.plan import PatchError, Plan
from clawshot.patch.shops import actor_path, resolve_member
from clawshot.patch.write import FileChanges, NewFile, NewFiles
from clawshot.progressive import CHAINS

MODEL_FLOW = "ClawshotProgressiveChestModel"
FLOW_PATH = keys.flow_path(MODEL_FLOW)
_CREATE = "EventCreateShowItemFromActorFileName"
_ACTIVATE = "EventIgnitionShowItem"
_DELETE = "EventDeleteShowItem"
_NATIVE_ENTRIES = (
    "GetPouchContentByActorNameForTreasureBox",
    "GetPouchContentByActorNameForShowPickUpWindow",
    "DisplayGetByActorName",
)
_GUEST_ACTIONS = {
    "EventPlayAS",
    "EventTriggerModelBindForItemGetDemo",
    "EventTriggerPlayerNoHit",
    "EventTriggerInvalidateShadow",
    "EventTriggerSetModelLodManual",
    "EventTriggerRequestDeath",
}


def _grant(family: str) -> DungeonGrant:
    return DungeonGrant(family.replace(" ", ""), "Content")


class _Display:
    def __init__(self, documents):
        original = documents[keys.POUCH].flowchart
        if original is None:
            raise PatchError(f"Progressive model experiment needs the {keys.POUCH} flowchart")
        # Borrow native nodes until a selected setter changes; trim copies only the retained closure.
        self.chart = evfl.Flowchart(
            MODEL_FLOW, list(original.actors), list(original.events), list(original.entry_points)
        )
        self.document = evfl.EventFlowFile(MODEL_FLOW, self.chart)
        donors = [actor for actor in documents[keys.SMALL].flowchart.actors if actor.name == "Player_Event"]
        if (
            len(donors) != 1
            or donors[0].entry_point != evfl.NONE
            or (donors[0].params or {}).get("BindTargetActorNameComponent") != "Player"
            or (donors[0].params or {}).get("ExceptionalBindType") != 4
        ):
            raise PatchError(f"{keys.SMALL}: progressive models need the native global Player binding: {donors!r}")
        player = copy.deepcopy(donors[0])
        player.actions = [_CREATE, _ACTIVATE, _DELETE]
        player.queries = []
        if any(actor.name == player.name for actor in self.chart.actors):
            raise PatchError(f"{keys.POUCH}: progressive model copy already contains Player_Event")
        self.player = len(self.chart.actors)
        self.chart.actors.append(player)
        self.wrappers = {}
        self.create = self._create()
        self.setters = set()

    def append(self, event):
        index = len(self.chart.events)
        event.name = f"{MODEL_FLOW}_{index}"
        self.chart.events.append(event)
        return index

    def _create(self):
        activate = self.append(
            evfl.ActionEvent(
                "",
                self.player,
                1,
                evfl.NONE,
                {
                    "IsWaitEnd": True,
                    "ItemPos": evfl.FloatArray((0.0, 0.0, 0.0)),
                    "IsScale": False,
                    "CreateTime": 0.0,
                    "IsInvalidateShadow": True,
                    "IsAsPlay": True,
                    "ASCommand": "Rotate_GetDemo",
                },
            )
        )
        # The fixed source wrapper already supplied this acquisition identity.
        first = self.append(
            evfl.ActionEvent("", self.player, 0, activate, {"IsWaitEnd": True, "Actor": evfl.Argument("ActorName")})
        )
        name = f"{MODEL_FLOW}_Create"
        self.chart.entry_points.append(evfl.EntryPoint(name, first))
        return name

    def _validate_receipt(self, name, family):
        pending = [name]
        seen = set()
        setters = set()
        while pending:
            entry = pending.pop()
            if entry in seen:
                continue
            seen.add(entry)
            for index in keys._reachable(self.chart, self.chart.entry_point(entry).main_event):
                event = self.chart.events[index]
                if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
                    if event.flowchart in ("", keys.POUCH, MODEL_FLOW):
                        pending.append(event.entry_point)
                elif isinstance(event, evfl.ActionEvent):
                    actor = self.chart.actors[event.actor]
                    if (
                        actor.name == "PouchSystemActor"
                        and actor.actions[event.action] == "EventTriggerSetForGetWindow"
                    ):
                        setters.add(index)
        if len(setters) != 1:
            raise PatchError(
                f"{family}: receipt {name!r} needs exactly one reachable window setter, got {sorted(setters)}"
            )
        return setters

    def wrapper(self, name, family) -> str | None:
        """Wrap a selected receipt; unrelated Pouch helpers stay in their original flow."""
        key = (name, family)
        if key in self.wrappers:
            return self.wrappers[key]
        prefix = f"Clawshot_{_grant(family).id}_"
        native = next((entry for entry in _NATIVE_ENTRIES if name == f"{prefix}{entry}"), None)
        if native is None:
            return None
        original = self.chart.entry_point(name)
        if not 0 <= original.main_event < len(self.chart.events):
            raise PatchError(f"{family}: frozen receipt {name!r} has no valid call: {original.main_event}")
        call = self.chart.events[original.main_event]
        params = getattr(call, "params", None) or {}
        actor = params.get("ActorName")
        if (
            not isinstance(call, evfl.SubFlowEvent)
            or call.flowchart != ""
            or call.entry_point != native
            or call.next != evfl.NONE
            or len(params) != 1
            or not isinstance(actor, evfl.Argument)
            or actor != "ActorName"
        ):
            raise PatchError(f"{family}: frozen receipt {name!r} needs one local ActorName forwarder: {call!r}")
        for index in self._validate_receipt(native, family) - self.setters:
            event = copy.copy(self.chart.events[index])
            if event.params != {"Actor": evfl.Argument("ActorName")}:
                raise PatchError(f"{keys.POUCH}: progressive window setter contract changed: {event!r}")
            event.next = self.append(
                evfl.SubFlowEvent("", "", self.create, event.next, {"ActorName": evfl.Argument("ActorName")})
            )
            self.chart.events[index] = event
            self.setters.add(index)
        delete = self.append(
            evfl.ActionEvent(
                "",
                self.player,
                2,
                evfl.NONE,
                {
                    "IsWaitEnd": True,
                    "IsFadeOut": False,
                    "IsScaleOut": False,
                    "ChangeVisibleOffWithRequestDelete": False,
                },
            )
        )
        receipt = self.append(evfl.SubFlowEvent("", "", name, delete, {"ActorName": evfl.Argument("ActorName")}))
        wrapper = f"{MODEL_FLOW}_{name}"
        self.chart.entry_points.append(
            evfl.EntryPoint(wrapper, receipt, [receipt], variables=copy.deepcopy(original.variables))
        )
        self.wrappers[key] = wrapper
        return wrapper

    def trim(self):
        """Keep only the requested receipts and their local call closure, with compact indices."""
        entries = {entry.name: index for index, entry in enumerate(self.chart.entry_points)}
        selected, events = set(), set()
        pending = list(self.wrappers.values())
        while pending:
            name = pending.pop()
            if name in selected:
                continue
            selected.add(name)
            reached = keys._reachable(self.chart, self.chart.entry_points[entries[name]].main_event)
            events.update(reached)
            for index in reached:
                event = self.chart.events[index]
                if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)) and event.flowchart in (
                    "",
                    keys.POUCH,
                    MODEL_FLOW,
                ):
                    pending.append(event.entry_point)
        entry_indices = sorted(entries[name] for name in selected)
        event_indices = sorted(events)
        actor_indices = sorted(
            {
                self.chart.events[index].actor
                for index in event_indices
                if isinstance(self.chart.events[index], (evfl.ActionEvent, evfl.SwitchEvent))
            }
        )
        entry_map = {evfl.NONE: evfl.NONE} | {old: new for new, old in enumerate(entry_indices)}
        event_map = {evfl.NONE: evfl.NONE} | {old: new for new, old in enumerate(event_indices)}
        actor_map = {old: new for new, old in enumerate(actor_indices)}
        kept_entries = []
        for index in entry_indices:
            entry = copy.deepcopy(self.chart.entry_points[index])
            entry.sub_flow_events = sorted(
                event_map[node]
                for node in keys._reachable(self.chart, entry.main_event)
                if isinstance(self.chart.events[node], (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent))
            )
            entry.main_event = event_map[entry.main_event]
            kept_entries.append(entry)
        kept_events = []
        for index in event_indices:
            event = copy.deepcopy(self.chart.events[index])
            if isinstance(event, (evfl.ActionEvent, evfl.SwitchEvent)):
                event.actor = actor_map[event.actor]
            if isinstance(event, (evfl.ActionEvent, evfl.JoinEvent, evfl.SubFlowEvent)):
                event.next = event_map[event.next]
            elif isinstance(event, (evfl.SwitchEvent, evfl.SubFlowSwitchEvent)):
                event.cases = [(case, event_map[target]) for case, target in event.cases]
            elif isinstance(event, evfl.ForkEvent):
                event.forks = [event_map[target] for target in event.forks]
                event.join = event_map[event.join]
            if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)) and event.flowchart == keys.POUCH:
                event.flowchart = MODEL_FLOW
            kept_events.append(event)
        kept_actors = []
        for index in actor_indices:
            actor = copy.deepcopy(self.chart.actors[index])
            actor.entry_point = entry_map[actor.entry_point]
            kept_actors.append(actor)
        self.chart.actors = kept_actors
        self.chart.events = kept_events
        self.chart.entry_points = kept_entries


class _Compiler(keys._Compiler):
    def __init__(self, documents, rows, analyzed_rows, families):
        self.family_grants = {family: _grant(family) for family in sorted(families)}
        super().__init__(documents, rows, analyzed_rows, list(self.family_grants.values()))
        self.families = {grant.id: family for family, grant in self.family_grants.items()}
        self.display = _Display(documents)
        self.documents[MODEL_FLOW] = self.display.document
        self.model_rows = {}

    def validate_row(self, name, target):
        family = self.families[target]
        row = self.by_row.get(name)
        if row is None:
            raise PatchError(f"{family}: progressive model experiment has no compiled EventSetting {name!r}")
        flow = Path(row["FlowchartFileName"]).stem
        if (
            row.get("EntryPointName") is None
            or not row["EntryPointName"].startswith(f"Clawshot_{target}_")
            or flow == keys.POUCH
            or flow not in self.originals
            or self.originals[flow].flowchart is None
        ):
            raise PatchError(f"{family}: expected a compiled chest event in a loaded source flow: {row!r}")
        return row, flow

    def clone_entry(self, flow, name, target, mode):
        if flow == keys.POUCH:
            if wrapper := self.display.wrapper(name, self.families[target]):
                return wrapper
            self.old_chart(flow).entry_point(name)
            return name
        if flow not in self.originals or self.originals[flow].flowchart is None:
            raise PatchError(f"{self.families[target]}: progressive models cannot clone {flow!r}:{name!r}")
        return super().clone_entry(flow, name, target, "display")

    def clone_node(self, flow, index, target, mode):
        chart = self.old_chart(flow)
        skipped = set()
        while index != evfl.NONE and isinstance(old := chart.events[index], evfl.ActionEvent):
            actor = chart.actors[old.actor]
            if actor.name != "PouchContentGuestPerformer":
                break
            operation = actor.actions[old.action]
            if operation not in _GUEST_ACTIONS:
                raise PatchError(f"{self.families[target]}: {flow} guest lifecycle changed: {old!r}, {operation!r}")
            if operation not in ("EventPlayAS", "EventTriggerModelBindForItemGetDemo"):
                break
            if index in skipped:
                raise PatchError(f"{self.families[target]}: {flow} guest display actions form a cycle")
            skipped.add(index)
            index = old.next
        if index == evfl.NONE:
            return index
        old = chart.events[index]
        result = super().clone_node(flow, index, target, mode)
        event = self.chart(flow).events[result]
        if isinstance(old, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
            called = old.flowchart or flow
            if called == keys.POUCH and (old.entry_point, self.families[target]) in self.display.wrappers:
                event.flowchart = MODEL_FLOW
            elif called == "NaviChat" and called != flow:
                # These already-compiled handoffs have generated names, not the native PlayDemo name.
                event.entry_point = self.clone_entry(called, old.entry_point, target, "display")
        if isinstance(event, evfl.ForkEvent) and any(branch == evfl.NONE for branch in event.forks):
            raise PatchError(f"{self.families[target]}: {flow} guest removal would leave an empty fork branch")
        return result

    def rewrite_action(self, flow, old_index, new_index, event, target, mode):
        actor = self.old_chart(flow).actors[event.actor]
        if actor.name != "EventSystemActor" or actor.actions[event.action] != "EventTransition":
            return
        name = (event.params or {}).get("EventName")
        if not isinstance(name, str) or isinstance(name, evfl.Argument):
            raise PatchError(f"{self.families[target]}: {flow} needs a literal compiled transition: {event!r}")
        row = self.by_row.get(name)
        if row is not None:
            entry = row.get("EntryPointName")
            if not name.startswith("Clawshot_Key_") and (entry is None or not entry.startswith("Clawshot_")):
                # Retained chests can continue into native story scenes. These registrations
                # are not family-owned and may omit an entry; preserve their complete handoff.
                return
        key = (name, target)
        if key not in self.model_rows:
            row, called = self.validate_row(name, target)
            digest = hashlib.sha256(f"{name}\0{target}".encode()).hexdigest()[:12]
            destination = f"{MODEL_FLOW}_{digest}"
            self.model_rows[key] = destination
            entry = self.clone_entry(called, row["EntryPointName"], target, "display")
            self.add_row(name, destination, called, entry)
        event.params["EventName"] = self.model_rows[key]


def _discard_superseded_entries(documents, rows, candidates):
    """Remove replaced selector exports only when no surviving entry or event row reaches them."""
    entries = {
        (flow, entry.name): entry for flow, document in documents.items() for entry in document.flowchart.entry_points
    }
    pending = list(entries.keys() - candidates)
    for row in rows:
        flow = Path(row.get("FlowchartFileName", "")).stem
        if flow in documents and documents[flow].flowchart.entry_points:
            name = row.get("EntryPointName") or documents[flow].flowchart.entry_points[0].name
            pending.append((flow, name))
    reached = set()
    while pending:
        key = pending.pop()
        if key in reached or key not in entries:
            continue  # Unrelated native registry debt is still checked by the registration oracle.
        reached.add(key)
        flow, _ = key
        chart = documents[flow].flowchart
        for index in keys._reachable(chart, entries[key].main_event):
            event = chart.events[index]
            if isinstance(event, (evfl.SubFlowEvent, evfl.SubFlowSwitchEvent)):
                pending.append((event.flowchart or flow, event.entry_point))
    obsolete = candidates - reached
    changed = set()
    for flow in sorted({flow for flow, _ in obsolete}):
        chart = documents[flow].flowchart
        removed = {name for owner, name in obsolete if owner == flow}
        dead = set().union(*(keys._reachable(chart, entries[flow, name].main_event) for name in removed))
        retained = [index for index, entry in enumerate(chart.entry_points) if entry.name not in removed]
        for index in retained:
            dead.difference_update(keys._reachable(chart, chart.entry_points[index].main_event))
        event_map = {evfl.NONE: evfl.NONE} | {
            old: new for new, old in enumerate(index for index in range(len(chart.events)) if index not in dead)
        }
        entry_map = {evfl.NONE: evfl.NONE} | {old: new for new, old in enumerate(retained)}
        for index in retained:
            entry = chart.entry_points[index]
            entry.main_event = event_map[entry.main_event]
            entry.sub_flow_events = [event_map[node] for node in entry.sub_flow_events]
        for actor in chart.actors:
            actor.entry_point = entry_map[actor.entry_point]
        chart.events = [event for index, event in enumerate(chart.events) if index not in dead]
        for event in chart.events:
            if isinstance(event, (evfl.ActionEvent, evfl.JoinEvent, evfl.SubFlowEvent)):
                event.next = event_map[event.next]
            elif isinstance(event, (evfl.SwitchEvent, evfl.SubFlowSwitchEvent)):
                event.cases = [(case, event_map[target]) for case, target in event.cases]
            elif isinstance(event, evfl.ForkEvent):
                event.forks = [event_map[target] for target in event.forks]
                event.join = event_map[event.join]
        chart.entry_points = [chart.entry_points[index] for index in retained]
        changed.add(flow)
    return changed


def _flow_transform(expected, replacement):
    encoded = evfl.write(replacement)
    if evfl.read(encoded) != replacement:
        raise PatchError(f"{replacement.name}: selected-model source read-back differs")

    def transform(data):
        if evfl.read(data) != expected:
            raise PatchError(f"{replacement.name}: selected-model source prior layers changed")
        return encoded

    return transform


def _table_transform(expected, replacement, path):
    def transform(data):
        document = byml.load(data)
        if difference := byml.difference(expected, document.root):
            raise PatchError(f"{path}: progressive model experiment's prior layers changed: {difference}")
        document.root = copy.deepcopy(replacement)
        encoded = byml.dump(document)
        if difference := byml.difference(replacement, byml.read(encoded)):
            raise PatchError(f"{path}: progressive model registration read-back differs: {difference}")
        return encoded

    return transform


def compile_experiment(
    documents, rows, analyzed_rows, requests: Mapping[str, str], *, enabled=False
) -> tuple[FileChanges, NewFiles]:
    """Isolate compiled event/family requests and share one copied receipt; disabled changes no bytes."""
    if not enabled or not requests:
        return {}, {}
    families = set(requests.values())
    if unsupported := families - CHAINS.keys():
        raise PatchError(f"Unsupported progressive model families: {sorted(unsupported)}")
    if MODEL_FLOW in documents:
        raise PatchError(f"Progressive model flow {MODEL_FLOW} already exists")
    compiler = _Compiler(documents, rows, analyzed_rows, families)
    replacements = {}
    superseded = set()
    for name, family in sorted(requests.items()):
        target = compiler.family_grants[family].id
        original, flow = compiler.validate_row(name, target)
        row = copy.deepcopy(original)
        row["EntryPointName"] = compiler.clone_entry(flow, row["EntryPointName"], target, "display")
        replacements[name] = row
        if row["EntryPointName"] != original["EntryPointName"]:
            superseded.add((flow, original["EntryPointName"]))
        compiler.row_sources[name] = name
    compiler.display.trim()
    changes = compiler.finish()
    final_rows = [replacements.get(row["__RowId"], row) for row in compiler.rows]
    changed_rows = [*replacements.values(), *compiler.rows[len(rows) :]]
    analysis = {row["__RowId"]: compiler.analyzed_row(row) for row in changed_rows}
    display_rows = {name for name, row in analysis.items() if MODEL_FLOW in row.get("SubFlowList", ())}
    # Each event transition's target is separately registered; outer events also preload nested children.
    for name, row in analysis.items():
        children = set(row.get("ChildEventList", ()))
        pending = list(children)
        while pending:
            nested = set(analysis.get(pending.pop(), {}).get("ChildEventList", ())) - children
            children.update(nested)
            pending.extend(sorted(nested))
        if name in requests and name not in display_rows and display_rows.isdisjoint(children):
            raise PatchError(f"{requests[name]}: source closure {name!r} has no selected-tier receipt")
        row["SubFlowList"] = sorted(set(row.get("SubFlowList", ())) | {MODEL_FLOW})
        if children or "ChildEventList" in row:
            row["ChildEventList"] = sorted(children)
    final_analysis = [row for row in analyzed_rows if row["__RowId"] not in analysis] + list(analysis.values())
    changes[keys.SETTINGS] = _table_transform(rows, sorted(final_rows, key=lambda row: row["__RowId"]), keys.SETTINGS)
    changes[keys.ANALYZED] = _table_transform(
        analyzed_rows, sorted(final_analysis, key=lambda row: row["__RowId"]), keys.ANALYZED
    )
    for flow in _discard_superseded_entries(compiler.documents, final_rows, superseded):
        changes[keys.flow_path(flow)] = _flow_transform(compiler.originals[flow], compiler.documents[flow])
    encoded = evfl.write(compiler.display.document)
    if evfl.read(encoded) != compiler.display.document:
        raise PatchError(f"Progressive model flow {MODEL_FLOW} does not read back")
    return changes, {FLOW_PATH: NewFile(encoded)}


def _validate_resources(read, families):
    """Require the known native acquisition contract for each routed tier, without adding assets."""
    actor_info = {row["__RowId"]: row for row in byml.read(read("RSDB/ActorInfo.Product.111.rstbl.byml.zs"))}
    game_actors = {row["__RowId"] for row in byml.read(read("RSDB/GameActorInfo.Product.111.rstbl.byml.zs"))}
    pouch_actors = {row["__RowId"] for row in byml.read(read("RSDB/PouchActorInfo.Product.111.rstbl.byml.zs"))}
    sizes = rstb.read(read(rstb.TABLE_PATH))
    for family in sorted(families):
        for tier in CHAINS[family]:
            path = f"Pack/Actor/{tier.actor}.pack.zs"
            if tier.actor not in actor_info or tier.actor not in game_actors or {tier.actor, tier.owned} - pouch_actors:
                raise PatchError(f"{family}: acquisition actor lacks native registry identities: {tier!r}")
            if sizes.get(path) is None:
                raise PatchError(f"{family}: acquisition pack has no native resource size: {path}")
            pack = sarc.read(read(path))
            components = resolve_member(pack, actor_path(tier.actor))["Components"]
            model = resolve_member(pack, components["ModelInfoRef"])
            performer = resolve_member(pack, components["EventPerformerRef"])
            info = actor_info[tier.actor]
            # Keep the measured Strength performer requirement until other native contracts are verified.
            if (
                info["ActorName"] != tier.owned
                or any(info[field] != model[field] for field in ("FmdbName", "ModelProjectName"))
                or performer.get("EventUniqueAin") != "Work/AI/Root/Event/PouchContent.event.root.ain"
            ):
                raise PatchError(
                    f"{family}: acquisition model/performer contract changed: "
                    f"{tier.actor}, {info}, {model}, {performer}"
                )


def changes(
    romfs: str | Path, plan: Plan, *, prior_changes: Sequence[FileChanges] = ()
) -> tuple[FileChanges, NewFiles]:
    """Route already bound progressive chests after all receipt finalizers."""
    requests = {}
    sources = set()
    for change in plan.changes:
        if change.item not in CHAINS:
            continue
        source = source_for(change.chest, change.kept_event.name if change.kept_event else None, progressive=True)
        if source is None or change.key_event is None:
            raise PatchError(
                f"{change.location}: {change.item} model experiment needs a compiled source binding, got {source!r}"
            )
        if requests.setdefault(change.key_event, change.item) != change.item:
            raise PatchError(f"{change.location}: conflicting progressive model families for {change.key_event!r}")
        sources.add(source)
    if not requests:
        return {}, {}
    root = Path(romfs)
    if (root / FLOW_PATH).exists():
        raise PatchError(f"Progressive model flow already exists: {FLOW_PATH}")
    dictionaries = zsdic.Dictionaries.from_romfs(root)

    def read(path):
        data = dictionaries.decompress(path, (root / path).read_bytes())
        for transforms in prior_changes:
            if transform := transforms.get(path):
                data = transform(data)
        return data

    rows = byml.read(read(keys.SETTINGS))
    analyzed_rows = byml.read(read(keys.ANALYZED))
    by_id = {row["__RowId"]: row for row in rows}
    needed = {keys.SMALL, keys.BIG, keys.POUCH, "NaviChat"}
    for name in sorted(sources | requests.keys()):
        if name not in by_id:
            raise PatchError(f"Progressive model experiment has no EventSetting for source/event {name!r}")
        needed.add(Path(by_id[name]["FlowchartFileName"]).stem)
    _validate_resources(read, set(requests.values()))
    documents = {name: evfl.read(read(keys.flow_path(name))) for name in sorted(needed)}
    return compile_experiment(documents, rows, analyzed_rows, requests, enabled=True)
