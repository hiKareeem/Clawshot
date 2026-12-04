# Release 0.3.4 documentation alignment

## Scope

Documentation only, based on candidate `34596dde8046f2d0c4e4912d879a41a03d2378b0` against
[v0.3.3](https://github.com/hiKareeem/Clawshot/releases/tag/v0.3.3). No version, product code, help strings,
tests, settings, item pools, runtime files or resource-list changes.

## Evidence and decisions

- Release evidence distinguishes human play, source/file evaluation and still-pending checks. Exact source
  heads `1c00380` and `ea94ce9` are candidate ancestors; the separate private pickup-packet head is not.
  [Current pickup receipts](../world-pickups.md#played-rows) now accompany README's historical integration links.
- The [crater record](r26-crater-exits.md#3-december-follow-up--the-summit-side-hammer-descent-needs-the-goron-tunic-claude)
  records Kareem's after-break crossing confirmation and no-Tunic heat report. The Tunic condition is Claude's
  conservative logic decision, not Kareem ruling it physically mandatory. A Tunic-worn seed replay, one-hit-KO
  protection and bean exits remain unplayed. The earlier Hover-not-counted issue was already removed in the
  candidate; the new README wording preserves the separate Bolero arrival guard.
- Defaults shuffle chests only; Recommended also shuffles boss hearts, which can now hold Boomerang or Hammer.
  Floor Heart Pieces and rupee spots remain off in both presets. Checked against `app/presets.toml`,
  `data/settings.toml`, `data/world_pickups.toml`, `pickup_builder.items_for` and `drops.floor_items` under
  `src/clawshot/`.
- The trailing Rupee section in `docs/logic.md` still described the older native-only restriction and refused
  all script-bound sources, contradicting its full-palette section and the played Lake letter replacements.
  Corrected against `rupees._check_actor`, `qualify`, `changes`, `ceiling` and `seed_setup`; unaudited bindings
  refuse, while the audited letter pair is supported. Family admission is not every-pair play proof.
- Review S3: narrowed the fanfare observations to WP-G1 (no standard Large get) and Impa WP-L1 (unchanged
  unshuffled lesson). Existing farewell-skip and instrument-stock rules remain; no general scene promise
  attributed to BBender. Only the dated maintainer note in the pickup record changed, not contributor text.
- Review S4: removed drafting leftovers from the [Big Poe report](r27-big-poe-lines.md), retained its inventory,
  used symbol references and narrowed fingerprint integrity to marked raw text, not control tags or message
  bytes. Recorded Claude's 57 synthetic / 5 every-language dump passes on the fix head and production CLI
  success on the gate head against main's refusal. These are reported prior checks, not new runs by this track.
  The fix remains not played. Player docs explain the affected settings, no-written-seed failure and count-5
  workaround on 0.3.3. README has no separate recent-fixes section; no unplayed fix was inserted under its
  in-game-check heading.
- All surviving stale-play scan hits remain bounded unplayed checks: trial counts 3–5, Light Arrows story,
  rupee routes, memory-game Heart Piece control, other scene replacements, adult-Fairy responses and
  wrong-age item-bar expectations. No play results from unmerged work are claimed here.

## Verification

The final `uv run ruff format --check` result is recorded in this documentation commit's message.

No pytest, collection, lint, seed build, boot or UI launch was run by this track. No tests were added;
no help strings changed, so there are no old-help-sentence test hits to list. Markdown-only changes do not
alter a running UI surface. The release gate and gameplay acceptance remain the maintainers' separate checks.

## Remaining played checks

- Hammer descent in a seed with Goron Tunic: approximately 5 minutes; verify break, void-out and crossing.
- One-hit-KO protection for that void-out: approximately 5 minutes per protection; not inferred from normal damage.
- Crater bean exits: approximately 5–8 minutes per direction on a natural planted-bean save.
- Big Poe moved-reward/count fix: approximately 5 minutes with a prepared caught-Poe save; verify sale,
  reward text, no repeat and Save/Continue. File tests do not replace this row.
- Kareem's Boomerang/boss-heart packet: approximately 3 minutes for reload and blue-warp/return-age checks.

No gameplay was scheduled or launched here. Other carried checks remain documented in the linked feature records.
