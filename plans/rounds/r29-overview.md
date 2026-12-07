# Round 29 — lineup

**Started:** 2026-12-07, from main after the [round 28](r28-overview.md) close (0.3.8 plus the round record).
**Goal:** Clawshot 0.3.9 with the fixes from the first long session on 0.3.8 and the Great Fairy text repair, and
the three held features carried forward to rows that can be played on Longshot 4.

Kareem played a new 0.3.8 seed on Longshot 4.0.0 on 6 December. What he reported is the first track below.

## Lineup

| Track | Branch | What it does for the player | Kareem's play |
|---|---|---|---|
| Small fixes | `r29/small-fixes` | The main page recovers by itself after a missed status request; Sheik's Hookshot line is right with free time travel; the Market Guard House Gold Skulltula no longer asks for a weapon; project and Discord links in the app; clearer wording when Longshot needs preparing; the tracker says why a shop shelf is closed; the bundled fairy notes match the evidence. Research only: Dampé's digging game. | About 3 minutes |
| Great Fairy text | `r29/fairy-text` | A Great Fairy with a shuffled reward no longer explains her original gift, and Hyrule Castle no longer shows the Spin Attack card. The method waits for Kareem's confirmation; the build is provisional until then. | About 10 minutes |
| Special shop shelves | `r29/shop-special` | Held work: a shop's special shelf sells a shuffled item once. Stays hidden until shops can hold arbitrary items. Also the shared tool that stages a play row on Longshot 4. | About 15 minutes |
| Trade items anywhere | `r29/trade-anywhere` | Held work: the adult trade items can be found anywhere and are picked from a quick-select strip. No public option yet. | About 15 minutes |
| Dungeon entrances | `r29/dungeon-entrances` | Held work: more dungeons join the entrance swap. Stays private until the whole paired set is done; the released option stays Forest and Fire only. | About 15 minutes |

Three read-only studies run beside the lineup and change no code: a fresh comparison with the other
randomizers, what Longshot 4's mod interface offers, and a plan for pots and crates as checks. Their reports are
local planning notes; what comes of them is decided with Kareem.

## Decisions at the start

- The lineup is the orchestrator's pick, at Kareem's word ("Handle it as you'd like ... the held tracks probably
  should come first").
- The Market Guard House rule change rests on Kareem's play of 6 December: the Skulltula left its crate, a pot
  thrown from the same room killed it, and he walked into the token.
- Kareem's earlier decisions stand: special shop shelves stay hidden until shops can hold arbitrary items
  (3 December); the wider dungeon set stays private until the full paired shuffle is done (4 December); trade
  items use his no-spoiler design.
- Headless checks still run on Longshot 3.2.0, where the control bridge works. Rows for Kareem's hands are staged
  on Longshot 4.0.0 (orchestrator's call, reversible).
- A held feature reaches a release only default-off, with output identical to 0.3.8 when it is off, after its
  rows are played.

## File ownership

| Track | Owns |
|---|---|
| Small fixes | `src/clawshot/ui/static/`, the Sheik lines in `patch/text.py`, `data/world/remake/child_gs_kills.toml`, the Play message in `pack/runtime.py`, the README and docs lines it corrects |
| Great Fairy text | The Great Fairy parts of `patch/gifts.py`, `patch/event_lines.py`, `patch/event_marks.toml`, their tests |
| Special shop shelves | The shop files of its held branch |
| Trade items anywhere | The trade selector, its assets, the trade parts of `patch/gifts.py`, their tests |
| Dungeon entrances | `data/dungeon_entrances.toml`, `generate/entrances.py`, `patch/entrances.py`, their tests |

Additive lines in shared files (a settings field, a settings entry, a composition line) need no request. Any
other edit to another track's file is asked for on the round thread first.

## Load rules

- Focused tests outside the lock: at most `-n 2` with one worker, one run per track, after a check that no game
  is running.
- Full gates, sweeps and seed batches: one at a time under the round lock, on the orchestrator's go. Synthetic
  `-n 8` with 4 workers, dump `-n 8` with 3 workers, sweeps 6 workers, decided per stage from a fresh process check.
- Agents never start the game. They write drivers, which the orchestrator runs headless while Kareem's game is
  closed.
- Every behaviour change is "built, not played" until Kareem plays it.
- Commits and merge commits carry the `Assisted-by` trailer.
