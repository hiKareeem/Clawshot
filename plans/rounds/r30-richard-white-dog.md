# Richard: any white dog for the first reward

## Scope

Based on main `1a30b6f28d47d2cf33ebda06e4227f2cdc47f91a`.
Kareem explicitly confirmed: **always on, no setting**, as implemented in
`70042db914e92e9e825c15ad62eb6fc96dcffec7`. Review passed with zero blockers
and zero should-fix findings.

The first completion accepts a following white dog. Brown dogs still
receive the native refusal. Canonical Richard and his repeat rewards
keep their original paths. No saved field, pool change or logic
relaxation is added.

The separate story-gates branch handles when the owner and dogs appear.
This branch does not open the mountain gate or change night schedules.

## Receipt and binding

The native owner dispatches following strays through
`EventQueryGameDataCheckStrayDogTakenAway`. Only its three white cases
enter the new return helper. Their existing typed actor/instance arguments
are retained; neither the closest white dog nor a placement hash is used
as a substitute for the current follower.

Before the first reward, the bound dog participates in the event and runs
the native `EventStrayDogSetTakenAwayDisableAll` action. The helper reuses
the argument-bound stray warp, player placement and dog camera, followed
by the existing success announcement and the finalized first reward.
It copies the current reward after the other writers, so a shuffled
assignment is not replaced with the vanilla item.

Only live presentation and receipt nodes are copied. Native Richard-only
schedule selection, movement and rejection dialogue are not applied to a
white stray. Completion retains the native first-reward marker, quest
Complete, go-home, random-appearance cleanup, thank-you, found-time and
revival writes. The white dog is not enabled to follow again by the helper.

An already completed quest returns through the original wrong-stray path;
it cannot claim the first reward again. All original nodes and actors stay
unchanged except the three white calls' target entry names.

## Evidence and limits

Native input: `Event/EventFlow/SubEvent_FindRichard.bfevfl.zs`.
The existing working-set event pattern already includes this file; no
new resource entry is needed. The native Talk root already declares the
reward and camera flows; the Near root does not enter this branch.
The new local entry declares its own direct calls.

At initial verification, the native following query and typed actor
arguments were the available identity contract; the exact relationship to
unsaved `Dog_CurrentBringAlong` and the stop action's internal clearing
behavior remained unproven. The played result below now identifies an
accepted ordinary white dog. No UInt64 encoding is assumed or written,
and release is covered by Kareem's later hand report below.

After the final code edit, scoped Ruff lint and format checks passed for
all six changed Python files. The bounded core run (`pytest -n 1`) passed
**93 tests**, with **6 native cases skipped**, in 3.95 seconds and exit 0.
It includes the 16 new Richard cases, gift composition, producer registry
and event-registration regressions.

The wider caller run produced a completed JUnit report with **573 named
tests passed, 6 skipped, no failures or errors**. Its 60-second tool
wrapper expired before the 68.47-second pytest completion, so its process
exit code was not retained. No process remained; the core files were
then checked with the bounded command above. The wider run was not
repeated.

All checks used `CLAWSHOT_WORKERS=1`, BelowNormal priority and windowless
execution, with all three dump variables unset. Those checks performed no
native test, seed or compiled build,
staging, game or launcher run. Later private-packet and hand evidence is
recorded separately below.

## Initial hand-row outline

Three minutes, on a naturally uncompleted child quest at night, with the
owner available under the packet's applicable story-gate behavior:

1. Bring a brown dog: native refusal, no reward or completion.
2. Bring an ordinary white dog rather than canonical Richard. The actual
   follower must be the dog shown and placed by the return scene. Receive
   the assigned first reward once, then walk away: it must stop following.
3. Recruit a white dog again and return: native refusal, no duplicate
   first reward. Canonical Richard's 72-hour repeat is not timed here.

No clock, health, quest, inventory or follower-state save edits are part
of this row. Native-only and shuffled-reward variants need separate
uncompleted baselines if both are played; neither result is claimed here.

## Played ordinary-white receipt — Longshot 4.1.0

Kareem played the private diagnostic variant of reviewed code
`70042db914e92e9e825c15ad62eb6fc96dcffec7`. The private packet adds
three case-specific saved Bools only; none enters the shipping patch.
Its staged and active mod inventories matched the instrumented packet.
Only read-only, hash-stable copies of the played saves were analyzed.

Kareem reported:

> Great, accepted the white dog from the entrance road, the other three
> are in the south, west and north alleys on the west side of town.
> The heart piece icon is where she stands, accepted by game.

Both copied autosave and manual save contain diagnostic values
White01 = 0, White02 = 0, White03 = 1, quest Complete and the native
first-reward marker true. The wallet is 128, from the staged 78:
the assigned Purple Rupee was received, consistent with one 50-rupee
reward. The reported heart-piece icon is not evidence of a heart-piece
grant.

White03 uniquely records native selector case 10 and the typed binding
`Animal_Dog_White` / `Stray_White_03`, placement Hash
`56045248516171561`. Its native route lies on the Market entrance road
beside `Market_Entrance`, matching the dog Kareem described. It is not
the native `Animal_Dog_Richard_01` actor. Thus **ordinary-white acceptance
and the assigned first receipt are PLAYED PASS**, not merely a replay
of canonical Richard's success path.

Kareem's follow-up hand report:

- Brown-dog refusal: **PLAYED PASS**.
- Accepted dog stops following: **PLAYED PASS**.
- Second-white refusal: **not reachable in play: she leaves and dogs can no longer be picked up**.

The other two ordinary white cases, canonical Richard and his 72-hour
repeat remain hand-unplayed in this packet.

No matching row-specific runtime `mods:` load line was retained in this
read-back; the shared runtime log already belonged to another row.
The private saved diagnostic proves execution of its accepted-white
branch, but is not presented as that missing log artifact.

This update records Kareem's play and save interpretation only. No new
product code, test, build, staging, lock, launcher or game run was made.
