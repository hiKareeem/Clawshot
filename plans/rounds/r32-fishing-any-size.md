# Fishing prizes from any fish

## Decision and scope

Kareem approved a new option on 20 December: **On in Recommended, Off in Defaults and presets derived from
Defaults**; ordinary kept fish caught with the normal lure only; English keeper wording, with the final text
approved below by Kareem. His answers to those three proposals were “Agree”, “Yeah, no sinking lure”,
and “Perfect”. The maintainers proposed the first-prize-only bypass rather than lowering every size threshold.

- Setting: `fishing_prize_any_size`; app **Fishing prizes from any fish**, under World;
  `--fishing-prize-any-size` / `--no-fishing-prize-any-size`.
- Fresh Recommended selects it. Defaults and the existing Defaults-based Broad/QoL recipes do not; neither do
  earlier saved presets or settings strings. Broad and QoL are maintainer recipes, not extra app presets.
- Both ages, native or shuffled first reward. Renting, actually catching and keeping a fish remain required.
- No rod, bite, escape, fish-size, population, loach, sinking-lure, record, board or repeat-prize retune.
- No new saved flags, item-stock captures, actor packs, resource inputs or runtime code.
- Both small-fish first prizes and the adult repeat were played on 21 December, Longshot 4.1.0; the limits below remain. The five newly approved introductory lines are not a new played claim.

## Native boundary and composition

Supported game 1.1.1/update v131072: `Event/EventFlow/MiniGame_Fishing.bfevfl.zs` has 661 native events.
Only `Event226` case 1, the ordinary-fish edge, is redirected. Four appended queries check sinking lure, age,
and the respective original prize flag. A normal-lure unearned prize reaches the existing `Event573` child
or `Event579` adult grant. An already-earned flag or sinking lure returns to native `Event581` grading.
The loach edge, three 40/50/60 comparisons, all native events, grant continuations and original flag setters
remain unchanged. Normal-lure loaches keep their own native extra payment and age-prize route.

The selected grant can already be a shuffled gift or the native scale's protected bonus wrapper. The bypass
keeps that exact source event, including any intervening bag follow-up, rather than emitting a literal item.
The common writer owns compression and resource-size growth. English wording is folded into `event_lines`:
validate the incoming native fingerprint, substitute a shuffled prize's marked name, then replace only the
instruction prefix. This avoids moving a name mark before it is used or rereading a modified archive as native.
Other languages and every other message keep their bytes when only this option changes.

## Logic and tracker

No logic or pool change. [The pond rules](../../src/clawshot/data/world/lake_hylia.toml) already require the
appropriate age at the fishing pond, not a minimum catch size. Rental and catching still happen in the game.
The original `MiniGame_Fishing_GetHeartPiece` and `MiniGame_Fishing_GetGoldScale` saved Bools remain the
collection observables. [Their tracker declarations](../../src/clawshot/patch/gift_rules.toml) still have
`accepted=false`: this change does not promote unconfirmed automatic tracking.

## WORDING FOR KAREEM

**Approved by Kareem on 20 December 2026: “Wording's good.”** This covers both keeper lines and the app help.
US English and European English only; both have the same native
text and fingerprint. `\n` below denotes the exact line break. A shuffled reward retains its existing name
substitution in place of “heart-shaped prize” or “golden prize”; the new prefix does not replace that name.

| Label, both English locales | Native visible text | Proposed visible text with the native reward |
|---|---|---|
| `Talk_153` | `If ya bring me a fish that's bigger than 50 cm,\nI'll give ya a beautiful heart-shaped prize!` | `Bring me any fish caught with the normal lure,\nand I'll give ya a beautiful heart-shaped prize!` |
| `Talk_154` | `If you bring me a fish that's bigger than 60 cm,\nI'll give ya a fantastic golden prize!` | `Bring me any fish caught with the normal lure,\nand I'll give ya a fantastic golden prize!` |

Kareem approved the five additional rental/explanation lines on **21 December 2026**: **“Fishing wording's good, thank you.”**
The source edits only their fingerprinted size-condition spans, retaining the original fee and every control/page
token. The approved visible replacement is **“Keep any fish caught with the normal lure for your first prize!”**
(with a period rather than an exclamation in `Talk_51`). `Talk_01`/`Talk_01_2` also replace the old comma/conjunction
with the approved exclamation and space. `Talk_01` and `Talk_129` retain 10 rupees; `Talk_01_2`, `Talk_51` and
`Talk_129_2` retain 30. This adds no named-prize span or new locale.

`Talk_152` stays native: `Event649`/`Event650` reach it only after that age's first prize is earned. Its
bigger/fancier advice describes later rupee grading, not a minimum for the first prize. The loach-only 50/60 cm
statements still describe its native 76–99 cm catch. Record-board variables, numbers, names and control tags are
untouched. The app and guide explicitly say **first prize**.

App help (under 400 characters):

> Keep any fish caught with the normal lure, then finish fishing for that age's first prize. Records and later
> rupee prizes stay as usual. Sinking lure catches don't qualify. On in Recommended, off in Defaults. Not yet
> tried in game.

## Private play rows

Longshot 4.1.0, supported game 1.1.1, private save copies only. The original checklists were **two rows, 6 minutes
each**; stop at the cap, never rush or call an unfinished second catch a pass. Maintainers prepared/staged the
private rows and Kareem played them on 21 December. The agent started no game or staging operation.

| Row | Required qualified start | Player actions and required evidence |
|---|---|---|
| CHILD-ANY-FISH, 6 min | Child at an accessible working pond; child first-prize Bool false; normal lure; enough rupees for two rentals; no held fish; a known record greater than the intended under-40 cm catch; other-age flag recorded. | Read the board; actually catch and keep a small normal-lure fish; finish fishing and receive the assigned first reward once. Record the centimetres and card. Save, Continue; prize retained, original child flag true, other age unchanged, board size/owner still accurate. Submit a second small fish: native repeat treatment, no second first reward. Save. |
| ADULT-ANY-FISH, 6 min | Adult at an accessible working pond; adult first-prize Bool false; normal lure; enough rupees; no held fish; known record above the intended below-40 cm catch; other-age flag recorded. | Same actions, adult reward and original adult flag. Record both catches, the actual repeat reward and reload result; compare the board and other-age flag to the start. |

A cheap sinking-lure catch may be added only if the qualified start makes it practical; it must still refuse
the first prize. Do not turn either row into a loach search. Starts cannot counterfeit a kept catch: kept-size,
kept-fish and lure fields are unsaved. Preserve start/manual/autosaves plus exact played logs showing the modified
fishing flow and enabled English archive loaded. Neither synthetic execution nor a native write is a played pass.

## Verification design

Synthetic cases cover small/boundary/large sizes at both ages; no kept fish; sinking-lure refusal; native repeats
and loach; original grants, bag follow-ups and once-only tails; native-boundary refusal; settings/CS1/CLI/app,
Recommended versus Defaults-derived recipes; English-only and partial-shuffle naming/control preservation;
fingerprints; the common writer's complete Off directory; headless app and Help/Settings surfaces.

Native cases read and write the real EVFL, retain both gift and protected-scale transformations, compose real
shuffled names in both English archives while all other locales retain their bytes, and execute the real enabled
public factory's returned transforms. A separate one-time whole-output proof compares every written file from
pinned main and this branch, with the same seed/settings, for Defaults and Recommended with this option off.
That comparison belongs to this feature delta, not a permanent snapshot that would forbid unrelated future changes.

Checks and observed results are recorded below only after they run.

### Repeat-row boundary

Reading: native `Event415` also retains its 26 cm cutoff. Qualify **27–39 cm** ordinary catches for the repeat
hand-in when the row specifically expects a rupee, rather than falsely making a 26 cm catch a failure. The
first-prize bypass itself has no such cutoff; a real kept 26 cm fish still qualifies while the flag is false.

## Executed verification

All commands used BelowNormal priority, no visible window, `CLAWSHOT_WORKERS=1`, two pytest workers and a
600-second command cap. The required game census admitted each executed command. A nonzero census earlier
paused execution before the next command; no game, staging or boot was started.

| Check | Observed result |
|---|---|
| Ruff project lint and format check | PASS; 985 Python files already formatted |
| Focused fishing, settings, name edits, price/text composition, writer audit and UI/API callers | 411 passed |
| Actual headless app switch, Recommended/Defaults reset, help panel, website Settings and Help | Three isolated runs passed; screenshots viewed and retained privately |
| Native fishing flow, shared gift/scale guard, real English marks/all other locale bytes, public factory and resource-size writer | 4 passed |
| Whole written-output Off identity against pinned main `ae01d560dead9568befd1420af9fcf229ecf2361` | PASS: Defaults 87 files; Recommended with fishing explicitly Off 111 files; every written file hashed, no excluded paths |
| Carryover/API callers after the exact new-default report update | 114 passed |
| Entire synthetic tier, attempted once | Stopped at the authorized 600-second cap, 22% displayed; no final count or green suite result |

The Off comparison used the same seed and three-area Gohma recipe in each independently imported source tree,
including all output files and metadata, not merely the new writer's empty Off transform. It is whole-output
parity for that recipe, not a full-world generation claim. Only tests changed afterward; production code did not.

The capped tier displayed six failures. A two-file diagnostic reproduced exactly six carryover-report
assertions: their expected added-controls lists lacked **Fishing prizes from any fish: Off (default)**.
Production restored Off correctly, retained the canonical settings string and preserved the historical release
catalogue. The test-only update admits exactly that new report row and checks the restored value stays Off;
the complete carryover/API/fishing-settings check then passed 114 cases. It does not suppress reports or alter
production. No second whole-suite run was made.

**The whole synthetic tier is not certified by the capped attempt.** After the 21 December run hold was released,
the five-introduction delta passed the following bounded checks, with one worker, BelowNormal/windowless and a
fresh zero game census before each command. Dump variables were unset except `OOT_ROMFS` on the native command.

| Wording-delta check | Observed result |
|---|---|
| Ruff check and format check, four changed Python files | PASS |
| Fishing, text/name callers, price composition, generation and writer-registration synthetic files | 274 passed in 24.67 seconds |
| Native fishing, event-line and Big Poe text-composition files | 11 passed in 35.23 seconds |
| Whole-suite collection only, no tests executed | 11,231 collected in 3.71 seconds; three existing iterator-parametrization deprecation warnings |
| Complete-output Off proof from two pinned source archives, run by the maintainer | PASS: Defaults 87 files, Recommended 111 files; 198 identical in total |

The synthetic command was `uv run --frozen --with pytest-xdist --extra ui pytest -q -n 1 -m 'not dump' -p no:cacheprovider`
on `test_fishing.py`, `test_fishing_text.py`, `test_fishing_settings.py`, `test_event_lines.py`,
`test_big_poe_lines.py`, `test_fairy_prices_composition.py`, `test_writer_pairs.py`,
`test_event_registration.py` and `test_generate.py`, all under `tests/`.
The native command used the same runner with `-m dump` on `test_fishing_dump.py`, `test_event_lines_dump.py`
and `test_big_poe_lines_dump.py`. It checked the actual five fingerprints, retained fees and every control/page
token, exact native `Talk_152`, mixed shuffled-prize names, and unchanged other-locale archive bytes. Collection
used `pytest --collect-only -q -p no:cacheprovider`. No whole synthetic execution, new boot or new hand row was run.

The 21 December maintainer-run Off comparison imported separate pinned archives of baseline
`e1e4d364e73bf7fb5514bc10460f91f1f3226f50` and wording source
`537b7f20accb6ad19b50ce0f013519aa449b9655`. Defaults and Recommended were each decoded from their own source,
required equal, and built with fishing disabled, the same private seed number and the existing three-area Gohma
recipe. This is **complete written-output identity for those area-sliced recipes**, not a full-world seed proof.
Every written file, including metadata, was hashed without exclusions or normalization. The operator reported
`OFF IDENTICAL TOTAL 198 files; PINNED BOTH; NOT STAGED OR BOOTED`, exit 0, and the receipt was read. The receipt
commit changed evidence only. The subsequent review repair below changes help/site prose and browser expectations,
not game writers, game text, settings values or defaults; this output comparison was not rerun for that copy-only delta.

### Review copy repair

The guide now distinguishes the first prize **earned for each played age** from the record sizes that stayed
unchanged. App and site copy no longer call the feature wholly unplayed: small catches at both ages and the
adult repeat reward were played. The child repeat was not played, reloading was not confirmed, and the five new
English introductory lines have not been tried in game. The site links to the guide and these play limits.
These changes stay on this branch; nothing was
published. The revised browser test passed with the fishing-setting, app-schema and UI callers:
**51 passed in 46.82 seconds**, one worker, BelowNormal/windowless, after a zero game census.
Ruff check/format passed for the changed test file. The real headless Edge witness exercised app F1 help,
Defaults/Recommended reset and both local site pages; both formerly stale assertions now require the bounded
played claims and their unconfirmed legs. All three captured surfaces were viewed:
`fishing-any-size-app.png`, `fishing-any-size-help.png` and `fishing-any-size-site-settings.png`
(private screenshots, not repository assets). No game-text, writer, option value, default or prize behaviour
changes in this review repair. The earlier 274 synthetic, 11 native and pinned 198-file Off results remain
bounded evidence for the unchanged writer source; they are not claimed as rerun for this help-only delta.

### Played 21 December

Kareem, Longshot 4.1.0, child row: **“No mention of size, got a 28cm and got a HP for it.”**
Adult row: **“Golden on first prize, blue rupee on second.”** Screenshots include adult 40 cm and 33 cm catches.
Both are below the native adult threshold and the 45 cm record; the 40 cm catch is outside the checklist's
preferred under-40 window, not a failure of the any-size first grant.

Reading stable copies of the private final profiles found the child first-prize Bool true, exactly one extra
heart quarter, the other-age Bool unchanged and both record sizes still 40/45 cm. The exact child flow and English
archive load lines were observed before its full rotated log was lost; no complete-log reader pass was claimed.
The adult frozen reader passed against the retained played log: Golden Scale stock/history set, adult prize
true, child prize false, life/pieces and both records unchanged. Its rupees went from 69 to 44 across the second
rental/reward, consistent with the reported blue rupee. Final-state evidence comes from stable copies of the private
played profiles, not a complete per-write history.

At 15:09 on 21 December, Kareem clarified: **“Oh no, I didn't report because I had already moved on to adult
fishing, didn't get a second child one. No issues with adult repeat though, do you need me to repeat or is that
enough?”** The child repeat was **not played**; the adult repeat was played without issues. Reloading remains
unconfirmed: Continue was not mentioned. Kept catch size/lure are unsaved, so their evidence is the player's
words/screenshots, not the save. The maintainers accepted these bounded results and ruled no replay was needed.
No new hand row is requested for the five-line wording-only repair; the new text itself remains unplayed.

The final copy clarification uses “The child repeat and reloading were not confirmed. The new English intro has
not been tried in game.” in app and site help, retains the unchanged-record-size sentence, and updates both browser
expectations. The app help is 366 characters. The residual delta was written during the run hold and verified
after its release: **51 passed in 44.96 seconds**, including the actual headless Edge app/help/site witness,
with one worker, BelowNormal/windowless and a zero game census before each command. Ruff check/format passed
for the changed browser test, and the 400-character cap was checked. The three newly captured surfaces were
viewed under the same private screenshot names listed above. No seed writer, game text, setting value or
default changed, and nothing was published. The earlier native and pinned Off proof was not rerun for this
copy-only clarification; no new hand replay was requested.
