# Round 29 — dungeon names in released hints

## Status and scope

Small released-option repair, independent of the hidden family-placement feature. Base: `71e2933be737713032b08a9fad6afb14e18470e5`. Focused synthetic/native QA passed after the maintainer authorized the temporary game-closed window. Full packet comparison remains queued for separate GO. No game was started and no in-game acceptance is claimed.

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

Those entries belong to `System/Resource/ResourceSizeTable.Product.111.Nin_Ounce_NVN2.rsizetable.zs`. Other text edits in a complete seed may already require a larger allocation; the full seed's exact path/hash deltas remain unmeasured. The native inverse test is not a randomized seed build.

```sh
uv run ruff format --check src/clawshot/patch/__init__.py tests/test_hint_dungeon_names.py tests/test_hint_dungeon_names_dump.py
uv run ruff check src/clawshot/patch/__init__.py tests/test_hint_dungeon_names.py tests/test_hint_dungeon_names_dump.py
uv run --with pytest-xdist pytest -n 2 -m 'not dump' tests/test_hint_dungeon_names.py tests/test_hints_text.py tests/test_hints_lines.py tests/test_item_display_names.py
uv run --with pytest-xdist pytest -n 2 -rP tests/test_hint_dungeon_names_dump.py
```

The synthetic command has all dump variables unset; the dump command alone receives the round-approved three dump variables. `CLAWSHOT_WORKERS=1`, BelowNormal and windowless for focused runs.

Requested evening paired packet check: one private seed each under existing `anywhere` and `all_anywhere`, baseline versus this branch, same settings/seed/dump. Require exact placement/sphere/settings/plan equality, inspect the exact generated path/hash deltas and permit only the output boundary above. No full suite or whole seed sweep is claimed; those await the maintainer's gate.

## Integration

The hidden placement branch inherited the source repair by fast-forward merge, not a conditional copy, and passed its own integrated native cases. Its off-proof baseline is main plus this standalone repair, as approved by the maintainer; the standalone paired packet proof still compares directly to the main base above.
