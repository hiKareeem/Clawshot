# Round 29 — small fixes

## Scope and decisions

The [round overview](r29-overview.md) assigns seven decided repairs, followed by research-only
Dampé digging questions. The Market Guard House relaxation is Kareem's decision, based on his
6 December 2026 play on Clawshot 0.3.8 / Longshot 4.0.0. No new public option is introduced.
Each decided item has a separate commit. Game-facing changes remain **built, not played**.

## 1. Main-page status recovery

`refreshJob` previously stopped polling after its first failed request (500 ms generation polling,
1 s game polling). It now retries after 1, 2, 4, 8 and then at most 15 seconds, warns only after
three consecutive misses, and clears its own warning on success. A separate action error survives.
A recovered idle state stops polling; generating and playing resume their normal cadence.

The code does **not establish why the reported fetch failed**. `Player.start` holds its lock while
preparing/starting Play, including the up-to-30-second build preflight; `Player.snapshot` takes the
same lock, so a concurrent job request can wait. The server is threaded, the tracker has a separate
route, and main-page fetch sets no request timeout. That contention is not proof of a network failure.
No runtime or transport workaround is inferred from the report.

The repository had HTTP and Node stand-in-DOM tests, not a committed Chromium harness. Added optional
Playwright coverage using the existing synthetic HTTP fixture and installed headless Chromium; no
browser dependency enters the app. Its clock is paused before navigation, and all requests remain
local. First attempts exposed test-only CSP string-evaluation and asynchronous-event/clock-drift
issues; arrow predicates, explicit request observation and a paused clock correct those causes.

Verification after the final edit:

- Scoped Ruff format check and lint: pass.
- `uv run --with pytest-xdist --with playwright pytest -n 2 -q --tb=short tests/test_ui_browser.py tests/test_ui_disconnect.py`:
  **12 passed** (four Chromium cases, eight existing disconnect cases).
- Focused pytest runs use a fresh successful player-process guard, windowless BelowNormal launch,
  `CLAWSHOT_WORKERS=1`, and all three dump variables unset.
- Viewed private screenshots `screenshots/job-disconnected.png` and `screenshots/job-recovered.png`:
  readable warning, automatic disappearance, unrelated action error retained; 1280 × 860.
- No full suite, full dump gate, seed, game, launcher or visible browser was run.
