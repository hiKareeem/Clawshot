# Gold Skulltula landmarks

Kareem asked for the remake spot rather than an ambiguous tree, old container or N64 room. Claude approved
names and directions only. Built, not played. No change to the world, grants, hint selection or save rules.

## Which name is used

- [The catalog](../../src/clawshot/data/location_names.toml) covers 100 sources: 97 inherited keys and three
  remake-only keys. Each entry cites the remake guides and its Banc source, Hash and position. Age and alternate
  copies share one entry. The 114 matching placements span 29 scenes; a placement in an age file is not proof
  that Link can reach it. Crosswalk: [original census](r3-census.md).
- Checks removes only the area heading: `Zora's River: Waterfall Ivy Skulltula` becomes `Waterfall Ivy Skulltula`.
  The full title and directions are in the detail panel. The catalog also supplies the Settings exclusion names
  and help where those locations are offered. Exclusion values remain keys.
- Existing folders: [the tracker](../../src/clawshot/tracker/seeds.py) fills in the current name and directions
  in memory for a token whose label falls back to its key. An authored label, including an older published
  landmark, stays as saved. No change to old hints, spoiler, notes, file digest, marks or save. The recorded
  source still wins over the catalog. Marks are keyed by seed fingerprint, slot and internal location, not text.
  A newly generated output with a different digest is a different mark namespace; there is no migration.

## New output compared with the previous catalog

| Surface | Difference |
|---|---|
| `spoiler.json` | Descriptions for named locations, including direction, source and census metadata where previously absent; any corresponding opening descriptions and rendered location-hint quotes. Not the location keys, placements, spheres, hint target or patch plan. |
| `play-note.md` | Names and directions wherever listed, including exclusions, and any affected Gossip quotes. |
| `romfs/Mals/<language>.Product.110.sarc.zs` | Only when a stone actually names a changed spot: its message in `EventFlowMsg/GossipStone.msbt`. Item/area-only rumors do not name the location. |
| Resource size table | Only the affected archives' size entries if their rounded requirements change. |
| App or pack metadata | A digest of changed seed files changes too (`output_sha256` and derived short hash). This is not an RNG or settings change. |

No overlay changes from the names alone without a location-specific clue. Physical token IDs, chest and enemy
placements, pickup packs, registry edits and flag pairs are independent of presentation. All comparisons below
are synthetic, not a dump or production seed build.

## Evidence

- Focused synthetic pytest, one worker: 28 repository cases passed across `test_names`, `test_tracker_name_wording`,
  `test_tracker_tokens`, two Checks cases in `test_tracker_logic_ui` and `test_skulltula_name_output`.
  Ruff format and lint passed on the five touched Python files. No full suite, dump tier, live profile or game.
- All 100 compact labels distinct; all 100 full labels distinct and globally unique in the catalog. All 5,300
  pairs of landmark and admitted reward fit a single two-row, 60-character English Gossip page using the
  catalog item labels. This tests word wrapping, not every font or the native text of every item.
- Four additional synthetic comparisons with the actual `1a30b6f2` catalog: an unaffected control was identical
  across all 11 files; no hint (9 files) and area-only hint (11) differed only in the two documents. A named
  hint (11) also changed USen and EUde message archives and their size entries. After accounting for the one
  message per archive and its sizing, the other members, messages and table entries matched. The committed
  [writer regression](../../tests/test_skulltula_name_output.py) uses an unnamed catalog for the old fallback.
- One additional headless Chromium case opened a synthetic old key-only spoiler, checked both compact and full
  titles and directions, and left the file identical. Private captures: `shots/gs-crater.png`, `shots/gs-ivy.png`.

Optional hand check (1 minute on a prepared seed): compare a named token's Gossip line to its spoiler quote,
then hover its Checks row. Expect the same landmark, area shown once, and directions in the panel. No game
proof claimed. Route questions (Deku back room, adult graveyard and ranch, fortress roof and seven night gates)
remain separate from the naming decision.
