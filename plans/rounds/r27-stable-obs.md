# Round 27: stable, read-only OBS link

## Status and approval requested

Proposal by cs27h, 4 December 2026, after the presets/report work was frozen at
`30ddcca10b23317d7badb8298eb07db67d3285f9`. No OBS implementation is included.

Kareem's request, verbatim:

> Another pain point, why do the OBS tracker links change with each seed/launch?

**Approve a separate loopback, read-only OBS listener, proposed default port 27345, a persistent OBS-only token in `obs.json`, explicit temporary-link fallback, and the exact wording below?** The normal app keeps its random port and rotating full-control token. The fixed port and new wording are proposed product choices, not decisions attributed to Kareem.

**Also proposed:** remember the existing OBS appearance controls in the same file so copying an unchanged setup after restart produces the same layout fragment. This does not restore generation settings or automatically open a previous seed/save. Implementation stops for approval.

## What changes the link today

| Observation from source | Evidence |
| --- | --- |
| Every LocalServer launch generates a new token and binds a random port. Both enter the OBS URL. | [server.py](../../src/clawshot/ui/server.py), `LocalServer.__init__` |
| A new seed alone, in the same app/page, does **not** change the URL. `updateObs` combines only origin, token prefix and appearance options. `configure` changes the tracker target, not that URL. | [tracker.js](../../src/clawshot/ui/static/tracker.js), `updateObs`, `configure` |
| OBS follows the configured Tracker seed/save/slot. Generating or viewing a seed does not by itself choose the Tracker's new target. | [tracker.py](../../src/clawshot/ui/tracker.py), `TrackerController`; [tracker instructions](../../docs/tracker.md) |
| The current OBS page has no controls, but its credential is the **same full-app token**, including the API header. It is not a separate read-only authorization scope. | [tracker.js](../../src/clawshot/ui/static/tracker.js), `request`; [server.py](../../src/clawshot/ui/server.py), `Handler` |
| OBS strips many private fields today, but the session's `seed_path` is not among the stripped fields. A persistent read credential should not simply reuse that broad response. | [saves.py](../../src/clawshot/tracker/saves.py), `TrackerSession._base`; [tracker.py](../../src/clawshot/ui/tracker.py), `snapshot(obs=True)` |

These are source findings, not new runtime observations. A relaunch explains the reported break; no seed-only URL rotation exists in the traced path. Changing OBS appearance options deliberately changes the URL fragment today.

## Recommended boundary

Use a **dedicated OBS server**, not a second accepted credential in the main app dispatcher.

| Surface | Address and credential | Authority |
| --- | --- | --- |
| Main app | Existing random loopback port, `/s/<session-token>/`, new token each launch | Existing authenticated app controls |
| OBS | Preferred loopback port, `/o/<obs-token>/tracker.html`, persistent OBS token | Explicit view/assets/inventory/icon reads only |
| Explicit temporary OBS link | Random loopback port and a fresh per-run read-only token | Same narrow read scope; no persistent preferences changed |

- Bind only `127.0.0.1`. Never bind all interfaces, open a firewall port, or make an external request.
- The main dispatcher never accepts the OBS token. The OBS dispatcher never calls the generic `Application.call` or forwards unknown routes to the app dispatcher.
- Only the authenticated main app may choose a seed/save/slot, change OBS preferences, reset a token, generate, browse, mark, open or play.
- Both views use the same TrackerController in the owning app. No second save scanner, generator, placement model or polling worker is introduced. The existing saved-progress semantics remain.
- Start the OBS listener with the normal full UI. Embedded/test servers opt into that component explicitly, like existing native-action capabilities, rather than claiming a real fixed port in every test.
- Close the OBS listener and release its ownership lock when that app closes. An already-loaded OBS page keeps polling and reconnects to the same URL when Clawshot returns. After restart it initially says the existing **Choose a seed in the app** until the player configures Tracker; no prior seed/save path is persisted or silently reopened.
- If OBS first tries to load its page while Clawshot is closed, its browser engine may need a source refresh after the app opens. The URL remains valid; do not promise JavaScript retry when the initial document never loaded.
- Keep the existing fragment options and defaults. Persist their values separately from seed settings; each already-configured Browser Source keeps its own fragment, so two sources can still show different sections. Deliberately changing appearance still requires copying that changed layout URL if the player wants it in an existing source.
- On a renderer-asset revision change, the loaded OBS page reloads **the same URL** to get updated JS/CSS. No main token is included in that signal. Reset rendering caches when a no-state view is cleared, so a restart followed by an identical snapshot cannot skip repopulating cleared tiles.

### Read surface and projection

Allow only these GET requests under the authenticated OBS prefix:

- `tracker.html`, `tracker.js`, `tracker.css`, and the existing shared `style.css` needed by that page.
- `api/tracker-obs`, through a pure, explicitly allowlisted presentation projection.
- `tracker-icons/<actor>.png`, with the current safe actor-ID checks and currently allowed icon set; no arbitrary paths or file proxy.

Snapshot reads additionally require an OBS-specific header, such as `X-Clawshot-OBS-Token`, compared in constant time. The browser's static/icon requests use the private token path as today. Keep Host, Origin, fetch-site, no-store, no-referrer, same-origin and CSP protections; no CORS allowance is added. Keep tokens out of access/error logs and exception messages.

All other methods and routes fail closed, including GET `schema`, jobs, seed library, documents and paths, and every POST (generation, presets, tracker configuration, marks, folder dialogs, open and Play). Query parameters cannot select a file, change a save/slot or enable spoilers. There is no redirect from an OBS path to the main app and no response containing its token or URL.

Allowlist the state fields the OBS renderer actually uses: the displayed seed number, inventory/song/reward cells and their safe display fields, dungeon counters/icons, hearts, tokens, Skulltula collection counts, and optional area names with collected/total counts. Do not copy raw metadata, settings strings, filesystem paths, identity/debug payloads, warnings, location names/rewards, in-logic data, entrance connections, marks or skips. Apply the whitelist at nested levels too, so a later tracker field cannot leak by default. Existing local icon-cache behavior may remain; no save, game or seed file is written.

The normal app retains all its existing tracking functionality. The old per-run OBS links require one deliberate copy of the new stable URL at upgrade; no control-token redirect or compatibility credential shim is proposed.

## File, port and failure behavior

`obs.json` lives beside `paths.json` and `presets.json`, outside the installation. Proposed format 1 contains the preferred `port`, a 256-bit random `token`, and the existing OBS appearance preferences. It contains no main token, seed number, seed/save/game path, dump data or generated output. Old versions ignore this separate file.

Use the existing atomic-replacement pattern, plus an OS-held per-preferences-profile ownership lock for the stable OBS service. The lock is released by the OS on process exit; never delete a guessed stale lock or kill another process.

1. **First launch:** acquire stable-service ownership, bind the preferred port, then persist the new token/preferences before advertising the link. A failed bind or write does not publish a link claimed to be durable. Two simultaneous launches cannot replace each other's newly created token.
2. **Normal restart/update:** reuse the saved port/token and appearance. No seed or generator version enters the URL. The app's own token still rotates.
3. **Port occupied by another program:** keep the app and tracker usable; do not steal/share the port or silently pick a new persistent port. Offer a port edit, **Retry OBS link**, or **Use temporary link**. The last action binds port 0 with a fresh per-run read-only token, clearly labels the result temporary, and changes no preferred port or persistent token. When this window explicitly switches back from a temporary link, close that temporary listener and tell the player to replace that URL. A failed port edit never replaces an already-working link with a temporary one.
4. **Another Clawshot window owns this profile's stable service:** leave that service following its own tracker. This second window does not take it over or edit/reset its preferences. It may retry after the owner closes, or offer its own explicitly temporary read-only link. There is no automatic cross-window seed switch.
5. **Change port:** accept integers 1024–65535, proposed default 27345. Bind the proposed port before closing the old working listener, then persist atomically. Failure leaves the working URL/preferences unchanged. Success intentionally changes the URL and tells the player to copy it again.
6. **Reset link:** confirm first. Bind or retain a usable stable listener before persisting a replacement OBS-only token, then switch the accepted token atomically and close any temporary listener. The old URL stops working. No main token or seed changes. A failed bind or write leaves the old link/preferences unchanged and gives no success.
7. **Unreadable/unknown preferences:** preserve the original file and do not silently rotate the credential. Keep the app usable, show the explicit warning, and require a confirmed reset to create new preferences. Do not overwrite files on a GET or during an unsuccessful startup.
8. **Immediate rebind:** synthetic Windows tests must prove stop/restart works while OBS was polling. Do not mask a conflict with `SO_REUSEPORT` or address-sharing behavior that permits another live listener. If safe rapid rebind cannot be demonstrated, stop before shipping rather than quietly weakening exclusivity.

## Exact proposed new wording

All new copy would live together, as the presets copy does. Existing appearance-control labels, **Copy URL**, **OBS URL copied**, and the existing OBS waiting/connection-lost messages stay unchanged.

| Surface | Exact wording |
| --- | --- |
| URL label | `OBS Browser Source URL (private)` |
| Stability help | `This link stays the same across restarts, updates and new seeds. Keep Clawshot running and choose the seed in Tracker.` |
| Scope/privacy help | `Private read-only link. Anyone with it on this computer can view your saved inventory. It cannot control Clawshot.` |
| Restart help | `After a restart, choose a seed in Tracker. You do not need to replace the OBS URL.` |
| Port field | `OBS port` |
| Proposed initial port value | `27345` |
| Port help | `Changing the port changes your OBS URL. Paste the new URL into OBS.` |
| Port action | `Apply port` |
| Invalid port | `Enter an OBS port from 1024 to 65535.` |
| Ready status | `OBS link ready.` |
| Port-in-use status | `OBS port {port} is in use. Choose another port, try again after closing the app using it, or use a temporary link.` |
| Other bind failure | `OBS could not use port {port}. Choose another port or use a temporary link.` |
| Occupied proposed port while current link works | `OBS port {port} is in use. Your current OBS link still works.` |
| Other failed port change while current link works | `OBS could not use port {port}. Your current OBS link still works.` |
| Other Clawshot owner | `Another Clawshot window is managing the stable OBS link. Use that window, or use a temporary link for this window.` |
| Retry action | `Retry OBS link` |
| Switching back from temporary link | `Stable OBS link ready. Copy this URL into OBS to replace the temporary link.` |
| Temporary action | `Use temporary link` |
| Temporary status | `Temporary OBS link: paste it into OBS for this session. It ends when you switch back to the stable link or close Clawshot.` |
| Temporary bind failure | `A temporary OBS link could not be started. The app tracker still works.` |
| Port-change success | `OBS port saved. Copy the new URL into OBS.` |
| Reset action | `Reset OBS link…` |
| Reset dialog title | `Reset OBS link?` |
| Reset confirmation | `This stops your old OBS link from working. Paste the new link into OBS.` |
| Reset buttons | `Reset link` · `Cancel` |
| Reset success | `OBS link reset. Copy the new URL into OBS.` |
| Unreadable preferences | `Saved OBS preferences could not be read. The original file has been kept. Reset the link to create new preferences.` |
| Failed persistent write | `OBS preferences could not be saved. No new link was enabled. Try again.` |

Only advertise/copy a link this window is actually serving. Disable Copy URL when none is available. Show stability/restart help only for a stable link; the temporary status replaces it during fallback. Do not turn a permission or malformed-file error into an apparently successful new URL.

## Tracker documentation coordination

[Tracker documentation](../../docs/tracker.md#obs-browser-source) and `tracker.js` belong to cs27b. Do not edit them before Claude coordinates ownership.

Requested documentation scope: **the OBS Browser Source section only**, specifically replace the current per-run-token paragraph at baseline lines **272–276**, immediately after the numbered setup at 258–270. Leave the remaining layout/fragment, two-source and tracker logic sections unchanged. Proposed replacement text:

> The OBS link is private and read-only. Its port, token and appearance choices live in `obs.json` beside Clawshot's folder preferences, outside the app, so restarting, updating or choosing another seed does not replace it. After restarting Clawshot, choose the seed and save in Tracker; OBS follows that same selection. Do not publish the link or paste it into a public chat.
>
> Clawshot binds only `127.0.0.1`. The OBS link can read the saved inventory view and its local icons, not change settings, choose files, generate, open folders or play. The main app keeps its separate per-run token. OBS makes no external requests and never starts the app's update check. OBS must run on the same computer.
>
> If the OBS port is busy, choose another **OBS port**, **Retry OBS link** after closing the app using it, or **Use temporary link**. A temporary link lasts only until Clawshot closes. Changing the saved port or choosing **Reset OBS link…** deliberately changes the URL: copy it into OBS again. Other Clawshot windows cannot silently take over the first window's stable link.
>
> Keep Clawshot running. If OBS tried to open its page while Clawshot was closed, refresh that Browser Source after opening Clawshot; keep the same URL.

Also coordinate the corresponding `tracker.js` changes, rather than touching cs27b's unrelated work: baseline OBS controls/link label **219–235**, URL composition **287–295**, OBS request header **57–62**, and standalone polling/render-cache recovery. Coordinate the backend OBS projection and obsolete per-run OBS route with that owner too. Shared renderer changes must preserve the app's Checks/logic behavior. No tracker logic, palette or seed generation changes are requested.

**Ownership needed before build:** the presets grant covered only three `server.py` regions. This design additionally needs the LocalServer initialization/close lifecycle and obsolete OBS static/route registration, without changing its main authentication checks. The production entry point needs the OBS runtime opt-in at [ui/__main__.py](../../src/clawshot/ui/__main__.py) **line 17**; its import gap **7–9** and final close **51–52** are the only other potential startup/shutdown touch points. Request these explicitly alongside the tracker coordination rather than treating the preset grant as ownership of the whole server.

## Verification required after approval

No OBS test, listener, port probe, driver or code change has run for this proposal. Source inspection is the current evidence.

- Pure config tests: first creation, restart/update reuse, no main-token persistence, saved appearance, invalid file preservation, failed atomic writes, explicit reset and old-token revocation. Cross-process initial creation/owner tests must not race tokens.
- Listener tests with synthetic state only: preferred port, occupied port, independent main-app operation, explicit temporary fallback without preference changes, failed port-change rollback, second Clawshot owner, owner exit/retry, and fast same-port restart while polling.
- Authorization matrix: both credentials against both listeners; every control/read-file route and method denied on OBS, wrong path/header tokens denied, hostile Host/Origin/fetch-site denied, malformed icon paths denied. An OBS token must never start a job, mutate marks/configuration, open a file/folder or launch anything.
- Privacy canaries at every nesting level: seed/save paths, raw metadata/settings, rewards at checks, logic, connections, warnings and future tracker fields absent, including while the main tracker has spoilers enabled. Test the exact renderer projection, not just hidden HTML.
- URL lifecycle: one exact stored URL survives app restart and a code-version change; configuring a second synthetic seed changes the displayed tracker without changing the URL. Layout changes affect only intended fragment options. First boot waits for explicit Tracker configuration, not an auto-opened user seed.
- Actual headless surface: existing URL reconnects, waiting-to-current state replaces old seed data, identical-state restart repaints after a clear, asset revision reloads the same URL, port collision/temporary/reset copy is clear, and two different layout fragments keep working. Private fixtures only; no game or real seed folder.
- Run focused server/tracker/config/renderer caller tests only, under the round's game gate and load caps. Existing generator, CS1/share and seed-byte invariance remain unchanged; no dump, native generation or runtime work is needed for this feature.

**Stop here for design/default/wording approval and coordinated tracker ownership.** No stable OBS option or listener has been built.
