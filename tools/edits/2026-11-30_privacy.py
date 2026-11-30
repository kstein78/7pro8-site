#!/usr/bin/env python3
"""30 Nov 2026 — privacy policy page, cookie-consent strings, footer links.

Adds to content/en.json:
  * ui strings for the consent banner and the footer (privacy, cookie settings)
  * the page "privacy" (EN master)
Adds the same ui strings to the hidden, hand-written content/ru.json.
Writes content/i18n/de.9.json and sr.9.json: DE/SR for every new English
string, keyed by i18n.key() of the English text.

Run once from the repo root; re-running replaces the page and the strings.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import i18n  # noqa: E402

UPDATED = "30 November 2026"

UI = {
    "privacy": ("Privacy policy", "Datenschutzerklärung", "Politika privatnosti", "Политика конфиденциальности"),
    "cookie_settings": ("Cookie settings", "Cookie-Einstellungen", "Podešavanja kolačića", "Настройки cookie"),
    "consent_title": ("Analytics cookies", "Analyse-Cookies", "Analitički kolačići", "Cookie аналитики"),
    "consent_text": (
        "We would like to use Google Analytics to see which pages are useful. It sets cookies and runs only if you allow it.",
        "Wir würden gern Google Analytics nutzen, um zu sehen, welche Seiten hilfreich sind. Es setzt Cookies und läuft nur, wenn Sie zustimmen.",
        "Želeli bismo da koristimo Google Analytics da vidimo koje stranice su korisne. Postavlja kolačiće i radi samo ako to dozvolite.",
        "Мы хотели бы использовать Google Analytics, чтобы видеть, какие страницы полезны. Он ставит cookie и работает только с вашего согласия.",
    ),
    "consent_more": ("Details", "Details", "Detalji", "Подробнее"),
    "consent_accept": ("Allow", "Zulassen", "Dozvoli", "Разрешить"),
    "consent_decline": ("Decline", "Ablehnen", "Odbij", "Отклонить"),
}

EMAIL = "7pro8design@gmail.com"

# (EN, DE, SR) for every block string of the page, in order.
T = {}


def t(en, de, sr):
    T[en] = (de, sr)
    return en


PAGE = {
    "slug": "privacy",
    "title": t("Privacy policy", "Datenschutzerklärung", "Politika privatnosti"),
    "title_tag": t("Privacy policy — 7pro8", "Datenschutzerklärung — 7pro8", "Politika privatnosti — 7pro8"),
    "description": t(
        "How 7PRO8 DOO handles personal data on www.7pro8.rs: hosting, cookies, Google Analytics with consent, enquiries and your rights.",
        "Wie die 7PRO8 DOO personenbezogene Daten auf www.7pro8.rs verarbeitet: Hosting, Cookies, Google Analytics mit Einwilligung, Anfragen und Ihre Rechte.",
        "Kako 7PRO8 DOO obrađuje podatke o ličnosti na www.7pro8.rs: hosting, kolačići, Google Analytics uz pristanak, upiti i vaša prava.",
    ),
    "blocks": [
        {
            "type": "pagehead",
            "kicker": t("Legal", "Rechtliches", "Pravne informacije"),
            "title": t("Privacy policy", "Datenschutzerklärung", "Politika privatnosti"),
            "lead": t(
                f"How 7PRO8 DOO handles personal data on www.7pro8.rs. Last updated: {UPDATED}.",
                "Wie die 7PRO8 DOO personenbezogene Daten auf www.7pro8.rs verarbeitet. Stand: 30. November 2026.",
                "Kako 7PRO8 DOO obrađuje podatke o ličnosti na www.7pro8.rs. Poslednja izmena: 30. novembar 2026.",
            ),
        },
        {
            "type": "prose",
            "title": t("Who is responsible", "Verantwortlicher", "Rukovalac"),
            "body": [
                t(
                    "The controller is 7PRO8 DOO Rakovac, Beočinski put 2, 21299 Rakovac, Serbia; company registration number 21899852, tax ID (PIB) 113613015. For any question about your data, write to "
                    + EMAIL + ".",
                    "Verantwortlich ist die 7PRO8 DOO Rakovac, Beočinski put 2, 21299 Rakovac, Serbien; Matrikelnummer 21899852, Steuernummer (PIB) 113613015. Fragen zu Ihren Daten richten Sie bitte an "
                    + EMAIL + ".",
                    "Rukovalac je 7PRO8 DOO Rakovac, Beočinski put 2, 21299 Rakovac, Srbija; matični broj 21899852, PIB 113613015. Za sva pitanja o vašim podacima pišite na "
                    + EMAIL + ".",
                ),
                t(
                    "We process personal data under the Law on Personal Data Protection of the Republic of Serbia (Official Gazette RS no. 87/2018) and, for visitors in the European Union, under the General Data Protection Regulation (GDPR, Regulation (EU) 2016/679).",
                    "Wir verarbeiten personenbezogene Daten nach dem serbischen Gesetz über den Schutz personenbezogener Daten (Amtsblatt RS Nr. 87/2018) und für Besucher in der Europäischen Union nach der Datenschutz-Grundverordnung (DSGVO, Verordnung (EU) 2016/679).",
                    "Podatke o ličnosti obrađujemo u skladu sa Zakonom o zaštiti podataka o ličnosti („Službeni glasnik RS”, br. 87/2018), a za posetioce iz Evropske unije i u skladu sa Opštom uredbom o zaštiti podataka (GDPR, Uredba (EU) 2016/679).",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("Visiting the site", "Besuch der Website", "Poseta sajtu"),
            "body": [
                t(
                    "The site runs on a server of Hetzner Online GmbH in Germany. To deliver a page, the server has to process your IP address, the address requested, your browser's identification and the time of the request. The server does not keep access logs. Legal basis: our legitimate interest in running a secure website (GDPR Art. 6(1)(f)).",
                    "Die Website läuft auf einem Server der Hetzner Online GmbH in Deutschland. Um eine Seite auszuliefern, muss der Server Ihre IP-Adresse, die aufgerufene Adresse, die Kennung Ihres Browsers und den Zeitpunkt der Anfrage verarbeiten. Zugriffsprotokolle werden nicht gespeichert. Rechtsgrundlage: unser berechtigtes Interesse am sicheren Betrieb der Website (Art. 6 Abs. 1 lit. f DSGVO).",
                    "Sajt radi na serveru kompanije Hetzner Online GmbH u Nemačkoj. Da bi isporučio stranicu, server mora da obradi vašu IP adresu, traženu adresu, oznaku vašeg pregledača i vreme zahteva. Server ne čuva evidenciju pristupa. Pravni osnov: naš legitimni interes za bezbedan rad sajta (član 6. stav 1. tačka (f) GDPR).",
                ),
                t(
                    "Fonts and images come from our own server. Without your consent the site loads nothing from third parties.",
                    "Schriften und Bilder kommen von unserem eigenen Server. Ohne Ihre Einwilligung lädt die Website nichts von Dritten.",
                    "Fontovi i slike dolaze sa našeg servera. Bez vašeg pristanka sajt ne učitava ništa od trećih strana.",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("Cookies", "Cookies", "Kolačići"),
            "list": [
                t(
                    "p8lang — remembers the language you chose; kept for 1 year. It is set only when you pick a language and serves a function you asked for, so it needs no consent.",
                    "p8lang — merkt sich die gewählte Sprache; Speicherdauer 1 Jahr. Wird nur gesetzt, wenn Sie eine Sprache wählen, und dient einer von Ihnen gewünschten Funktion; daher ist keine Einwilligung nötig.",
                    "p8lang — pamti jezik koji ste izabrali; čuva se 1 godinu. Postavlja se samo kada izaberete jezik i služi funkciji koju ste sami zatražili, pa za njega nije potreban pristanak.",
                ),
                t(
                    "p8consent — stores your choice about analytics; kept for 6 months.",
                    "p8consent — speichert Ihre Entscheidung zur Analyse; Speicherdauer 6 Monate.",
                    "p8consent — čuva vaš izbor u vezi sa analitikom; čuva se 6 meseci.",
                ),
                t(
                    "_ga and _ga_<ID> — Google Analytics; kept for 2 years; set only after you allow analytics.",
                    "_ga und _ga_<ID> — Google Analytics; Speicherdauer 2 Jahre; nur nach Ihrer Zustimmung.",
                    "_ga i _ga_<ID> — Google Analytics; čuvaju se 2 godine; postavljaju se samo kada dozvolite analitiku.",
                ),
            ],
        },
        {
            "type": "prose",
            "anchor": "analytics",
            "title": t("Google Analytics", "Google Analytics", "Google Analytics"),
            "body": [
                t(
                    "If you allow it, we use Google Analytics 4 to count visits and see which pages are useful. The provider is Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Ireland. Google signals and ad personalisation are switched off. Google Analytics 4 does not log or store IP addresses. Visit-level analytics data is kept for 2 months.",
                    "Wenn Sie zustimmen, nutzen wir Google Analytics 4, um Besuche zu zählen und zu sehen, welche Seiten hilfreich sind. Anbieter ist die Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland. Google Signals und personalisierte Werbung sind deaktiviert. Google Analytics 4 protokolliert und speichert keine IP-Adressen. Daten auf Ebene einzelner Besuche werden 2 Monate aufbewahrt.",
                    "Ako to dozvolite, koristimo Google Analytics 4 da brojimo posete i vidimo koje stranice su korisne. Pružalac usluge je Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irska. Google signali i personalizacija oglasa su isključeni. Google Analytics 4 ne beleži i ne čuva IP adrese. Podaci na nivou pojedinačnih poseta čuvaju se 2 meseca.",
                ),
                t(
                    "Data may be transferred to Google LLC in the USA. For transfers from the EU, Google relies on the EU–US Data Privacy Framework (Commission adequacy decision of 10 July 2023).",
                    "Daten können an die Google LLC in den USA übermittelt werden. Für Übermittlungen aus der EU stützt sich Google auf das EU-US Data Privacy Framework (Angemessenheitsbeschluss der Kommission vom 10. Juli 2023).",
                    "Podaci mogu biti preneti kompaniji Google LLC u SAD. Za prenos iz EU Google se oslanja na EU–US Data Privacy Framework (odluka Evropske komisije o adekvatnosti od 10. jula 2023).",
                ),
                t(
                    "Legal basis: your consent (GDPR Art. 6(1)(a); Art. 12 of the Serbian Law on Personal Data Protection). Without consent the analytics script is not loaded at all. You can withdraw consent at any time with “Cookie settings” at the bottom of every page; the analytics cookies are then deleted. More in Google's privacy policy: policies.google.com/privacy.",
                    "Rechtsgrundlage: Ihre Einwilligung (Art. 6 Abs. 1 lit. a DSGVO; Art. 12 des serbischen Datenschutzgesetzes). Ohne Einwilligung wird das Analyse-Skript gar nicht geladen. Sie können die Einwilligung jederzeit über „Cookie-Einstellungen“ unten auf jeder Seite widerrufen; die Analyse-Cookies werden dann gelöscht. Mehr in der Datenschutzerklärung von Google: policies.google.com/privacy.",
                    "Pravni osnov: vaš pristanak (član 6. stav 1. tačka (a) GDPR; član 12. Zakona o zaštiti podataka o ličnosti). Bez pristanka analitički skript se uopšte ne učitava. Pristanak možete u svakom trenutku povući preko „Podešavanja kolačića” na dnu svake stranice; analitički kolačići se tada brišu. Više u Google-ovoj politici privatnosti: policies.google.com/privacy.",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("When you contact us", "Wenn Sie uns kontaktieren", "Kada nam se obratite"),
            "body": [
                t(
                    "When you write or call us by email, phone, WhatsApp, Viber or Telegram, we use what you send — name, contact details, the content of the message — to answer and to prepare a possible cooperation. The enquiry form on this site opens your own email program; nothing is sent through the site itself.",
                    "Wenn Sie uns per E-Mail, Telefon, WhatsApp, Viber oder Telegram kontaktieren, nutzen wir Ihre Angaben — Name, Kontaktdaten, Inhalt der Nachricht —, um zu antworten und eine mögliche Zusammenarbeit vorzubereiten. Das Anfrageformular auf dieser Website öffnet Ihr eigenes E-Mail-Programm; über die Website selbst wird nichts gesendet.",
                    "Kada nam pišete ili nas pozovete putem e-pošte, telefona, WhatsApp-a, Viber-a ili Telegram-a, koristimo ono što pošaljete — ime, kontakt podatke, sadržaj poruke — da bismo odgovorili i pripremili moguću saradnju. Obrazac za upit na ovom sajtu otvara vaš program za e-poštu; preko samog sajta ništa se ne šalje.",
                ),
                t(
                    "Legal basis: steps prior to a contract (GDPR Art. 6(1)(b)) and our legitimate interest in answering business enquiries (Art. 6(1)(f)). Our email runs on Google's Gmail; the messengers are run by their own providers under their own privacy policies. We keep correspondence as long as the enquiry and any cooperation that follows require, and longer only where the law obliges us to keep business records.",
                    "Rechtsgrundlage: vorvertragliche Maßnahmen (Art. 6 Abs. 1 lit. b DSGVO) und unser berechtigtes Interesse an der Beantwortung geschäftlicher Anfragen (Art. 6 Abs. 1 lit. f DSGVO). Unsere E-Mail läuft über Gmail von Google; die Messenger werden von ihren eigenen Anbietern nach deren Datenschutzbestimmungen betrieben. Korrespondenz bewahren wir auf, solange die Anfrage und eine folgende Zusammenarbeit es erfordern, und länger nur, wenn gesetzliche Aufbewahrungspflichten bestehen.",
                    "Pravni osnov: radnje pre zaključenja ugovora (član 6. stav 1. tačka (b) GDPR) i naš legitimni interes da odgovaramo na poslovne upite (član 6. stav 1. tačka (f) GDPR). Naša e-pošta radi preko Google-ovog Gmail-a; mesindžere vode njihovi pružaoci prema sopstvenim pravilima privatnosti. Prepisku čuvamo dok to zahtevaju upit i eventualna saradnja, a duže samo kada nas zakon obavezuje da čuvamo poslovnu dokumentaciju.",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("Sharing", "Weitergabe", "Deljenje podataka"),
            "body": [
                t(
                    "We do not sell personal data and do not use it for automated decisions or profiling. Beyond the providers named here, data goes to others only where the law requires it.",
                    "Wir verkaufen keine personenbezogenen Daten und nutzen sie nicht für automatisierte Entscheidungen oder Profiling. Über die hier genannten Anbieter hinaus geben wir Daten nur weiter, wenn das Gesetz es verlangt.",
                    "Ne prodajemo podatke o ličnosti i ne koristimo ih za automatizovano odlučivanje ili profilisanje. Osim pružaocima navedenim ovde, podatke dajemo drugima samo kada to zakon zahteva.",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("Your rights", "Ihre Rechte", "Vaša prava"),
            "body": [
                t(
                    "You have the right to access, rectification, erasure, restriction of processing, data portability and objection, and to withdraw consent at any time with effect for the future. Write to "
                    + EMAIL + ".",
                    "Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch sowie das Recht, eine Einwilligung jederzeit mit Wirkung für die Zukunft zu widerrufen. Schreiben Sie an "
                    + EMAIL + ".",
                    "Imate pravo na pristup, ispravku, brisanje, ograničenje obrade, prenosivost podataka i prigovor, kao i pravo da pristanak povučete u svakom trenutku, sa dejstvom ubuduće. Pišite na "
                    + EMAIL + ".",
                ),
                t(
                    "You may also complain to the Commissioner for Information of Public Importance and Personal Data Protection, Bulevar kralja Aleksandra 15, 11120 Belgrade, Serbia, office@poverenik.rs. Visitors in the EU can also turn to the data protection authority in their own country.",
                    "Sie können sich außerdem beim serbischen Beauftragten für Informationen von öffentlicher Bedeutung und den Schutz personenbezogener Daten beschweren: Bulevar kralja Aleksandra 15, 11120 Belgrad, Serbien, office@poverenik.rs. Besucher in der EU können sich auch an die Datenschutzbehörde ihres Landes wenden.",
                    "Možete podneti i pritužbu Povereniku za informacije od javnog značaja i zaštitu podataka o ličnosti, Bulevar kralja Aleksandra 15, 11120 Beograd, office@poverenik.rs. Posetioci iz EU mogu se obratiti i nadzornom organu u svojoj zemlji.",
                ),
            ],
        },
        {
            "type": "prose",
            "title": t("Changes", "Änderungen", "Izmene"),
            "body": [
                t(
                    "We update this policy when the site or the law changes; the date at the top shows the current version.",
                    "Wir passen diese Erklärung an, wenn sich die Website oder das Recht ändert; das Datum oben zeigt die aktuelle Fassung.",
                    "Ovu politiku ažuriramo kada se promene sajt ili propisi; datum na vrhu pokazuje važeću verziju.",
                ),
            ],
        },
    ],
}


def main():
    en_path = ROOT / "content/en.json"
    ru_path = ROOT / "content/ru.json"
    en = json.loads(en_path.read_text())
    ru = json.loads(ru_path.read_text())

    for k, (e, _de, _sr, r) in UI.items():
        en["ui"][k] = e
        ru["ui"][k] = r
    en["pages"] = [p for p in en["pages"] if p["slug"] != "privacy"] + [PAGE]

    tables = {"de": {}, "sr": {}}
    for k, (e, de, sr, _r) in UI.items():
        tables["de"][i18n.key(e)] = de
        tables["sr"][i18n.key(e)] = sr
    for e, (de, sr) in T.items():
        tables["de"][i18n.key(e)] = de
        tables["sr"][i18n.key(e)] = sr

    en_path.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n")
    ru_path.write_text(json.dumps(ru, ensure_ascii=False, indent=2) + "\n")
    for lang, table in tables.items():
        (ROOT / f"content/i18n/{lang}.9.json").write_text(
            json.dumps(dict(sorted(table.items())), ensure_ascii=False, indent=2) + "\n")
    print("strings:", len(T) + len(UI))


if __name__ == "__main__":
    main()
