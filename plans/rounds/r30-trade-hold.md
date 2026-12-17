# Round 30: hold trade shuffle for 0.3.13

Kareem chose to leave trade items anywhere out of 0.3.13. A Weird Egg from a chest failed to hatch in play;
the [trade work](r30-trade-anywhere.md) needs a new receipt design. This change prevents new trade seeds. It
does not fix a private seed or change which item an existing save owns.

The maintainer confirmed that neither 0.3.11 nor 0.3.12 shipped `shuffle_trade_items`. No released preset or
string needs migration. Private or hand-edited inputs asking for the shuffle must fail, not silently turn into
a different recipe. The app, CLI and generator use the same English refusal. Explicit `off` and omission are
both accepted. The control is absent from Settings, the carry-over report's new choices and CLI help.

The release hold is one revertible change on `07e1d90c`. The underlying trade writers and logic stay in place.
Only tests construct held trade inputs for the dormant logic and registration checks. The courtyard still keeps
its native transaction under child or both trade families; the owl and child progress guards still compose.

## Scope of proof

- Focused synthetic tests: 461 passed with one worker, including the CLI, direct API, CS1, form validation,
  named presets, shared seeds, generation refusal and carry-over of strings labelled 0.3.8, 0.3.10, 0.3.11
  and 0.3.12. Includes the child owl and courtyard policy matrices. Scoped Ruff format and lint passed.
- Headless browser: no trade control before or after enabling Gift. The private older string was refused
  with HTTP 400, retained in the input and reported in the app's alert. The alert was above the viewport
  when using the carry-over button at the bottom of Settings (private capture `shots/trade-held.png`).

- Compared a frozen export of `07e1d90c` with the hold using `tests/test_app.py`'s synthetic world, fill and
  writer, seed 42, Chest and Gift, no fast start, in separate one-worker runs. Both explicit `off` and omitted
  produced identical bytes in all four files: manifest, compressed placement, spoiler and play note. Whole
  output `tree_digest`: `0ca0905bb5e8b551ad249598da4d80fa41124f29d366453077a78781cb69c1a8`.
- This is a synthetic comparison, not a dump build, seed sweep or in-game test. No version bump or change to
  the released settings snapshots.
