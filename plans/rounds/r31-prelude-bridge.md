# Round 31 - Zelda's escape from the town side

**Private, not played.** Leave Prelude of Light alone. If child Link reaches the raised drawbridge from town while Zelda is about to flee, the same scene should play once and leave him outside. This is separate from whether Link may walk out at night. No new setting, change to item placement or repair to an existing mod folder.

## Why

On 18 December 2026, Longshot 4.1.0, Kareem tried one child warp on 0.3.14 with the escape pending. Only Prelude ownership was added to a private library save. He reached the Temple, walked out of the Market and was stopped at the raised bridge, still blocked after reloading. The Field map starts **inside** the gate. Both the arrival autosave and his manual save were on that side. This was not a play of the change below.

Kareem approved trying the same escape from either side. His recollection, verbatim:

> I think the Zelda sequence has Link moved from the initial overlap to a specific point in the Field side, where Zelda and then Gannondorf come close and interact with him. I think that if we go B, that'll teleport link and solve the problem, no camera issues or anything.

**Reading, remake 1.1.1:** the landing is fixed, but the explicit move is **after** the movie. In `DoorOfTime_Escape`, Event13 waits for `Dm_HrlField_0060`. Fork 89 runs Event78 (lower the bridge) in parallel with Event34 then Event84. The latter sends `Player_Event` directly to (12, 148.1, 58.7), facing 0, on the Field side. No branch checks which way Link came in. Navi and the camera follow (187 and 81). That doesn't establish where Link appears in the movie, whether the request fires on load or whether the moat works afterwards.

## What changes

The [child Field change](../../src/clawshot/patch/market_bridge.py) extends the existing escape area toward town. Using the box scale as full spans, the town face moves from Z 41.51 to 31.50, covering the Market exit at 32.16 and the blocked save at 32.81, short of the way back into town near 29.08. The Field face stays at 57.07. These are placement bounds, not measured contact. Width, height, bridge, storm, story checks, camera, scene, moat and adult map stay as they were. The [ordinary escape](../03-game-data.md) still waits for Step03. [Later quest orders](../../src/clawshot/patch/door_stage.py) still use the existing send-off, quest and scene history checks. Refusing Prelude instead could take away the child's way back from the [Colossus or Crater](../../docs/logic.md).

## Proof still needed

[Focused cases](../../tests/test_market_bridge.py) cover both positions, the unchanged outside edge, preservation of the rest of the file and refusal of changed inputs. The [shared placement check](../../tests/test_writer_pairs_dump.py) includes chests, loose items, rupees, tokens and Talon's prop. Written, not run.

Four separate private starts proposed on 4.1.0: repeat the warp and collect both moat rewards once (5 minutes), load the blocked save without moving Link first (3), approach normally from outside (3), and return from the Colossus with Prelude as the only way back to a safe area (4). Require the changed child Field file in each played log. Check for early or missed contact, camera or collision trouble, a wrong landing, repeat scenes and a missing or repeated reward. A passing fresh arrival would not by itself show that a save at the boards is rescued.
