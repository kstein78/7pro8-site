#!/usr/bin/env python3
"""
7pro8 static site builder (www.7pro8.rs).

Reads content/site.json (shared config) and content/<lang>.json (per-language
content), renders every page through templates/page.html and writes a fully
static tree to dist/ that can be served by any web server.

Usage:
    python3 build.py            # build into dist/
    python3 build.py --serve    # build, then serve dist/ on :8000
"""

import argparse
import html
import json
import os
import re
import shutil
import sys
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.path.insert(0, str(Path(__file__).parent / "tools"))
import i18n  # noqa: E402

ROOT = Path(__file__).parent.resolve()
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
TEMPLATES = ROOT / "templates"

DIST = ROOT / "dist"

# Preview builds (GitHub Pages, any staging host) must not be indexed: the draft
# should never outrank or pre-empt the real site. Set SITE_PREVIEW=1.
PREVIEW = os.environ.get("SITE_PREVIEW") == "1"

# Languages marked "hidden" in site.json (Russian since 30 Nov 2026) are not
# built at all: no pages, no switcher entry, no hreflang, no sitemap. The content
# file stays and can still be checked locally with SITE_ALL_LANGS=1.
ALL_LANGS = os.environ.get("SITE_ALL_LANGS") == "1"

MISSING_IMAGES = []


# --------------------------------------------------------------------------
# image handling
# --------------------------------------------------------------------------

PLACEHOLDER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 800" \
role="img" aria-label="{alt}">
  <rect width="1200" height="800" fill="{bg}"/>
  <g fill="none" stroke="{line}" stroke-width="2">
    <path d="M0 0 L1200 800 M1200 0 L0 800"/>
    <rect x="1" y="1" width="1198" height="798"/>
  </g>
  <rect x="360" y="330" width="480" height="140" fill="{bg}" stroke="{line}"/>
  <text x="600" y="382" font-family="Helvetica, Arial, sans-serif" font-size="26"
        fill="{text}" text-anchor="middle">photo to be supplied</text>
  <text x="600" y="424" font-family="Helvetica, Arial, sans-serif" font-size="20"
        fill="{dim}" text-anchor="middle">{short}</text>
</svg>
"""

PALETTE = {"bg": "#16181c", "line": "#33302a", "text": "#c0a265", "dim": "#6d6a64"}


def resolve_image(src, alt=""):
    """Return a usable URL for an image reference.

    If static/img/<src> exists it is used as-is. If it does not, a labelled
    SVG placeholder is generated so the layout can be reviewed before the
    photography is dropped in. Every miss is reported at the end of the build.
    """
    if not src:
        return ""
    if src.startswith(("http://", "https://", "data:")):
        return src

    rel = src.lstrip("/")
    real = STATIC / "img" / rel
    if real.exists():
        return f"/static/img/{rel}"

    if rel not in MISSING_IMAGES:
        MISSING_IMAGES.append(rel)

    ph_rel = f"_placeholder/{rel}.svg"
    ph_path = DIST / "static" / "img" / ph_rel
    ph_path.parent.mkdir(parents=True, exist_ok=True)
    short = rel
    ph_path.write_text(
        PLACEHOLDER_SVG.format(alt=html.escape(rel), short=html.escape(short), **PALETTE),
        encoding="utf-8",
    )
    return f"/static/img/{ph_rel}"


# --------------------------------------------------------------------------
# build
# --------------------------------------------------------------------------


def load(name):
    with open(CONTENT / name, encoding="utf-8") as fh:
        return json.load(fh)


# Since 30 Nov 2026 every language has its own prefix (/en/, /sr/, /de/) and the
# site root is only a language chooser: Caddy sends "/" to the visitor's saved
# choice (cookie p8lang) or browser language; templates/root.html does the same
# in JavaScript for hosts without that rule (the GitHub Pages preview).
PREFIX_ALL = True


def page_url(lang, slug, default_lang):
    """URL for a page: /<lang>/<slug>/ (the default language too, see PREFIX_ALL)."""
    prefix = "" if (lang == default_lang and not PREFIX_ALL) else f"/{lang}"
    if slug in ("", "index", "/"):
        return f"{prefix}/" if prefix else "/"
    return f"{prefix}/{slug.strip('/')}/"


UNTRANSLATED = {}


def _prefix_hrefs(node, lang):
    """Internal links of a hand-written content file get the language prefix,
    the same as i18n.transform does for generated languages."""
    if isinstance(node, dict):
        return {k: (i18n.localise_href(v, lang) if k == "href" and isinstance(v, str)
                    and not v.startswith(f"/{lang}/") else _prefix_hrefs(v, lang))
                for k, v in node.items()}
    if isinstance(node, list):
        return [_prefix_hrefs(v, lang) for v in node]
    return node


def content_for(lang):
    """Hand-written content/<lang>.json wins; otherwise generate from the
    English source and content/i18n/<lang>.json."""
    path = CONTENT / f"{lang}.json"
    if path.exists():
        data = load(f"{lang}.json")
        if PREFIX_ALL and lang == "en":
            data = _prefix_hrefs(data, lang)
        return data
    data, missing = i18n.generate(lang)
    if data is not None:
        UNTRANSLATED[lang] = missing
    return data



def snippet(text: str, limit: int = 160) -> str:
    """Search results show about 155-160 characters of a description. Whole
    sentences are kept up to that length; if that leaves too little, the text
    is cut at a word and marked. A first sentence longer than the limit is
    kept whole."""
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = parts[0]
    for part in parts[1:]:
        if len(out) + 1 + len(part) > limit:
            break
        out += " " + part
    if len(out) < 100:                      # one short sentence: add words
        cut = text[:limit - 1]
        out = cut[:cut.rindex(" ")].rstrip(" ,;:—–-") + "…"
    return out


_HEADING = re.compile(r"(<(h[1-3])\b[^>]*>)(.*?)(</\2>)", re.S)
_HYPHENATED = re.compile(r"(?<![\w&-])(\w+(?:-\w+)+)(?![\w-])")


def keep_hyphenated(page: str) -> str:
    """Headings are narrow and balanced, and the browser is free to break at
    a hyphen: "Mercedes-/Benz Sprinter", "S-/Class V222". Short hyphenated
    words in h1-h3 are kept on one line."""
    def heading(m):
        inner = m.group(3)
        if "<" in inner:            # nested markup: leave alone
            return m.group(0)
        inner = _HYPHENATED.sub(
            lambda w: f'<span class="nb">{w.group(1)}</span>' if len(w.group(1)) <= 16 else w.group(1),
            inner)
        return m.group(1) + inner + m.group(4)
    return _HEADING.sub(heading, page)

def build():
    MISSING_IMAGES.clear()
    UNTRANSLATED.clear()

    site = load("site.json")
    if not ALL_LANGS:
        site["languages"] = [l for l in site["languages"] if not l.get("hidden")]
    default_lang = site["default_language"]
    langs = [l["code"] for l in site["languages"]]

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.globals["img"] = resolve_image
    env.filters["snippet"] = snippet
    env.globals["build_year"] = date.today().year
    env.globals["preview"] = PREVIEW

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    # static assets
    shutil.copytree(STATIC, DIST / "static", dirs_exist_ok=True)
    # /favicon.ico at the root: browsers and search engines ask for it there.
    shutil.copy2(STATIC / "favicon.ico", DIST / "favicon.ico")

    all_urls = []
    page_template = env.get_template("page.html")

    available = {
        l["code"] for l in site["languages"]
        if (CONTENT / f"{l['code']}.json").exists() or (CONTENT / "i18n" / f"{l['code']}.json").exists()
    }

    for lang_meta in site["languages"]:
        lang = lang_meta["code"]
        data = content_for(lang)
        if data is None:
            print(f"  skip {lang}: no content file and no translation table")
            continue

        # Draft pages ("draft": true — e.g. the full founders page kept for
        # further editing) exist only in preview builds, never in production.
        pages = [p for p in data["pages"] if PREVIEW or not p.get("draft")]
        # every page needs to know where its siblings live, for the nav and
        # for the language switcher
        for page in pages:
            page["url"] = page_url(lang, page["slug"], default_lang)

        by_slug = {p["slug"]: p for p in pages}

        for page in pages:
            alternates = []
            for other in site["languages"]:
                if other["code"] not in langs:
                    continue
                alternates.append(
                    {
                        "code": other["code"],
                        "hreflang": other.get("html_lang", other["code"]),
                        "label": other["label"],
                        "url": page_url(other["code"], page["slug"], default_lang),
                        "current": other["code"] == lang,
                        "available": other["code"] in available,
                    }
                )

            nav = []
            for item in data["nav"]:
                target = by_slug.get(item["slug"])
                if not target:
                    continue
                nav.append(
                    {
                        "label": item["label"],
                        "url": target["url"],
                        "current": target["slug"] == page["slug"],
                    }
                )

            rendered = page_template.render(
                site=site,
                lang=lang,
                lang_meta=lang_meta,
                data=data,
                page=page,
                nav=nav,
                alternates=alternates,
                pages=by_slug,
            )

            out_dir = DIST / page["url"].strip("/")
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(keep_hyphenated(rendered), encoding="utf-8")

            if not page.get("noindex") and not page.get("draft"):
                base = site["base_url"].rstrip("/")
                all_urls.append((
                    base + page["url"],
                    page.get("changed", ""),
                    [(a["hreflang"], base + a["url"]) for a in alternates if a["available"]]
                    + ([("x-default", base + "/")] if PREFIX_ALL else
                       [("x-default", base + a["url"]) for a in alternates
                        if a["code"] == default_lang and a["available"]]),
                ))

        print(f"  {lang}: {len(pages)} pages")

    # sitemap + robots
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
               ' xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    built = date.today().isoformat()
    for url, changed, langs_of in all_urls:
        sitemap.append("  <url>")
        sitemap.append(f"    <loc>{html.escape(url)}</loc>")
        sitemap.append(f"    <lastmod>{changed or built}</lastmod>")
        for code, href in langs_of:
            sitemap.append(
                f'    <xhtml:link rel="alternate" hreflang="{code}" href="{html.escape(href)}"/>')
        sitemap.append("  </url>")
    sitemap.append("</urlset>")
    (DIST / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")

    # The root: a language chooser (see PREFIX_ALL). Caddy normally redirects "/"
    # before this file is reached; it is the fallback and the preview's entry.
    if PREFIX_ALL:
        (DIST / "index.html").write_text(
            env.get_template("root.html").render(
                site=site, langs=[l for l in site["languages"]],
                default_lang=default_lang, preview=PREVIEW),
            encoding="utf-8")

    # Redirect stubs: old addresses (the Squarespace site, renamed pages, and
    # since 30 Nov 2026 the English pages that used to live at the root) keep
    # working on any static host. The Caddyfile gets proper 301s as well.
    redirects = dict(site.get("redirects", {}))
    if PREFIX_ALL:
        redirects = {old: f"{default_lang}/{new}" for old, new in redirects.items()}
        for page in content_for(default_lang)["pages"]:
            if page["slug"] and not page.get("draft"):
                redirects.setdefault(page["slug"].strip("/") + "/", f"{default_lang}/{page['slug'].strip('/')}/")
    REDIRECT_HTML = (
        '<!DOCTYPE html><html><head><meta charset="utf-8">'
        '<title>Moved</title><meta name="robots" content="noindex">'
        '<link rel="canonical" href="{abs}">'
        '<meta http-equiv="refresh" content="0; url=/{new}"></head>'
        '<body><a href="/{new}">{abs}</a></body></html>\n'
    )
    for old, new in redirects.items():
        stub = DIST / old.strip("/") / "index.html"
        if stub.exists():
            continue
        stub.parent.mkdir(parents=True, exist_ok=True)
        stub.write_text(
            REDIRECT_HTML.format(new=new, abs=site["base_url"].rstrip("/") + "/" + new),
            encoding="utf-8",
        )
    caddy = ["# generated by build.py — imported inside the www.7pro8.rs block"]
    for old, new in redirects.items():
        caddy.append(f"redir /{old.rstrip('/')} /{new} permanent")
        caddy.append(f"redir /{old} /{new} permanent")
    (DIST / "_redirects.caddy").write_text("\n".join(caddy) + "\n", encoding="utf-8")

    (DIST / "404.html").write_text(
        env.get_template("404.html").render(site=site), encoding="utf-8"
    )

    # Service page: the photo inventory. Never linked, never indexed, never in
    # the sitemap — it exists so the photography can be judged without opening
    # every page and guessing. See tools/photo_audit.py.
    import photo_audit  # noqa: E402

    rows = photo_audit.collect(default_lang if (CONTENT / f"{default_lang}.json").exists() else "en")
    order = ["missing", "replace", "tight", "ok", "good"]
    counts = photo_audit.summary(rows)
    photos_dir = DIST / "_photos"
    photos_dir.mkdir(parents=True, exist_ok=True)
    (photos_dir / "index.html").write_text(
        env.get_template("photos.html").render(
            site=site,
            rows=rows,
            tally=[(v, counts[v]) for v in order if v in counts],
            unused=photo_audit.unused(),
            generated=date.today().isoformat(),
        ),
        encoding="utf-8",
    )
    flagged = sum(counts.get(v, 0) for v in ("missing", "replace", "tight"))
    print(f"  photo inventory: {len(rows)} images, {flagged} flagged — /_photos/")

    if PREVIEW:
        (DIST / "robots.txt").write_text(
            "# preview build — not for indexing\nUser-agent: *\nDisallow: /\n",
            encoding="utf-8",
        )
    else:
        (DIST / "robots.txt").write_text(
            "User-agent: *\nAllow: /\nDisallow: /_photos/\n\nSitemap: "
            + site["base_url"].rstrip("/")
            + "/sitemap.xml\n",
            encoding="utf-8",
        )

    print(f"\nBuilt {len(all_urls)} pages into {DIST}"
          + (" (preview: noindex)" if PREVIEW else ""))

    for lang, missing in UNTRANSLATED.items():
        report = DIST / f"_untranslated-{lang}.txt"
        report.write_text("\n".join(missing) + ("\n" if missing else ""), encoding="utf-8")
        state = f"{len(missing)} strings still in English" if missing else "fully translated"
        print(f"{lang}: {state}" + (f" (see {report.name})" if missing else ""))

    if MISSING_IMAGES:
        report = DIST / "_missing-images.txt"
        report.write_text("\n".join(sorted(MISSING_IMAGES)) + "\n", encoding="utf-8")
        print(
            f"{len(MISSING_IMAGES)} image slots are still placeholders "
            f"(list written to {report.name}; see IMAGES.md)"
        )
    return 0


def serve(port=8000):
    import http.server
    import socketserver

    os.chdir(DIST)
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", port), handler) as httpd:
        print(f"serving {DIST.name}/ on http://localhost:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    rc = build()
    if args.serve:
        serve(args.port)
    sys.exit(rc)
