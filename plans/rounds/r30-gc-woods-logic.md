# Goron City child shortcut logic

## Evidence and decision

Kareem reported on 14 December 2026, Longshot 4.1.0, that the child Goron City-to-Lost Woods wall's Bomb Flowers are on the wall and cannot be picked up. A child Bracelet alone therefore does not establish this shortcut. The maintainer approved an age guard for the existing strength alternative, preserving the previously played adult carried-flower route. No runtime, item-pool, option/default, save, generated output or version changes are included.

The effective rule is in [adult_goron_city.toml](../../src/clawshot/data/world/remake/adult_goron_city.toml). Its filename is not an age restriction: [load_spec](../../src/clawshot/world/load.py) applies all remake override files to shared region/event names. The seed's copies-only child `Progressive_Strength_Upgrade` helper resolves to the native `Goron Bracelet` capability in [world.toml](../../src/clawshot/data/world/world.toml). Previously that unguarded strength alternative treated the child Bracelet alone as an opener, without usable explosives or a fire source.

The strength correction guards both progressive strength and the fixed Bracelet with adult age. Child usable bombs continue through [bombs.toml](../../src/clawshot/data/world/remake/bombs.toml), including the existing `bombs_without_bracelet` option. Din's Fire still needs magic; the ordinary Hammer capability remains adult-only.

## Played child-fire route

Kareem corrected the opener for owl row 30 on 14 December 2026, Longshot 4.1.0: he used a **lit Deku Stick**, not Din's Fire, to ignite the wall's Bomb Flowers and open the shortcut. The control row 31 opener was not reported. Child stick ignition is therefore **PLAYED** in the remake. The provisional child-fire guard was dropped; only the strength age guard from `37883023a655e3d51d5dd81e6bec2279cc92796f` is retained.

The `Goron City Child Fire` alternative is independent of strength: [goron_city.toml](../../src/clawshot/data/world/goron_city.toml) derives it either from Din's Fire in the city or from Sticks in Darunia's chamber. That shared child-fire event remains a valid opener. The regression starts with Sticks, Zelda's Lullaby and an ocarina, **without Bracelet, Bomb Bag or Din's Fire**, and reaches the shortcut through this production event.

| Age / capability, at the wall | Shortcut |
|---|---|
| Child, Bracelet only | Closed |
| Child, strength copy only, copies-only world | Closed |
| Child, bag only, native lift | Closed |
| Child, bag and native Bracelet | Open |
| Child, bag only, `bombs_without_bracelet` | Open |
| Child, Din's Fire without magic | Closed |
| Child, Din's Fire with magic | Open |
| Child, Hammer alone | Closed |
| Child, carried stick fire / chamber torch-fire event, no strength or explosives | Open |
| Adult, played Bracelet/strength flower route | Open |
| Adult, inherited child-fire event | Open |

## Tracker mirror check

At base `1a30b6f2`, [tracker_logic.toml](../../src/clawshot/data/tracker_logic.toml) contains save-cell/item and story mappings, not a separate `GC Woods Warp Open` rule. Its held Bracelet stock mapping remains correct and is not removed. [patch.logic_world](../../src/clawshot/patch/logic_world.py) prepares the canonical seed world for the tracker; [SeedLogic.search](../../src/clawshot/tracker/logic.py) consumes that world. Regression coverage feeds synthetic held Bracelet/bag save stocks through these real tracker seams. No duplicate mirror is introduced.

## Other adult-file audit

All 21 `adult_*.toml` override files were inspected for the same strength/fixed-Bracelet/flower helper issue. An adult filename alone never makes a rule adult-only. The other relevant age-global strength clauses are listed below; they are not automatically additional bugs and are not changed in this track.

| File / original line | Rule scope and disposition |
|---|---|
| `adult_death_mountain_trail.toml:3` | Explicit `is_adult`; no child strength leak. |
| `adult_dodongos_cavern.toml:11,16,21,26,31,41,46,51,56,66` | Shared `dc_bomb_flower` routes. Existing evidence explicitly retains ordinary child carried flowers and adds the played adult Low-lift capability. This GC wall report does not invalidate those different flowers. |
| `adult_fire_temple.toml:15` | Age-global strength plus keys and raw ranged-item alternatives. Candidate for separate child-entry/geometry audit; no new child reachability or native failure is established here. |
| `adult_forest_temple.toml:19` | Age-global strength, keys, and age-aware `can_use(Bow)`; ordinary child Bow use is not admitted. No global age promise is inferred for equip-swap settings. |
| `adult_shadow_temple.toml:132` | Age-global strength-or-Hookshot cube/token alternative. Candidate for separate child-entry/geometry audit; no native child cube-lift claim is made. |
| `adult_water_temple.toml:105,117` | Age-global strength, but both require age-aware usable Iron Boots (and the first also usable Bow/Longshot). Not the unconditional child Bracelet opener found in GC. |

The remaining 14 adult override files contain no strength/fixed-Bracelet/`dc_bomb_flower` branch of this form. This is a bounded audit of this leakage pattern, not an in-game certification of every adult-file rule.

**Follow-up only, outside this branch:** audit child entry and native geometry for the Fire Temple elevator-strength route and Shadow Temple falling-spikes cube/token route. No Fire/Shadow rule is changed here.

## Verification

Focused synthetic coverage uses production prepared copies-only worlds and the tracker. The fixture redirects Root's existing starting-age/Time-Travel gate to GC and isolates the GC exit fan-out, excluding the ordinary Field/Kokiri back route without admitting an unearned adult phase. It covers child negatives/real openers, the bomb-lift option, preserved adult alternatives, and the inherited child torch-fire branch separately. Existing played-adult Goron flower regressions are retained. No dump, seed generation, game run or gate lock is needed for this data-only logic correction.

Final played-stick verification after the source citation and no-Bracelet stick regression: `uv run --frozen --with pytest-xdist pytest -n 1 -q --tb=short tests/test_r30_gc_woods_logic.py tests/test_r22_goron_flowers.py`: **33 passed**. Scoped Ruff format/check passed. `CLAWSHOT_WORKERS=1`, dump variables unset, BelowNormal/windowless; the fresh player-game check reported zero. No full suite, dump tests, seed generation, game, or lock was run. The provisional fire-guard commit is not retained in this branch.
