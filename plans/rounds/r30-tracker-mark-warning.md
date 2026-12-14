# Round 30: review hand marks in Checks

The maintainer chose **review only**: a false read on a provisional gift is not proof the player missed it.
Do not reopen it. The ordinary open counts, filters, area completion, mark permissions and settlement rules
stay as in [D4](../tracker-auto-checks.md) and [D8](../tracker-in-logic.md).

- `tracker/state.py` keeps a mark on an unknown read or a provisional false read. `tracker/saves.py` still
  settles marks on accepted true/false reads and provisional true. A skip stays in storage, unused if collected.
- `_flag_open` used to bypass all marked and skipped rows. Marks don't grant inventory or change routes, so
  the ordinary per-age reachability test, including restock, answers what would happen if one mark were undone.
  For marked or skipped **false** reads only, keep those flags as `would_be_in_logic` and stop before open
  totals, supply notes or puzzle explanations. No placement lookup. OBS already removes check rows.
- `tracker.js` still treats marks and skips as finished. Readable false marks have an **Unconfirmed** badge
  and matching detail and accessible text. Count only those reachable for this age view, with skips counted
  separately as information. Neither count includes unreadable marks. Review shows the matching rows, even
  in hidden finished or folded areas, without persisting a filter or disturbing the player's folds.

## Verification

Focused synthetic tests at one worker: 178 passed across `test_tracker_track`, `test_tracker_restock`,
`test_tracker_logic`, `test_tracker_logic_ui`, `test_tracker_options` and a private headless Edge check.
Covered accepted/provisional settlement, unknown shops, held/restock/blocked routes, age and vanilla views,
normal totals, folds, undo, unavailable logic and OBS. Scoped Ruff formatting and lint passed. Inspected
`shots/summary.png` and `shots/review.png` (synthetic, spoiler-free, 1320 × 780). No game or dump run.

**Hand check (1 minute, not played):** with a provisional hand mark and a skip that would both be reachable,
choose Open and in logic, hide finished areas and collapse all. Review should show both rows, the badge only
on the mark, with neither added to the open totals. Back to checks should restore the folds and filters.
