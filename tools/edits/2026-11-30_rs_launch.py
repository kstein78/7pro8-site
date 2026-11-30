"""30.11: before the move to Hetzner and 7pro8.rs (Kosta).

1. Russian version hidden (site.json, build.py); no mention of Russia or of
   7pro8.com outside the founders' bios: "Russian" dropped from the
   correspondence languages, ZiL-41047 in the project table becomes
   "Executive limousine", the form subject says 7pro8.rs.
2. Telegram edits: "Tooling multiplies craftsmanship" (manufacturing),
   no comma in the home headline, founders page = pagehead + portraits only;
   the full page is kept as a draft at /founders/full/ (built in previews only).
   The V-Class line 1 cover is a file change (static/img), not in here.
3. VLE renders: home VLE block, a VLE card first on Projects, a lead image and
   a two-render gallery on the VLE page, VLE share image.
4. SEO: keyword titles for home, product, engineering, manufacturing,
   availability, partners, contact; descriptions for engineering, contact,
   founders; ui.home for breadcrumbs.

Usage: python3 -I tools/edits/2026-11-30_rs_launch.py   (run once)
"""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import i18n  # noqa: E402


def load(p):
    raw = p.read_text(encoding="utf-8")
    d = json.loads(raw)
    assert json.dumps(d, ensure_ascii=False, indent=2) + "\n" == raw, p
    return d


def save(p, d):
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def page(d, slug):
    hits = [p for p in d["pages"] if p["slug"] == slug]
    assert len(hits) == 1, slug
    return hits[0]


def block(pg, **match):
    hits = [b for b in pg["blocks"] if all(b.get(k) == v for k, v in match.items())]
    assert len(hits) == 1, (pg["slug"], match, len(hits))
    return hits[0]


# English text -> (German, Serbian). Every new or changed EN string.
T = {}


def tr(en, de, sr):
    T[en] = (de, sr)
    return en


en_p = ROOT / "content" / "en.json"
ru_p = ROOT / "content" / "ru.json"
en = load(en_p)
ru = load(ru_p)

# ---------------------------------------------------------------- 1. Russia, domain
part = page(en, "partners")
form = block(part, type="form")
assert form["subject"] == "Partner enquiry from 7pro8.com"
form["subject"] = tr("Partner enquiry from 7pro8.rs", "Partneranfrage über 7pro8.rs", "Upit partnera sa 7pro8.rs")
rform = block(page(ru, "partners"), type="form")
assert rform["subject"] == "Запрос партнёра с 7pro8.com"
rform["subject"] = "Запрос партнёра с 7pro8.rs"

LANG_EN = ("we correspond in English, German, Serbian and Russian.", "we correspond in English, German and Serbian.")
LANG_EN2 = ("We correspond in English, German, Serbian and Russian.", "We correspond in English, German and Serbian.")
LANG_DE = ("Englisch, Deutsch, Serbisch und Russisch", "Englisch, Deutsch und Serbisch")
LANG_SR = ("engleskom, nemačkom, srpskom i ruskom", "engleskom, nemačkom i srpskom")
de_tab, sr_tab = i18n.load_table("de"), i18n.load_table("sr")
for slug, idx, (old, new) in (("company", 0, LANG_EN), ("contact", 1, LANG_EN2)):
    pg = page(en, slug)
    b = [b for b in pg["blocks"] if b["type"] == "split" and any(old in s for s in b.get("body", []))]
    assert len(b) == 1, slug
    s_old = b[0]["body"][idx]
    assert old in s_old
    s_new = s_old.replace(old, new)
    de_old, sr_old = de_tab[i18n.key(s_old)], sr_tab[i18n.key(s_old)]
    assert LANG_DE[0] in de_old and LANG_SR[0] in sr_old
    b[0]["body"][idx] = tr(s_new, de_old.replace(*LANG_DE), sr_old.replace(*LANG_SR))

table = block(page(en, "range"), type="table")
zil = [r for r in table["rows"] if r[0] == "ZiL-41047"]
assert len(zil) == 1
zil[0][0] = tr("Executive limousine", "Repräsentationslimousine", "Reprezentativna limuzina")
rtable = block(page(ru, "range"), type="table")
rzil = [r for r in rtable["rows"] if r[0].startswith("ЗиЛ")]
assert len(rzil) == 1, [r[0] for r in rtable["rows"]]
rzil[0][0] = "Представительский лимузин"

# ---------------------------------------------------------------- 2. Telegram edits
hero = block(page(en, ""), type="hero")
assert hero["title"] == "Privacy partitions, built in series"
hero["title"] = tr("Privacy partitions built in series",
                   "Trennwände aus der Serienfertigung", "Pregrade iz serijske proizvodnje")

for d, old, new, tag in (
    (en, "Why tooling matters more than craftsmanship", "Tooling multiplies craftsmanship",
     "Tooling multiplies craftsmanship — how our partitions are made"),
    (ru, "Почему оснастка важнее мастерства", "Оснастка умножает мастерство",
     "Оснастка умножает мастерство — как делаются наши перегородки"),
):
    pg = page(d, "manufacturing")
    ph = block(pg, type="pagehead")
    assert ph["title"] == old and pg["title_tag"] == old
    ph["title"] = new
    pg["title_tag"] = tag
tr("Tooling multiplies craftsmanship", "Werkzeug vervielfacht Handwerkskunst", "Alat umnožava majstorstvo")
tr("Tooling multiplies craftsmanship — how our partitions are made",
   "Werkzeug vervielfacht Handwerkskunst — so entstehen unsere Trennwände",
   "Alat umnožava majstorstvo — kako nastaju naše pregrade")

FULL = {"en": ("Founders — full version (draft)",), "ru": ("Основатели — полная версия (черновик)",)}
for d, lang, desc in (
    (en, "en", tr("Evgenii Abramov and Ilya Bolshakov, the founders of 7pro8: both in the industry since "
                  "the early nineties, working as their own team since 2009 and as 7pro8 since 2015.",
                  "Evgenii Abramov und Ilya Bolshakov, die Gründer von 7pro8: beide seit Anfang der "
                  "Neunziger in der Branche, seit 2009 als eigenes Team, seit 2015 als 7pro8.",
                  "Evgenii Abramov i Ilya Bolshakov, osnivači kompanije 7pro8: obojica u ovoj grani od "
                  "početka devedesetih, kao svoj tim od 2009, a kao 7pro8 od 2015. godine.")),
    (ru, "ru", "Евгений Абрамов и Илья Большаков, основатели 7pro8: оба в отрасли с начала девяностых, "
               "своей командой — с 2009 года, как 7pro8 — с 2015 года."),
):
    pg = page(d, "founders")
    assert [b["type"] for b in pg["blocks"]] == ["pagehead", "duo", "lanes", "chronicle", "note", "cta"]
    full = copy.deepcopy(pg)
    full["slug"] = "founders/full"
    full["title_tag"] = FULL[lang][0]
    full["draft"] = True
    full["noindex"] = True
    pg["blocks"] = pg["blocks"][:2]
    pg["description"] = desc
    d["pages"].insert(d["pages"].index(pg) + 1, full)
tr("Founders — full version (draft)", "Gründer — vollständige Fassung (Entwurf)", "Osnivači — puna verzija (nacrt)")

# ---------------------------------------------------------------- 3. VLE renders
for d, alt in ((en, tr("Render of the 7pro8 partition for the Mercedes-Benz VLE",
                       "Rendering der 7pro8-Trennwand für den Mercedes-Benz VLE",
                       "Render pregrade 7pro8 za Mercedes-Benz VLE")),
               (ru, "Рендер перегородки 7pro8 для Mercedes-Benz VLE")):
    b = [b for b in page(d, "")["blocks"] if b.get("image", {}).get("src") == "home/vle-development.jpg"]
    assert len(b) == 1
    b[0]["image"]["src"] = "vle/render-front-purple.jpg"
    b[0]["image"]["alt"] = alt

for d, card in (
    (en, {"href": "/vle/", "title": "Mercedes-Benz VLE",
          "meta": tr("Two full-size lines and VLE Lite · ready in 2027",
                     "Zwei vollwertige Linien und VLE Lite · fertig 2027",
                     "Dve pune linije i VLE Lite · spremno 2027."),
          "tag": "In development", "tag_kind": "dev", "image": "vle/render-detail-amber.jpg"}),
    (ru, {"href": "/ru/vle/", "title": "Mercedes-Benz VLE",
          "meta": "Две полноразмерные линии и VLE Lite · готовность 2027",
          "tag": "В разработке", "tag_kind": "dev", "image": "vle/render-detail-amber.jpg"}),
):
    pj = block(page(d, "portfolio"), type="projects")
    assert not any("vle" in i["href"] for i in pj["items"])
    pj["items"].insert(0, card)

VLE = {
    "en": dict(
        alt=tr("Render of the Mercedes-Benz VLE partition: veneer, leather and contour lighting",
               "Rendering der Trennwand für den Mercedes-Benz VLE: Furnier, Leder und Konturbeleuchtung",
               "Render pregrade za Mercedes-Benz VLE: furnir, koža i konturno osvetljenje"),
        caption=tr("Design render of the partition in development",
                   "Design-Rendering der Trennwand in Entwicklung",
                   "Dizajnerski render pregrade u razvoju"),
        gtitle=tr("First renders", "Erste Renderings", "Prvi renderi"),
        g1=tr("Veneer rail and contour lighting", "Furnierleiste und Konturbeleuchtung",
              "Furnirana letvica i konturno osvetljenje"),
        g2=tr("Side module with umbrella stowage", "Seitenmodul mit Schirmhalter",
              "Bočni modul sa držačem za kišobran")),
    "ru": dict(alt="Рендер перегородки для Mercedes-Benz VLE: шпон, кожа и контурная подсветка",
               caption="Дизайн-рендер перегородки в разработке",
               gtitle="Первые рендеры",
               g1="Планка из шпона и контурная подсветка",
               g2="Боковой модуль с держателем для зонта"),
}
for d, lang in ((en, "en"), (ru, "ru")):
    v = VLE[lang]
    pg = page(d, "vle")
    assert [b["type"] for b in pg["blocks"]] == ["pagehead", "split", "grid", "note", "cta"]
    pg["share_image"] = "share/vle-share.jpg"
    pg["blocks"][0]["image"] = {"src": "vle/render-front-amber.jpg", "alt": v["alt"], "caption": v["caption"]}
    pg["blocks"].insert(2, {"type": "gallery", "cols": 2, "title": v["gtitle"], "items": [
        {"src": "vle/render-detail-purple.jpg", "alt": v["g1"], "caption": v["g1"]},
        {"src": "vle/render-side-purple.jpg", "alt": v["g2"], "caption": v["g2"]},
    ]})

# ---------------------------------------------------------------- 4. SEO
SEO_TITLES = {
    "": ("7pro8 — interior partitions for premium vehicles",
         tr("7pro8 — privacy partitions for luxury vehicles",
            "7pro8 — Trennwände für Luxusfahrzeuge", "7pro8 — pregrade za luksuzna vozila")),
    "product": ("What a 7pro8 partition adds, and what it leaves alone",
                tr("Vehicle privacy partition — what it adds and what it leaves alone",
                   "Fahrzeug-Trennwand — was sie hinzufügt und was sie unberührt lässt",
                   "Pregrada za vozilo — šta donosi, a šta ostavlja netaknuto")),
    "capabilities": ("The full cycle in-house — design, engineering, tooling, production",
                     tr("Vehicle interior engineering — design, CAD, tooling, production",
                        "Engineering für Fahrzeuginterieurs — Design, CAD, Werkzeugbau, Fertigung",
                        "Inženjering enterijera vozila — dizajn, CAD, alati, proizvodnja")),
    "range": ("What 7pro8 can supply today — model programme and project history",
              tr("Partitions available to order — models in series and in development",
                 "Trennwände zum Bestellen — Modelle in Serie und in Entwicklung",
                 "Pregrade za poručivanje — modeli u seriji i u razvoju")),
    "partners": ("Working with 7pro8 — scope, responsibilities and lead times",
                 tr("Partition kits for dealers and coachbuilders — working with 7pro8",
                    "Trennwand-Bausätze für Händler und Karosseriebauer — Zusammenarbeit mit 7pro8",
                    "Kompleti pregrada za dilere i ateljee za prenamenu — saradnja sa 7pro8")),
    "contact": ("Contact 7pro8 — Serbia",
                tr("Contact 7pro8 — order a partition or interior engineering",
                   "Kontakt 7pro8 — Trennwand oder Interieur-Engineering anfragen",
                   "Kontakt 7pro8 — porudžbina pregrade ili inženjeringa enterijera")),
}
for slug, (old, new) in SEO_TITLES.items():
    pg = page(en, slug)
    assert pg["title_tag"] == old, (slug, pg["title_tag"])
    pg["title_tag"] = new

SEO_DESC = {
    "capabilities": tr(
        "Engineering for your own interior project: 3D scanning, design, CAD surfaces and mechanisms, "
        "tooling and series production of partitions — one team, one point of contact, one line of responsibility.",
        "Engineering für Ihr eigenes Interieurprojekt: 3D-Scan, Design, CAD-Flächen und Mechanismen, "
        "Werkzeugbau und Serienfertigung von Trennwänden — ein Team, ein Ansprechpartner, eine Verantwortung.",
        "Inženjering za vaš sopstveni projekat enterijera: 3D skeniranje, dizajn, CAD površine i mehanizmi, "
        "alati i serijska proizvodnja pregrada — jedan tim, jedan kontakt, jedna odgovornost."),
    "contact": tr(
        "Contact 7pro8 in Serbia to order privacy partitions or engineering for your own vehicle interior "
        "project. Partner enquiries are answered within two working days.",
        "Kontaktieren Sie 7pro8 in Serbien, um Trennwände oder Engineering für Ihr eigenes Fahrzeuginterieur "
        "anzufragen. Partneranfragen beantworten wir innerhalb von zwei Werktagen.",
        "Kontaktirajte 7pro8 u Srbiji za porudžbinu pregrada ili inženjering za vaš projekat enterijera vozila. "
        "Na upite partnera odgovaramo u roku od dva radna dana."),
}
for slug, desc in SEO_DESC.items():
    page(en, slug)["description"] = desc

en["ui"]["home"] = tr("Home", "Startseite", "Početna")
ru["ui"]["home"] = "Главная"

# ---------------------------------------------------------------- write
save(en_p, en)
save(ru_p, ru)
for lang, n in (("de", 0), ("sr", 1)):
    p = ROOT / "content" / "i18n" / f"{lang}.8.json"
    assert not p.exists()
    save(p, {i18n.key(k): v[n] for k, v in T.items()})
print(f"en, ru edited; {len(T)} strings into de.8.json and sr.8.json")
