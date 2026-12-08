# Round 29 — dungeon names in released hints

## Status and scope

Small released-option repair, independent of the hidden family-placement feature. Base: `71e2933be737713032b08a9fad6afb14e18470e5`. Focused synthetic/native QA and the separately authorized one-seed paired packet proof passed. The proof built `138331e60159d81193343748bb7c07fb497e6dde` against that base. No game was started and no in-game acceptance is claimed.

The maintainer requested this separate repair on 7 December after a read-only main name lookup confirmed the defect. No version bump, placement change, hint-selection change, settings change, source adapter or runtime change is included.

## Cause and change

`patch.hint_step` previously looked up the native actor's English noun for each hinted item. Small keys share one actor, boss keys (including Ganon's) another, and maps/compasses likewise. The noun therefore discarded the owner carried by the logic item:

- `Small Key (Forest Temple)` became `Small Key`.
- `Boss Key (Forest Temple)` and `Boss Key (Ganons Castle)` both became `Boss Key`.
- `Map (Fire Temple)` became `Dungeon Map`.

The correction retains the canonical dungeon-qualified item name for `SmallKey`, `HideoutSmallKey`, `BossKey`, `GanonBossKey`, `Map` and `Compass` when that item is in the existing hint payload. Other items keep the native display name. No second parser, setting or qualifier format is introduced. The change is six lines in `hint_step`; it does not modify the general native item-name reader used by other scene/text writers.

All existing hint language archives receive the same English qualified name, following the existing hint-language policy in [settings](../../docs/settings.md). This is not a new translation policy and does not change item-get text.

## Who could see the released defect

The renderer lost the owner whenever it received one of those families. Actual hint selection is narrower than the renderer:

| Existing settings | Normally eligible dungeon-family hints |
|---|---|
| `dungeon_items=own_dungeon` | Ordinary home dungeon families are excluded by home-item hint restrictions. Shuffled Fortress keys can still be eligible with `shuffle_hideout_keys=true`. |
| `dungeon_items=anywhere` | Released small keys, plus optional shuffled Fortress keys. Boss keys remain home/restricted. |
| `dungeon_items=all_anywhere` | Small keys and temple/Ganon boss keys, plus optional shuffled Fortress keys. |

- The item-bearing `item`, `sometimes` and `random` hint wordings could display the ambiguous generic noun when their chosen location held an eligible key. Balanced, Strong and Very strong can select those kinds; both mask-required and no-mask hints use the same name path.
- `always` uses the same location/item renderer and is corrected too, but the released always-location list contains no chest destinations for these chest-only families. This is renderer coverage, not a claim that stock seeds placed keys at NPC always hints.
- Way of the Hero carries an item in its payload but its wording names only the destination area. Its spoken text does not change; its returned item-name overlay can change. Barren hints have no item and are unchanged. Junk hints, including the Useless distribution, have no item and are unchanged.
- Stock maps and compasses are non-progression priority items. Current `_worth_naming` selection does not automatically hint them, so the generic map lookup is **not evidence that a normal released seed actually spoke a map hint**. Their explicit renderer path is covered to avoid dropping the owner if such a payload is supplied.
- Fortress keys use the existing canonical `Small Key (Thieves Hideout)` name; this is target naming only, not a change to Fortress placement or guard/rescue logic.

No player's seed was inspected to identify affected settings, and none is described here.

## Output boundary

For a seed with an affected hinted family, expected differences are:

1. `romfs/Mals/<language>.Product.110.sarc.zs`: only the affected messages inside `EventFlowMsg/GossipStone.msbt` change. Every other archive member and unrelated message remains equal.
2. `spoiler.json`: affected `hints[].text` and the `item_names` display overlay only. Canonical placements, hint targets/kinds/areas, spheres, settings, settings string and patch plan are unchanged.
3. `play-note.md`: the same corrected display names in hint/reward text, through that overlay.
4. If the longer text needs a larger archive allocation, the existing writer may raise only those text archives' entries in the resource-size table. This is size bookkeeping, not an additional logic/resource patch. The native test reports whether this occurs for its fixture; a paired full packet comparison remains pending.

The GossipStone event flow, all placement files, actor packs, grants, receipt flags and non-hint text writers are unchanged. A seed with no affected hinted family retains the old output. No private generated output or game data is stored in the repository.

## Tests written

- Synthetic real SARC/MSBT archives and actor-name lookups: three released dungeon modes × four item-bearing hint kinds. Keys for two dungeons, temple/Ganon boss keys, Fortress keys, map and compass keep distinct targets in both supplied language archives. A plain Bow keeps the native synthetic name, and its old/new archive bytes match.
- The synthetic test compares all non-text spoiler fields and all non-text hint fields to the previous generic-name overlay; placements are identical. It also checks the play-note output.
- Read-only dump test, both mask modes: run the real native name lookup and every available language transform; inverse-check all non-hint members/messages against the old hint transform; assert any mask-gate flow bytes are identical; print archive count and exact allocation deltas. This test creates no randomized seed or game output.

## Focused verification

The maintainer's later game-closed authorization allowed focused QA only, not seed builds, off proofs, fixture extension, drivers, sweeps or staging. Every command began with a successful process query showing zero game processes and was monitored to stop if one appeared. Runs were windowless, BelowNormal, `-n 2`, `CLAWSHOT_WORKERS=1`; every command finished within two minutes.

- Final Ruff format/check: all three scoped Python files passed. Formatting and a wrapped test diagnostic only; no product behavior changed during QA.
- Synthetic selection below: **30 passed in 3.00 s**.
- Final native selection below: **2 passed in 1.71 s**, both mask modes, all **16** language archives. Every other archive member/message and the mask-gate flow bytes matched the old transform.
- The text-only native fixture required these allocation increases in both mask modes:

| Archive | Old allocation | New allocation |
|---|---:|---:|
| `Mals/CNzh.Product.110.sarc.zs` | 2308920 | 2309016 |
| `Mals/TWzh.Product.110.sarc.zs` | 2296376 | 2296472 |

Those entries belong to `System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs`. These are the native text-only fixture's allocations; the separately authorized complete seed has its own measured deltas below. The native inverse test itself is not a randomized seed build.

```sh
uv run ruff format --check src/clawshot/patch/__init__.py tests/test_hint_dungeon_names.py tests/test_hint_dungeon_names_dump.py
uv run ruff check src/clawshot/patch/__init__.py tests/test_hint_dungeon_names.py tests/test_hint_dungeon_names_dump.py
uv run --with pytest-xdist pytest -n 2 -m 'not dump' tests/test_hint_dungeon_names.py tests/test_hints_text.py tests/test_hints_lines.py tests/test_item_display_names.py
uv run --with pytest-xdist pytest -n 2 -rP tests/test_hint_dungeon_names_dump.py
```

The synthetic command has all dump variables unset; the dump command alone receives the round-approved three dump variables. `CLAWSHOT_WORKERS=1`, BelowNormal and windowless for focused runs.

The original paired-packet proposal covered both released anywhere modes. The later authorization allowed only one fixed seed on main and on the repair, so the complete packet proof below uses `all_anywhere`; no additional `anywhere` packet was built. Synthetic cases still cover all three released modes, and native text tests cover both mask modes.

## Authorized paired packet proof

One fixed private seed, identical `all_anywhere`, balanced hints, always-readable hints and read-only layered input: main built in **72.73 s**, repair in **71.05 s**. Builds were serial, windowless, BelowNormal, one worker, under the assigned lock. Each began with zero game processes; the runner monitored processes and had a slot deadline. The lock was released after comparison. No product code changed for this proof.

Both output trees contain **132 files**: **113 byte-identical**, **19 changed**. The complete file SHA-256 manifests and decoded inverse-comparison receipt are private. Settings, settings string, placements, spheres, hint targets/kinds/areas and every other spoiler field matched exactly. Only fourteen hint messages and eight display-overlay item entries changed. Replaying the same play-note renderer with the old versus new verified overlay reproduced each actual note exactly.

| Changed output file | Permitted difference |
|---|---|
| `spoiler.json` | `hints[].text` and `item_names` only |
| `play-note.md` | Those same display names and hint text only |
| `romfs/System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs` | Only the sixteen text-archive allocation entries below |
| `romfs/Mals/CNzh.Product.110.sarc.zs` | Fourteen GossipStone messages; allocation +256 |
| `romfs/Mals/EUde.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/EUen.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/EUes.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/EUfr.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/EUit.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/EUnl.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/EUpl.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/EUru.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/JPja.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/KRko.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/TWzh.Product.110.sarc.zs` | Same messages; allocation +256 |
| `romfs/Mals/USen.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/USes.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/USfr.Product.110.sarc.zs` | Same messages; allocation +224 |
| `romfs/Mals/USpt.Product.110.sarc.zs` | Same messages; allocation +256 |

For each language archive, only `EventFlowMsg/GossipStone.msbt` differed. Its label set, attributes and every other message were equal after restoring those fourteen messages; the repaired visible text matched the spoiler's qualified lines. Every other archive member was byte-identical. Restoring only the listed text-archive allocations made the resource tables equal: no gameplay resource entry changed. Thus the extra resource-table file is necessary text-size bookkeeping, not a placement or runtime change. This is a passing text/overlay-only proof, not an in-game result or a placement sweep.

## Future display row

A four-minute row-input folder is prepared for a Temple of Time Gossip Stone, using the private paired-proof packet and a byte-identical copy of the library's `child-temple-of-time-entrance` account, slot 03. Its no-game command passed: all 132 packet hashes, all three save hashes, library-copy equality and the documented GameData hash matched. Hints are `always`, so this row does not require an unproven Mask of Truth inventory.

The checklist requires readable dungeon-qualified text, closing and rereading the stone, then Save and Continue within the session and another visit. Obtain the runtime's selected-language mod-loaded proof and screenshots. Dropping the persistence revisit is the first time-saving cut and leaves persistence unproven.

Not staged, booted or played. Shared Longshot 4 staging and an orchestrator boot/load confirmation are still required before offering the row to a player; runtime logs and human readability/clipping/persistence observations do not yet exist. No custom launcher, headless driver, game start or staging command was run. The hidden placement feature's sweep remains unrun.

## Integration

The hidden placement branch inherited the source repair by fast-forward merge, not a conditional copy, and passed its own integrated native cases. Its off-proof baseline is main plus this standalone repair, as approved by the maintainer; the standalone paired packet proof still compares directly to the main base above.

## Played results

**PLAYED, Kareem, 7 December 2026, Longshot 4.0.0, the staged Temple of Time stone row, on product
head `138331e60159d81193343748bb7c07fb497e6dde`** (merged to main in `ccedd4bb`). The row was staged
and booted after the section above was written; "Not staged, booted or played" no longer holds for it.

He read the right-hand stone: its hint named a Small Key together with its dungeon, legibly and inside
the box. His words: "I honestly thought the 'small key' hints were the 'garbage' tier hints lmao, this
is so much more useful".

Still unplayed: boss keys, the final boss key, maps and compasses, other hint kinds, other languages,
and rereading the stone after Save and Continue (he did not report that step).
