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
on a save after visiting Zelda while the forest was closed; its cause is
unknown. With the cut off, that conversation is unchanged. The website's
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
- 96 skip-OFF configurations combining the three forests with earlier tree,
  owl, bridge-farewell, courtyard and first-pull choices. The three synthetic
  EVFL byte strings equal the published main fast-start composition, not
  merely an assertion that a default is false.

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
- Focused synthetic/caller tests: **227 passed** with one pytest worker:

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

The 96 OFF cases compare the three affected synthetic EVFL byte strings
against the unchanged main fast-start composition. They do not establish
native whole-output identity. The three prepared native Mido delta cases,
native writer/event audits, seed build, packet preparation, staging, boot
and game play have **not** run and still require GO.

## Private hand rows — 14 minutes total

All rows use private copied profiles and saves, Longshot's
`skip_cinematics=false`, this option ON, the bridge-farewell skip OFF and
the Field-owl skip OFF. Use the game's one manual Save/Continue choice,
not invented numbered manual slots. Do not rewind any histories, quest
steps, inventory, clocks or NPC state.

| Row | Qualified natural starting state / forest | Minutes | Required observation |
|---|---|---:|---|
| Kept Mido | Child before the path conversation; first castle stage, first bridge farewell pending; closed | 5 | Brief covered handoff, no Mido/Saria/Navi path boxes; Mido's later position/talk works; first bridge farewell/reward and Field arrival work; save/Continue and re-entry do not repeat it. The owl is already seen, so this is not first-owl proof. |
| Early Zelda | Child before the path conversation after visiting Zelda; prior rewards retained; actual open composition | 4 | Report Mido's position before the trigger. Cut completes without a missing-actor wait, stray Saria or camera/sound/control fault. Later Mido talk works, rewards are unchanged, and Continue/re-entry causes no repeated conversation or reward. This is not a fresh open-forest playthrough. |
| First owl | Natural post-Gohma pre-path child save with bridge farewell and Field owl unseen, castle first stage; prefer closed_deku | 5 | Cut, first farewell, Field arrival and first owl work, with no rollback, duplicate reward or lost control. **Still needs a natural owl-unseen save or maintainer capture.** |

The two existing pre-path copies qualify the first two rows but both
already have the owl histories and Field-arrival record. A castle Step01
value alone does not qualify the third row. If no natural source can be
provided, first-owl runtime continuity remains unproved; no flag rewind is
an acceptable substitute. Drop older reward-regression repeats before
expanding the 14-minute budget. There is no schedule-repair OFF hand row,
because that change was explicitly declined.

## Sources

- [Earlier story trace and played returns](r30-story-skips.md).
- [Native Mido functional tail](../../src/clawshot/patch/mido.py), retained
  rather than replaced.
- [Final composition](../../src/clawshot/patch/__init__.py) and
  [story transform](../../src/clawshot/patch/deku_tree_story.py).
- The maintainer-approved private plan, native caller/fade readouts and
  copied-baseline qualification receipts. No saves or live seed files were
  opened for this implementation. No Longshot source was opened or copied.
