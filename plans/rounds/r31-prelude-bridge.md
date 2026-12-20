# Round 31 - Zelda's escape from the town side

**Private, not played.** Leave Prelude of Light alone. If child Link reaches the raised drawbridge from town while Zelda is about to flee, the same scene should play once and leave him outside. This is separate from whether Link may walk out at night. No new setting, change to item placement or repair to an existing mod folder.

## Why

On 18 December 2026, Longshot 4.1.0, Kareem tried one child warp on 0.3.14 with the escape pending. Only Prelude ownership was added to a private library save. He reached the Temple, walked out of the Market and was stopped at the raised bridge, still blocked after reloading. The Field map starts **inside** the gate. Both the arrival autosave and his manual save were on that side. This was not a play of the change below.

Kareem approved trying the same escape from either side. His recollection, verbatim:

> I think the Zelda sequence has Link moved from the initial overlap to a specific point in the Field side, where Zelda and then Gannondorf come close and interact with him. I think that if we go B, that'll teleport link and solve the problem, no camera issues or anything.

**Reading, remake 1.1.1:** the landing is fixed, but the explicit move is **after** the movie. In `DoorOfTime_Escape`, Event13 waits for `Dm_HrlField_0060`. Fork 89 runs Event78 (lower the bridge) in parallel with Event34 then Event84. The latter sends `Player_Event` directly to (12, 148.1, 58.7), facing 0, on the Field side. No branch checks which way Link came in. Navi and the camera follow (187 and 81). That doesn't establish where Link appears in the movie, whether the request fires on load or whether the moat works afterwards.

## What changes

The [child Field change](../../src/clawshot/patch/market_bridge.py) extends the existing escape area toward town. Width, height, bridge, storm, story checks, camera, scene, moat and adult map stay as they were. The [ordinary escape](../03-game-data.md) still waits for Step03. [Later quest orders](../../src/clawshot/patch/door_stage.py) still use the existing send-off, quest and scene history checks. Refusing Prelude instead could take away the child's way back from the [Colossus or Crater](../../docs/logic.md).

### How far the box reaches

**Independent cross-check, not a new play.** On 8 December, the private round 29 roads runs walked out of Gerudo Valley into the Lost Woods on Longshot 3.2.0 (automated, child v5 and adult v6). The load receipts identify the child and adult Valley Static files. Comparing those files with the remake's originals shows unchanged `AiGroups` and unchanged entrance `Area` actors (child `17205933862324659416`, adult `7301190149428242998`). The request's destination changed, not the sensor. Like the escape sensor these are boxes with no shape override.

| Valley departure | Last sample without event | First sample with event | Distance from box centre at first event |
| --- | --- | --- | --- |
| Child | Frame 5063 | Frame 5128 | 14.68 m |
| Adult | Frame 3338 | Frame 3412 | 13.06 m |

The box scale is 12.67 × 5 × 14. If these were full spans, even its farthest corner would be only 9.77 m from its centre, independent of rotation. The child's recorded position moved from (77.20, 92.77, 28.49) to (78.01, 92.27, 30.75), about −15.97 to −13.54 along the box's local Z after undoing its rotation. The adult went from about −16.20 to −11.90. Both bracket −14, not −7. The event was followed by the map change. These samples support **half-extents**; they do not identify the exact contact frame, the player's collision radius or how a different event handles a load inside its box.

On that reading the first proposal would have reached Z 18.71–69.86, overlapping the way back into town and starting about 5 m too early outside. Instead keep the native Field face at Z 64.86 and move only the town face from 33.72 to 31.50. This leaves about 1.48 m before the return area ends at 30.02. Both the arrival (32.16) and blocked save (32.81) are inside the proposed box, not necessarily crossing its edge. The estimated top is Y 152.20, not the full-span estimate of 150.82. These are placement bounds, not measured escape contacts.

## Proof still needed

[Focused cases](../../tests/test_market_bridge.py) cover both positions, the unchanged outside edge, preservation of the rest of the file and refusal of changed inputs. The [floor heart check](../../tests/test_freestanding_dump.py) requires the child Field file, checks both faces by actor hash and restores only the two Z values alongside the heart edits before comparing the entire tree. The [shared placement check](../../tests/test_writer_pairs_dump.py) includes chests, loose items, rupees, tokens and Talon's prop. Written, not run.

Four separate private starts proposed on 4.1.0. Require the changed child Field file in each played log. Check for camera or collision trouble, a wrong landing, repeat scenes and a missing or repeated reward.

1. Leave town after Prelude (5 minutes). No escape in the Market. Let go as the Field loads, then walk straight forward if needed. Check one escape, outside control, both moat rewards once and no repeat on reload.
2. Load the unchanged blocked manual save cold (3). Stay still, then step forward if needed. Report which started the scene. Needing to back away and re-enter fails either row. Verify the outside reload separately.
3. Approach from the Field (3). Check the side of the road and the moat bank away from the bridge, then save on the centre line before the normal approach. Keep the pre-scene position to check for early firing. A distant save alone cannot settle the edge.
4. Return from the Colossus with Prelude as the only safe return song (4). Check the Temple landing and the trip through town as in the first row.
