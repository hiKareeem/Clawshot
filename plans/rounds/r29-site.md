# Player website and README

## Scope

The player website lives in [site](../../site/index.html): Home, Get started,
What it shuffles, Tracker, Help, and Credits and licence. It is hand-written
static HTML with one CSS file, one original SVG mark and four current-app image
crops. There is no JavaScript, build step, package manager, analytics, remote font
or third-party embedded content. The palette and installed type stacks come
from the app's [own CSS](../../src/clawshot/ui/static/style.css).

The main action links to the latest GitHub release. The site makes no changes
to generator behavior, settings, game files or the app. No game artwork is used.
Kareem accepted the design direction on 9 December. The existing placeholder
mark is retained unchanged, with no further drawn artwork planned.

## Replaceable placeholder

The only drawn SVG on the site is [site/mark.svg](../../site/mark.svg).
There are no other decorative SVGs or inline illustrations; the route sketch
was removed before design acceptance. No new artwork was added after acceptance.
Replace `site/mark.svg` with a community-made SVG to change the mark. Its one
runtime file reference is the `.brand-mark` rule in [style.css](../../site/style.css);
all page headers use that class. The favicon is deliberately empty, not a second
logo reference. The current mark's shape and colours have not changed.

## Content evidence and choices

Functional claims are checked against published main
`2ec89d706cf576b112d69eda84e27d5690e5b6cb`: its [README](../../README.md),
[settings](../../docs/settings.md), [tracker](../../docs/tracker.md),
[UI](../../docs/ui.md), [seed packs](../../docs/seed-pack.md), and the public
[app labels/help](../../src/clawshot/app/settings.toml). The audit retains an
immutable full README, not the optional shortened proposal.

The private claims table records 596 current sentence/atomic-claim rows, with
source files and exact line ranges. All cited excerpts are checked against
immutable source snapshots. Every source-reference overlap with changed main
lines was reviewed: twelve overlaps, five surviving bindings updated. The
rendered-block comparator checks for omitted clauses. Website observations are
labelled separately and do not prove game behavior.

The only release-version maintenance point in site text is
[Help, release-baseline](../../site/help.html#release-baseline). On release,
review its issue summaries against the new release notes, update that one
version, and review the feature limits beside each experimental option.
Version-dependent issue details, including the Fortress jail-key warning, live
on Help. The corresponding shuffle option links directly to its safety advice;
Home has no issue warning box. Its single, unboxed public-testing line explains
the difference between a seed's rule-model proof and routes played in game.
Experimental limits remain beside their options, with the detailed issue list
on Help. No private or hidden features are mentioned.

Great Fairy fee controls are now described in the published README and settings
reference, so the settings page includes them. Their limited play coverage has
one canonical explanation on Help. The Fortress warning retains the unresolved
missing-reward risk after the repair. Help also explains the new Skulltula name
and unchanged names in older seeds; the retired outline warning is removed.
Credits preserve every person and project named in README and [NOTICE](../../NOTICE).
The maintainer approved NOTICE as an attribution-source exception and the
brief's no-affiliation/own-copy declarations as legal-source exceptions.
Goggles of Truth (Abyss)'s digging acknowledgment cites the
[digging docstring](../../src/clawshot/patch/digging.py) and
[research attribution](r29-digging.md): it was research informing an independent
implementation, not copied digging code. No game-behavior claim uses these
attribution exceptions.
The maintainer also approved the README's Ship of Harkinian inspiration line as
an inspiration-only credit, not attribution of copied code.

## Design and review

The revised direction uses the app's exact page, panel, foreground, muted,
amber and header-band colours. Headings use the app's Palatino-based serif
stack; body and navigation use its Candara-based sans stack. Both are installed
font stacks with no redistributed font files. There is one dark scheme and no
second accent colour. This follows maintainer review rather than inventing a
separate identity around the screenshots. Reading columns remain at most 66ch.

Home shows Recommended settings beside its introduction and a larger tracker
image below. The route sketch and obsolete screenshots were removed. Download
has an adjacent GitHub/platform note and own-game requirement. Mobile navigation
is one horizontally scrolling row; keyboard focus scrolls its final link into
view. The small link/claw mark remains a placeholder, not an approved logo.

All app images were captured from the current app in headless Chromium, with
native open/play capabilities disabled, in-memory preferences and no remote
requests. Settings shows Recommended; Generate shows an idle form with an
example number/folder, not a fabricated success. The selected tracker entry
uses the existing [synthetic supply fixture](../../tests/test_tracker_supply_browser.py)
and invented saved holdings, not a real seed, save or dump. The image caption
labels the example data. No pytest functions or seed generation were run.

The image crops are `site/images/app-settings.png`, `app-generate.png`,
`app-checks.png`, and `app-checks-detail.png`. The narrow tracker crop preserves
readable details instead of shrinking the whole desktop into a phone width.
The full tracker picture remains available through its ordinary image link.

Headless Chromium captures were made for all six pages at 1280 and 390 pixels.
Private review capture names, relative to the external review folder supplied
to the maintainers:

- `shots/index-1280.png`, `shots/index-390.png`
- `shots/start-1280.png`, `shots/start-390.png`
- `shots/shuffle-1280.png`, `shots/shuffle-390.png`
- `shots/tracker-1280.png`, `shots/tracker-390.png`
- `shots/help-1280.png`, `shots/help-390.png`
- `shots/credits-1280.png`, `shots/credits-390.png`
- `shots/mark-sizes.png`, plus viewport and overview captures.

The revised review covers all page overviews and desktop/mobile first
viewports, the tracker image and keyboard-scrolled mobile navigation.
The mark is inspected at 16 and 32 pixels on the real header-band colour
(visual judgement, not trademark clearance).

The private preview command uses `uv run --with playwright --with pillow python`
with an external review script, an ephemeral loopback static server, and Edge's
headless Chromium engine. It never opens a visible browser or starts a game.
Checks cover local links/fragments and responsive image sources, all six pages
at both widths, no document overflow, no third-party requests, keyboard focus,
mobile navigation scrolling, and native Help disclosures. The static website
is exercised with JavaScript disabled and reduced motion enabled. Eight used
text/ground pairings are measured against WCAG AA for normal text; this is not
a certification of every accessibility need.

No pytest, Ruff gates, seed generation, game build or game run was performed:
this track changes documentation and static website files only. No new product
tests or play rows are needed. No game behavior is claimed proven by this work.

## Deploying clawshot.link

These are maintainer steps, not actions performed by this change.

1. Review and merge the website commit to `main`. In repository **Settings →
   Pages → Build and deployment**, select **GitHub Actions** as Source. Allow
   the `github-pages` environment to deploy from `main` if it has restrictions.
2. In the owner's GitHub **Settings → Pages**, verify `clawshot.link` using
   GitHub's generated TXT challenge. Keep that TXT record. GitHub recommends
   verification to reduce domain-takeover risk; do not invent the challenge.
3. In repository **Settings → Pages → Custom domain**, enter `clawshot.link`
   and Save **before changing DNS**. `site/CNAME` is **kept**, solely as a
   record of the intended domain. With this Actions deployment, GitHub ignores
   the CNAME file: the repository's Pages custom-domain setting, not that file,
   sets the domain.
4. At the domain's DNS provider, replace conflicting apex website records with
   all four GitHub Pages **A** records, host `@`:
   `185.199.108.153`, `185.199.109.153`, `185.199.110.153`,
   `185.199.111.153`. Alternatively, a provider supporting apex ALIAS/ANAME can
   point `@` to `hikareeem.github.io` instead. Do not point at a repository path.
5. For IPv6, optionally add all four **AAAA** records at `@` as well:
   `2606:50c0:8000::153`, `2606:50c0:8001::153`,
   `2606:50c0:8002::153`, `2606:50c0:8003::153`. Keep IPv4 A records too when
   using IPv6. Do not create wildcard records.
6. Recommended: add `www` as a **CNAME** to `hikareeem.github.io` (no repository
   name), so GitHub can redirect `www.clawshot.link` to the configured apex.
7. Run **Actions → Publish player website → Run workflow** on `main` if the
   merge's initial run preceded Pages setup. The workflow also runs on `main`
   pushes changing `site/` or its own workflow file. It uploads only `site/`,
   with no generator or site build step, using official GitHub actions only.
8. Wait for DNS and certificate provisioning; GitHub says propagation and the
   HTTPS option can take up to 24 hours. In repository Pages settings, confirm
   DNS checks pass, then enable **Enforce HTTPS**. Verify the apex and optional
   www redirect, Download and each page on the deployed site. This branch has
   not exercised a real Actions deployment, DNS or a certificate.

Sources: GitHub's [custom-domain instructions](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
and [custom Pages workflows](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).
If disabling the site later, keep domain verification and remove unsafe DNS
pointing at an unconfigured site. Do not leave a dangling unverified domain.

## Separate README proposal

The unchanged accepted proposal is preserved on `r29/site-readme` at
`41a69e7ec0896c662f0f36a0788e7027462c89c9`. Its proposal files are `README.md`
and `plans/player-status.md`.

The website-only `r29/site` branch restores README byte-identically to published
main `2ec89d706cf576b112d69eda84e27d5690e5b6cb` and removes
`plans/player-status.md`. Its diff contains only `site/`, the Pages workflow
and this round file. No rebase or history rewrite is involved.

The following preservation results describe the separate proposal, not the
website branch's current files.

The optional README is reduced from the published README's 596 to 95 lines.
The source block from At a glance through Known issues now contains 414 lines,
including all 23 added lines. The preservation comparison resolves old and new
relative links to the same files in the optional `plans/player-status.md` record.
It also compares the run-from-source and credits/licence sections unchanged.
The new fee paragraph is retained in the short README too. The new Recent
checks entries, revised Fortress warning and Launcher 2.1 detection observation
remain in the full moved record, rather than being condensed away.

Final verification passed six HTML structures, PNG dimensions, the accepted
mark, CNAME and the main-only official-actions Pages workflow; all 122 local
references/fragments and twelve desktop/mobile browser cases passed.
The claims audit validated 521 canonical citation ranges/excerpts across 596
rows and covered all 187 rendered factual blocks. The 414-line preservation
comparison and unchanged run-from-source/credits sections passed.
Rendered checks covered Fortress residual risk, fee bounds and zero offerings,
limited Fairy play coverage, the Skulltula rename/older names, the retired
outline warning and the single release baseline. Keyboard focus, mobile
navigation, responsive crops, JavaScript-disabled reading and reduced motion
passed. All twelve screenshots were viewed, including native-size release
detail crops. Contrast measured 6.27:1 to 16.03:1 across eight text/ground pairs.
No product gates, pytest, seed build or game were run.
Design and content are accepted. Actual Actions deployment, domain/DNS and
HTTPS remain untested until maintainer setup. Nothing was pushed, enabled
or published by this work.

## Website maintenance for 0.3.12

The [published release notes](https://github.com/hiKareeem/Clawshot/releases/tag/v0.3.12)
at main `3ec3399719f449c9cc909363462aef02b92db51e` are the source for this
documentation-only update. The single site release label remains on
[Help](../../site/help.html#release-baseline). Both Download buttons already
use the latest-release URL, which resolves to the published release; no
version-specific asset URL is introduced.

Help now describes the [first progressive Bomb Bag issue](../../site/help.html#bomb-bag),
including its effect with Defaults or Recommended, and the
[King Dodongo report](../../site/help.html#boss-heart). The latter retains both
the player's report and the different result when the same seed was tried
again; no fix or reliable runtime workaround is claimed. The corresponding
shuffle entries link to these canonical warnings.

The pickup instructions now follow the original kind of spot rather than the
replacement item: use the pick-up action at boss hearts and floor Heart Pieces;
collect a freestanding-rupee replacement as a rupee. Dampé's Boomerang/no-glow
observation is included without broadening the other play coverage. Relative
phrases about an earlier release were removed from the Fortress and renamed
Skulltula notes so changing the release baseline does not change their meaning.
The experimental labels already match the published release and are unchanged.
No progressive-model repair, trade-item feature or hidden option is advertised.

Verification uses static HTML/local-link validation and headless Chromium at
1280 and 390 pixels for Help, What it shuffles, Home and Get started. Review
captures are grouped under `shots-0312/` in the external website review folder.
The two new warnings, their incoming links, collection instructions, the single
release label and latest-release Download buttons are the maintenance checks.
No pytest, product gate, seed generation, native build or game run is required
or performed. This commit does not push, merge, deploy or change Pages or DNS.
