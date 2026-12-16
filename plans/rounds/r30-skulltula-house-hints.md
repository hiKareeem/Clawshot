# Round 30: House of Skulltula reward previews

Kareem verified that all five cursed sons can be spoken to on the first visit at zero tokens. He asked that
each tell the player his own reward. The maintainer put the first 100-token reward alongside Dad's next
reward and confirmed that the existing freed-son previews should remain unchanged. Base: `1a30b6f2`.

## Who previews what

Game 1.1.1. The child and both adult Kakariko placements share
`KakarikoVillage_Common_Level_GatheringTokenGold_01_18ce.logic.module.ainb`. Node 12 reads token stock;
the comparators below create a cursed actor below its threshold and the corresponding human at or above it,
independently of Dad's claims. The speakers' numbers run **backwards** from the order of the rewards.

| Cursed son (`Npc_SkullChild_`) | Compare / ≥ nodes | Human (`Npc_Hylia_`) | Tokens | Dad's `NextGoal` event / `Talk_` label |
|---|---|---|---:|---|
| Fifth, 005 | 14 / 16 | 029 | 10 | 342 / 28 |
| Fourth, 004 | 17 / 18 | 028 | 20 | 335 / 23 |
| Third, 003 | 19 / 20 | 027 | 30 | 330 / 24 |
| Second, 002 | 21 / 22 | 026 | 40 | 336 / 25 |
| First, 001 | 23 / 24 | 025 | 50 | 337 / 26 |

Only the cursed son's `Talk_00` changes. `Mask_05` and the 31 existing freed-son edits are untouched.
The 10-token son's existing explanation after claiming 10 and before claiming 30 can still name both items.
There is no child for 100. `GatheringTokenGold:NextGoal` checks the five `GetReward` flags, not how often
Link has asked. At 0–9, `SkullDad_Choice` E83/E228 saves the one-time introduction/menu flag. The **second**
ordinary conversation takes E84 → E340 → `NextGoal`. No need to exhaust the hunting tips. At 10–49 Dad pays
outstanding tiers in order and can give the next target in the same talk. After 50, `Talk_27`, `Talk_201` and
`Talk_202` cover the final target, last-child and recent-talk paths. These name 100 once, not twice.

Only admitted tiers with NPC shuffle (including expanded Gift) get the new previews, even when the item
is junk or matches vanilla. Review caught a distinction in partial CS1 settings: an eligible gift need not
be shuffled. Song, Boss or Cutscene without NPC retains the original 10–50 Dad and freed-son text, with
no new cursed-son or 100 preview. The synthetic comparison covers both active and inactive settings.
Gift already shuffles the first 100 reward (E215); the 100-token setting only permits progression there.
The repeat Gold Rupee (E471), quest completion, actor logic, EVFL, placements and settings are unchanged.
English names and highlights use the existing pouch and custom-item writers in all 16 languages. Each new
message uses at most two 40-cell rows per page. Two short rewards fit on one page; longer ones stay in the
same message with a page break between rewards. Keep speaker style, not ruby for replaced Japanese words.

## Verification and hand row

Synthetic tests cover the five pairs, all Dad routes, single-tier and absent selections, short and long names,
colour resets, unrelated dialogue and composition with other message writers. The dump tests additionally
check the original language archives; these and play are separate from the focused synthetic checks.

The early status and checklists below predate the [played results](#played-results).

**Two minutes, Longshot 4.1.0, game 1.1.1, not yet played on this branch.** Use a private Gift-shuffled build,
100-token progression allowed, six distinct recognizable rewards, a fresh zero-token child save at the House,
no mask and no prior Dad conversation. Keep the six expected names from that build for the checker.

1. **0:00–1:15:** talk to Fifth, Fourth, Third, Second and First Son. Each names only his own 10/20/30/40/50
   reward respectively. Check the speaker, coloured item, line ends and ability to dismiss each box.
2. **1:15–2:00:** talk to the Cursed Rich Man, leave the introductory menu, then talk again. The same message
   must show the Fifth Son's 10 reward and the distinct 100 reward, both highlighted. Advance any pages;
   no clipping, colour bleed or grant. Confirm zero tokens and the runtime `mods:` load for the active
   `Mals/<language>.Product.110.sarc.zs` from this build.

## Played results

**15 December 2026 · Longshot 4.1.0 · House of Skulltula at zero tokens**
(`ea31bf3fab5b43cb3d1f8a18563b6720363d0818`). Kareem passed the reward-preview check:
“Perfect, this is so much better.” It covered the five cursed sons' own rewards from 10 through
50 tokens and the father's next reward and 100-token reward after the introduction.

This was a check of the conversations before collecting any tokens, not a transcript of each line.
It did not test collecting the rewards, the father's later prompts, repeat payouts, reloading or
every language.
