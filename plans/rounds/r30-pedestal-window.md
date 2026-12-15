# Pedestal reward naming after the silent receipt

## Decision and scope

Kareem requested that a silently credited pedestal item be named rather than forcing a
search through the inventory. This fixes the existing shuffled Master Sword Pedestal
on main, independently of the optional short-first-pull sequence. The selected approach
appends an explicitly attributed receipt to Rauru's existing acquisition message; it does
not add a new dialog action, move an item grant or create another receipt state.

The [sword play record](r19-sword.md#2026-11-20-played-failure-and-native-handoff-repair)
explains the temporary silent fallback: inserting a normal grant/get at the white-faded
boot froze before adulthood. That boundary stays unchanged. Native ownership, equipment,
age, all three map reservations, Rauru's separate reward and the story tail stay intact.

## Construction

The compiler consumes effective sources after sword/reward/model edits and before the
short-first-pull compiler. It validates the native first/repeat gate, captured ownership
timing and unconditional Rauru boot envelope. A changed/missing Rauru path or a source
without its qualified acquisition text is refused before output, not silently ignored.
The current Rauru palette remains the nine native stones/medallions.

Only Rauru's call uses a specialized closure of the existing GetPouchContent entry. Its
verbs, branches, arguments, grant and dialog waits are copied unchanged; only the
source-local acquisition message ID differs. The original shared get entries/messages
remain unchanged for every other source. The added text first retains the native Rauru
reward message, then names the other item separately as also received from the Pedestal
of Time. The existing localized item-name/declined-form renderer supplies the name.
Our source-attribution headings cover all 16 archives; each added page has at most two
40-cell rows. No item name is truncated. Longer names paginate inside the existing box.
There is no line for a vanilla Master Sword at the pedestal.

The first-pull successor accepts this qualified source-local get entry and preserves it
when copying Rauru's effective call. No source/grant is replaced with a raw canonical get.
The pedestal fix itself depends on no short-pull module or setting and can ship alone.

## Configuration and persistence boundary

| Case | Treatment |
|---|---|
| Full native pull, native Rauru reward | Same native Rauru get receives the source-local text. |
| Full native pull, shuffled Rauru reward | Read the effective reward call, retain its own item and Notes target. |
| Short first pull | Compile this receipt first; the handoff copies the qualified call without another UI wait or grant. Reversed order is refused. |
| Free time travel | It changes pedestal/Sheik admission placements, not this native first-pull grant/get envelope. Both settings values are tested; native seed policy still requires it for sword shuffle. |
| Vanilla Master Sword at the pedestal | Return no transforms and read no resources. |
| Child-only pedestal item | Credit remains before the age change, without arbitrary direct equip; the later text names that item separately. |
| Rauru history already true before a pending native Rauru get | The qualified ordinary acquisition message does not depend on a first-time caption; it still names the credited item. |
| Repeat pull after the first source is consumed | Native first-pull history chooses repeat travel, which has no pedestal grant or added receipt. |
| Adult-start request | There is no adult-start native seed option in this base; unsupported fast-start input is refused by generation validation. No imaginary supported adult-start path is claimed. |
| Missing/bypassed Rauru boot, non-qualified reward/get or changed compilation source | Refuse loudly. No invisible credit is accepted as the presentation result. |

No saved key or pending latch is introduced. Synthetic replay resumes the same native
Rauru entry with serialized item/history values and checks no second pedestal grant;
a completed first pull still selects unchanged repeat travel. This is not proof of the
runtime's cold-load dispatcher. The short-pull notice and repeat travel now have the
played evidence below. A cold quit between ownership and presentation and the full
native 0/7/8 profiles remain **owed**. The played packet's selected receipt path and
16 locale archives were qualified before staging; this does not replace those full
native profiles or the pending current-base whole-tree comparison.

## Verification and handoff

Focused synthetic execution, locale/envelope/refusal cases, actual short-pull compiler
composition and common-writer sizing are the no-game checks. Native marked cases and
both native writer profiles are provided but are not run while the game is open. The
three-minute hand recipe is separate and must use a newly built receipt-enabled packet;
an old silent packet cannot certify this change. No game, staging, seed build or gate
is part of the implementation turn.

The initial implementation's focused synthetic execution passed **259 distinct cases**:
33 receipt cases, nine writer-audit cases, two all-writer/all-language composition
cases, one real short-pull compiler composition case, and 214 existing sword/settings/
registration/key-binding/app-schema callers. The caller checks were split into 64 and
150 cases, each below two minutes. Scoped Ruff format and lint passed. Native marked cases, real writer profiles,
seed builds, output-tree parity, staging and gameplay were **not run**.

The first hand row budgets three minutes for the combined short-pull source, two distinct
names, owned-but-not-equipped child shield, native control and a completed-pull reload.
It does not pretend to cover a cold quit in the pre-Rauru gap or the full native movie;
those remain explicit runtime acceptance items rather than a claimed synthetic pass.

## Selected-path admission repair

A message on some other get arm is not a receipt for this source. Admission now
measures Rauru's actual `Shine_Get_C18` entry and the selected reward's interprocedural
get path, not a union of all reachable message sites. Every terminating selected get
path must contain exactly one waited acquisition receipt and one reward add, both
before and after cloning. The source cut must call its effective grant exactly once.
Fork arms are summed and joined; switch alternatives and implicit returns remain
separate outcomes. Cycles, opaque calls, changed targets and unqualified return
dispatches refuse. An orphan intact `Event48` is not evidence that the cut runs it.

The [native ocarina study](r11-ocarina.md) records the actor-result
binding: Fire Stone selects 7, Water Stone 8, the other seven sage rewards 0.
Read-only current EVFL inspection confirms the matching OpenGetWindow dispatch.
The two stone entries each call DefaultGetMessage first; their other-stone history
queries choose supplemental story text, not another generic acquisition message.
This is **decoded routing evidence**, not a native execution of the corrected compiler.
Three marked native cases cover default/Fire/Water and remain **not run**.

The authored fixture now models 0/7/8 and both stone-history tails. New cases exercise
all nine rewards, no-get/double-get/unwaited/history alternatives, dead and bypassed
source cuts, and parallel cut semantics. The selected-path/locale/writer/review controls
passed **90 cases**. The actual first-pull compiler and both native/moved Rauru ×
shuffled/vanilla pedestal integration controls passed **five cases**. The required
qualified-entry admission is owned by the first-pull successor, not
implemented as a raw-get fallback here. Actual cold-load dispatch is still unplayed.

Final corrected-head verification: **309 distinct synthetic cases passed**: the 90
selected-path/locale/writer/review cases, five real compiler integration cases and
214 existing sword/settings/registration/key-binding/app-schema callers (64 and 150
in separate bounded commands). Final scoped Ruff checks passed. All used one worker.
These are implementation-freeze counts: native cases/profiles, real output comparisons,
builds and gameplay were unrun then. Subsequent packet and played evidence follows.

## Played notice and repeat pull — Longshot 4.1.0

**PLAYED PASS — Kareem, 15 December 2026, Skip cinematics off.** The controlled
packet combined the notice and short-first-pull changes at source
`40d6aeede6eba5043b9f82914ff9bbdfc4e7759a`, tree
`d517c6b0189485b38a7219f68a229cccbeeb2749`. Before play, its actual written
selected path qualified with one receipt and one reward add, all 16 locale archives
qualified, and the original baseline's ownership/get flags were false.

The English screenshots show the separate sage reward first, followed by the
source-attributed pedestal notice. The latter fits two centred lines without clipping.
Kareem reported: "Great, no issues aside from Link standing with his back turned lmao,
messages are good, everything else skipped".

Read-only copies of both the automatic and manual saves contain the assigned child-only
shield owned with stock one, but not equipped; both era shield selectors retain the
previously owned shield. The separate sage reward has stock one and its native get flag
set. The assigned pedestal item's standalone get flag remains false, as expected for the
unchanged atomic no-get receipt; naming it in the sage message does not run another grant.
Master Sword and Prelude ownership remain false, and all six first-pull histories are
set. This proves the relevant state was written to both saves, not by itself a cold reload
or a historical no-duplicate-grant test.

Kareem subsequently clarified: "No worries about the back-turn. I saved and continued I
thought, went to child and back, no repeat."

- **Child return and second adult pull: PLAYED PASS**, with no repeated reward or message.
- **Save/Continue: reported, not certain.** His "I thought" is retained as uncertainty;
  the decoded saves establish the saved state, not independent observation of Continue.
- **Back-facing pose: ACCEPTED as is, closed.** Earlier first-pull play already showed
  the same standing, back-facing presentation without the pedestal notice. The native-reward
  short-pull helper and notice helper both omit cinematic pose/camera actions. The inspected
  native alternatives depend on movie bindings or scene anchors, not a qualified single
  unchanged command for this helper. No cosmetic fix was made.

**Still owed, unchanged:** a cold quit after the atomic pedestal grant but before
Rauru's text, and the full native 0/7/8 profiles. The short-pull English play does not
certify an uninterrupted native first-pull movie, every reward arm or the other
15 locales in game. The saved-state read and this documentation update ran no pytest,
seed build, staging, game or gate lock.
