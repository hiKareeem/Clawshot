# Non-checks are not unfinished checks

On 19 December 2026 Kareem agreed to retire duplicate and failure payouts, temporary game
objects, itemless traps, loans, repeat sellers and renewable supplies from the shuffle backlog.
This does not remove any placement or source of supplies. The
[register](../../src/clawshot/data/non_checks.toml) is for the census report and the app’s
**Excluded locations** list, not an input to the fill.

## What the count means

| Entries | Evidence and boundary |
|---:|---|
| 6 | [Ordinary chests](r18-chests.md): child Valley tent, Goron sign failure, red and blue race repeats, missable windmill and unreachable forest copy. The adult tent, correct solution, actual race prizes, later windmill and Lost Woods bean route still count. |
| 12 | [Treasure Chest Game](r17-chests-tokens.md): ten room boxes and the owner’s first key last only for that game; the later red payout is a separate census actor. The [first prize](r31-tcg-first-prize.md) stays shuffled. |
| 6 | [Itemless traps](../../src/clawshot/data/world/remake.toml): the older game’s six Ice Trap entries already have `n64_only` reasons. |
| 8 | [Mask loans](r5-shops.md): quest access, not the 64 ordinary shop shelves. |
| 12 | [Repeat sellers](r6-tokens.md): 12 actor identities, not 12 independent rewards. Nine other actors serve the four saved one-time sales. The right theater variants map to one world name. The one Dodongo room 7 seller matches the side room by [elimination](../../src/clawshot/data/world/remake/child_dodongos_cavern.toml), not a new census link. |
| 13 | [Refills](r8-freestanding.md): translated drop labels for four supply events, not a count of fish or fairies. A fairy refill does not retire its container, a Great Fairy visit or a shop slot. |

That is **57 entries**, not 57 locations. The 31 world entries plus five distinct repeat-seller
matches identify 36 world keys. No seller is matched by assuming the same stock or area. In
particular the nine imported Crater, Goron City and ranch grotto names are **not** retired here:
[the inherited rules](r4-logic-child.md) do not prove nine independent matches. No route changes.

## Compatibility and checks

`keep_vanilla` still prevents shuffling a fixed item; it is not a request to shuffle it later.
Of 28 explicit pins, 16 are permanent non-checks (six ordinary and ten session boxes). The
other 12 are not classified by this decision. The only world edit corrects the explanation for
the Kokiri copy, not its `False` rule, item, name or presence. The app filters new suggestions,
not submitted names. A previously valid selection stays editable under **Other**; settings strings,
validation and the logic world keep their original identities. No game or tracker change.

- The census assertion `count <= MAX_PENDING` stays. Previously the report counted every
  unlinked covered name without `n64_only` against 237. Now it subtracts only the registered
  names and uses **229**. An additional set equality checks the exact difference: six fixed
  boxes, the salesman and the room 7 seller. This is a ceiling, not an observed pending count.
  All link, kind, area and N64-only checks still run before this subtraction. No assertion removed.
- The census also separates repeat actor IDs from the four once-sale families and checks the
  game boxes, prize pair, loans and traps. Picker regressions cover the canonical counterparts,
  the original first prize, retired names and an older valid exclusion through settings replay.
- Focused command after approval: `uv run --with pytest-xdist pytest -n 1 tests/test_world_census.py tests/test_app_location_picker.py tests/test_app_carryover.py tests/test_player_words.py tests/test_patch_chests.py tests/test_scrub_seed.py` with one generator worker and no dump variables.
- Paired proof after approval: in isolated trees at `2f95b7b4` and this change, use the same
  generator version, game files and input numbers 1 through 10 in each of Defaults, Recommended,
  and Recommended with the Goron failure chest already excluded. Use the ordinary game-backed
  setup, including Scrub sale normalization. Require 30 complete pairs, no one-sided failures,
  the same settings and identical full location-to-item maps including fixed entries. Compare
  shuffled key sets, spheres, hints and relative output-file hashes separately. A missing key,
  an extra key or a changed item is a difference, not a skipped pair. Expected: zero moved
  placements. A digest or equal item counts alone does not establish this.

Written, not run: no pytest, paired fills, browser or game visit. No in-game visit is needed.
