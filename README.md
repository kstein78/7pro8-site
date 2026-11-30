# 7pro8 — www.7pro8.rs

Static site for 7pro8 (7PRO8 DOO, Serbia). Every page is generated from JSON content
files, so adding a language means translating one file rather than rewriting
HTML, and correcting a figure means editing one line rather than hunting through
markup.

No database, no CMS, no build toolchain beyond Python and Jinja2. The output is
plain HTML that any web server can serve.

---

## Quick start

```bash
pip install -r requirements.txt

python build.py                # builds into dist/
python build.py --serve        # ... and serves it on :8000

python tools/check_links.py    # every internal link and asset resolves
python tools/make_preview.py   # single-file previews of selected pages
```

`make_preview.py` inlines the CSS, the script and every image into one HTML
file per page, so a preview can be opened from disk or emailed without a
server.

---

## Layout

```
content/
  site.json        identity, contacts, languages, form endpoint  (shared)
  en.json          English content — all 19 pages
  ru.json          Russian content — all 19 pages
templates/
  base.html        head, header, language switcher, footer
  page.html        renders a page's list of content blocks
  theme-head.html  font links
  404.html
  blocks/          one template per block type (hero, grid, table, form, ...)
static/
  css/site.css
  js/site.js       mobile nav, glass toggle, form submit — all optional
  img/             photography goes here (see IMAGES.md)
tools/
  check_links.py
  extract_deck_images.py     crops photography out of the presentation slides
  extract_founder_images.py  collects the founder-page archive photography
  add_founder_page.py        builds the founder page structure and placeholder copy
deploy/
  7pro8.rs.caddy         Caddy site blocks (imported; never the whole Caddyfile)
  nginx-7pro8.rs.conf    nginx server blocks, if nginx is what runs on the server
dist/              generated — not committed
preview/           generated single-file previews — not committed
```

## How a page is built

A page is a list of blocks. Each block has a `type` that maps to a template in
`templates/blocks/`. To change a page, reorder or edit its blocks; to add a new
kind of section, add one small template and use it.

Available block types: `hero`, `pagehead`, `prose`, `grid`, `split`, `process`,
`metrics`, `table`, `twocol`, `projects`, `lineup`, `gallery`, `spec`, `note`,
`cta`, `form`.

Most blocks accept `"tone": "paper"` or `"tone": "dark"` to change the band
background.

## Languages

Three public languages (EN, DE, SR) plus a hidden Russian file:

Pages with `"draft": true` (the full founders page at `/founders/full/`) are built only in preview builds — never in production, never in the sitemap.

| Language | URL prefix | Source |
|---|---|---|
| English | `/` | `content/en.json` — the master text |
| German | `/de/` | generated: `content/en.json` + `content/i18n/de*.json` |
| Russian | — | `content/ru.json` — **hidden since 30 Nov 2026**: `"hidden": true` in site.json, not built (`SITE_ALL_LANGS=1` builds it locally) |
| Serbian (Latin) | `/sr/` | generated: `content/en.json` + `content/i18n/sr*.json` |

**How German and Serbian work.** Every human-readable string in `en.json` has a
translation in the table, keyed by a short hash of its English text. The build
assembles the full German and Serbian sites from those two sources. Links get the
language prefix automatically.

Change an English sentence and its hash changes: the build then reports that
string as untranslated for German and Serbian (`dist/_untranslated-de.txt`,
`_untranslated-sr.txt`) and shows it in English until it is translated. A stale
translation can never silently stay on the page.

```bash
python tools/i18n.py pending de   # what still needs translating, with keys
python tools/i18n.py review sr    # EN and SR side by side, for proofreading
```

To fix a translation, find the English sentence in the review output, take its
key, and edit that line in `content/i18n/de*.json` or `sr*.json`.

Terminology follows the German and Serbian partner decks: *Trennwand, Bausatz,
Werkzeug, Bezug, Einbau, Tragrahmen, Sichtpaneele*; *pregrada, komplet, alat,
presvlačenje, montaža, noseći ram, vidljivi paneli*. Serbian is in Latin script,
as in the deck, and pages declare `lang="sr-Latn"`.

**Russian** stays a separate file because it was written as its own text, not
translated. Changes to the English do not flow into it; `tools/add_founders_page.py`
writes the founders page into both `en.json` and `ru.json`.

## Images and the logo

All photography lives in `static/img/`, and is currently filled from the 2026
partner presentation by `tools/extract_deck_images.py`. Those crops are
presentation-resolution and should be replaced by the original photographs before
the site carries real traffic. Any slot without a file gets a labelled
placeholder at build time and is listed in `dist/_missing-images.txt`.

The logo is `static/img/logo-7pro8.svg`, redrawn as vector from the mark on the
decks. If the original artwork file turns up, drop it in over this one.

See **IMAGES.md** for the full slot list, the crop provenance and the two rights
questions to settle before publishing.

---

## Data still to supply before going live

Contact and legal data in `content/site.json` are filled from the Serbian
business register (APR) and the current site. One field is left:

| Field | State |
|---|---|
| `form_endpoint` | Still `https://formspree.io/f/TODO_FORM_ID`. While it contains `TODO`, the enquiry form does not post anywhere: on submit it opens the visitor's mail program with the enquiry written out (labels in the page's language) and addressed to `email`. Put a real Formspree or Web3Forms endpoint in and the form posts to it, with the same mailto fallback underneath. |

The address in `email` is still a Gmail one; see OPEN-ITEMS.md.

---

## Data audit — every figure published on the site

All figures come from the 2026 partner presentation. Nothing was estimated,
rounded or invented during the build.

| Figure | Where it appears | Source |
|---|---|---|
| Founded 2007 | Hero, company, footer copyright | Deck cover, "2007 — founded" |
| 450+ kits delivered | Hero, company | Deck cover and company slide |
| 20+ partition models | Hero | Deck cover |
| 4 premium marques | Hero | Deck cover |
| 19 years in the segment | Company | Deck company slide |
| 30–40 complex partitions a year | Home, company, availability | Deck company slide and history slide |
| 3–4 simple partitions a year | Home, availability | Deck history slide |
| 4 months / 1 day / 1–3 days | Home, partners, project pages | Deck cooperation slide |
| €70,000 tooling investment | Manufacturing, Range Rover page | Deck production slide; Range Rover slide |
| 14 models / 8 series-tooled / 460 kits | Availability | Deck history slide |
| Every row of the project history table | Availability | Deck history slide, verbatim |
| Per-project volumes and years | Project pages | Deck portfolio slides |
| VLE unveiled 10 March 2026, series production at Vitoria since June 2026 | Home, VLE, availability | Deck product range slide |

### Inconsistencies in the source material

The deck contradicts itself in a few places. The open ones — 450+ against 460
kits, and 20+ partition models against 14 vehicle models — are in
OPEN-ITEMS.md with the rest of the list. Settled:

- **2005 against 2007.** The old site's footer said 2005; the new one uses the
  deck's 2007 everywhere, as the year of the first partition.
- **"Founded 2007" against "7pro8 as a firm since 2015".** The pages now say
  what each year is: the first partition in 2007, the company in its own right
  since 2015 (founders page), registered in Serbia as 7PRO8 DOO since 2023
  (company page, and `foundingDate` in the structured data).

### Geography

The site names the country, Serbia, and where it helps, Europe. The town and the
province appear only in the legal address: the footer, the registered-office
line on the contact page and the structured data. Any new copy follows the same
rule.

The EU duty-free argument (partners page, company page, home description)
holds for kits made in Serbia: preferential origin needs sufficient working or
processing there and a proof of origin with each shipment.

### Deliberately not published

The indicative price table from the deck (V-Class €25,000–28,000, Rolls-Royce
Phantom €60,000–70,000, new project from €70,000, Escalade completion cost
€80,000–90,000) is **not** on the site, by design:

- it is the negotiating position, and publishing it removes the room to move;
- it points KLASSEN and every other competitor straight at the price shelf;
- the figures are for a partition *without* trimming and installation, so an end
  client reading them as retail prices would break the partner's own economics.

Instead every page routes to the enquiry form, which asks for model, market and
volume — the three things needed to quote properly. If you want a public price
anchor later, the right form is a "from €X" figure on the availability page, not
the table.

---

## Deployment

Step-by-step instructions, including the GitHub Pages preview used before the
domain is ready, are in **DEPLOY.md**. What follows is the production server
setup it refers to.

### Preview vs production builds

`SITE_PREVIEW=1 python build.py` marks every page `noindex, nofollow`, writes a
`robots.txt` that disallows everything and adds a small `preview` marker in the
corner. Use it for any staging host. The plain `python build.py` used for
production does none of that.

### One-time setup on the Hetzner server

**The server (204.168.150.18) already runs other projects.** Everything below
adds 7pro8.rs next to them and changes nothing else: no package that grabs
ports 80/443, no overwritten config, no restart — only reloads after a
config test. First look at what is there:

```bash
# as root — read only
ss -ltnp '( sport = :80 or sport = :443 )'      # who serves the web: caddy, nginx, docker/traefik…?
ls /etc/caddy /etc/nginx/sites-enabled 2>/dev/null
df -h / && free -m
```

- **Caddy already runs** → its config gets `deploy/7pro8.rs.caddy` via import
  (instructions at the top of that file).
- **nginx already runs** → `deploy/nginx-7pro8.rs.conf` (instructions in the file).
- **Something else on 80/443** (Docker, Traefik, Apache…) → stop here and route
  7pro8.rs through that proxy to `/srv/7pro8/current`; do not install a second
  web server, it would fight for the ports and take the other sites down.
- **Nothing on 80/443** → `apt install -y caddy`, then as for Caddy.

The site's own files and user, the same in every case:

```bash
mkdir -p /srv/7pro8/releases
adduser --disabled-password --gecos "" deploy      # skip if the user exists
mkdir -p /home/deploy/.ssh
# paste the deploy key's public half into /home/deploy/.ssh/authorized_keys
chown -R deploy:deploy /srv/7pro8 /home/deploy/.ssh
chmod 700 /home/deploy/.ssh && chmod 600 /home/deploy/.ssh/authorized_keys
command -v rsync || apt install -y rsync
```

The deploy user can write only to `/srv/7pro8`; a deploy never touches the web
server's configuration or any other project. A broken build cannot go live
either: the workflow checks the links first and switches the `current`
symlink only after a complete upload.

### One-time setup on GitHub

Create the repository, push, then add four repository secrets under
Settings → Secrets and variables → Actions:

| Secret | Value |
|---|---|
| `SSH_PRIVATE_KEY` | private half of a deploy-only ed25519 key |
| `SSH_HOST` | server hostname or IP |
| `SSH_USER` | `deploy` |
| `SSH_KNOWN_HOSTS` | output of `ssh-keyscan -H <host>` |

`.github/workflows/deploy-hetzner.yml` is deliberately manual (Actions → Run
workflow) so it cannot fail while there is no server yet; the comment at the top
of the file says how to make it automatic. It builds the site, checks the links,
and rsyncs it to a timestamped release directory. The `current` symlink is switched
atomically, so a half-uploaded build is never served, and the last five releases
are kept for instant rollback:

```bash
ln -sfn /srv/7pro8/releases/<previous> /srv/7pro8/current.tmp
mv -Tf /srv/7pro8/current.tmp /srv/7pro8/current
```

### Migrating away from Squarespace

Keep the Squarespace subscription running until the new site is live and the DNS
has propagated. Before cancelling, download the images — the current site's
photography lives on the Squarespace CDN and disappears with the subscription.
IMAGES.md lists which page each one is on.

Old Squarespace URLs worth redirecting, since they may be linked from elsewhere:

| Old | New |
|---|---|
| `/main/maybach-x222-a1` | `/portfolio/mercedes-maybach-s-class-x222/` |
| `/main/mercedes-benz-sprinter` | `/portfolio/mercedes-benz-sprinter/` |
| `/main/mercedes-benz-v-class-a1` | `/portfolio/mercedes-benz-v-class-line-2/` |
| `/main/mercedesbenz-vclass-busmanufacture` | `/portfolio/mercedes-benz-v-class-line-1/` |
| `/main/mercedes-benz-v222-long-armortech` | `/portfolio/mercedes-benz-s-class-v222/` |
| `/main/range-rover-long-a1` | `/portfolio/range-rover-lwb/` |
| `/main/rolls-royce-ghost-ewb` | `/portfolio/rolls-royce-ghost-ewb/` |
| `/main/rolls-royce-phantom-ewb` | `/portfolio/rolls-royce-phantom-ewb/` |
| `/contact` | `/contact/` |

Nothing to add by hand: `build.py` writes the list into every release as
`_redirects.caddy` and `deploy/7pro8.rs.caddy` imports it. Every old address also has
a small redirect page, so the links survive on a host without redirect rules.

---

## Design notes

Night ground throughout, as in the presentation. Bodoni Moda — a high-contrast
didone — as the display face, Jost for labels set in the spaced capitals the deck
uses for its section headers, and a brass accent taken from interior trim.
Hairlines replace boxes and borders; the hero is a full-bleed photograph with the
headline set over it; grid sets are numbered exactly as the deck numbers them.

The one interactive element is the switch in the hero that makes the glass
opaque: it demonstrates the product instead of describing it. Nothing else
animates on load or on scroll.

The risk of this direction is photography. On a dark ground a mediocre photograph
looks worse than it does on a light one, so every image needs to be properly lit
and colour-graded before launch.

### Readability layer — and how to undo it

`"type": "legible"` in `content/site.json` switches on the last section of
`static/css/site.css`: body text at weight 360 instead of 300, lighter greys
(small text at 5.7:1 contrast instead of 3.6:1), and the smallest spaced
capitals a touch larger. Three ways back to the original, quickest first:

- **Look, don't change:** open any page with `?type=classic` (or
  `?type=legible`); the choice holds for that browser tab.
- **Switch:** set `"type": "classic"` in `content/site.json` and push.
- **Everything as it was:** the branch `type-classic` is the site exactly as
  it stood before the layer.

### Fonts

Self-hosted in `static/fonts/` (SIL Open Font License, licences included), taken
from the Fontsource packages on npm. No request goes to Google, so there is no
cookie-consent question in the EU.

Bodoni Moda has no Cyrillic. Russian headings therefore fall through, glyph by
glyph, to Playfair Display, the nearest high-contrast face that has Cyrillic.
Latin words inside a Russian heading (model names) stay in Bodoni. Jost covers
Latin, Latin-Ext and Cyrillic on its own. A browser downloads only the subsets a
page actually uses: an English page loads two files, a Russian page three.


---

## The founders page

`/founders/` covers both founders, Evgenii Abramov and Iliya Bolshakov, who have
worked together since the early 2000s. It replaced the earlier single-founder
page; the old `/founder/` address redirects. Built by
`tools/add_founders_page.py`, photography by `tools/extract_founder_images.py`.

Sections: two portraits with short bios → a two-lane timeline on a shared year
axis (block `lanes`), with a full career list per founder underneath → the
twelve-project chronicle, newest first → closing links.

**What is real and what is a placeholder**

| Real | Placeholder |
|---|---|
| Iliya's career, 2000 → 7pro8 (supplied by him) | Everything about Evgenii: bio, career, portrait |
| The project photographs and their EXIF-derived years | Every project description (marked DRAFT / ЧЕРНОВИК) |
| | Both portraits |
| | The exact year the two started working together |

Evgenii's lane is drawn dashed until his record arrives. To fill it, edit
`EVGENII_SEGMENTS` in `tools/add_founders_page.py` — same shape as Iliya's
list, one line per employer — and rerun the script and the build.

Under each project the page says where *Iliya* was working at the time. That
mapping is inferred from photograph dates and labelled as such; which projects
Evgenii worked on is not recorded anywhere yet.

### Before this page goes public

1. **Evgenii's career and portrait**, and the year they started working together.
2. **The Hummer client.** The archive names a well-known public figure. The page
   does not, and should not without that person's written agreement.
3. **The registration plate** on the home-built car is legible in the scans.
4. **Drawing credits.** The W221 sketch is signed "Chelnokov": credit it.
5. **Former employers.** Most projects on the page were done at SV-ART, A-Level,
   Avtoganza, Cardi Design and Car Fashion. Confirm what may be shown and under
   whose name.
6. **"Founded 2007" vs "a company since 2015".** The page now says both
   precisely — first partition 2007, company since 2015. The home and company
   pages still say "founded 2007"; align them.
7. **Two magazine covers** in the 2009 entry are 93 px thumbnails and will look
   blurred at any size. Replace them or drop them.

---

## Redirects

`content/site.json` → `redirects` maps old addresses to new ones: the renamed
founder page and every old Squarespace URL (`/main/maybach-x222-a1` and so on).
The build writes a meta-refresh stub for each, so they work on any static host,
and `dist/_redirects.caddy` with proper 301 rules to paste into the Caddyfile.

## A relative-URL copy for previews

`dist/` uses root-absolute links, which is correct for 7pro8.rs but breaks on
any sub-path. `python tools/make_relative.py` writes `dist-relative/` with every
internal link relative and pointing at an explicit `index.html`, and copies only
the images actually used — that is the copy published for review.
