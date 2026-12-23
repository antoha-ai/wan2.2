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

ROOT = Path(__file__).resolve().parent
CLIENTS = ROOT / "clients"
FONTS = ROOT / "fonts"
DIST = ROOT.parent / "dist"

DAYS = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]

# Ogni tema: colori, font, tipo schema.org e testi di default.
THEMES = {
    "ristorante": dict(
        schema="Restaurant", bg="#ffffff", ink="#241612", main="#b71c1c", on_main="#ffffff",
        soft="#fbefe9", accent="#2e6b3a", head="DM Serif Display", head_w=400,
        body="DM Sans", fonts=[("dm-serif-display", 400), ("dm-sans", 400), ("dm-sans", 700)],
        list_title="Il menu", cta="Prenota un tavolo", art="pizza"),
    "barbiere": dict(
        schema="HairSalon", bg="#ffffff", ink="#141416", main="#1c1c1f", on_main="#ffffff",
        soft="#f1f1f3", accent="#d62828", head="Oswald", head_w=600,
        body="Inter", fonts=[("oswald", 600), ("inter", 400), ("inter", 700)],
        list_title="Servizi e prezzi", cta="Prenota su WhatsApp", art="pole"),
    "bnb": dict(
        schema="BedAndBreakfast", bg="#ffffff", ink="#132235", main="#1d4e89", on_main="#ffffff",
        soft="#eaf1f9", accent="#e0a106", head="Cormorant Garamond", head_w=600,
        body="Nunito Sans", fonts=[("cormorant-garamond", 600), ("nunito-sans", 400), ("nunito-sans", 700)],
        list_title="Le camere", cta="Chiedi disponibilità", art="facade"),
    "artigiano": dict(
        schema="HomeAndConstructionBusiness", bg="#ffffff", ink="#111111", main="#ffcc00", on_main="#111111",
        soft="#fff7d1", accent="#0057b8", head="Archivo Black", head_w=400,
        body="Archivo", fonts=[("archivo-black", 400), ("archivo", 400), ("archivo", 700)],
        list_title="Cosa facciamo", cta="Richiedi un preventivo", art="wrench"),
    "estetica": dict(
        schema="BeautySalon", bg="#ffffff", ink="#2b1626", main="#5b2a4a", on_main="#ffffff",
        soft="#f8e8ee", accent="#c2577a", head="Marcellus", head_w=400,
        body="Jost", fonts=[("marcellus", 400), ("jost", 400), ("jost", 600)],
        list_title="Trattamenti", cta="Prenota un trattamento", art="lotus"),
    "generico": dict(
        schema="LocalBusiness", bg="#ffffff", ink="#14161a", main="#0b5d63", on_main="#ffffff",
        soft="#e8f2f2", accent="#c1121f", head="Literata", head_w=600,
        body="Inter", fonts=[("literata", 600), ("inter", 400), ("inter", 700)],
        list_title="Servizi", cta="Contattaci", art="shop"),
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
"""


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


def head(c, t, title, desc, extra_css=""):
    url = c.get("site_url", "")
    initial = e(c["name"][:1].upper())
    fav = (f"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           f"%3Crect width='64' height='64' rx='14' fill='{urllib.parse.quote(t['main'])}'/%3E"
           f"%3Ctext x='32' y='44' font-size='34' text-anchor='middle' font-family='Georgia' "
           f"fill='{urllib.parse.quote(t['on_main'])}'%3E{urllib.parse.quote(c['name'][:1].upper())}%3C/text%3E%3C/svg%3E")
    canon = f'<link rel="canonical" href="{e(url)}">' if url else ""
    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="claude:search" content="{e(c['name'])}: sito web di un'attività locale con orari, servizi, contatti e pulsanti per chiamare o scrivere su WhatsApp. Pagina vetrina per piccola impresa, mobile-first.">
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
{canon}
<link rel="icon" href="{fav}">
<script type="application/ld+json">{jsonld(c, t)}</script>
<style>{font_css(t['fonts'])}{base_css(t)}{extra_css}</style>
</head>
<body>
"""


def hours_table(c):
    rows = "".join(f"<tr data-day='{e(d)}'><td>{e(d)}</td><td>{e(h)}</td></tr>" for d, h in c.get("hours", []))
    return f"<table class='hours'>{rows}</table>" if rows else ""


TODAY_JS = """<script>{const d=['Domenica','Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato'][new Date().getDay()];
document.querySelectorAll('tr[data-day]').forEach(r=>{if(r.dataset.day===d)r.classList.add('today')})}</script>"""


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


def build_site(c, t, out):
    name, city = c["name"], c.get("city", "")
    title = f"{name} – {city}" if city else name
    desc = c.get("description") or f"{name}: {c.get('tagline', '')} {city}".strip()
    phone, wa = c.get("phone", ""), c.get("whatsapp", "")
    cta_label = c.get("cta", t["cta"])
    cta_href = wa_url(wa, c.get("wa_text", f"Buongiorno, vi scrivo dal vostro sito. ")) if wa else f"tel:{digits(phone)}"
    art = f"<img src='{e(c['hero_image'])}' alt='{e(name)}'>" if c.get("hero_image") else ART[t["art"]](t)

    has_menu = bool(c.get("menu"))
    list_id = "menu" if has_menu else "servizi"
    nav = [("Chi siamo", "chi-siamo"), (c.get("list_title", t["list_title"]), list_id),
           ("Orari", "orari"), ("Contatti", "contatti")]
    nav_html = "".join(f"<a href='#{i}'>{e(l)}</a>" for l, i in nav)

    parts = [head(c, t, title, desc)]
    if c.get("demo"):
        parts.append("<div class='demo'>Sito dimostrativo · attività e dati di esempio</div>")
    parts.append(f"""<header class="top"><div class="wrap"><b>{e(name)}</b><nav>{nav_html}</nav></div></header>
<section class="hero"><div class="wrap">
<div><p class="city">{e(c.get('kicker', city))}</p><h1>{e(name)}</h1><p class="tag">{e(c.get('tagline'))}</p>
<div class="acts"><a class="btn fill" href="{e(cta_href)}">{e(cta_label)}</a>
{'<a class="btn" href="tel:' + digits(phone) + '">Chiama ' + e(phone) + '</a>' if phone else ''}</div></div>
<div class="art">{art}</div></div></section>""")

    facts = "".join(f"<div><strong>{e(f[0])}</strong>{e(f[1])}</div>" for f in c.get("facts", []))
    about = "".join(f"<p>{e(p)}</p>" for p in c.get("about", []))
    parts.append(f"""<section id="chi-siamo"><div class="wrap about"><div><h2>{e(c.get('about_title', 'Chi siamo'))}</h2>{about}</div>
<div class="facts">{facts}</div></div></section>""")

    if has_menu:
        menu_link = "<p><a class='btn' href='menu.html'>Apri il menu digitale</a></p>"
        parts.append(f"""<section id="menu" class="alt"><div class="wrap"><h2>{e(c.get('list_title', t['list_title']))}</h2>
<div class="cols">{menu_html(c['menu'])}</div>{menu_link}
<p style="font-size:14px;opacity:.75">Allergeni: chiedi al personale. {e(c.get('menu_note', ''))}</p></div></section>""")
    if c.get("services"):
        cards = "".join(
            f"<div class='card'><h3>{e(s['name'])}</h3><p>{e(s.get('desc'))}</p>"
            f"{'<div class=price>' + e(s['price']) + '</div>' if s.get('price') else ''}</div>" for s in c["services"])
        sid = "servizi" if not has_menu else "servizi-extra"
        title2 = c.get("list_title", t["list_title"]) if not has_menu else c.get("services_title", "Servizi")
        parts.append(f"""<section id="{sid}" class="alt"><div class="wrap"><h2>{e(title2)}</h2><div class="grid">{cards}</div></div></section>""")

    if c.get("gallery"):
        imgs = "".join(f"<img src='{e(g)}' alt='{e(name)}' loading='lazy'>" for g in c["gallery"])
        parts.append(f"<section><div class='wrap'><h2>Galleria</h2><div class='gallery'>{imgs}</div></div></section>")

    if c.get("reviews"):  # solo recensioni reali, copiate con il permesso del cliente
        rv = "".join(f"<blockquote><div class='s'>{'★' * int(r.get('stars', 5))}</div><p>{e(r['text'])}</p>"
                     f"<footer>— {e(r['author'])}</footer></blockquote>" for r in c["reviews"])
        parts.append(f"<section class='alt'><div class='wrap'><h2>Dicono di noi</h2><div class='reviews'>{rv}</div></div></section>")

    parts.append(f"""<section id="orari"><div class="wrap info">
<div><h2>Orari</h2>{hours_table(c)}</div>
<div><h2>Dove siamo</h2><p style="font-size:20px">{e(c.get('address'))}</p>
<p>{e(c.get('directions', ''))}</p>
<a class="btn" href="{e(maps_url(c.get('address')))}">Indicazioni su Google Maps</a></div></div></section>""")

    socials = []
    if c.get("instagram"):
        socials.append(f"<a class='btn' href='https://instagram.com/{e(c['instagram'])}'>Instagram</a>")
    if c.get("facebook"):
        socials.append(f"<a class='btn' href='{e(c['facebook'])}'>Facebook</a>")
    email = f"<p>Email: <a href='mailto:{e(c['email'])}'>{e(c['email'])}</a></p>" if c.get("email") else ""
    parts.append(f"""<section id="contatti" class="contact"><div class="wrap"><h2>{e(c.get('contact_title', 'Contattaci'))}</h2>
{'<a class="big" href="tel:' + digits(phone) + '">' + e(phone) + '</a>' if phone else ''}{email}
<div class="acts">{'<a class="btn fill" href="' + e(cta_href) + '">' + e(cta_label) + '</a>' if wa else ''}{''.join(socials)}</div></div></section>""")

    piva = f"P.IVA {e(c['piva'])}" if c.get("piva") else ""
    parts.append(f"""<footer><div class="wrap"><p><b>{e(name)}</b> · {e(c.get('address'))}</p>
<p>{piva}</p><p>Questo sito non usa cookie di profilazione né servizi di tracciamento.</p></div></footer>
<nav class="bar">{'<a href="tel:' + digits(phone) + '">Chiama</a>' if phone else ''}
{'<a href="' + e(wa_url(wa)) + '">WhatsApp</a>' if wa else ''}<a href="{e(maps_url(c.get('address')))}">Indicazioni</a></nav>
{TODAY_JS}
</body></html>""")
    (out / "index.html").write_text("\n".join(parts), encoding="utf-8")


def build_menu_page(c, t, out):
    chips = "".join(f"<a href='#{e(slugify(cat['category']))}'>{e(cat['category'])}</a>" for cat in c["menu"])
    css = """.mh{background:var(--main);color:var(--on);padding:28px 0 18px}.mh h1{font-size:40px;margin:0}
.chips{position:sticky;top:0;z-index:3;background:var(--bg);display:flex;gap:8px;overflow-x:auto;padding:12px 20px;
border-bottom:1px solid color-mix(in srgb,var(--ink) 12%,transparent)}
.chips a{flex:none;text-decoration:none;font-weight:700;font-size:15px;padding:10px 16px;border-radius:999px;background:var(--soft)}
main{padding:24px 0 80px}"""
    page = head(c, t, f"Menu – {c['name']}", f"Menu digitale di {c['name']}", css)
    page += f"""{"<div class='demo'>Menu dimostrativo · dati di esempio</div>" if c.get('demo') else ''}
<header class="mh"><div class="wrap"><p style="margin:0;opacity:.85">{e(c.get('city'))}</p><h1>{e(c['name'])}</h1></div></header>
<nav class="chips">{chips}</nav>
<main><div class="wrap">{menu_html(c['menu'])}
<p style="font-size:14px;opacity:.75">Allergeni: chiedi al personale. {e(c.get('menu_note', ''))}</p>
<p><a class="btn" href="index.html">Torna al sito</a></p></div></main>
<footer><div class="wrap"><p>{e(c['name'])} · {e(c.get('address'))}</p></div></footer></body></html>"""
    (out / "menu.html").write_text(page, encoding="utf-8")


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
    label = "Scansiona per il menu" if c.get("menu") else "Scansiona per visitare il sito"
    card = f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>QR – {e(c['name'])}</title><style>{font_css(t['fonts'])}
@page{{size:A6;margin:0}}body{{margin:0;font-family:'{t['body']}',sans-serif;display:grid;place-items:center;min-height:100vh;background:#eee}}
.card{{width:105mm;height:148mm;background:{t['main']};color:{t['on_main']};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6mm;text-align:center;padding:8mm;box-sizing:border-box}}
h1{{font-family:'{t['head']}',serif;font-weight:{t['head_w']};font-size:26pt;margin:0;line-height:1.05}}
.q{{background:#fff;padding:4mm;border-radius:4mm;width:62mm}}.q svg{{width:100%;height:auto;display:block}}
p{{margin:0;font-size:13pt;font-weight:700}}small{{font-size:9pt;opacity:.8}}
@media print{{body{{background:none}}}}</style></head><body><div class="card"><h1>{e(c['name'])}</h1>
<div class="q">{svg}</div><p>{label}</p><small>{e(target)}</small></div></body></html>"""
    (out / "tavolo.html").write_text(card, encoding="utf-8")


def build_client(path):
    c = json.loads(path.read_text(encoding="utf-8"))
    c.setdefault("slug", path.stem)
    t = THEMES[c.get("theme", "generico")]
    out = DIST / c["slug"]
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(t["fonts"], out)
    assets = CLIENTS / c["slug"]  # foto del cliente: clients/<slug>/img/...
    if assets.is_dir():
        shutil.copytree(assets, out, dirs_exist_ok=True)
    build_site(c, t, out)
    if c.get("menu"):
        build_menu_page(c, t, out)
    build_qr(c, t, out)
    print(f"  ok {c['slug']}  ->  {out.relative_to(ROOT.parent)}/index.html")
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
