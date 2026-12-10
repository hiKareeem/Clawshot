"""The ocarinas' world actors ``Obj_Clawshot_Ocarina_Fairy`` and ``Obj_Clawshot_Ocarina_Time``
(ocarina-song-drops-everywhere, O7 and plan task 16).

The game's only ocarina world pickup, ``Obj_Ocarina_Time``, floats in the castle moat: its physics are a large dynamic
object's ``Box`` body, which on a floor is an invisible box Link grabs and hangs on (BBender, runs F1, 2026-11-24:
findings F1-a and F1-c). These actors are built instead on ``Obj_Arrow_Fire``, the native free-standing item pickup
the song floor actors use, by the shared builder (``patch.pickup_builder``, options ``[builders.ocarina]`` in
``data/world_pickups.toml``; played at floors, boss hearts and Skulltulas):

- the pack: the arrow's, its ActorParam renamed and pointing at the ocarina (ActorName, the ocarina's ModelInfo
  member, an AnimationParam of its own built in code, a PouchContentParam of its own ``{$parent: the ocarina's,
  PouchActor: the ocarina, GetDemoOffsetPos: the arrow's}``, an ELinkParam of its own naming its glow user); the
  arrow's GameParameterTable, SLink and Capture references dropped and a GameParameterTable of its own named
  (``pickup_builder.PARAMETER_TABLE``); every other member, the pickup body included, copied unchanged;
- the glow (BBender, 2026-11-24: a slight floor glow like the songs' light, without sparks or aura, warm white): an
  ELink user per ocarina copied from the heart container, as the song users are, whose floor and get-pose calls play
  only the songs' light clone (``songs.LIGHT``); ``static`` gets the clones from ``songs.patch_static`` when the
  seed's song step does not already add them;
- the rows: the arrow's ``ActorInfo`` row with the ocarina's model fields, ``ActorName``, animations and glow user;
  the arrow's ``GameActorInfo`` row; the ocarina's ``PouchActorInfo`` row without ``OcarinaTypeValue`` (as the
  native ``Obj_Ocarina_Time`` row is ``Item_Ocarina_Time``'s without it; keeping it did not make the picked-up
  ocarina playable, run G1t).

One actor per ocarina serves the boss heart and free-standing floors and the Skulltula drop (as the Token donor; the
native ``Obj_Ocarina_Time`` donor left the Fairy as the instrument until a reload, run TB3). A seed gets them only
when the settings could place that ocarina where one is needed (:func:`pickups_for`).

This module keeps what is the ocarinas' alone: the names, the kinds, the settings rule and the pickup receipt
(:func:`receipt_changes`), which ``make_seed`` composes when the builder's delivery asks for it.
"""

import copy
from collections.abc import Iterable, Mapping
from pathlib import Path

from clawshot.formats import evfl, zsdic
from clawshot.patch import bags, getitem, keys, pickup_table
from clawshot.patch.items import ItemActors
from clawshot.patch.plan import PatchError
from clawshot.patch.write import FileChanges
from clawshot.world.model import World

FAIRY = getitem.FAIRY
TIME = getitem.TIME
_TABLE = pickup_table.table()
PICKUPS = {ocarina: _TABLE.by_actor(ocarina).world_actor for ocarina in (FAIRY, TIME)}
"""Native ocarina -> its generated world actor (the compatibility table's derived name)."""
PICKUP = PICKUPS[FAIRY]  # the Fairy's, also its Skulltula donor
# Fairy Token/Gohma passes and the later roof/Rupee replays are cited by the current admission tables.
# The floor kinds are the compatibility table's (data/world_pickups.toml); Token stays admitted by
# data/token_rewards.toml until the table takes the Token adapter (P6).
KINDS = {ocarina: ("Token", *_TABLE.by_actor(ocarina).kinds()) for ocarina in (FAIRY, TIME)}


def pickups_for(shuffle: Iterable[str]) -> list[str]:
    """Native ocarina identities whose world actors the settings can need, in stable policy order.

    This is the PR #41 eligibility ceiling: a Gift kind plus an admitted destination. Seed composition builds
    only the actually placed pickup contracts/donors; native get cosmetics remain selected from settings.
    Both ocarinas are admitted at the three floor kinds; Token admission remains in its own table.
    """
    shuffle = set(shuffle)
    if not getitem.gift_kinds(shuffle):
        return []
    return [ocarina for ocarina, kinds in KINDS.items() if shuffle.intersection(kinds)]


def needed(placements: Mapping[str, str], world: World, actors: ItemActors) -> list[str]:
    """The ocarinas (in :data:`PICKUPS` order) whose world actor this seed needs: one placed at a kind of
    :data:`KINDS`. A seed gets :func:`build` only when the list is not empty."""
    found = {
        actors.actors.get(placements.get(name, ""))
        for name, location in world.locations.items()
        if location.type in KINDS.get(actors.actors.get(placements.get(name, ""), ""), ())
    }
    return [ocarina for ocarina in PICKUPS if ocarina in found]


# ---------------------------------------------------------------------------------------------------------------
# The receipt (plan 17, finding T1-a)

RECEIPT_FLOWS = ("Dm_SY_Get", "Dm_SY_Get_WithoutPlayer")
RECEIPT_PREFIX = "ClawshotOcarinaReceipt_"
_OWN_ADD = ("PouchContentGuestPerformer", "EventTriggerAddOwnToPouch")


def patch_receipt(chart: evfl.Flowchart) -> None:
    """After the pickup's own add, an ocarina (the message target its ``EventTriggerSetOwnNameToMessage`` just set) is
    added again by name, as every grant that plays at once adds it and as the native moat pickup's movie does
    (``Dm_MelodyGet_Time``). A world pickup grants only through ``EventTriggerAddOwnToPouch``, which left the instrument
    owned and shown but unplayable until a reload (BBender, runs T1, F1, G1s, 2026-11-24). Other pickups run as
    before."""
    if any(event.name.startswith(RECEIPT_PREFIX) for event in chart.events):
        raise PatchError(f"{chart.name}: ocarina receipt already patched")
    adds = [
        index
        for index, event in enumerate(chart.events)
        if isinstance(event, evfl.ActionEvent)
        and (chart.actors[event.actor].name, chart.actors[event.actor].actions[event.action]) == _OWN_ADD
    ]
    if len(adds) != 1:
        raise PatchError(f"{chart.name}: expected one {_OWN_ADD[1]}, found {len(adds)}")
    own = chart.events[adds[0]]
    onward = own.next
    # The native no-player flow has no GameDataActor until the receipt needs its identity query.
    if not any(actor.name == "GameDataActor" for actor in chart.actors):
        chart.actors.append(evfl.Actor("GameDataActor"))
    game, is_string = keys._operation(chart, "GameDataActor", "queries", "EventQueryIsGameDataString64")
    pouch, add = keys._operation(chart, "PouchSystemActor", "actions", "EventTriggerAddOrRemovePouchContent")
    test = onward
    for ocarina in reversed(tuple(PICKUPS)):
        grant = len(chart.events)
        chart.events.append(
            evfl.ActionEvent(
                RECEIPT_PREFIX + ocarina,
                pouch,
                add,
                onward,
                {
                    "Actor": ocarina,
                    "Num": 1,
                    "IsEquipDIrect": False,
                    "IsSetMessageTargetActorName": True,
                    "IsGetEvent": False,
                },
            )
        )
        chart.events.append(
            evfl.SwitchEvent(
                RECEIPT_PREFIX + "Is" + ocarina,
                game,
                is_string,
                [(0, grant), (1, test)],
                {"GameDataName": bags.MESSAGE_TARGET, "Index": -1, "Value": ocarina},
            )
        )
        test = len(chart.events) - 1
    own.next = test


def receipt_changes(romfs: str | Path) -> FileChanges:
    """Patch both normal and camera-obstructed world receipts, preserving their native presentation and cleanup.

    Compose before ``ocarina.changes``, which keeps Time selected after either flow's added Fairy grant.
    """
    romfs = Path(romfs)
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = {}
    for name in RECEIPT_FLOWS:
        path = keys.flow_path(name)
        if not (romfs / path).is_file():
            raise PatchError(f"the dump has no {path}, which the ocarina receipt patches")
        original = evfl.read(dictionaries.decompress(path, (romfs / path).read_bytes()))
        if original.flowchart is None:
            raise PatchError(f"{path}: not a flowchart")
        changed = copy.deepcopy(original)
        patch_receipt(changed.flowchart)
        encoded = evfl.write(changed)
        if evfl.read(encoded) != changed:
            raise PatchError(f"{path}: the ocarina receipt does not read back")

        # Bind each flow's source and output independently, not the loop's final values.
        def transform(data: bytes, *, expected=original, replacement=encoded, source=path) -> bytes:
            if evfl.read(data) != expected:
                raise PatchError(f"{source}: the ocarina receipt source changed after binding")
            return replacement

        changes[path] = transform
    return changes
