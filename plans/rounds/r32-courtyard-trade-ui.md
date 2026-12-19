# Child trade items and the Zelda and Impa skip

On 19 December the maintainers requested a visible explanation of an existing conflict. With
**Child trade items** on, the game keeps the full Zelda and Impa sequence. Both checks still give
their assigned rewards. The [child trade transaction](r30-trade-anywhere.md#courtyard-letter-transaction-seam)
must check capacity and record the Letter source separately from the scene history. The
[short sequence](r30-zelda-courtyard.md) does not perform that transaction.

The app uses its existing setting dependency to disable the skip and show the reason beside it.
The row remains keyboard-readable. A string or preset requesting both still loads with **On**
selected but unavailable. The settings report repeats the reason once. Turning trade off restores
the requested skip and removes just that notice. Dismissing the report does not change either
setting. Only Off and Child are available; the private combined trade mode still fails validation.

No change to validation, settings encoding, the pool, placement, reachability or the game patch.
In particular `patch/__init__.py` still omits the short handoff under child trade. This is not a
claim that a short sequence with shuffled child trade has been built or played.

Written, not run: schema and carry-over cases cover exact replay and older strings, including the
continued refusal of adult trade. The headless app cases cover the disabled row, reason, keyboard
help, exact import, saved preset, no notice when the skip was off and re-enabling the stored choice.
The existing courtyard policy tests exercise the writer boundary. No in-game row needed.

```sh
uv run --with pytest-xdist --with playwright pytest -n 1 -m 'not dump' tests/test_app_schema.py tests/test_app_carryover.py tests/test_ui_trade_items.py tests/test_zelda_courtyard_policy.py
```
