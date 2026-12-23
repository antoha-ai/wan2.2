"""Landing page dell'agenzia: pacchetti, esempi, FAQ, contatti. Dati in agency.json."""
import json
from pathlib import Path

from build import THEMES, e, font_css, copy_fonts, wa_url, digits

ROOT = Path(__file__).resolve().parent

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0f1217);--ink:light-dark(#10131a,#eef0f4);
--sub:light-dark(#4a5160,#a9b0bd);--line:light-dark(#e3e6ec,#262b35);--card:light-dark(#f5f7fa,#171b23);
--blue:#0b4f8a;--red:#c1121f;--head:'Literata',Georgia,serif;--body:'Inter',system-ui,sans-serif}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth;scroll-padding-top:72px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--body);overflow-x:clip}
a{color:inherit}
h1,h2,h3{font-family:var(--head);font-weight:600;line-height:1.08;margin:0 0 .45em}
h1{font-size:clamp(38px,6vw,58px)}h2{font-size:clamp(30px,4vw,42px)}h3{font-size:22px}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px}
section{padding:80px 0}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 24px;border-radius:999px;
font-weight:700;text-decoration:none;border:2px solid currentColor}
.btn.red{background:var(--red);border-color:var(--red);color:#fff}
a:focus-visible,summary:focus-visible{outline:3px solid var(--red);outline-offset:3px}
header{position:sticky;top:0;z-index:5;background:var(--blue);color:#fff}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px}
header b{font-family:var(--head);font-size:22px;font-weight:600}
header nav{display:flex;gap:22px;align-items:center}
header nav a{text-decoration:none;font-weight:600;font-size:15px}
header nav .btn{min-height:40px;padding:8px 18px}
@media(max-width:820px){header nav a:not(.btn){display:none}}
.hero{background:var(--blue);color:#fff;padding:48px 0 0;overflow:hidden}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:32px;align-items:end}
.hero .txt{padding-bottom:72px}
.hero p{font-size:20px;max-width:36ch;margin:0 0 28px;color:#dbe7f4}
.hero .acts{display:flex;gap:12px;flex-wrap:wrap}
.phones{position:relative;height:clamp(360px,46vw,540px)}
.phone{position:absolute;bottom:-40px;width:42%;aspect-ratio:390/800;border-radius:28px;background:#0a0c10;padding:9px;
box-shadow:0 20px 50px rgba(0,0,0,.35)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:20px;display:block}
.phone:nth-child(1){left:2%;transform:rotate(-7deg);bottom:-70px}
.phone:nth-child(2){left:29%;z-index:2;bottom:-20px}
.phone:nth-child(3){left:56%;transform:rotate(7deg);bottom:-70px}
@media(max-width:820px){.hero .wrap{grid-template-columns:1fr}.hero .txt{padding-bottom:8px}.phones{height:380px}}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:24px;padding:48px 0;border-bottom:1px solid var(--line)}
.facts strong{display:block;font-family:var(--head);font-size:44px;line-height:1;color:var(--red);font-weight:600}
.facts span{color:var(--sub)}
.prices{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px;margin-top:28px}
.price{background:var(--card);border-radius:20px;padding:26px;display:flex;flex-direction:column;gap:8px;border:2px solid transparent}
.price.top{border-color:var(--red)}
.price .tag{font-size:13px;font-weight:700;color:var(--red)}
.price .eur{font-family:var(--head);font-size:44px;font-weight:600;line-height:1}
.price ul{margin:8px 0 0;padding-left:20px;color:var(--sub)}
.price li{margin:4px 0}
.note{color:var(--sub);margin-top:20px}
.demos{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px;margin-top:28px}
.demo{background:var(--card);border-radius:20px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column}
.demo img{width:100%;aspect-ratio:390/520;object-fit:cover;object-position:top;display:block}
.demo div{padding:14px 18px 18px}
.demo b{display:block;font-size:17px}
.demo span{color:var(--sub);font-size:15px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:28px}
.step{border-top:4px solid var(--blue);padding-top:18px}
.step p{color:var(--sub);margin:0}
details{border-bottom:1px solid var(--line);padding:16px 0}
summary{cursor:pointer;font-weight:700;font-size:18px;min-height:32px}
details p{color:var(--sub);margin:10px 0 0;max-width:70ch}
.contact{background:var(--blue);color:#fff;text-align:center}
.contact p{color:#dbe7f4;font-size:19px}
.contact .num{font-family:var(--head);font-size:clamp(30px,5vw,48px);display:block;margin:8px 0 24px}
footer{padding:28px 0;color:var(--sub);font-size:14px}
"""


def build_landing(demos, themes, dist):
    a = json.loads((ROOT / "agency.json").read_text(encoding="utf-8"))
    fonts = [("literata", 600), ("inter", 400), ("inter", 700)]
    copy_fonts(fonts, dist)
    if "000" in digits(a["whatsapp"])[:6]:
        print("  ! agency.json: inserisci il tuo numero WhatsApp prima di condividere la landing")

    order = a.get("demo_order", [])
    demos = sorted(demos, key=lambda d: order.index(d["slug"]) if d["slug"] in order else 99)
    wa = wa_url(a["whatsapp"], a.get("wa_text", ""))
    shots = [d for d in demos if (dist / "shots" / f"{d['slug']}.jpg").exists()]
    phones = "".join(f"<div class='phone'><img src='shots/{e(d['slug'])}.jpg' alt='Esempio: {e(d['name'])}'></div>"
                     for d in shots[:3])
    facts = "".join(f"<div><strong>{e(v)}</strong><span>{e(l)}</span></div>" for v, l in a["facts"])
    prices = "".join(
        f"<div class='price{' top' if p.get('top') else ''}'>"
        f"{'<span class=tag>' + e(p['tag']) + '</span>' if p.get('tag') else ''}"
        f"<h3>{e(p['name'])}</h3><div class='eur'>{e(p['price'])}</div><span>{e(p['for'])}</span>"
        f"<ul>{''.join('<li>' + e(i) + '</li>' for i in p['items'])}</ul></div>" for p in a["packages"])
    demo_cards = "".join(
        f"<a class='demo' href='{e(d['slug'])}/index.html'>"
        f"{'<img src=shots/' + e(d['slug']) + '.jpg alt=\"\" loading=lazy>' if d in shots else ''}"
        f"<div><b>{e(d['name'])}</b><span>{e(d.get('kicker', ''))}</span></div></a>" for d in demos)
    steps = "".join(f"<div class='step'><h3>{e(s[0])}</h3><p>{e(s[1])}</p></div>" for s in a["steps"])
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in a["faq"])

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(a['brand'])} – siti web per attività locali</title>
<meta name="claude:search" content="Landing page di un servizio che crea siti web e menu digitali con QR code per ristoranti, barbieri, B&B, artigiani e centri estetici. Mostra pacchetti con prezzi, esempi di siti su telefono, passaggi e domande frequenti, con contatto WhatsApp. Pagina per web agency o freelance.">
<meta name="description" content="{e(a['description'])}">
<style>{font_css(fonts)}{CSS}</style>
</head>
<body>
<header><div class="wrap"><b>{e(a['brand'])}</b><nav><a href="#prezzi">Prezzi</a><a href="#esempi">Esempi</a>
<a href="#come">Come funziona</a><a href="#faq">Domande</a><a class="btn red" href="{e(wa)}">WhatsApp</a></nav></div></header>
<section class="hero"><div class="wrap">
<div class="txt"><h1>{e(a['headline'])}</h1><p>{e(a['sub'])}</p>
<div class="acts"><a class="btn red" href="{e(wa)}">Scrivimi su WhatsApp</a><a class="btn" href="#esempi">Guarda gli esempi</a></div></div>
<div class="phones">{phones}</div></div></section>
<div class="wrap"><div class="facts">{facts}</div></div>
<section id="prezzi"><div class="wrap"><h2>Prezzi chiari, pagamento unico</h2>
<p style="color:var(--sub);max-width:60ch">{e(a['prices_intro'])}</p>
<div class="prices">{prices}</div><p class="note">{e(a['prices_note'])}</p></div></section>
<section id="esempi" style="background:var(--card)"><div class="wrap"><h2>Esempi di siti</h2>
<p style="color:var(--sub)">Attività di fantasia, create per mostrare il risultato. Aprili dal telefono.</p>
<div class="demos">{demo_cards}</div></div></section>
<section id="come"><div class="wrap"><h2>Come funziona</h2><div class="steps">{steps}</div></div></section>
<section id="faq" style="padding-top:0"><div class="wrap"><h2>Domande frequenti</h2>{faq}</div></section>
<section class="contact" id="contatti"><div class="wrap"><h2>Vuoi vedere la bozza del tuo sito?</h2>
<p>{e(a['contact_line'])}</p><span class="num">{e(a['phone'])}</span>
<a class="btn red" href="{e(wa)}">Scrivimi su WhatsApp</a>
{'<p style="margin-top:20px">' + e(a['email']) + '</p>' if a.get('email') else ''}</div></section>
<footer><div class="wrap">{e(a['brand'])} · {e(a['owner'])} · {e(a['area'])}<br>{e(a.get('legal', ''))}</div></footer>
</body></html>"""
    (dist / "index.html").write_text(page, encoding="utf-8")
    print(f"  ok landing  ->  dist/index.html")
