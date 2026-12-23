"""Landing page dell'agenzia: pacchetti, esempi, FAQ, contatti. Dati in agency.json.

Identità: sera sulle Dolomiti (enrosadira). Cielo notturno, accento corallo, la cresta delle
montagne disegnata una volta al caricamento: l'unico elemento forte della pagina.
"""
import json
import random
from pathlib import Path

from build import e, font_css, copy_fonts, wa_url, digits

ROOT = Path(__file__).resolve().parent

CSS = """
:root{color-scheme:light;--bg:#ffffff;--ink:#101826;--sub:#4b5566;--line:#e4e7ec;--night:#101826;--night2:#18233a;
--rosa:#ff6a4d;--rosa-ink:#c2391f;--head:'Bricolage Grotesque',system-ui,sans-serif;--body:'Manrope',system-ui,sans-serif}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth;scroll-padding-top:72px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 var(--body);overflow-x:clip}
a{color:inherit}
a,.btn,summary{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
h1,h2,h3{font-family:var(--head);font-weight:700;line-height:1.02;margin:0 0 .45em;letter-spacing:-.025em;text-wrap:balance}
h2{font-size:clamp(32px,4.6vw,52px)}h3{font-size:22px;letter-spacing:-.01em}
.wrap{max-width:1200px;margin:0 auto;padding:0 20px}
section{padding:88px 0}
.lead{color:var(--sub);max-width:58ch;margin:0}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:12px 24px;border-radius:999px;
font-weight:700;text-decoration:none;border:2px solid currentColor}
.btn.go{background:var(--rosa);border-color:var(--rosa);color:var(--night)}
a:focus-visible,summary:focus-visible{outline:3px solid var(--rosa);outline-offset:3px}
header{position:sticky;top:0;z-index:5;background:var(--night);color:#fff}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:64px}
header b{font-family:var(--head);font-size:22px;font-weight:700;letter-spacing:-.02em}
header nav{display:flex;gap:22px;align-items:center}
header nav a{text-decoration:none;font-weight:600;font-size:15px}
header nav .btn{min-height:40px;padding:8px 18px}
@media(max-width:820px){header nav a:not(.btn){display:none}}
.hero{position:relative;background:var(--night);color:#fff;padding:56px 0 0;overflow:hidden}
.hero .ridge{position:absolute;left:0;right:0;bottom:0;width:100%;height:58%;display:block}
.hero .ridge path.edge{stroke-dasharray:1;stroke-dashoffset:0}
@media(prefers-reduced-motion:no-preference){.hero .ridge path.edge{stroke-dashoffset:1;animation:draw 2.6s cubic-bezier(.4,.1,.2,1) .2s forwards}}
@keyframes draw{to{stroke-dashoffset:0}}
.hero .wrap{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:32px;align-items:end}
.hero .txt{padding-bottom:96px}
.hero h1{font-size:clamp(46px,7vw,96px);line-height:.95;letter-spacing:-.04em;margin-bottom:.32em}
.hero p{font-size:clamp(18px,1.6vw,20px);max-width:38ch;margin:0 0 30px;color:#c9d2e0}
.hero .acts{display:flex;gap:12px;flex-wrap:wrap}
.phones{position:relative;height:clamp(380px,46vw,560px)}
.phone{position:absolute;bottom:-40px;width:42%;aspect-ratio:390/800;border-radius:30px;background:#05080e;padding:9px;
box-shadow:0 24px 60px rgba(0,0,0,.45)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:22px;display:block}
.phone:nth-child(1){left:2%;transform:rotate(-6deg);bottom:-80px}
.phone:nth-child(2){left:29%;z-index:2;bottom:-24px}
.phone:nth-child(3){left:56%;transform:rotate(6deg);bottom:-80px}
@media(max-width:820px){.hero .wrap{grid-template-columns:1fr}.hero .txt{padding-bottom:12px}.phones{height:390px}.hero .ridge{height:34%}}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:28px;padding:56px 0;border-bottom:1px solid var(--line)}
.facts strong{display:block;font-family:var(--head);font-size:clamp(44px,5vw,60px);line-height:1;letter-spacing:-.04em;margin-bottom:8px}
.facts span{color:var(--sub);display:block;max-width:28ch}
.plist{list-style:none;margin:36px 0 0;padding:0;border-top:2px solid var(--ink)}
.plist>li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 28px;padding:28px 0;border-bottom:1px solid var(--line)}
.plist h3{margin:0}
.plist .for{color:var(--sub);grid-column:1}
.plist .eur{grid-column:2;grid-row:1/3;font-family:var(--head);font-size:clamp(36px,4vw,48px);font-weight:700;line-height:1;
letter-spacing:-.03em;font-variant-numeric:tabular-nums;align-self:center}
.plist ul{grid-column:1/-1;margin:10px 0 0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:8px}
.plist ul li{display:block;padding:6px 12px;border:1px solid var(--line);border-radius:999px;font-size:15px;color:var(--sub)}
.plist>li.top{border-left:5px solid var(--rosa);padding-left:20px;margin-left:-25px}
.plist .tag{display:inline-block;margin-left:10px;padding:3px 10px;border-radius:999px;background:var(--rosa);color:var(--night);
font:700 13px/1.4 var(--body);vertical-align:middle;letter-spacing:0}
@media(max-width:820px){.plist>li.top{margin-left:-20px;padding-left:15px}}
.note{color:var(--sub);margin-top:22px}
.demos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px 28px;margin-top:40px}
@media(max-width:900px){.demos{grid-template-columns:repeat(2,minmax(0,1fr))}}
.demo{text-decoration:none;display:block}
.demo img{width:100%;aspect-ratio:390/600;object-fit:cover;object-position:top;display:block;border-radius:22px;
border:1px solid var(--line);transition:transform .25s ease}
@media(hover:hover){.demo:hover img{transform:translateY(-4px)}}
.demo b{display:block;font-family:var(--head);font-size:22px;letter-spacing:-.02em;margin-top:14px}
.demo span{color:var(--sub);font-size:15px}
.steps{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:32px;counter-reset:s}
.steps li{counter-increment:s}
.steps li::before{content:counter(s);display:block;font-family:var(--head);font-weight:700;font-size:64px;line-height:1;
letter-spacing:-.04em;color:var(--rosa-ink);margin-bottom:12px;font-variant-numeric:tabular-nums}
.steps p{color:var(--sub);margin:0}
details{border-bottom:1px solid var(--line);padding:18px 0}
summary{cursor:pointer;font-weight:700;font-size:18px;min-height:32px;list-style:none;display:flex;justify-content:space-between;gap:16px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-family:var(--head);font-size:28px;line-height:1;color:var(--rosa-ink);transition:transform .2s ease}
details[open] summary::after{transform:rotate(45deg)}
details p{color:var(--sub);margin:10px 0 0;max-width:70ch}
.contact{background:var(--night);color:#fff}
.contact p{color:#c9d2e0;font-size:19px;max-width:52ch}
.contact .num{font-family:var(--head);font-weight:700;font-size:clamp(36px,6vw,72px);letter-spacing:-.03em;display:block;
margin:10px 0 28px;text-decoration:none;font-variant-numeric:tabular-nums}
footer{padding:28px 0 36px;color:var(--sub);font-size:14px}
footer .wrap{display:flex;flex-wrap:wrap;gap:6px 24px}
"""


def ridge_svg(seed="vetrina"):
    """Cresta delle Dolomiti: guglie irregolari, bordo corallo che si disegna al caricamento."""
    rnd, W, H = random.Random(seed), 1440, 320
    x, pts = 0, [(0, rnd.uniform(296, 308))]
    while x < W:
        x += rnd.uniform(28, 70)
        if x < W * .46:  # sotto il testo la cresta resta bassa; le guglie stanno a destra, dietro i telefoni
            y = rnd.uniform(290, 310)
        else:
            y = rnd.uniform(30, 120) if rnd.random() < .35 else rnd.uniform(150, 245)
        pts.append((min(x, W), y))
    line = " L".join(f"{px:.0f},{py:.0f}" for px, py in pts)
    return (f'<svg class="ridge" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            f'<path d="M{line} L{W},{H} L0,{H} Z" fill="var(--night2)"/>'
            f'<path class="edge" d="M{line}" pathLength="1" fill="none" stroke="var(--rosa)" stroke-width="2.5" '
            f'stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')


def build_landing(demos, themes, dist):
    a = json.loads((ROOT / "agency.json").read_text(encoding="utf-8"))
    fonts = [("bricolage-grotesque", 700), ("manrope", 400), ("manrope", 600), ("manrope", 700)]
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
        f"<li class='{'top' if p.get('top') else ''}'>"
        f"<h3>{e(p['name'])}{'<span class=tag>' + e(p['tag']) + '</span>' if p.get('tag') else ''}</h3>"
        f"<span class='eur'>{e(p['price'])}</span><span class='for'>{e(p['for'])}</span>"
        f"<ul>{''.join('<li>' + e(i) + '</li>' for i in p['items'])}</ul></li>" for p in a["packages"])
    demo_cards = "".join(
        f"<a class='demo' href='{e(d['slug'])}/index.html'>"
        f"{'<img src=shots/' + e(d['slug']) + '.jpg alt=\"\" loading=lazy width=390 height=600>' if d in shots else ''}"
        f"<b>{e(d['name'])}</b><span>{e(d.get('kicker', ''))}</span></a>" for d in demos)
    steps = "".join(f"<li><h3>{e(s[0])}</h3><p>{e(s[1])}</p></li>" for s in a["steps"])
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in a["faq"])
    tel = "+" + digits(a["phone"])

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#101826">
<title>{e(a['brand'])}: siti web per attività di Bolzano</title>
<meta name="claude:search" content="Landing page di un servizio che crea siti web e menu digitali con QR code per ristoranti, barbieri, B&B, artigiani e centri estetici. Mostra pacchetti con prezzi, esempi di siti su telefono, passaggi e domande frequenti, con contatto WhatsApp. Pagina per web agency o freelance.">
<meta name="description" content="{e(a['description'])}">
<style>{font_css(fonts)}{CSS}</style>
</head>
<body>
<header><div class="wrap"><b>{e(a['brand'])}</b><nav><a href="#prezzi">Prezzi</a><a href="#esempi">Esempi</a>
<a href="#come">Come funziona</a><a href="#faq">Domande</a><a class="btn go" href="{e(wa)}">WhatsApp</a></nav></div></header>
<section class="hero">{ridge_svg()}<div class="wrap">
<div class="txt"><h1>{e(a['headline'])}</h1><p>{e(a['sub'])}</p>
<div class="acts"><a class="btn go" href="{e(wa)}">Scrivimi su WhatsApp</a><a class="btn" href="#esempi">Guarda gli esempi</a></div></div>
<div class="phones">{phones}</div></div></section>
<div class="wrap"><div class="facts">{facts}</div></div>
<section id="prezzi"><div class="wrap"><h2>Prezzi chiari, pagamento unico</h2>
<p class="lead">{e(a['prices_intro'])}</p>
<ul class="plist">{prices}</ul><p class="note">{e(a['prices_note'])}</p></div></section>
<section id="esempi" style="padding-top:24px"><div class="wrap"><h2>Esempi di siti</h2>
<p class="lead">Attività di fantasia, create per mostrare il risultato. Aprili dal telefono.</p>
<div class="demos">{demo_cards}</div></div></section>
<section id="come" style="padding-top:24px"><div class="wrap"><h2>Come funziona</h2><ol class="steps">{steps}</ol></div></section>
<section id="faq" style="padding-top:0"><div class="wrap"><h2>Domande frequenti</h2>{faq}</div></section>
<section class="contact" id="contatti"><div class="wrap"><h2>Vuoi vedere la bozza del tuo sito?</h2>
<p>{e(a['contact_line'])}</p><a class="num" href="tel:{e(tel)}">{e(a['phone'])}</a>
<a class="btn go" href="{e(wa)}">Scrivimi su WhatsApp</a>
{'<p style="margin-top:20px">' + e(a['email']) + '</p>' if a.get('email') else ''}</div></section>
<footer><div class="wrap"><span>{e(a['brand'])}</span><span>{e(a['owner'])}</span><span>{e(a['area'])}</span>
{'<span>' + e(a['legal']) + '</span>' if a.get('legal') else ''}</div></footer>
</body></html>"""
    (dist / "index.html").write_text(page, encoding="utf-8")
    print(f"  ok landing  ->  dist/index.html")
