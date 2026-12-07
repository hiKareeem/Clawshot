# Great Fairy reward explanations

## Decision and scope
**Provisional decision:** the orchestrator chose **A** on 7 December 2026; Kareem may overturn it when he reviews the options. The repair this round is approved; the method is not yet confirmed by Kareem. No new option or placement/logic change is introduced.

**Question for Kareem: confirm A, or choose B/C below?** B remains a localized talk substitution at the same isolated explanation branch, without changing the grant, gauge, recovery or farewell routing.

| Method | What the player sees | Failure risk | Build risk | Hand play |
|---|---|---|---|---|
| A — recommended, provisional | Correct item-get, preserved gauge/heal scene and farewell; no original-gift explanation or Spin Attack card | A wrong scene edge could strand the farewell or recovery | Small, guarded flow edit; no translated wording | 10 minutes, four families |
| B — alternative | Correct item-get, a short neutral fairy line, preserved recovery/farewell; no Spin Attack card | Unapproved wording or poor translations; scene timing still needs checking | Larger message edit across languages; explanation branch can be retained instead of removed | 10 minutes, four families |
| C — card only | Existing original-gift speech remains; no Spin Attack card | Still tells the player the shuffled reward has the native gift's effects | Smallest edit, but does not repair the reported speech | 3 minutes at Hyrule Castle |

No sister advice, unrelated tutorial, new wording or public option is in scope. No user-facing release line is written before method confirmation. This changes newly generated shuffled-fairy output, not existing saves or seeds.

## Starting evidence and plan

The branch starts at `53aee38f3be13646ad18c64f8e254c9c2d94694e` (0.3.8 and round records). The [round 28 record](r28-great-fairies.md#next-round) and [heart repair](r27-fairy-heal.md) are the baseline.

Read-only inspection of all six native scene flows confirms a material implementation detail: the obsolete explanation is a terminal talk branch inside the C16 parallel fork, not a sequential step whose `next` can be bypassed. Remove only that branch from its fork; keep its sibling animation branches and join. Hyrule Castle also requests the Spin Attack guide after its C15-01 grant; disconnect only that terminal request while retaining the inserted once-only source flag. The shared handover wrappers stay unchanged except for the existing heart repair.

Planned gift-writer touch points: new private `_fairy_presentation` helper and its first-grant call from `patch_flowchart`; no trade-item functions. Remove obsolete post-gift name-mark entries, retaining Wisdom's pre-gift name mark. Synthetic and focused dump tests cover six scenes, both heart kinds and ordinary rewards, preserved branches/joins, source flags, recovery and farewell, and unchanged unshuffled transforms.

## Flow families

| Fountain | Scene suffix | First grant / shared handover | Explanation talk / C16 fork |
|---|---|---|---|
| Hyrule Castle | Power | `Event141` / `GetInEvent_Demo_NotLookatObjectEntry` | `Event33` / `Event126` |
| Zora's Fountain | Frore | `Event174` / same ordinary entry | `Event31` / `Event126` |
| Desert Colossus | Nayru | `Event163` / same ordinary entry | `Event34` / `Event109` |
| Death Mountain summit | Din | `Event212` / `GetInEvent_GreatFairyDin` | `Event44` / `Event206` |
| Death Mountain Crater | Wisdom | `Event144` / `GetInEvent_GreatFairyWisdom` | `Event34` / `Event106` |
| Ganondorf's Castle | Courage | `Event144` / `GetInEvent_GreatFairyCourge` | `Event34` / `Event116` |

The ordinary family shares the exact callee entry, not scene bytes. Wisdom retains the double-magic gauge continuation, Courage the defense gauge continuation, and Din the `GreatFairy_HasNoMPOnDinDemo` branch and native gauge continuation. Each scene's C16 explanation fork and recovery/farewell remain independently traced; a shared wrapper is not evidence of scene equality. Native Power `Event35` calls `ActionGuide:OpenActionGuideSceenForce` with guide type 5 after its grant.

## Verification and acceptance

The provisional repair is built. No game has been started by this track. It remains **built, not played** until Kareem confirms the method and completes the Longshot 4 rows. Automated Longshot 3.2.0 visits, if run by the operator, are separate evidence and do not qualify Longshot 4 or human acceptance.

Focused checks after the final code/test edit, each using two pytest workers and one generator worker, BelowNormal priority, hidden windows and a fresh successful player-game process check:

- Synthetic/caller command: `uv run --with pytest-xdist pytest -n 2 tests/test_fairy_heal.py tests/test_event_lines.py tests/test_gifts.py tests/test_bags.py tests/test_event_models.py tests/test_gift_display.py tests/test_gifts_display.py` — **181 passed**.
- Dump command: `uv run --with pytest-xdist pytest -n 2 tests/test_gifts_dump.py::test_dump_six_fairy_heart_grants_and_outer_preloads tests/test_gifts_dump.py::test_dump_fairy_presentation_preserves_every_other_scene_operation tests/test_gifts_dump.py::test_dump_gift_shuffle_moves_great_fairies_through_their_new_flags tests/test_gifts_dump.py::test_dump_each_changed_flow_round_trips_and_differs_only_where_intended tests/test_event_lines_dump.py` — **9 passed**, using the supported read-only dump. Dump variables were unset for the synthetic run.
- `uv run ruff format --check` and `uv run ruff check`, each scoped to the four changed Python files — **passed**.
- Full synthetic suite, full dump gate and seed sweep — **not run**; no full-gate permission requested.

New coverage includes six shuffled scenes with each of an ordinary item, Container and Piece; six unmoved scene selections; four changed presentation contracts; retained pre-gift naming; and real-dump scene differences, untouched parallel siblings/joins, source setters, recovery/farewell and timeline equality. Existing heart-wrapper tests prove the native add/`CheckHeart` pair and unchanged shared continuations. The complete gift-flow intended-difference oracle passed too.

Initial synthetic failures printed a missing `Index` in the invented query; native query payloads confirmed the fixture omission. Initial dump comparison failures were printed and traced to other fountains' existing source-flag reads inside Din's shared advice flow; the oracle now includes those explicitly declared rules. No product behavior was changed to satisfy either assertion.
