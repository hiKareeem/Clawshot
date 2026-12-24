"""Played named-key opening contracts, shared by native fill eligibility and event compilation."""

SMALL_CHESTS = frozenset({"Obj_TBox_A_01", "Obj_TBox_A_06", "Obj_TBox_GlassTruth_A_01"})
BIG_CHESTS = frozenset({"Obj_TBox_A_02", "Obj_TBox_A_03"})

EVENT_OPENED = {"Obj_TBox_A_01_memo11": "HrlField_Note_11_Treaurebox_D_T"}
"""Chest actors the game opens through an event of their own, with that event (the actor's ``GetEventName``): the one
chest of the dump with no opening above (world-pickups W24; research 2026-12-01, plans/world-pickups.md: the Hyrule
Field heart piece chest, whose event runs ``Dm_SY_TreasureboxSmall:Success_`` beside Navi's talk)."""
PLAYED_EVENT_OPENED: frozenset[str] = frozenset({"Obj_TBox_A_01_memo11"})
"""Event openings played for dungeon items. The Hyrule Field chest: BBender, Longshot 4.1.0, build 1.1.1,
2026-12-21, each from a save beside the unopened chest: a named small key (run wp41g row G1, the Gerudo
Training Ground's count 0 to 1, no other dungeon's changed) and a named boss key (run wp42h row H1, the Fire Temple's
flag alone), the saves read by Claude. Maps and compasses take the boss key's step and are inferred from row H1
(Claude's proposal). W73, plans/world-pickups.md, "Played: phase 5"."""


PLAYED_PROGRESSIVE_EVENT_OPENED: frozenset[str] = frozenset()
"""F4 (wp40f) played the former progressive grant, not the current snapshot and carrier."""


def source_for(chest: str, kept_event: str | None = None, *, progressive: bool = False) -> str | None:
    """Kept source events retain their own lifecycle; other kinds need a played default opening."""
    if kept_event is not None:
        return kept_event
    kind = chest.removesuffix("_NoBake")
    if kind in (PLAYED_PROGRESSIVE_EVENT_OPENED if progressive else PLAYED_EVENT_OPENED):
        return EVENT_OPENED[kind]
    if kind in SMALL_CHESTS:
        return "Dm_SY_TreasureboxSmall"
    if kind in BIG_CHESTS:
        return "Dm_SY_Treasurebox"
    return None
