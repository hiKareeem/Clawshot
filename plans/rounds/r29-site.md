# Player website and README

## Scope

The player website lives in [site](../../site/index.html): Home, Get started,
What it shuffles, Tracker, Help, and Credits and licence. It is hand-written
static HTML with one CSS file, two original SVG drawings and four resized app
screenshots. There is no JavaScript, build step, package manager, analytics,
remote font or third-party embedded content. System sans-serif fonts are a
 deliberate choice to avoid downloads and keep the reading close to the app.

The main action links to the latest GitHub release. The site makes no changes
to generator behavior, settings, game files or the app. No game artwork is used.
**The abstract link/claw mark and text wordmark are placeholders for Kareem to
accept or replace. Design acceptance is still pending.**

## Content evidence and choices

The player-facing sources are [README](../../README.md),
[settings](../../docs/settings.md), [tracker](../../docs/tracker.md),
[UI](../../docs/ui.md), [seed packs](../../docs/seed-pack.md), the public labels
and help in [settings metadata](../../src/clawshot/app/settings.toml),
[NOTICE](../../NOTICE), and the published
[release notes](https://github.com/hiKareeem/Clawshot/releases/latest).
The latest published release at writing was newer than the initial brief's
baseline; the site follows the published release, not that older baseline.

The only release-version maintenance point in site text is
[Help, release-baseline](../../site/help.html#release-baseline). On release,
review its issue summaries against the new release notes, update that one
version, and review the feature limits beside each experimental option.
The supplied screenshots show an older app layout and are captioned that way;
they are not presented as current-version screenshots.

The site distinguishes the generator's logic-model proof from played routes.
It puts the Fortress jail-key warning beside that option and on Home and Help.
It names unplayed runtime, tracker, entrance and pickup coverage near the
corresponding choice. It does not mention private or hidden features.

The working settings metadata includes Great Fairy fee controls without a
matching claim in the selected published release notes. This overview omits
those controls rather than asserting they have shipped. **Maintainers should
confirm their release status before adding player-facing fee instructions.**
No other documentation files were edited. Credits preserve the people and
projects named in README and NOTICE. Goggles of Truth (Abyss) is additionally
credited for the digging approach as in the published release notes; no code
or text was copied from that project for this website.

## Design and review

The chosen direction uses a schematic route as its one expressive element:
a familiar check leads to an unexpected item and another route. This is an
illustration of the idea, not a generated seed or game map. A cool light
background, blue-green ink and links, and copper warning text form one designed
scheme; no alternate dark scheme is claimed. Reading columns are at most 66ch.
Navigation stays visible on small screens without a menu script. Focus outlines,
a skip link and native disclosure controls work with JavaScript disabled.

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

All page overviews and each page's desktop/mobile first viewport were inspected.
The first visual review found an unnecessarily narrow Home headline and three
incorrect image aspect-ratio reservations; both were corrected before the
second capture. The placeholder mark remains legible at 16 and 32 pixels
(visual judgement, not trademark clearance).

The private preview command uses `uv run --with playwright --with pillow python`
with an external review script, an ephemeral loopback static server, and Edge's
headless Chromium engine. It never opens a visible browser or starts Clawshot.
Checks cover local links and fragments, all six pages at both widths, no
horizontal overflow, no third-party requests, visible keyboard focus and native
Help disclosures, with JavaScript disabled and reduced motion enabled.
The eight designed text/background pairings measured 5.37:1 to 12.76:1,
above WCAG AA for normal text. That does not certify every accessibility need.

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
   and Save **before changing DNS**. The committed `site/CNAME` records the
   intended name, but GitHub ignores CNAME files for custom Actions publishing:
   the repository setting is required.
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

The README proposal is kept in its own commit so it can be omitted independently.
It links players to the site and retains run-from-source, contributions and
credits/licence material. The former At a glance, Status, Recent in-game checks,
automated checks and Known issues are retained in a separate record under plans;
relative links are rebased for the new location rather than discarded.

The optional README is reduced from 573 to 88 lines. The 391 original lines
from At a glance through Known issues are preserved in
[player-status.md](../player-status.md), in order, with only relative link
targets changed. A private line-by-line comparison resolved old and new links
to the same files and confirmed no record text was lost. Run-from-source and
credits/licence sections are unchanged.

Post-change verification: the private static check passed six HTML structures,
four image dimensions, two SVG files, CNAME and the official-actions,
main-only Pages workflow. The second headless capture passed all 12 page/width
cases and 116 local links/fragments. The README preservation check passed all
391 moved lines and 74 local documentation file links. These are static and
browser checks, not product test gates. The actual GitHub Actions deployment,
domain/DNS and HTTPS remain untested until maintainer setup.
