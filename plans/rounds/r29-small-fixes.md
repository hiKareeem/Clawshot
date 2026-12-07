# Round 29 — small fixes

## Scope and decisions

The [round overview](r29-overview.md) assigns seven decided repairs, followed by research-only
Dampé digging questions. The Market Guard House relaxation is Kareem's decision, based on his
6 December 2026 play on Clawshot 0.3.8 / Longshot 4.0.0. No new public option is introduced.
Each decided item has a separate commit. The sections below were written before the gate and the
play check; [Gate and play result](#gate-and-play-result) at the end records both.

## 1. Main-page status recovery

`refreshJob` previously stopped polling after its first failed request (500 ms generation polling,
1 s game polling). It now retries after 1, 2, 4, 8 and then at most 15 seconds, warns only after
three consecutive misses, and clears its own warning on success. A separate action error survives.
A recovered idle state stops polling; generating and playing resume their normal cadence.
If the server stays gone, retries continue indefinitely at up to 15-second intervals. This is intended.

The code does **not establish why the reported fetch failed**. `Player.start` holds its lock while
preparing/starting Play, including the up-to-30-second build preflight; `Player.snapshot` takes the
same lock, so a concurrent job request can wait. The server is threaded, the tracker has a separate
route, and main-page fetch sets no request timeout. That contention is not proof of a network failure.
No runtime or transport workaround is inferred from the report.

The repository had HTTP and Node stand-in-DOM tests, not a committed Chromium harness. Added optional
Playwright coverage using the existing synthetic HTTP fixture and installed headless Chromium; no
browser dependency enters the app. Its clock is paused before navigation, and all requests remain
local. First attempts exposed test-only CSP string-evaluation and asynchronous-event/clock-drift
issues; arrow predicates, explicit request observation and a paused clock correct those causes.

Verification after the final edit:

- Scoped Ruff format check and lint: pass.
- `uv run --with pytest-xdist --with playwright pytest -n 2 -q --tb=short tests/test_ui_browser.py tests/test_ui_disconnect.py`:
  **12 passed** (four Chromium cases, eight existing disconnect cases).
- Focused pytest runs use a fresh successful player-process guard, windowless BelowNormal launch,
  `CLAWSHOT_WORKERS=1`, and all three dump variables unset.
- Viewed private screenshots `screenshots/job-disconnected.png` and `screenshots/job-recovered.png`:
  readable warning, automatic disappearance, unrelated action error retained; 1280 × 860.
- No full suite, full dump gate, seed, game, launcher or visible browser was run.

## 2. Sheik's first adult arrival

Read-only native trace: `AllSage` Event9 calls `Dm_TimeTemple_0050`, then Event0 calls
`Dm_TimeTemple_0055`. The misleading direction spans **five** messages, not one:
`Dm_TimeTemple_0055` Event113/115/116/117/118 show `Dm_TimeTemple_0055_0024`–`0028`.
They introduce Kakariko, describe it, place the tool there, recommend asking around, and send Link
there. All five must change to remove the false contextual clue.

The same deterministic Hookshot-source choice and neutral no-source rule cover that passage.
When a location exists, the five boxes continue the native explanation that the Forest Temple's
steps have crumbled. This is the maintainer review's provisional wording, subject to Kareem's veto.
With no source, all five original neutral replacements remain unchanged. The production caller
also supplies no source when any Hookshot-family upgrade is already in the starting inventory,
even if another progressive copy is placed. The diary uses the same starting-family check.
Arrival pages use 40 columns / two rows, retaining the existing style/highlight helpers. Both repeat
hints remain. No flow, grant, actor, travel gate, setting, or resource-list entry changes.

- Scoped Ruff format/lint: pass.
- `tests/test_sheik_text.py tests/test_hints_lines.py`: **13 passed** (including five missing-arrival-label
  refusals, neutral slice and deterministic actual-source coverage).
- Dump `tests/test_sheik_text_dump.py`: **1 passed**, all 16 archives; exact changed-label set,
  full parsed inverse and unrelated stone composition.
- Dump `tests/test_hints_seed_dump.py -k the_stones`: **2 passed, 2 deselected**; actual written
  seed archives retain stone text and identify a real Hookshot-family source in both hint modes.
  The broader initial caller run hit its 60-second command deadline; it is not counted as a pass.
  The narrowed output-only run above completed in 79.38 seconds.
- No human reading or game launch. Required Longshot 4 row: **3 minutes**, first adult arrival
  with free time travel enabled; read the whole revised passage, check the named source against
  the private packet expectation, then finish the scene and confirm walking / pedestal return.
  Require the patched `Mals/USen.Product.110.sarc.zs` load evidence. This is the only required
  human row; do not substitute repeat NPC talks for arrival coverage.

### Arrival reading order for review

Actual transform output, using the fictitious **Example Hill Chest**, never a played seed.
Line breaks below are the 40-column wrapping; bold marks the source highlight. Both columns
retain all five native message steps, in order.

| Box / label suffix | With a Hookshot location | No Hookshot location, or a starting Hookshot upgrade |
|---|---|---|
| 1 / 0024 | Link, you will need a tool to reach it. | The road ahead may lead far from the old<br>paths. |
| 2 / 0025 | Seek the Hookshot at **Example Hill Chest**. | There are many paths ahead. Choose your<br>next destination with care. |
| 3 / 0026 | It will carry you across the broken<br>steps. | Use the equipment you find to explore. |
| 4 / 0027 | It may open other paths as well. | A new tool can open paths you could not<br>take before. |
| 5 / 0028 | Your first order of business is to find<br>it. | Choose your next destination with care. |

### Native Japanese ruby boundary

The native Japanese `0027` message begins with ruby attached to the old village word.
The generic stone formatter would retain that obsolete reading on the new English line.
Arrival messages now use the existing bounded NPC formatter, which strips replaced-word ruby
while preserving speaker/style tags. Repeat messages are unchanged. The five visible boxes above
are unchanged by this correction.

The review correction's scoped Ruff format/lint passed for all seven changed code/test files.
The **167-pass** synthetic/browser focus includes both exact five-box sets, the source-only
condition and preservation of the leading animation/prompt tags on `0024` and `0028`.
The **3-pass** native focus covers the all-language inverse, thirteen-writer composition, and
the real production caller with a starting Hookshot and another progressive copy still placed.
The native oracle checks the `0024`/`0028` prefix tags and requires no stale ruby in all 16 archives.

The final private production packet was rebuilt into a new v3 folder, never over v1 or v2:
**178 shuffled checks, 19 spheres, 134 written resources**. Free time travel and open Door/forest
are explicit. This is a normal production seed, not a pinned placement or game result.

## 3. Market Guard House Skulltula

Applied Kareem's approved `is_child and can_break_crate` rule only to this check.
Lon Lon Ranch, Zora's Fountain, Kakariko and the bean-patch rules are unchanged.
The source and player logic guide credit his 6 December pot kill / walked-in token.

Native read-only confirmation: `Banc/Market/Market_Child_Static.bcett.byml.zs` contains
44 `Obj_Pot_A_01` actors in the room around Skulltula Hash `8942465719711548237`.
For example pot Hash `2165030477346767192` is at approximately (17.23, 102.87, 61.83).
`Pack/Actor/Obj_Pot_A_01.pack.zs` contains `Pot` / `Pot_S` LiftableParam components,
the SimpleCarriable grab attention client and `Obj_Pot` AttackParam (base attack 2).
That agrees with the world's 44 child pot rows; the actual killing method is played
evidence, not a deduction from a pot's drop table.

- Scoped Ruff format/lint: pass.
- `tests/test_child_gs_kills.py tests/test_baba_drops.py tests/test_world_token_routes.py`:
  **31 passed**. The unarmed child accesses the crate token; adult is refused; both tree
  tokens still need a child attack. The adult-sword regression no longer incorrectly
  counts this room's pot kill as a carried-weapon requirement.
- No new game play or placement sweep. This changes the logic model under the explicitly
  approved exception; it does not patch the crate, enemy, pot, token or game save.

## 4. Project and community links

The shared app header now always shows GitHub and the README's Discord invite, including
Tracker and narrow layouts. They use the existing release-link convention: a new browser
target with `noopener noreferrer`. The OBS HTML contains neither link.

- Scoped Ruff format/lint: pass.
- `tests/test_ui_browser.py`: **8 passed** (four polling regressions plus main/Tracker at
  620 and 1280 px). Clicks opened the correct separate destinations, with no opener or referrer,
  while the app stayed on its selected screen. The final run intercepted external navigation
  with an explicit HTTPS regex; no outside page was fetched in that run.
- Test setup corrections: screen navigation intentionally adds a fragment; the original
  popup glob missed Discord's redirect, so the final fixture uses explicit regex interception.
- Viewed `screenshots/links-game-1280.png` and `screenshots/links-tracker-620.png`; also retained
  `screenshots/links-game-620.png` and `screenshots/links-tracker-1280.png` privately.
- Native pywebview / OS-browser handoff is not separately launched; no game row needed.

## 5. Play's preparation advice

The unchanged refusal now says: “Start the game once from the Longshot Launcher and let it
finish preparing, then quit and press Play again. If it has never been built, build it in the
launcher first.” The README, UI guide, seed-pack guide and pack READ ME give the same sequence.
This distinguishes an unbuilt game from an existing game needing preparation after an update.
No preflight, launch, save-copy or refusal condition changes.

- Scoped Ruff format/lint: pass.
- The final combined focus below included all `tests/test_pack_longshot4.py` and
  `tests/test_app_play.py` cases: all passed. Refused preflights still start no process;
  the existing tests now check preparation, quit/retry and never-built advice.
- Combined focused command: `tests/test_pack_longshot4.py tests/test_app_play.py
  tests/test_tracker_stock.py tests/test_tracker_logic.py tests/test_tracker_logic_ui.py
  tests/test_ui_browser.py tests/test_ui_release.py`: **229 passed**.
- Test launches were held by the player-process guard during the maintainer's load checks;
  no pytest started then. No runtime preparation or game launch by this track.

## 6. Why a shop shelf is closed

The maintainer approved extending the file scope to the existing `data/shops.toml`
availability rows and `tracker/logic.py`. Added guidance-only `after` strings beside the unchanged
release rules. The tracker compiles those rules once with the world's normal item/helper facts;
it annotates only open, out-of-logic shelves whose release is unmet. The side panel's **Shelf release**
row follows the selected age, never prints a rule expression, and does not blame a story requirement
that is already satisfied. “Either age” considers the ages that can reach the shop.

Covered releases: the five child Kokiri shelves (“Opens after Mido lets you past”), adult-only
Goron/Zora shelves, King Dodongo's stock releases, and the prior-Blue-Fire releases.
No search, stock rule, price, pool or placement changes.

- Scoped Ruff format/lint: pass.
- The final stock-edit focus was the **229 passed** command in item 5: seven new stock cases,
  one new real-browser shelf case, existing tracker logic/renderer callers, Play and release tests.
- The first focus printed three failures: the isolated shop start bypassed the world's starting-age
  gate, and the new guidance compiler omitted bottle facts. Printed the actual reachable ages,
  rule reads and Blue Fire helper; restored complete item facts and an age-gated test start,
  with a real bottle in the Blue Fire fixture. The cause-directed final focus passed.
- Dump `tests/test_tracker_stock_dump.py`: **1 passed**. The same bounded Kokiri/Lost Woods/Deku
  seed was generated serially with and without all guidance strings. Placements, every location
  rule and every path/SHA-256 in both complete written output trees matched.
- The synthetic oracle additionally proves the entire loaded world spec, including availability
  and price rules, is equal without the strings; search results are unchanged before/after guidance.
- Viewed `screenshots/shelf-child-release.png` and `screenshots/shelf-adult-route.png` privately:
  the child sees the Mido release; changing to adult removes that story claim while retaining the
  separate route/age failure. Headless Chromium only; no gameplay or collected-state claim.

Review compatibility correction: if one optional release rule cannot compile, omit only that
shelf's guidance. A `RuleError` must not prevent `SeedLogic` or the tracker session from loading,
and successfully compiled shelves retain their notes. Search and availability stay untouched.
The new handmade-spoiler regression omits the Mido event and native age helper, opens through
`TrackerSession`, and still shows King Dodongo's note for the other closed shelf. It passed in the
final **167-pass** focused synthetic/browser run, alongside the existing tracker and HTTP callers.

## 7. Bundled Great Fairy evidence

README and the settings guide now identify all six fountains' completed automated heart-reward
visits on **Clawshot 0.3.7 / Longshot 3.2.0**, explicitly not human play or Longshot 4 qualification.
The prose distinguishes selected reward/age cases from every combination and natural access;
the guide explicitly qualifies the deliberately adjusted Crater arrival fixture.
The [round 28 coverage table](r28-great-fairies.md#coverage-and-fixtures) is the evidence, not a new run.

No literal “other fountains have no completed visit” sentence was found in this checkout's README
or bundled docs. Added the missing current, bounded evidence rather than inventing a removed quote.
Only verification prose changed for this item; no new test pins mutable wording.
The three existing bundled-release tests passed in the **229-pass** focused run above.
No fairy runtime experiment or human check was repeated for this documentation update.

## Decided-fix freeze and human row

Items 1–7 have separate commits; the native ruby boundary has one additional scoped correction.
No version bump, push, merge, full gate or placement sweep was run. No resource-list entry was added.
No game, launcher or visible browser was started by this track. Runtime behavior remains built,
not played, apart from the explicitly credited earlier player reports.

Changed files:

- UI: `src/clawshot/ui/static/app.js`, `index.html`, `style.css`, `tracker.js`.
- Game text / logic: `src/clawshot/patch/text.py`, `src/clawshot/patch/__init__.py`,
  `src/clawshot/data/world/remake/child_gs_kills.toml`.
- Play: `src/clawshot/pack/runtime.py`, `src/clawshot/pack/templates/READ ME FIRST.txt`.
- Tracker metadata / projection: `src/clawshot/data/shops.toml`, `src/clawshot/tracker/logic.py`.
- Player docs: `README.md`, `docs/ui.md`, `docs/settings.md`, `docs/logic.md`,
  `docs/seed-pack.md`, `docs/tracker.md`; this round record.
- Regression files: `tests/test_ui_browser.py`, `tests/test_sheik_text.py`,
  `tests/test_sheik_text_dump.py`, `tests/test_hints_seed_dump.py`, `tests/test_child_gs_kills.py`,
  `tests/test_baba_drops.py`, `tests/test_pack_longshot4.py`, `tests/test_tracker_stock.py`,
  `tests/test_tracker_stock_dump.py`.

After review, scoped Ruff format/lint passed; synthetic/browser focus **167 passed** and native
arrival/caller/composition **3 passed**. Earlier stock/UI/Play/release focus **229 passed**,
rule checks **31 passed**, actual written-hint outputs **2 passed**, and stock-guidance
same-output native oracle **1 passed**. These scopes overlap; they are not a whole-suite total.

**SHEIK-ARRIVAL-v3, Longshot 4.0.0, 3 minutes:** staged with shared stager revision 3, using the
main environment, final private production packet and a fresh writable copy of the library's
child Temple-of-Time entrance checkpoint, slot 03, under the approved private account identifier.
The three progress/account/caption hashes match both the original and the previous private copy;
no inventory or story edits. First-pull, 0050 and 0055 histories are false. Dry-run and actual staging
passed without executing Longshot. The older staged rows remain immutable and must not be booted.
All 16 written arrival passages were read back; the private checklist holds the actual expectation.
The v2/v3 output trees differ only in the 16 message archives, not placements, reports or flows.
The checklist closes the launcher too, resets the private copy on every start and requests all five
arrival boxes, control return and free child return. The 3-minute cap includes walking/earlier scenes;
an overrun or unattempted step is UNCLEAR, never a shortened PASS. No timing is claimed from human
play. This is the only row; no optional row is requested ahead of it.
The row booted on Longshot 4.0.0 and Kareem played it on 7 December: see
[Gate and play result](#gate-and-play-result).

The two five-box columns for review are in [Arrival reading order](#arrival-reading-order-for-review).
Dampé digging remains research-only until the separate question is answered.

## 8. Dampé digging research — decision pending

No digging patch, setting, packet, driver or seed was built. No game was started for this research.
Read-only evidence comes from the active `Npc_Hylia_Dampe_001.110` flow, its NPC pack, the dedicated
digging-prize pack, the child Graveyard placement files and the current gift writer.

The ordinary dig reaches the NPC's custom lottery after preparation. Its rupee-rate input is 95;
that is not proof of a universal 5% heart chance. Separate results check the native completion flag,
with claimed rewards falling back to rupees; response memory, further payment and the prize/rock
scenes also matter. No explicit attempt counter or ten-dig guarantee was found in the inspected
flow or gameplay/blackboard parameters. The custom selector's internal RNG/odds remain unknown;
the game executable was not inspected. Merely changing the rate is not a proven first-dig fix.

Credit: **Goggles of Truth (Abyss)**, Apache-2.0, approved reading at tag **0.8.8**, commit
`75a49f7f417c48da7e3006bd5a8003d487b420db`; `src/generator/qol.zig` lines 806–925 and 1028–1132,
and `src/generator/patches.zig` lines 354–369. Its project link is in the [README credits](../../README.md).
The mechanism below is restated independently; no source code or prose was copied. No ootrr source
was read; its release-note comparison alone is not used to infer an implementation.

The peer routes one prepared soil to the existing unclaimed-prize path before the ordinary lottery,
and keeps random prize-candidate results elsewhere on the native rupee fallback. Native confirmation:
`Event433` identifies eleven prepared soils; case 9 names `Soil_BigHit_B` and its matching big-hit
camera/warp anchors. `Event93` is the ordinary lottery's sole direct predecessor. The matching soil
and anchors exist in the child Static file. This supports a **first completed paid dig at a specified
spot**, not an arbitrary first dig anywhere. The peer calls it the spot by the Hylian Shield grave;
that visual landmark still needs confirmation by a person on Longshot 4.

The rising heart is separate from the true award. The NPC holds `Obj_Heart_Piece_Digging_Hole`
under a fixed holder key, starts its `Act_Dig` animation, and removes that same prop on a parallel
short-wait branch beside the real get-item call. A model-only change on this carrier can show the reward
without changing its lifecycle or globally reskinning ordinary heart pieces. The peer reports
Hookshot/Hammer visual checks; those are not Clawshot or Longshot 4 proof. Our dump confirms the
holder, model, animation and removal contract. Arbitrary spawn-actor substitution is not equivalent.
The existing actual grant, completion guard, payment/refusal and cleanup paths must remain intact.

| Decision alternative | Player result and principal risk | Proposed human cap |
|---|---|---|
| Keep lottery; repair only the rising model | Same random wait; correct appearance must rise and disappear. No win within the row means UNCLEAR. | 6 minutes |
| Guaranteed specified spot plus correct model — recommended | One completed paid dig there gives the prize; other spots stay ordinary. Confirm landmark, fees/refusal, two appearances, one grant, cleanup and Save/Continue/re-entry. | Two 4-minute rows |
| First valid dig anywhere plus correct model | Removes the landmark search; ordinary-soil/camera/response-state compatibility is not yet proved. | 8 minutes after a reviewed design |
| Cap paid attempts plus correct model | Needs an agreed count and per-visit versus saved-counter semantics; reload, fee, refusal and off-by-one risks. | 10 minutes after those decisions |

The arbitrary-first-dig and counter routes are **inferences/design candidates**, not built or played
facts. These rows are alternatives, not cumulative requests. The recommended pair plus Sheik totals
11 minutes; drop the cap experiment first, then the arbitrary-soil experiment. The peer's optional
ten extra dig checks are a separate feature and are not proposed: no new checks, pool or logic changes.
All digging work stays research-only until the maintainer's question is answered.

## Gate and play result

**Gate, 7 December 2026, on the merge of this branch into main.** Format and lint clean. Synthetic tier
7,133 passed, 1,079 skipped. Dump tier 1,060 passed, 3 skipped; native sample 1 passed. The three
skips are the two standing ones (no 1.0.0 effect archive in the dump; the optional native reader is
not built) and `tests/test_ui_browser.py`, which skips itself because the gate environment has no
Playwright. That file was then run alone on the same commit with Playwright added: 9 passed. A later
round should add Playwright to the gate's synthetic stage so those cases run inside it.

**Seed sweeps against 0.3.8.** 500 seeds with the options off and 300 with dungeon entrances on: no
seed failed, and no placement differs from 0.3.8 in any of the 800. The playthrough order changed in
the 600 seeds of the two recipes that shuffle Gold Skulltula tokens: the Market Guard House token is
reachable earlier in every one, every other changed location is also earlier, and nothing entered or
left logic. That is the Guard House rule and nothing else.

**PLAYED, Kareem, 7 December 2026, Longshot 4.0.0, the staged Sheik row.** "Sheik ok." The second
arrival box read "Seek the Hookshot at Death Mountain Crater: Upper Grotto Chest." and fitted its box
(his screenshot). That closes item 2. The other game-facing change, the Guard House rule, rests on his
6 December play. The status-polling, link, Play-message and tracker changes are AUTOMATED only.

**Dampé digging.** Kareem chose the guaranteed dig spot, built on its own branch; it is not part of
this merge.
