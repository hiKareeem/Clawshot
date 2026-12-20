# Checks: why a night check is in logic before night falls

An open check can be **in logic** before the clock starts: the player can do the missing step with what
is available now. The maintainers chose to explain that step in **Check details**, not to move the check
out of logic. For the selected age, **After: Meet Zelda and finish Impa's lesson** names the step only
when the save shows it unfinished and the check needs it. A silver puzzle can still appear below it.
The list order, colours, counts and **Open and in logic** filter stay the same.

## What makes the line appear

- The [save mapping](../../src/clawshot/data/tracker_logic.toml) already reads Impa's send-off
  (`HavePlayedEvent.Dm_HrlField_0020`) for `Met Child Zelda`. The [clock rule](../../src/clawshot/data/world/remake/child_hyrule_castle.toml)
  also needs the arrival in Hyrule Field. A missing arrival alone does not mean the player needs Zelda.
  An unreadable send-off is not evidence the lesson is unfinished.
- For a known false send-off that the search can reach, [Checks](../../src/clawshot/tracker/logic.py)
  starts a fresh search from the same saved facts and removes only the event that grants the send-off.
  It keeps the selected route's restock allowance and prices, recomputes reachable silver puzzles and
  asks about the same collection age. **Either** can use a way around the step at either age. A surviving
  route means no line. No rewards are inspected. The separate area hint for showing the Letter still
  asks what a saved gate would open, not what an already reachable check needs.
- Expected extra searches, from the code, **not measured**: zero with the lesson saved, unknown or
  unreachable; one for a typical reachable, unfinished lesson with one supply allowance. Each additional
  distinct allowance used by a reachable check costs at most one more search, shared across all checks
  and ages. Unchanged inventory reuses those searches. Saved and unknown story facts are part of the
  inventory key, so a changed flag or a rollback replaces the searches even with identical gear.

## Evidence still needed

Written, not run or played. [Save and route cases](../../tests/test_tracker_after_steps.py) use synthetic
saves for Richard, the Treasure Chest Game, a night Skulltula, an older save without the flag, rollback,
an adult bypass, sticks and silver rupees. [Detail cases](../../tests/test_tracker_logic_ui.py) compare
rows and headings with the filter on and check the combined wording. The existing browser case
`test_closed_shelf_explains_only_the_selected_ages_unmet_release` in [the app suite](../../tests/test_ui_browser.py)
exercises the age-specific panel, not this new line.

Focused command after clearance (two workers, one generator worker, no dump variables):

```sh
CLAWSHOT_WORKERS=1 uv run --with pytest-xdist pytest -n 2 tests/test_tracker_{after_steps,logic,logic_data,logic_inventory,logic_ui,sources,restock,silver_rupees,boss_gate}.py tests/test_r22_tracker_reports.py
```

After play closes, compare `build_state` time before and after on the same recipe seed from the maintainers'
own sweep, never a player's seed. Use matching synthetic saves before and after the send-off, a warm repeat
and a rollback. Separate first build from rebuilds; compare the same checks and counts and record the number
of extra searches. One minute by hand with prepared saves: open a reachable night check before the lesson,
then after it and back again. Look for the line to disappear and return without the check changing colour.

## Later: Talon (not implemented)

Map `Talon_AfterWakeUp` and verify when the ranch opens in native play (`Step03_02`) and with child trade
shuffled (`Step04`). Check before and after the wake-up, including a spent Cucco with acquisition history
and an older save. Only then test **After: Wake Talon at Hyrule Castle** against alternative routes and
order it before the lesson when both steps are needed.
