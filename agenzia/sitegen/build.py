#!/usr/bin/env python3
"""Generatore di siti per piccole attività locali.

Uso:
    python3 build.py              # costruisce tutti i clienti + la landing dell'agenzia
    python3 build.py trattoria-il-glicine barberia-ottone   # solo questi

Ogni cliente è un file JSON in clients/. L'output va in ../dist/<slug>/:
    index.html   sito completo (un solo file, CSS inline, font locali)
    menu.html    menu digitale per QR (solo se il JSON ha "menu")
    qr.svg       QR code verso il sito o il menu (serve "site_url")
    tavolo.html  cartoncino da stampare con il QR
"""
import html
import json
import shutil
import sys
import urllib.parse
from pathlib import Path

from art import ART
from patterns import CSS as PATTERN_CSS, mix, pattern
from booking import BOOKING_CSS, BOOKING_JS, TXT as BOOK_TXT, KIND as BOOK_KIND, booking_html

ROOT = Path(__file__).resolve().parent
CLIENTS = ROOT / "clients"
FONTS = ROOT / "fonts"
DIST = ROOT.parent / "dist"

# Carattere per mestiere (chiave = "art"): font scelti per il soggetto, motivo grafico nell'apertura.
STYLES = {
    "hair": dict(head="Instrument Serif", head_w=400, body="Manrope", h1_track="-.01em",
                 fonts=[("instrument-serif", 400), ("manrope", 400), ("manrope", 700)]),
    "nails": dict(head="Bricolage Grotesque", head_w=700, body="Manrope", h1_track="-.035em",
                  fonts=[("bricolage-grotesque", 700), ("manrope", 400), ("manrope", 700)]),
    "lotus": dict(head="Fraunces", head_w=300, body="Manrope", h1_track="-.02em",
                  fonts=[("fraunces", 300), ("manrope", 400), ("manrope", 700)]),
    "pizza": dict(head="Gloock", head_w=400, body="Manrope", h1_track="-.02em",
                  fonts=[("gloock", 400), ("manrope", 400), ("manrope", 700)]),
    "pole": dict(head="Big Shoulders Display", head_w=800, body="Manrope", h1_track="0",
                 fonts=[("big-shoulders-display", 800), ("manrope", 400), ("manrope", 700)]),
    "facade": dict(head="Young Serif", head_w=400, body="Manrope", h1_track="-.02em",
                   fonts=[("young-serif", 400), ("manrope", 400), ("manrope", 700)]),
    "wrench": dict(head="Space Grotesk", head_w=700, body="Manrope", h1_track="-.03em",
                   fonts=[("space-grotesk", 700), ("manrope", 400), ("manrope", 700)]),
}

DAYS = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]

# Ogni tema: colori, font, tipo schema.org e testi di default.
THEMES = {
    "ristorante": dict(
        schema="Restaurant", bg="#ffffff", ink="#241612", main="#b71c1c", on_main="#ffffff",
        soft="#fbefe9", accent="#2e6b3a", head="DM Serif Display", head_w=400,
        body="DM Sans", fonts=[("dm-serif-display", 400), ("dm-sans", 400), ("dm-sans", 700)],
        art="pizza"),
    "barbiere": dict(
        schema="HairSalon", bg="#ffffff", ink="#141416", main="#1c1c1f", on_main="#ffffff",
        soft="#f1f1f3", accent="#d62828", head="Oswald", head_w=600,
        body="Inter", fonts=[("oswald", 600), ("inter", 400), ("inter", 700)],
        art="pole"),
    "bnb": dict(
        schema="BedAndBreakfast", bg="#ffffff", ink="#132235", main="#1d4e89", on_main="#ffffff",
        soft="#eaf1f9", accent="#e0a106", head="Cormorant Garamond", head_w=600,
        body="Nunito Sans", fonts=[("cormorant-garamond", 600), ("nunito-sans", 400), ("nunito-sans", 700)],
        art="facade"),
    "artigiano": dict(
        schema="HomeAndConstructionBusiness", bg="#ffffff", ink="#111111", main="#ffcc00", on_main="#111111",
        soft="#fff7d1", accent="#0057b8", head="Archivo Black", head_w=400,
        body="Archivo", fonts=[("archivo-black", 400), ("archivo", 400), ("archivo", 700)],
        art="wrench"),
    "estetica": dict(
        schema="BeautySalon", bg="#ffffff", ink="#2b1626", main="#5b2a4a", on_main="#ffffff",
        soft="#f8e8ee", accent="#c2577a", head="Marcellus", head_w=400,
        body="Jost", fonts=[("marcellus", 400), ("jost", 400), ("jost", 600)],
        art="lotus"),
    "generico": dict(
        schema="LocalBusiness", bg="#ffffff", ink="#14161a", main="#0b5d63", on_main="#ffffff",
        soft="#e8f2f2", accent="#c1121f", head="Literata", head_w=600,
        body="Inter", fonts=[("literata", 600), ("inter", 400), ("inter", 700)],
        art="shop"),
}


def e(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def digits(phone):
    return "".join(c for c in str(phone or "") if c.isdigit())


def font_css(fonts, prefix="fonts/"):
    out = []
    for fid, w in fonts:
        fam = fid.replace("-", " ").title().replace("Dm ", "DM ")
        out.append(
            f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;font-display:swap;"
            f"src:url({prefix}{fid}-latin-{w}-normal.woff2) format('woff2')}}")
    return "".join(out)


def copy_fonts(fonts, dest):
    (dest / "fonts").mkdir(parents=True, exist_ok=True)
    for fid, w in fonts:
        name = f"{fid}-latin-{w}-normal.woff2"
        shutil.copy(FONTS / name, dest / "fonts" / name)


def maps_url(address):
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(address or "")


def wa_url(number, text=""):
    url = "https://wa.me/" + digits(number)
    return url + ("?text=" + urllib.parse.quote(text) if text else "")


def base_css(t):
    return f"""
:root{{color-scheme:light;--bg:{t['bg']};--ink:{t['ink']};--main:{t['main']};--on:{t['on_main']};
--soft:{t['soft']};--acc:{t['accent']};--head:'{t['head']}',Georgia,serif;--body:'{t['body']}',system-ui,sans-serif}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-behavior:smooth;scroll-padding-top:72px}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--body);overflow-x:clip}}
a{{color:inherit}}
img{{max-width:100%;display:block}}
h1,h2,h3{{font-family:var(--head);font-weight:{t['head_w']};line-height:1.08;margin:0 0 .4em}}
h1{{font-size:clamp(40px,7vw,68px)}}
h2{{font-size:clamp(30px,4.5vw,44px)}}
h3{{font-size:21px;font-family:var(--body);font-weight:700}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px}}
section{{padding:72px 0}}
.btn{{display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:12px 22px;border-radius:999px;
font-weight:700;text-decoration:none;border:2px solid currentColor}}
.btn.fill{{background:var(--acc);color:#fff;border-color:var(--acc)}}
.btn:focus-visible,a:focus-visible{{outline:3px solid var(--acc);outline-offset:3px}}
a,.btn{{touch-action:manipulation;-webkit-tap-highlight-color:transparent}}
h2,h3{{text-wrap:balance}}
.price{{font-variant-numeric:tabular-nums}}
header.top{{position:sticky;top:0;z-index:5;background:var(--main);color:var(--on)}}
header.top .wrap{{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px}}
header.top b{{font-family:var(--head);font-weight:{t['head_w']};font-size:22px}}
header.top nav{{display:flex;gap:20px;flex-wrap:wrap}}
header.top nav a{{text-decoration:none;font-weight:600;font-size:15px}}
@media(max-width:760px){{header.top nav{{display:none}}}}
.demo{{background:var(--ink);color:#fff;text-align:center;font-size:13px;padding:6px 12px}}
.hero{{background:var(--main);color:var(--on);padding:40px 0 64px}}
.hero .wrap{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:40px;align-items:center}}
.hero p.tag{{font-size:20px;max-width:34ch;margin:0 0 28px}}
.hero .city{{font-weight:700;margin:0 0 12px;opacity:.85}}
.hero .acts{{display:flex;gap:12px;flex-wrap:wrap}}
.hero .art svg,.hero .art img{{width:100%;height:auto;max-height:440px;object-fit:cover;border-radius:24px}}
@media(max-width:760px){{.hero .wrap{{grid-template-columns:1fr}}.hero .art{{order:-1;max-width:220px;margin:0 auto}}.hero{{padding-top:24px}}}}
.about{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px}}
.about p{{margin:0 0 1em;max-width:62ch}}
.facts{{display:grid;gap:14px;align-content:start}}
.facts div{{background:var(--soft);border-radius:16px;padding:18px 20px}}
.facts strong{{display:block;font-family:var(--head);font-size:30px;color:var(--main);font-weight:{t['head_w']}}}
@media(max-width:760px){{.about{{grid-template-columns:1fr}}}}
.alt{{background:var(--soft)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}}
.card{{background:var(--bg);border-radius:18px;padding:22px}}
.card p{{margin:.2em 0 0;opacity:.85}}
.card .price{{font-weight:700;color:var(--acc);font-size:19px;margin-top:10px}}
.menu-cat{{margin:0 0 36px}}
.menu-cat h3{{font-family:var(--head);font-weight:{t['head_w']};font-size:28px;color:var(--main);margin-bottom:12px}}
.item{{display:flex;gap:12px;align-items:baseline;padding:10px 0;border-bottom:1px dashed color-mix(in srgb,var(--ink) 25%,transparent)}}
.item .n{{font-weight:700}}
.item .d{{display:block;font-size:15px;opacity:.8}}
.item .p{{margin-left:auto;font-weight:700;white-space:nowrap}}
.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:0 48px}}
.gallery{{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:8px}}
.gallery img{{flex:0 0 min(80%,420px);aspect-ratio:4/3;object-fit:cover;border-radius:16px;scroll-snap-align:start}}
.reviews{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}}
.reviews blockquote{{margin:0;background:var(--bg);border-radius:18px;padding:22px}}
.reviews .s{{color:var(--acc);letter-spacing:2px}}
.info{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:40px}}
@media(max-width:760px){{.info{{grid-template-columns:1fr}}}}
table.hours{{width:100%;border-collapse:collapse}}
table.hours td{{padding:10px 0;border-bottom:1px solid color-mix(in srgb,var(--ink) 15%,transparent)}}
table.hours td:last-child{{text-align:right}}
table.hours tr.today td{{font-weight:700;color:var(--main)}}
.contact{{background:var(--main);color:var(--on)}}
.contact .big{{font-family:var(--head);font-size:clamp(28px,5vw,46px);text-decoration:none;display:inline-block;margin:6px 0 18px}}
.contact .acts{{display:flex;gap:12px;flex-wrap:wrap}}
footer{{background:var(--ink);color:#fff;padding:32px 0 96px;font-size:14px}}
footer p{{margin:4px 0;opacity:.85}}
.bar{{position:fixed;left:0;right:0;bottom:0;z-index:6;display:none;background:var(--ink)}}
.bar a{{flex:1;color:#fff;text-align:center;padding:14px 4px;font-weight:700;text-decoration:none;font-size:15px}}
.bar a+a{{border-left:1px solid rgba(255,255,255,.2)}}
@media(max-width:760px){{.bar{{display:flex}}}}
.bar{{left:12px;right:12px;bottom:12px;border-radius:999px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.28)}}
.bar a.wa{{background:var(--acc)}}
.hv2{{position:relative;overflow:hidden;padding:0;min-height:min(84svh,740px);display:grid;align-items:end}}
.hv2 .pat{{position:absolute;inset:0 0 0 44%}}
.hv2 .pat svg{{width:100%;height:100%;display:block}}
.hv2 .wrap{{display:block;position:relative;width:100%}}
.hv2 .hx{{max-width:680px;padding:96px 0 80px}}
.hv2 h1{{font-size:clamp(46px,7.6vw,104px);line-height:.96;letter-spacing:{t.get('h1_track', '-.01em')};margin-bottom:.28em;text-wrap:balance}}
.hv2 .tag{{font-size:clamp(18px,2vw,21px);max-width:36ch}}
.hv2 .city{{font-weight:600;opacity:.8;margin-bottom:18px}}
@media(max-width:760px){{.hv2{{min-height:0}}.hv2 .pat{{inset:0 0 auto 0;height:300px;-webkit-mask-image:linear-gradient(#000 55%,transparent);mask-image:linear-gradient(#000 55%,transparent)}}
.hv2 .hx{{padding:236px 0 48px}}}}
.svc{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));column-gap:64px}}
.svc li{{display:grid;grid-template-columns:1fr auto;gap:4px 16px;padding:22px 0;border-top:1px solid color-mix(in srgb,var(--ink) 16%,transparent)}}
.svc h3{{font-family:var(--head);font-weight:{t['head_w']};font-size:clamp(24px,2.6vw,30px);line-height:1.15;margin:0}}
.svc p{{margin:0;opacity:.72;grid-column:1}}
.svc .price{{grid-column:2;grid-row:1;font-weight:700;color:var(--main);white-space:nowrap;align-self:baseline}}
.facts div{{background:none;border-radius:0;padding:16px 0;border-top:1px solid color-mix(in srgb,var(--ink) 16%,transparent)}}
.facts strong{{font-size:26px}}
.steps ol{{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:32px;counter-reset:st}}
.steps li{{counter-increment:st;max-width:34ch}}
.steps li::before{{content:counter(st);display:block;font-family:var(--head);font-weight:{t['head_w']};font-size:72px;line-height:1;color:var(--acc);margin-bottom:10px}}
@media(min-width:761px){{.svc{{grid-template-columns:1fr 1fr}}}}
@media(max-width:760px){{
section{{padding:52px 0}}
.svc{{grid-template-columns:1fr 1fr;column-gap:18px}}
.svc li{{grid-template-columns:1fr;padding:16px 0;align-content:start}}
.svc h3{{font-size:21px;hyphens:auto;-webkit-hyphens:auto;overflow-wrap:anywhere}}
.svc p{{font-size:14px;line-height:1.45}}
.svc .price{{grid-column:1;grid-row:auto}}
.facts{{grid-template-columns:1fr 1fr;gap:0 18px}}
.facts div{{padding:12px 0}}
.facts strong{{font-size:20px;line-height:1.2}}
.about{{gap:16px}}
.steps ol{{gap:14px;margin-top:18px}}
.steps li{{display:grid;grid-template-columns:48px 1fr;align-items:start;max-width:none}}
.steps li::before{{font-size:44px;margin:0}}
}}
.btn{{transition:transform .2s ease,box-shadow .2s ease}}
@media(hover:hover){{.btn:hover{{transform:translateY(-2px);box-shadow:0 10px 24px color-mix(in srgb,var(--ink) 25%,transparent)}}
.svc li{{transition:padding-left .25s ease}}.svc li:hover{{padding-left:8px}}}}
@media(prefers-reduced-motion:no-preference){{
.hv2 .hx>*{{animation:hin .9s cubic-bezier(.2,.8,.2,1) both}}
.hv2 .hx>*:nth-child(2){{animation-delay:.08s}}.hv2 .hx>*:nth-child(3){{animation-delay:.16s}}.hv2 .hx>*:nth-child(4){{animation-delay:.24s}}
.bar{{animation:barin .6s cubic-bezier(.2,.8,.2,1) .9s both}}
@supports(animation-timeline:view()){{
.svc li,.facts div,.steps li,.info>*,table.hours tr{{animation:rise linear both;animation-timeline:view();animation-range:entry 0% cover 22%}}}}}}
@keyframes hin{{from{{opacity:0;transform:translateY(26px)}}}}
@keyframes barin{{from{{transform:translateY(140%)}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(28px)}}}}
"""


# Testi dell'interfaccia per lingua. Aggiungere una lingua = aggiungere un blocco qui.
LABELS = {
    "it": dict(name="IT", days=DAYS, closed="Chiuso", about="Chi siamo", hours="Orari", where="Dove siamo",
               contacts="Contatti", contact_title="Contattaci", call="Chiama", directions="Indicazioni",
               maps="Indicazioni su Google Maps", gallery="Galleria", reviews="Dicono di noi",
               open_menu="Apri il menu digitale", allergens="Allergeni: chiedi al personale.", back="Torna al sito",
               demo="Sito dimostrativo: attività e dati di esempio", demo_menu="Menu dimostrativo: dati di esempio",
               nocookie="Questo sito non usa cookie di profilazione né servizi di tracciamento.", menu="Menu",
               scan_menu="Scansiona per il menu", scan_site="Scansiona per visitare il sito", services="Servizi",
               wa_text="Buongiorno, vi scrivo dal vostro sito. ",
               bozza="Bozza gratuita preparata da {by} per {name}. Non è il sito ufficiale."),
    "de": dict(name="DE", days=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
               closed="Ruhetag", about="Über uns", hours="Öffnungszeiten", where="So finden Sie uns",
               contacts="Kontakt", contact_title="Kontakt", call="Anrufen", directions="Route",
               maps="Route in Google Maps", gallery="Galerie", reviews="Das sagen unsere Gäste",
               open_menu="Digitale Speisekarte öffnen", allergens="Allergene: Bitte fragen Sie unser Personal.",
               back="Zur Website", demo="Demo-Website: Betrieb und Daten sind Beispiele",
               demo_menu="Demo-Speisekarte: Beispieldaten",
               nocookie="Diese Website verwendet keine Profiling-Cookies und keine Tracking-Dienste.", menu="Speisekarte",
               scan_menu="Scannen für die Speisekarte", scan_site="Scannen für unsere Website", services="Leistungen",
               wa_text="Guten Tag, ich schreibe Ihnen über Ihre Website. ",
               bozza="Kostenloser Entwurf von {by} für {name}. Nicht die offizielle Website."),
    "en": dict(name="EN", days=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
               closed="Closed", about="About us", hours="Opening hours", where="Find us", contacts="Contact",
               contact_title="Get in touch", call="Call", directions="Directions", maps="Directions on Google Maps",
               gallery="Gallery", reviews="What guests say", open_menu="Open the digital menu",
               allergens="Allergens: please ask our staff.", back="Back to the website",
               demo="Demo website: business and details are examples", demo_menu="Demo menu: sample data",
               nocookie="This website uses no profiling cookies or tracking services.", menu="Menu",
               scan_menu="Scan for the menu", scan_site="Scan to visit our website", services="Services",
               wa_text="Hello, I'm writing from your website. ",
               bozza="Free draft by {by} for {name}. Not the official website."),
}
THEME_TEXT = {  # (titolo lista, pulsante principale) per tema e lingua
    "ristorante": {"it": ("Il menu", "Prenota un tavolo"), "de": ("Speisekarte", "Tisch reservieren"), "en": ("Menu", "Book a table")},
    "barbiere": {"it": ("Servizi e prezzi", "Prenota su WhatsApp"), "de": ("Leistungen und Preise", "Termin per WhatsApp"), "en": ("Services and prices", "Book on WhatsApp")},
    "bnb": {"it": ("Le camere", "Chiedi disponibilità"), "de": ("Zimmer", "Verfügbarkeit anfragen"), "en": ("Rooms", "Check availability")},
    "artigiano": {"it": ("Cosa facciamo", "Richiedi un preventivo"), "de": ("Unsere Leistungen", "Angebot anfordern"), "en": ("What we do", "Request a quote")},
    "estetica": {"it": ("Trattamenti", "Prenota un trattamento"), "de": ("Behandlungen", "Behandlung buchen"), "en": ("Treatments", "Book a treatment")},
    "generico": {"it": ("Servizi", "Contattaci"), "de": ("Leistungen", "Kontakt aufnehmen"), "en": ("Services", "Contact us")},
}


# Ordine delle sezioni per tema: ogni mestiere ha la sua pagina, non solo testi diversi.
ORDER = {
    "estetica": ["services", "book", "about", "steps", "gallery", "reviews", "info", "contact"],
    "barbiere": ["services", "book", "about", "gallery", "reviews", "info", "contact"],
    "ristorante": ["menu", "book", "about", "services", "gallery", "reviews", "info", "contact"],
    "bnb": ["book", "about", "services", "steps", "gallery", "reviews", "info", "contact"],
    "artigiano": ["urgent", "services", "book", "steps", "about", "reviews", "info", "contact"],
    "generico": ["about", "services", "book", "steps", "gallery", "reviews", "info", "contact"],
}
URGENT = {"it": ("Guasto urgente?", "Rispondiamo anche il sabato e la domenica."),
          "de": ("Dringender Schaden?", "Wir sind auch am Wochenende erreichbar."),
          "en": ("Urgent problem?", "We answer on weekends too.")}


# Aspetto per mestiere: forme, superfici e disposizione diverse, così un barbiere non sembra un B&B.
VARIANT = {
    "barbiere": """
:root{color-scheme:dark;--bg:#0e0e10;--ink:#ececec;--soft:#161619;--card:#1c1c20;--r:6px;--chip-r:6px;--chip-r2:6px;--btn-r:6px}
.btn{border-radius:6px;text-transform:uppercase;letter-spacing:.06em;font-size:15px}
h2{text-transform:uppercase;letter-spacing:.01em}
.svc{grid-template-columns:1fr!important;max-width:780px}
.svc li{display:flex!important;flex-wrap:wrap;align-items:baseline;gap:2px 12px;padding:16px 0!important;border-top:0;border-bottom:1px solid rgba(255,255,255,.08)}
.svc h3{text-transform:uppercase;font-size:clamp(20px,2.4vw,26px)!important}
.svc li::after{content:"";flex:1;order:1;min-width:24px;border-bottom:2px dotted rgba(255,255,255,.28);transform:translateY(-6px)}
.svc .price{order:2;color:var(--acc)!important;font-size:22px}
.svc p{order:3;flex-basis:100%;font-size:14px}
.facts div,table.hours td{border-color:rgba(255,255,255,.1)}
.contact,footer,.bar,.demo{background:#000}
.book{--main:var(--acc);--on:#fff}
.facts strong,table.hours tr.today td,.menu-cat h3{color:var(--acc)}
.hero .btn:not(.fill){color:#fff}
""",
    "estetica": """
:root{--r:28px;--chip-r:999px;--chip-r2:18px}
.svc{gap:12px!important}
.svc li{background:var(--bg);border:0;border-radius:22px;padding:20px 22px!important;transition:transform .25s ease;
box-shadow:0 14px 30px -20px color-mix(in srgb,var(--main) 55%,transparent)}
.svc .price{background:var(--soft);padding:2px 12px;border-radius:999px;font-size:15px;justify-self:start}
@media(hover:hover){.svc li:hover{padding-left:22px;transform:translateY(-3px)}}
.facts{gap:10px!important}
.facts div{background:var(--soft);border:0;border-radius:18px;padding:14px 16px!important}
.book{--bk-bg:linear-gradient(170deg,var(--soft),var(--bg))}
@media(max-width:760px){.svc{gap:10px!important}.svc li{padding:14px!important;border-radius:18px}.svc h3{font-size:18px!important;hyphens:manual!important}}
""",
    "bnb": """
:root{--r:4px;--chip-r:4px;--chip-r2:4px;--btn-r:4px}
.btn{border-radius:4px;border-width:1.5px}
.hv2 .hx{padding-bottom:130px}
.book{background:none;padding:0;margin-top:-76px;position:relative;z-index:2}
.book .bk-in{background:var(--bg);border-radius:4px;padding:clamp(20px,3vw,34px);box-shadow:0 30px 60px -30px rgba(0,0,0,.45)}
.book .bk{box-shadow:none;padding:0;background:none}
@media(min-width:861px){.k-room .bk{display:grid;grid-template-columns:1fr 1fr;column-gap:28px}.k-room .bk>.sum,.k-room .bk>.go,.k-room .bk>.priv{grid-column:1/-1}}
.svc{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))!important;gap:16px!important}
.svc li{background:var(--bg);border:1px solid color-mix(in srgb,var(--ink) 12%,transparent);border-top:4px solid var(--acc);padding:24px!important;align-content:start}
@media(hover:hover){.svc li:hover{padding-left:24px}}
@media(max-width:760px){.book{margin-top:-36px}.svc{display:flex!important;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 -20px;padding:0 20px 8px}
.svc li{flex:0 0 78%;scroll-snap-align:start}}
""",
    "ristorante": """
:root{--r:16px;--chip-r:10px;--chip-r2:10px;--btn-r:10px}
.book{--bk-bg:var(--main)}
.book .bk-head{color:var(--on)}
.book .bk-head p{opacity:.85}
""",
    "artigiano": """
:root{--r:0px;--chip-r:0;--chip-r2:0;--btn-r:0}
.btn{border-radius:0}
.urgent{background:var(--ink);color:#fff}
.urgent .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px 20px;flex-wrap:wrap;padding-top:16px;padding-bottom:16px}
.urgent p{margin:0;font-size:18px}.urgent b{color:var(--main)}
.urgent .btn{background:var(--main);color:var(--on);border-color:var(--main)}
.svc{counter-reset:sv;gap:14px!important}
.svc li{counter-increment:sv;border:2px solid var(--ink);padding:20px!important;background:var(--bg);align-content:start}
.svc li::before{content:counter(sv,decimal-leading-zero);font-family:var(--head);font-size:32px;line-height:1;color:var(--acc);grid-column:1/-1}
@media(hover:hover){.svc li:hover{padding-left:20px}}
.book{--bk-bg:var(--ink)}
.book .bk-head{color:#fff}
.book .bk{border:3px solid var(--main)}
@media(max-width:760px){.svc{gap:10px!important}.svc li{padding:14px!important}.svc h3{font-size:16px!important;hyphens:manual!important;overflow-wrap:break-word!important}}
""",
}


def page_name(base, lang, langs):
    """index.html / index-de.html, menu.html / menu-de.html"""
    return f"{base}.html" if lang == langs[0] else f"{base}-{lang}.html"


def localized(c, lang):
    """Unisce i testi tradotti (c['i18n'][lang]) sopra quelli di base."""
    if lang == c["langs"][0]:
        return c
    return {**c, **c.get("i18n", {}).get(lang, {})}


def jsonld(c, t):
    data = {
        "@context": "https://schema.org", "@type": t["schema"], "name": c["name"],
        "address": c.get("address"), "telephone": c.get("phone"),
        "url": c.get("site_url"), "description": c.get("tagline"),
        "openingHours": [f"{d}: {h}" for d, h in c.get("hours", [])] or None,
    }
    if c.get("price_range"):
        data["priceRange"] = c["price_range"]
    data = {k: v for k, v in data.items() if v}
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def head(c, t, title, desc, lang="it", base="index", extra_css=""):
    url = c.get("site_url", "").rstrip("/")
    langs = c.get("langs", ["it"])
    fav = (f"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           f"%3Crect width='64' height='64' rx='14' fill='{urllib.parse.quote(t['main'])}'/%3E"
           f"%3Ctext x='32' y='44' font-size='34' text-anchor='middle' font-family='Georgia' "
           f"fill='{urllib.parse.quote(t['on_main'])}'%3E{urllib.parse.quote(c['name'][:1].upper())}%3C/text%3E%3C/svg%3E")
    links = ""
    if url:
        links = f'<link rel="canonical" href="{e(url)}/{page_name(base, lang, langs)}">'
        links += "".join(f'<link rel="alternate" hreflang="{l}" href="{e(url)}/{page_name(base, l, langs)}">'
                         for l in langs if len(langs) > 1)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="{e(t['main'])}">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(c['name'])}: sito web di un'attività locale con orari, servizi, contatti e pulsanti per chiamare o scrivere su WhatsApp. Pagina vetrina per piccola impresa, mobile-first.">
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if c.get("bozza_di") else ''}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{links}
<link rel="icon" href="{fav}">
<script type="application/ld+json">{jsonld(c, t)}</script>
<style>{font_css(t['fonts'])}{base_css(t)}{PATTERN_CSS if t.get('art') in STYLES else ''}.lang{{display:flex;gap:4px}}.lang a{{font-size:14px;font-weight:700;padding:6px 8px;border-radius:8px;text-decoration:none}}.lang a[aria-current]{{background:rgba(255,255,255,.2)}}{extra_css}</style>
</head>
<body>
"""


def lang_switch(c, lang, base):
    langs = c.get("langs", ["it"])
    if len(langs) < 2:
        return ""
    return "<span class='lang'>" + "".join(
        f"<a href='{page_name(base, l, langs)}' hreflang='{l}'{' aria-current=true' if l == lang else ''}>{LABELS[l]['name']}</a>"
        for l in langs) + "</span>"


def hours_table(c, L):
    rows = []
    for i, (d, h) in enumerate(c.get("hours", [])):
        day = L["days"][i] if d in DAYS else d          # i giorni si traducono da soli
        text = L["closed"] if h == "Chiuso" else h
        rows.append(f"<tr data-i='{i}'><td>{e(day)}</td><td>{e(text)}</td></tr>")
    return f"<table class='hours'>{''.join(rows)}</table>" if rows else ""


TODAY_JS = """<script>{const i=(new Date().getDay()+6)%7;
document.querySelectorAll('tr[data-i]').forEach(r=>{if(+r.dataset.i===i)r.classList.add('today')})}</script>"""


def menu_html(menu):
    cats = []
    for cat in menu:
        items = "".join(
            f"<div class='item'><span><span class='n'>{e(i['name'])}</span>"
            f"{'<span class=d>' + e(i.get('desc')) + '</span>' if i.get('desc') else ''}</span>"
            f"<span class='p'>{e(i.get('price'))}</span></div>" for i in cat["items"])
        cats.append(f"<div class='menu-cat' id='{e(slugify(cat['category']))}'><h3>{e(cat['category'])}</h3>{items}</div>")
    return "".join(cats)


def slugify(s):
    out = "".join(ch.lower() if ch.isalnum() else "-" for ch in s)
    return "-".join(p for p in out.split("-") if p)


def build_site(c, t, out, lang):
    L, langs = LABELS[lang], c["langs"]
    tt_list, tt_cta = THEME_TEXT[c.get("theme", "generico")][lang]
    name, city = c["name"], c.get("city", "")
    title = f"{name} – {city}" if city else name
    desc = c.get("description") or f"{name}: {c.get('tagline', '')} {city}".strip()
    phone, wa = c.get("phone", ""), c.get("whatsapp", "")
    cta_label = c.get("cta", tt_cta)
    cta_href = wa_url(wa, c.get("wa_text", L["wa_text"])) if wa else f"tel:{digits(phone)}"
    art = f"<img src='{e(c['hero_image'])}' alt='{e(name)}'>" if c.get("hero_image") else ART[t["art"]](t)
    list_title = c.get("list_title", tt_list)
    menu_page = page_name("menu", lang, langs)

    has_menu = bool(c.get("menu"))
    list_id = "menu" if has_menu else "servizi"
    theme = c.get("theme", "generico")
    kind = BOOK_KIND.get(theme, "appt")
    bookable = kind in ("table", "room") or bool(c.get("services"))
    nav = [(list_title, list_id), (L["about"], "chi-siamo"), (L["hours"] if c.get("hours") else L["where"], "orari"), (L["contacts"], "contatti")]
    if bookable:
        nav.insert(1, (BOOK_TXT[lang]["title"][kind], "prenota"))
    nav_html = "".join(f"<a href='#{i}'>{e(l)}</a>" for l, i in nav)

    parts = [head(c, t, title, desc, lang, "index", (BOOKING_CSS if bookable else "") + VARIANT.get(theme, ""))]
    if c.get("bozza_di"):
        parts.append(f"<div class='demo'>{L['bozza'].format(by=e(c['bozza_di']), name=e(name))}</div>")
    elif c.get("demo"):
        parts.append(f"<div class='demo'>{L['demo']}</div>")
    pat = pattern(t, c.get("slug", name))
    if bookable:
        cta_href, cta_label = "#prenota", BOOK_TXT[lang]["title"][kind]
    second = (f'<a class="btn" href="{e(wa_url(wa, c.get("wa_text", L["wa_text"])))}">WhatsApp</a>' if wa and bookable
              else f'<a class="btn" href="tel:{digits(phone)}">{L["call"]} {e(phone)}</a>' if phone else '')
    acts = f'<div class="acts"><a class="btn fill" href="{e(cta_href)}">{e(cta_label)}</a>{second}</div>'
    header = f"""<header class="top"><div class="wrap"><b>{e(name)}</b><nav>{nav_html}</nav>{lang_switch(c, lang, 'index')}</div></header>"""
    if pat:
        parts.append(f"""{header}
<section class="hero hv2"><div class="pat">{pat}</div><div class="wrap"><div class="hx">
<p class="city">{e(c.get('kicker', city))}</p><h1>{e(name)}</h1><p class="tag">{e(c.get('tagline'))}</p>{acts}</div></div></section>""")
    else:
        parts.append(f"""{header}
<section class="hero"><div class="wrap">
<div><p class="city">{e(c.get('kicker', city))}</p><h1>{e(name)}</h1><p class="tag">{e(c.get('tagline'))}</p>{acts}</div>
<div class="art">{art}</div></div></section>""")

    S = {}
    if theme == "artigiano" and phone:
        S["urgent"] = (f"<div class='urgent'><div class='wrap'><p><b>{e(URGENT[lang][0])}</b> {e(URGENT[lang][1])}</p>"
                       f"<a class='btn' href='tel:{digits(phone)}'>{L['call']} {e(phone)}</a></div></div>")
    facts = "".join(f"<div><strong>{e(f[0])}</strong>{e(f[1])}</div>" for f in c.get("facts", []))
    about = "".join(f"<p>{e(p)}</p>" for p in c.get("about", []))
    S["about"] = f"""<section id="chi-siamo"><div class="wrap about"><div><h2>{e(c.get('about_title', L['about']))}</h2>{about}</div>
<div class="facts">{facts}</div></div></section>"""

    if has_menu:
        S["menu"] = f"""<section id="menu" class="alt"><div class="wrap"><h2>{e(list_title)}</h2>
<div class="cols">{menu_html(c['menu'])}</div><p><a class='btn' href='{menu_page}'>{L['open_menu']}</a></p>
<p style="font-size:14px;opacity:.75">{L['allergens']} {e(c.get('menu_note', ''))}</p></div></section>"""
    if c.get("services"):
        cards = "".join(
            f"<li><h3>{e(s['name'])}</h3>{'<span class=price>' + e(s['price']) + '</span>' if s.get('price') else ''}"
            f"<p>{e(s.get('desc'))}</p></li>" for s in c["services"])
        sid = "servizi" if not has_menu else "servizi-extra"
        title2 = list_title if not has_menu else c.get("services_title", L["services"])
        S["services"] = f"""<section id="{sid}" class="alt"><div class="wrap"><h2>{e(title2)}</h2><ul class="svc">{cards}</ul></div></section>"""
    if bookable:
        S["book"] = booking_html(c, lang, wa)
    if c.get("steps"):
        st = "".join(f"<li>{e(x)}</li>" for x in c["steps"]["items"])
        S["steps"] = f"<section class='steps'><div class='wrap'><h2>{e(c['steps']['title'])}</h2><ol>{st}</ol></div></section>"

    if c.get("gallery"):
        imgs = "".join(f"<img src='{e(g)}' alt='{e(name)}' loading='lazy'>" for g in c["gallery"])
        S["gallery"] = f"<section><div class='wrap'><h2>{L['gallery']}</h2><div class='gallery'>{imgs}</div></div></section>"

    if c.get("reviews"):  # solo recensioni reali, copiate con il permesso del cliente
        rv = "".join(f"<blockquote><div class='s'>{'★' * int(r.get('stars', 5))}</div><p>{e(r['text'])}</p>"
                     f"<footer>— {e(r['author'])}</footer></blockquote>" for r in c["reviews"])
        S["reviews"] = f"<section class='alt'><div class='wrap'><h2>{L['reviews']}</h2><div class='reviews'>{rv}</div></div></section>"

    hours_col = f"<div><h2>{L['hours']}</h2>{hours_table(c, L)}</div>" if c.get("hours") else ""
    S["info"] = f"""<section id="orari"><div class="wrap info">
{hours_col}
<div><h2>{L['where']}</h2><p style="font-size:20px">{e(c.get('address'))}</p>
<p>{e(c.get('directions', ''))}</p>
<a class="btn" href="{e(maps_url(c.get('address')))}">{L['maps']}</a></div></div></section>"""

    socials = []
    if c.get("instagram"):
        socials.append(f"<a class='btn' href='https://instagram.com/{e(c['instagram'])}'>Instagram</a>")
    if c.get("facebook"):
        socials.append(f"<a class='btn' href='{e(c['facebook'])}'>Facebook</a>")
    email = f"<p>Email: <a href='mailto:{e(c['email'])}'>{e(c['email'])}</a></p>" if c.get("email") else ""
    wa_btn = f'<a class="btn fill" href="{e(wa_url(wa, c.get("wa_text", L["wa_text"])))}">WhatsApp</a>' if wa else ''
    S["contact"] = f"""<section id="contatti" class="contact"><div class="wrap"><h2>{e(c.get('contact_title', L['contact_title']))}</h2>
{'<a class="big" href="tel:' + digits(phone) + '">' + e(phone) + '</a>' if phone else ''}{email}
<div class="acts">{wa_btn}{''.join(socials)}</div></div></section>"""
    parts += [S[k] for k in ORDER.get(theme, ORDER["generico"]) if k in S]

    piva = f"P.IVA {e(c['piva'])}" if c.get("piva") else ""
    bar_mid = (f'<a class="wa" href="#prenota">{e(BOOK_TXT[lang]["title"][kind].split()[0])}</a>' if bookable
               else f'<a class="wa" href="{e(wa_url(wa))}">WhatsApp</a>' if wa else '')
    bar_end = (f'<a href="{e(wa_url(wa))}">WhatsApp</a>' if wa and bookable else f'<a href="{e(maps_url(c.get("address")))}">{L["directions"]}</a>')
    parts.append(f"""<footer><div class="wrap"><p><b>{e(name)}</b> · {e(c.get('address'))}</p>
<p>{piva}</p><p>{L['nocookie']}</p></div></footer>
<nav class="bar">{'<a href="tel:' + digits(phone) + '">' + L['call'] + '</a>' if phone else ''}{bar_mid}{bar_end}</nav>
{TODAY_JS}{BOOKING_JS if bookable else ''}
</body></html>""")
    (out / page_name("index", lang, langs)).write_text("\n".join(parts), encoding="utf-8")


def build_menu_page(c, t, out, lang):
    L, langs = LABELS[lang], c["langs"]
    chips = "".join(f"<a href='#{e(slugify(cat['category']))}'>{e(cat['category'])}</a>" for cat in c["menu"])
    css = """.mh{background:var(--main);color:var(--on);padding:28px 0 18px}.mh h1{font-size:40px;margin:0}
.mh .wrap{display:flex;justify-content:space-between;align-items:end;gap:12px;flex-wrap:wrap}
.chips{position:sticky;top:0;z-index:3;background:var(--bg);display:flex;gap:8px;overflow-x:auto;padding:12px 20px;
border-bottom:1px solid color-mix(in srgb,var(--ink) 12%,transparent)}
.chips a{flex:none;text-decoration:none;font-weight:700;font-size:15px;padding:10px 16px;border-radius:999px;background:var(--soft)}
main{padding:24px 0 80px}"""
    page = head(c, t, f"{L['menu']} – {c['name']}", f"{L['menu']} {c['name']}", lang, "menu", css)
    page += f"""{"<div class='demo'>" + L['demo_menu'] + "</div>" if c.get('demo') else ''}
<header class="mh"><div class="wrap"><div><p style="margin:0;opacity:.85">{e(c.get('city'))}</p><h1>{e(c['name'])}</h1></div>{lang_switch(c, lang, 'menu')}</div></header>
<nav class="chips">{chips}</nav>
<main><div class="wrap">{menu_html(c['menu'])}
<p style="font-size:14px;opacity:.75">{L['allergens']} {e(c.get('menu_note', ''))}</p>
<p><a class="btn" href="{page_name('index', lang, langs)}">{L['back']}</a></p></div></main>
<footer><div class="wrap"><p>{e(c['name'])} · {e(c.get('address'))}</p></div></footer></body></html>"""
    (out / page_name("menu", lang, langs)).write_text(page, encoding="utf-8")


def build_qr(c, t, out):
    base = c.get("site_url")
    if not base:
        print(f"  ! {c['slug']}: manca site_url, QR non generato")
        return
    try:
        import qrcode
        import qrcode.image.svg
    except ImportError:
        print("  ! pip install qrcode  (QR non generato)")
        return
    target = base.rstrip("/") + ("/menu.html" if c.get("menu") else "/")
    img = qrcode.make(target, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    svg = img.to_string(encoding="unicode")
    (out / "qr.svg").write_text(svg, encoding="utf-8")
    key = "scan_menu" if c.get("menu") else "scan_site"
    label = " · ".join(LABELS[l][key] for l in c["langs"])
    card = f"""<!DOCTYPE html><html lang="{c['langs'][0]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR – {e(c['name'])}</title><style>{font_css(t['fonts'])}
@page{{size:A6;margin:0}}body{{margin:0;font-family:'{t['body']}',sans-serif;display:grid;place-items:center;min-height:100vh;background:#eee}}
.card{{width:105mm;height:148mm;background:{t['main']};color:{t['on_main']};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6mm;text-align:center;padding:8mm;box-sizing:border-box}}
h1{{font-family:'{t['head']}',serif;font-weight:{t['head_w']};font-size:26pt;margin:0;line-height:1.05}}
.q{{background:#fff;padding:4mm;border-radius:4mm;width:62mm}}.q svg{{width:100%;height:auto;display:block}}
p{{margin:0;font-size:12pt;font-weight:700}}small{{font-size:9pt;opacity:.8}}
@media print{{body{{background:none}}}}</style></head><body><div class="card"><h1>{e(c['name'])}</h1>
<div class="q">{svg}</div><p>{e(label)}</p><small>{e(target)}</small></div></body></html>"""
    (out / "tavolo.html").write_text(card, encoding="utf-8")


def build_client(path):
    c = json.loads(path.read_text(encoding="utf-8"))
    c.setdefault("slug", path.stem)
    c.setdefault("langs", ["it"])
    t = {**THEMES[c.get("theme", "generico")], **c.get("colors", {})}
    if c.get("art"):
        t["art"] = c["art"]
    t.update(STYLES.get(t.get("art"), {}))
    if t["bg"].lower() == "#ffffff":  # niente bianco pieno: un velo del colore dell'attività, più caldo e meno "vuoto"
        t["bg"] = mix(t["soft"], "#ffffff", .45)
    out = DIST / c["slug"]
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(t["fonts"], out)
    assets = CLIENTS / c["slug"]  # foto del cliente: clients/<slug>/img/...
    if assets.is_dir():
        shutil.copytree(assets, out, dirs_exist_ok=True)
    for lang in c["langs"]:
        cl = localized(c, lang)
        build_site(cl, t, out, lang)
        if cl.get("menu"):
            build_menu_page(cl, t, out, lang)
    build_qr(c, t, out)
    print(f"  ok {c['slug']} [{'/'.join(c['langs'])}]  ->  {out.relative_to(ROOT.parent)}/index.html")
    return c


def main(argv):
    DIST.mkdir(exist_ok=True)
    files = sorted(CLIENTS.glob("*.json"))
    if argv:
        files = [CLIENTS / f"{a}.json" for a in argv]
    print("Clienti:")
    built = [build_client(f) for f in files]
    if not argv:
        from landing import build_landing
        build_landing([c for c in built if c.get("demo")], THEMES, DIST)


if __name__ == "__main__":
    main(sys.argv[1:])
