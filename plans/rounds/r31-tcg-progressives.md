# Treasure Chest Game: progressive first prize

## Scope and decisions

This track is stacked on first-prize head `fbe6c84f4f70cb20e0de646275de5a67201eb039`. That first-prize branch remains independently releasable with its upgrade holds; it does not depend on this lift. The [first-prize record](r31-tcg-first-prize.md) describes that frozen scope and its Boomerang play, not this expanded palette.

On 18 December 2026, Kareem chose to wait for the lift rather than release 0.3.15 with the progressive limit: **“Yeah let's hold for the lift, I can play more rows tonight or in the morning, it's fine.”** On differing mechanisms: **“If Bomb Bag and magic are different, add one of the third type, just to prove it.”** The maintainer accepted planning all five code-derived shapes; Kareem chooses which rows to play. No progressive TCG receipt is played yet.

Only the eight raw progressive sets are released at the first prize. The first-prize identity, Lens/child/night logic, native 10-rupee fee, room boxes/keys, later red-rupee prize, preview and owner line are unchanged. All ten held key/map/compass/jail types remain held, including both special key-ring types. No new setting, version bump or runtime change.

## Existing binding, not another delivery pipeline

`chest_openings.source_for` already returns the kept minigame event. `patch/progressive.changes` loads its source flow and creates an entry-time snapshot with fixed-tier leaves. The existing key compiler clones the kept lifecycle and its shared big-chest/pouch calls, preserving the native winning/ending actions and original registrations. Every native minigame actor was read as global, not entry-scoped.

The source-local raw-family exclusion is removed from `treasure_game.py` and `generate/prepare.py`. The targeted-type ceiling is not changed. This broadens candidate destinations and can change a seed's placements globally through fill order; it is not a one-placement-only or output-byte-identity promise.

The public pipeline remains progressive binding → bag guards → keep-Time receipt. The Player-managed model pass is still private `dev_strength_models`, off by default. It is tested separately, not promoted. Public rising models may remain the base-family model; the selected reward text and saved inventory are the acquisition contract, as in the ordinary-chest play record.

No extra actor pack input or new resource declaration is expected. The existing neutral Bomb Bag carrier, canonical payloads and event-registry writer are reused.

## Mechanisms and ordinary-chest evidence

The five shapes are not five wholly different receipt engines: all end at the same positive pouch grant. They differ in the decisions or companions surrounding it. Bow/Slingshot have the same mandatory-base predicate as Strength **plus** a real ammo-bag grant/guard; Strength has no such companion. Those are kept separate rather than compressed to meet a row count.

| Delivery shape | Sets | Distinguishing code | Ordinary-chest play, with limits | New TCG representative |
|---|---|---|---|---|
| Capacity first | Magic | `patch/progressive.py:108–116` reads saved `MPMax` before meter-history tiers | [Round 14 remaining-tops](r14-progressive.md#native-gate-admission-correction): Double Magic, saved 240→480, played 13 November. Longshot rc.2 packet is recorded; that version is not restated in the hand-result paragraph. The capacity-without-meter-history adversarial state is **built only**. | Magic, MP240 with both meter histories absent |
| Neutral content before selection | Bomb Bag | `progressive_carriers.py`; source snapshot must not see a canonical Small Bag acquired from loading the chest content | [Round 30 First bag, models off/on and Second bag, models on](r30-bomb-bag-tier.md#hand-results--played-pass): Longshot **4.1.0**, 20/20/30 capacities. The public first-bag control is directly played; 30→40 on this repair is hand-unplayed. | First Bomb Bag from a no-bag start |
| Child base before adult tiers | Strength | `patch/progressive.py:118–126` forces the missing Bracelet even when adult gauntlets are owned | [Round 14 remaining-tops](r14-progressive.md#native-gate-admission-correction): Golden Gauntlets, lower tiers retained, Longshot rc.2 packet (play paragraph does not repeat version). Exact missing-Bracelet/Silver-owned shape is **built only**; [Round 14 facts](r14-progressive.md#feasibility-first--verdict-posted-before-pool-implementation) separately cite the played child/adult ownership distinction. | Bracelet with Silver Gauntlets already owned |
| Weapon first, with ammo-bag companion | Bow/quiver; Slingshot/bullet bag | Same mandatory-base predicate, then `patch/bags.py:55–61,130–174` checks all bag tiers before giving a missing Small Bag | [Round 14 remaining-tops](r14-progressive.md#native-gate-admission-correction): Quiver50 and Bullet Bag50, lower tiers retained, Longshot rc.2 packet (not repeated in play paragraph). Exact no-weapon/larger-bag preservation case is **built only**. | Slingshot with a larger bullet bag already owned |
| Highest owned, capped | Hookshot; scale; wallet | `patch/progressive.py:96–107`; no MP override, neutral carrier, mandatory base or ammo companion | [Round 14 Mido chests](r14-progressive.md#played-bundle-failure-merge-held): Hookshot→Longshot and Silver→Golden Scale saved; [remaining-tops](r14-progressive.md#native-gate-admission-correction): Giant Wallet, lower tier retained. Those hand checks ran on Longshot per [the round outcome](r14-overview.md#after-round-14); rc.2 is the recorded packet version, not a new reading of their played logs. | Longshot with Hookshot owned |

The historical rows are not a claim that all sets were replayed with today's compiler or on 4.1.0. The [current ordinary-chest native matrix](r30-bomb-bag-tier.md#native-verification--passed) covers 184 written roots in each model mode but is automated, not another play.

## Proposed hand rows — not yet built or played

All five use private child Market/lobby starts, night, Lens and 240 MP, 99 rupees, first prize not won and all twelve game boxes closed. No orphan button/shortcut is allowed. Private edited starts list every typed edit; no real save is altered. Each row is about **6 minutes**, **30 minutes total** if all are chosen. They use the public path, model experiment off, on Longshot 4.1.0/game 1.1.1. Native room choices and the paid entry remain intact.

| Row | Start state beyond the common start | What the player must see | What it proves | What still rests on analogy |
|---|---|---|---|---|
| TCG-MAGIC, 6m | MPMax240, both meter stocks/history absent; Lens remains usable | Follow Lens choices; correct Double Magic get, owned double meter and 480 saved capacity after Save/Continue; no Heart Piece | Capacity-first override with no canonical meter-history flag, common minigame handoff and persistence | First-meter birth at MP0 is out of logic here and unplayed; it certifies no other family |
| TCG-BOMB, 6m | All three canonical Bomb Bags absent; bomb ammo zero; neutral carrier is not an owned bag | First bag card; “Carry up to 20”, not 30; Small owned, Medium/Large absent, retained after Continue | Carrier does not pre-own Small before the entry snapshot; literal first-tier receipt | Higher Bomb Bag receipts at this source remain analogy with the same fixed binding and ordinary-chest evidence |
| TCG-STRENGTH, 6m | Child Bracelet absent; Silver Gauntlets owned; Gold absent | Bracelet card and child Bracelet owned; Silver still owned after Continue | Missing child base wins over higher adult ownership, without an ammo companion | Later Silver/Gold receipts at this source remain analogy |
| TCG-SLING, 6m | Slingshot absent; Large Bullet Bag owned; no Small/Medium bag; seed ammo available | Slingshot card, usable child weapon, 50-capacity bag preserved and no Small Bag downgrade; Save/Continue retains it | Mandatory weapon-first selection and existing-capacity guard on the minigame receipt | Bow/quiver uses the same parameterized predicate and bag helper; a missing-bag Small companion is statically covered, not this row's played state |
| TCG-PLAIN, 6m | Hookshot owned; Longshot absent | Longshot get and ownership, Hookshot retained, Save/Continue; adult-only use unchanged | Plain next-tier selection through this source | Scale/wallet payload effects, first/capped states and adult Longshot use are not played by this row |

Start checklist: inspect Items and both RB sorts/buttons, stop on any unexpected ownership or unowned assignment; Save even when clean. Pay 10, use the Lens briefly to choose the key chest in each room, then open the first prize. The preview/owner can still say Piece of Heart. Report the actual get text and owned tier, finish the owner's dialogue, Save, Continue and check retention, then Save again. Stop at the row cap rather than rush. A time-gated repeat refusal is report-only; no clock change or forced repeat.

The representative choices cannot certify all eight sets individually. One row per shape gives evidence for the differing source mechanisms; the exact analogy limits are listed, not hidden. No row is to be silently dropped to meet three. If hand time must shrink, request Kareem's choice; dropping a shape leaves that shape unplayed.

## Proof scope

- Public source policy admits all eight raw sets and continues to reject every targeted type and forced key ring. Existing destination and pool rules, source identity and tier screens remain in force.
- Invented flowcharts pass through the real serialized kept-event progressive compiler, shared bag and keep-Time finalizers, and optionally the separate private model compiler. Each ownership subset, capped case, MP-first state, mandatory base, missing/higher companion bag and delayed unrelated grant is exercised.
- Executed synthetic branches assert grant before native win/cleanup. The native reader remains a reachability union, **not** a stock-commit or grant-before-clear dominance proof.
- Original source events/registrations, native repeat and room/loss handlers, unrequested source bytes and ordinary progressive callers are protected. Request ordering is deterministic. Tracker first-win collection is checked with all eight family rewards, independently of misleading inventory/chest-open flags.
- The maintainer's native file compiles the real first-prize source for each family, validates the final fixed payload/receipt flags for ownership subsets, checks source registrations, source-prefix preservation and an inverse of only the first actor's content/event fields. The optional model pass has a separate native witness. No native case is run by this track.
- The Market Banc chest footprint and its Door composition supplement are separable from the lift. The minigame flow's progressive/model owners and the existing native flow-pair recipe explicitly exercise that new source.

## Verification and release status

Focused synthetic verification passed **241 tests**: 52 source-execution/admission cases, 98 first-prize cases, 9 writer-factory audit cases, 17 progressive-event cases and 65 progressive-model cases. The final run used two workers, one internal worker, BelowNormal/windowless after a successful no-game query, with dump variables unset. Ruff formatting and lint passed for all eight changed Python files. No production compiler repair was required.

The nine new native cases are written, not run. No native tier, seed build, packet build, staging, boot or game has been run for this lift. The five proposed rows have not been prepared or played. 0.3.15 waits for the accepted lift and Kareem's selected hand checks; this record does not admit an unplayed shape by implication.
