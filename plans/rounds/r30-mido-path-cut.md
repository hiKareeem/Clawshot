# Optional post-Gohma path conversation cut

## Decision and scope

Kareem, 15 December 2026: **“Mido scene cut only”.** This targets the next
release, 0.3.14, from published main
`adb26c370feb9aaef3c0a08689aad11948e09168`.

Extend **Shorten the Great Deku Tree's story after Gohma (experimental)**,
using its existing default-off setting. The additional cut applies in
`closed`, `closed_deku` and `open` forest compositions. No new setting,
changed preset, seed-logic rule or game-version change is introduced.

The always-on schedule proposal is not included. Mido's schedule rows,
the kept-Mido guard, new-game defaults, request actor, areas and AINBs are
unchanged. The published off-screen Mido sighting remains one observation
on a save after visiting Zelda while the forest was closed, with the story
option ON before this path cut existed; its cause is unknown. With the cut
off, that conversation is unchanged. The website's
published-release warning is not edited by this branch.

## Transform

The existing final story application point now calls one option-gated
factory. Disabled, it returns no transforms before reading or serializing
any event data. This makes the byte-preservation contract directly testable
without adding a second option gate or a compatibility alias.

The enabled factory retains the two already-shipped return/reward edits and
adds `Event/EventFlow/Npc_Kokiri_Mido_Child.bfevfl.zs`:

1. Keep the native `Event105` player-event startup.
2. Insert `UISystemActor.EventEventFadeOut` before the handoff. Register the
   action on the existing actor, preserving all prior action indices. Reuse
   the native black FadeIn parameters: `Color=0`, `Length=1`, waiting enabled
   and `IsNoPlayAnime=false`. Do not interpret Length as a frame count.
3. Replace only the `Event111` transition to `Dm_Kokiri_0145` with
   `HavePlayedEvent.Dm_Kokiri_0145=true`, at the triggered call site rather
   than New Game. Keep successor `Event29`.
4. Replace the two linear, choice-free Navi talks, `Event85` and `Event108`,
   with one-frame waits and their original successors.
5. Preserve the native blocker-clear and Mido-completion Bool writes,
   Mido's schedule-anchor warp, Link/Navi placement, listener restoration,
   look-lock release, camera reset, FadeIn and autosave.

No entry, subflow call, registration table, actor pack or GameDataList row
is added. Entry-local subflow registrations remain unchanged. The native
caller and fade shapes were checked against the earlier read-only native
trace; the test fixture is built by code with invented dialogue and
presentation parameters, not copied resource bytes.

The working set already includes all event flows through
[resources.toml](../../src/clawshot/pack/resources.toml); that file is
unchanged. The new shared Mido file is declared under `gamedata` and
`deku_tree_story` in the writer registry. Their existing native composition
witness now includes this file. The broad event-registration recipe enables
the existing story option and declares its writer.

## Synthetic proof and limits

The focused regressions cover:

- all three forest modes and both earlier tree-talk/Field-owl choices;
- explicit saved castle stages Step01 and Complete, without inventing AI,
  schedule, warp or subflow side effects;
- the triggered history and two original Bool writes, native functional
  tail, unchanged other entries and subflow calls, and valid action indices;
- an existing FadeOut action, without duplicate registration or index drift;
- changed choices, speakers, continuations, entry/caller sharing, fade,
  transition target and missing completion nodes being refused;
- 12 distinct skip-OFF configurations: the three forests combined with the
  two earlier tree-talk and two Field-owl choices. The three synthetic EVFL
  byte strings equal the published main fast-start composition, not merely
  an assertion that a default is false. Farewell, courtyard and first-pull
  bits do not affect this fixture and are not counted as extra coverage.

This is a synthetic EVFL identity proof, not a native full-output-folder
comparison. A real-dump delta test for all three forest modes is prepared,
as are the existing writer-pair and event-registration audits. Running
those, a same-input native OFF comparison, packet preparation and play all
wait for an explicit maintainer GO and the shared lock.

The native sound cleanup remains even though the scene is skipped. Its
runtime effect, the covered placement handoff, stray scene-only actors,
camera/control recovery and later-scene continuity require play. No
animation completion or schedule latch is fabricated by the synthetics.

### Verification result

- Player/launcher checks succeeded with no matching processes immediately
  before the permitted runs. All subprocesses were windowless and
  BelowNormal, with `CLAWSHOT_WORKERS=1` and dump variables unset.
- Scoped `ruff format --check` and `ruff check`: **passed**, seven touched
  Python files. These were not whole-project gates.
- Before review, focused synthetic/caller tests: **227 passed** with one
  pytest worker, including 84 redundant OFF cases since removed:

  ```sh
  uv run --with pytest-xdist pytest -n 1 -m "not dump" -q \
    tests/test_mido_path_cut.py tests/test_deku_tree_story.py \
    tests/test_fast_start_mido.py tests/test_writer_pairs.py \
    tests/test_event_registration.py tests/test_app_schema.py \
    tests/test_app.py::test_schema_is_exhaustive_and_replay_preserves_values
  ```

- A separate temporary, one-worker pytest browser case: **1 passed** in
  headless Edge. It used synthetic HTTP data, isolated preferences and
  seed-root paths, with native open/play disabled. The actual Settings help
  was focused and its capture inspected: default-off, added path scope,
  unplayed status and unchanged schedules are readable. The temporary case
  was removed after the check; its capture is retained for review.

The 12 distinct OFF cases compare the three affected synthetic EVFL byte
strings against the unchanged main fast-start composition. They do not establish
native whole-output identity. The three prepared native Mido delta cases,
native writer/event audits, seed build, packet preparation, staging, boot
and game play have **not** run and still require GO.

Maintainer review follow-up corrects the historical sighting to story-option
ON before this cut, and reduces the OFF matrix from 96 executions to 12
distinct compositions. After the review edits:

- **169 passed** at `-n 1`: 143 repository synthetic/caller cases and 26
  private offline operator/help-surface cases. Dump variables were unset;
  the player/launcher guard was clear, with one generator worker and
  windowless BelowNormal subprocesses.
- Scoped Ruff format/check: **passed** for the changed regression and the
  two private operator Python files.
- The offline checks exercise settings preparation and pool normalization
  without fill, both operator control-flow paths with native/staging
  substitutes, failure receipts, exact whole-tree comparison, refusal of
  incomplete native reports, fake-lock owner handling, PowerShell parsing
  and failure-code propagation, and archived-source/version isolation.
  Installed main-environment metadata is unchanged. These are not native
  build or staging results.
- The corrected help was inspected in a headless app capture. It says the
  sighting happened with the option ON, before the path cut existed.

The private commands prepare the native whole-output OFF comparison and
three native cases, followed by an explicitly selected two-row packet
gated by the same-revision proof. The completed native proof and prepared
packet are recorded below; the earlier offline checks are not substituted
for either result.

## Played results

**16 December 2026 · Longshot 4.1.0 · `81d1ea46` (merged in `589e0ebf`).**
With Skip cinematics off, a player saw a short fade instead of the
conversation with Mido, Saria and Navi on the path back to the village.

- **Kept Mido, closed forest:** Mido's later lines, the bridge farewell and
  the reward still worked.
- **Early Zelda, open forest:** on a continued save after visiting Zelda,
  Mido started at the Deku Tree and his later talk still worked.

The conversation did not repeat after Continue on either visit. Neither
was a fresh open-forest start or a first Hyrule Field owl meeting. The
reports and saved progress survive, but the two game logs do not.

## Selected private hand rows — 9 minutes; first owl left unplayed

All rows use private copied profiles and saves, Longshot's
`skip_cinematics=false`, this option ON, the bridge-farewell skip OFF and
the Field-owl skip OFF. Use the game's one manual Save/Continue choice,
not invented numbered manual slots. Do not rewind any histories, quest
steps, inventory, clocks or NPC state.
Read newly written autosaves independently before accepting the manual-save
result. Mido visibility, audio and camera recovery require observations in
play; saved flags alone cannot establish them. The second row is a continued
early-Zelda save under an open composition, not a fresh open-forest start.

| Row | Qualified natural starting state / forest | Minutes | Required observation |
|---|---|---:|---|
| Kept Mido | Child before the path conversation; first castle stage, first bridge farewell pending; closed | 5 | Brief covered handoff, no Mido/Saria/Navi path boxes; Mido's later position/talk works; first bridge farewell/reward and Field arrival work; save/Continue and re-entry do not repeat it. The owl is already seen, so this is not first-owl proof. |
| Early Zelda | Child before the path conversation after visiting Zelda; prior rewards retained; actual open composition | 4 | Report Mido's position before the trigger. Cut completes without a missing-actor wait, stray Saria or camera/sound/control fault. Later Mido talk works, rewards are unchanged, and Continue/re-entry causes no repeated conversation or reward. This is not a fresh open-forest playthrough. |
| First owl — unbuilt and unplayed | Natural post-Gohma pre-path child save with bridge farewell and Field owl unseen, castle first stage; prefer closed_deku | 5 planned, not selected | Original continuity row retained as a record, not claimed coverage. The first Hyrule Field owl meeting after the cut was not played. |

Kareem, 15 December 2026: **“We can leave Mido row 3.”** The maintainer's
read-only scan of **12,752** library and watcher progress saves found no
natural post-Gohma save with the Field unvisited satisfying the original
predicate. The two usable pre-path sources already have the owl histories
and Field-arrival record; a castle Step01 value alone is insufficient.

Row 3 remains written, **unbuilt and unplayed**. Its predicate is not
weakened and no flags are edited to manufacture a source. The option help
and settings documentation explicitly retain the unplayed first-Field-owl
limit. Private preparation requires explicit `WithoutOwlRow`, records its
omission and stages only the 5- and 4-minute rows. The core cut and Mido
schedules are unchanged from the previously reviewed implementation.

There is no schedule-repair OFF hand row because that change was declined.
This coverage decision changes text only; no additional play or native
proof is implied. After this text change, **94 focused cases passed** at
`-n 1` (app schema plus private operator/reader/help-surface cases), with
dump variables unset, one worker and windowless BelowNormal processes.
Scoped Ruff format/check passed for the four private Python files. The
actual app help was captured headlessly and inspected with the explicit
unplayed first-Field-owl sentence visible. No seed build, dump test,
staging, boot or play was performed for this text change.

## Native proof and prepared hand rows

This records preparation only. See [Played results](#played-results) for the later visits.

The maintainer completed the native proof on
`81d1ea46e055382a5f74fb784eebeeecf2fbb2cb` against base
`adb26c370feb9aaef3c0a08689aad11948e09168`. With identical private seed and
settings, **all 154 whole-output files were byte-identical with the option
OFF**. The three native composition cases passed: closed forest,
closed-until-Deku forest and open forest. The proof's own completed verdict
is PASS; no game was started by that proof.

The same frozen source then built and staged the explicit two-row packet.
Its own completed verdict is PASS: **two rows staged; owl row not built;
no game**. The maintainer refreshed the profiles' settings and separately
booted each staged row on Longshot 4.1.0:

| Row | Mod RomFS files | Loaded map | Crashes | Coverage |
|---|---:|---|---:|---|
| Kept Mido, closed forest | 142 | Kokiri Forest, child | 0 | BOOT ONLY; hand row unplayed |
| Early Zelda, open composition | 171 | Kokiri Forest, child | 0 | BOOT ONLY; hand row unplayed |

Both pinned staged baselines stand at the Great Deku Tree end of the path
back to the village, just after the return landing and before the
Mido/Saria/Navi conversation trigger. Both are children, after Gohma, with
the path conversation and Mido's completion flag still unset. This is not
a claim about Mido's visibility in either row; that still needs play.

The private read-back accepts a staged row folder as its only argument.
It verifies the row's pinned decoder and baseline hashes, copies the saves
before decoding, and records every autosave before the manual save with
hashes, write times and saved-state differences. The working-save mirror
is separate supporting data, not committed-save proof. An untouched staged
manual save or a good later manual save cannot establish an earlier
autosave's result. It reports path history, Mido's completion and blocker,
quest progression and prior rewards; visibility, audio, camera, control
and transient presentation remain hand observations.

These native/staging/boot results do not mark either hand row played.
The first-Field-owl row remains unbuilt and unplayed by the recorded
coverage decision. This evidence update changes the round record only;
the core cut is unchanged.

## Sources

- [Earlier story trace and played returns](r30-story-skips.md).
- [Native Mido functional tail](../../src/clawshot/patch/mido.py), retained
  rather than replaced.
- [Final composition](../../src/clawshot/patch/__init__.py) and
  [story transform](../../src/clawshot/patch/deku_tree_story.py).
- The maintainer-approved private plan, native caller/fade readouts,
  completed native comparison and packet receipts. The pinned private
  staged baselines were read only to confirm the handoff positions; no
  live seed or player profile was opened. No Longshot source was opened
  or copied.
