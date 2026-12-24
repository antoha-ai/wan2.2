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
:root{color-scheme:dark;--bg:#0a0f1c;--ink:#eef1f7;--sub:#a3adc2;--line:rgba(255,255,255,.09);--glass:rgba(255,255,255,.045);
--night2:#131c31;--rosa:#ff6a4d;--viola:#8b7bff;--head:'Bricolage Grotesque',system-ui,sans-serif;--body:'Manrope',system-ui,sans-serif;
--mono:ui-monospace,'SF Mono',Menlo,Consolas,monospace}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth;scroll-padding-top:72px}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 var(--body);overflow-x:clip}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;
background:radial-gradient(60vw 50vh at 85% 0%,rgba(255,106,77,.13),transparent 70%),radial-gradient(50vw 50vh at 0% 60%,rgba(139,123,255,.12),transparent 70%),
linear-gradient(rgba(255,255,255,.035) 1px,transparent 1px) 0 0/56px 56px,linear-gradient(90deg,rgba(255,255,255,.035) 1px,transparent 1px) 0 0/56px 56px}
a{color:inherit}
a,.btn,summary{touch-action:manipulation;-webkit-tap-highlight-color:transparent}
h1,h2,h3{font-family:var(--head);font-weight:600;line-height:1.08;margin:0 0 .45em;letter-spacing:-.02em;text-wrap:balance}
h2{font-size:clamp(26px,3.2vw,38px)}h3{font-size:19px;letter-spacing:-.01em}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
section{padding:72px 0}
.lead{color:var(--sub);max-width:58ch;margin:0}
.kick{font:500 13px/1 var(--mono);color:var(--rosa);letter-spacing:.02em;margin:0 0 14px;display:block}
.glass{background:var(--glass);border:1px solid var(--line);border-radius:20px;-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 22px;border-radius:999px;
font-weight:700;text-decoration:none;border:1px solid var(--line);background:var(--glass);transition:transform .2s ease,box-shadow .2s ease}
.btn.go{background:var(--rosa);border-color:var(--rosa);color:#14101a;box-shadow:0 0 0 0 rgba(255,106,77,.5)}
@media(hover:hover){.btn:hover{transform:translateY(-2px)}.btn.go:hover{box-shadow:0 10px 30px rgba(255,106,77,.35)}}
a:focus-visible,summary:focus-visible{outline:2px solid var(--rosa);outline-offset:3px}
header{position:sticky;top:0;z-index:5;background:rgba(10,15,28,.72);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:62px}
header b{font-family:var(--head);font-size:20px;font-weight:600;letter-spacing:-.02em}
header nav{display:flex;gap:22px;align-items:center}
header nav a{text-decoration:none;font-weight:600;font-size:14px;color:var(--sub)}
header nav a:hover{color:var(--ink)}
header nav .btn{min-height:38px;padding:7px 16px;color:#14101a}
@media(max-width:820px){header nav a:not(.btn){display:none}}
.hero{position:relative;padding:56px 0 0;overflow:hidden}
.hero .ridge{position:absolute;left:0;right:0;bottom:0;width:100%;height:58%;display:block}
.hero .ridge path.edge{stroke-dasharray:1;stroke-dashoffset:0}
.hero .stars circle{fill:#fff}
@media(prefers-reduced-motion:no-preference){.hero .ridge path.edge{stroke-dashoffset:1;animation:draw 2.6s cubic-bezier(.4,.1,.2,1) .2s forwards}
.hero .stars circle{animation:tw 3.4s ease-in-out infinite alternate}
.phone{animation:fl 6s ease-in-out infinite alternate}.phone:nth-child(2){animation-delay:-2s}.phone:nth-child(3){animation-delay:-4s}
.hero .txt>*{animation:in .9s cubic-bezier(.2,.8,.2,1) both}.hero .txt>*:nth-child(2){animation-delay:.08s}.hero .txt>*:nth-child(3){animation-delay:.16s}.hero .txt>*:nth-child(4){animation-delay:.24s}
@supports(animation-timeline:view()){.reveal>*{animation:in linear both;animation-timeline:view();animation-range:entry 0% cover 20%}}}
@keyframes draw{to{stroke-dashoffset:0}}@keyframes tw{from{opacity:.15}to{opacity:.9}}
@keyframes fl{to{translate:0 -12px}}@keyframes in{from{opacity:0;transform:translateY(24px)}}
.hero .wrap{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:32px;align-items:end}
.hero .txt{padding-bottom:96px}
.hero h1{font-size:clamp(38px,5.4vw,68px);line-height:1.02;letter-spacing:-.035em;margin-bottom:.38em}
.hero h1 em{font-style:normal;background:linear-gradient(90deg,var(--rosa),var(--viola));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{font-size:clamp(16px,1.4vw,18px);max-width:40ch;margin:0 0 28px;color:var(--sub)}
.hero .acts{display:flex;gap:12px;flex-wrap:wrap}
.phones{position:relative;height:clamp(360px,44vw,540px)}
.phone{position:absolute;bottom:-40px;width:42%;aspect-ratio:390/800;border-radius:30px;background:#05080e;padding:8px;
border:1px solid rgba(255,255,255,.12);box-shadow:0 24px 60px rgba(0,0,0,.55),0 0 60px rgba(139,123,255,.12)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:22px;display:block}
.phone:nth-child(1){left:2%;rotate:-6deg;bottom:-80px}
.phone:nth-child(2){left:29%;z-index:2;bottom:-24px}
.phone:nth-child(3){left:56%;rotate:6deg;bottom:-80px}
@media(max-width:820px){.hero .wrap{grid-template-columns:1fr}.hero .txt{padding-bottom:12px}.phones{height:370px}.hero .ridge{height:34%}}
.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:-8px}
.facts div{padding:20px 22px}
.facts strong{display:block;font-family:var(--head);font-weight:600;font-size:clamp(24px,3vw,34px);line-height:1;letter-spacing:-.03em;margin-bottom:8px}
.facts span{color:var(--sub);font-size:14px;line-height:1.45;display:block}
@media(max-width:620px){.facts{gap:8px}.facts div{padding:14px 12px}.facts span{font-size:12.5px}}
.plist{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:30px 0 0;padding:0;list-style:none}
.plist>li{padding:24px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 16px;align-content:start;transition:border-color .25s ease,transform .25s ease}
@media(hover:hover){.plist>li:hover{border-color:rgba(255,106,77,.45);transform:translateY(-3px)}}
.plist h3{margin:0}
.plist .for{color:var(--sub);font-size:14px;grid-column:1}
.plist .eur{grid-column:2;grid-row:1/3;font-family:var(--head);font-size:clamp(28px,3vw,36px);font-weight:600;line-height:1;
letter-spacing:-.03em;font-variant-numeric:tabular-nums;align-self:start}
.plist ul{grid-column:1/-1;margin:14px 0 0;padding:14px 0 0;border-top:1px solid var(--line);list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:6px 16px;font-size:14px;color:var(--sub)}
.plist ul li{position:relative;padding-left:14px;line-height:1.4}
.plist ul li::before{content:"";position:absolute;left:0;top:.55em;width:5px;height:5px;border-radius:50%;background:var(--rosa)}
.plist>li.wide{grid-column:1/-1}.plist>li.wide ul{grid-template-columns:repeat(4,minmax(0,1fr))}.plist .eur.txt{font-size:18px;letter-spacing:0;padding-top:4px;color:var(--sub)}
@media(max-width:820px){.plist>li.wide ul{grid-template-columns:1fr 1fr}}
.plist>li.top{background:linear-gradient(var(--night2),var(--night2)) padding-box,linear-gradient(135deg,var(--rosa),var(--viola)) border-box;border:1px solid transparent}
.plist .tag{display:inline-block;margin-left:8px;padding:2px 9px;border-radius:999px;background:var(--rosa);color:#14101a;font:700 12px/1.5 var(--body);vertical-align:middle;letter-spacing:0}
@media(max-width:820px){.plist{grid-template-columns:1fr}.plist>li{padding:18px}}
@media(max-width:420px){.plist ul{grid-template-columns:1fr}}
.note{color:var(--sub);margin-top:18px;font-size:14px}
.demos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-top:30px}
.demo{text-decoration:none;display:block;padding:10px 10px 16px;transition:border-color .25s ease,transform .25s ease}
@media(hover:hover){.demo:hover{border-color:rgba(139,123,255,.5);transform:translateY(-4px)}}
.demo img{width:100%;aspect-ratio:390/560;object-fit:cover;object-position:top;display:block;border-radius:14px}
.demo b{display:block;font-family:var(--head);font-weight:600;font-size:18px;letter-spacing:-.01em;margin:12px 6px 0}
.demo span{color:var(--sub);font-size:13px;margin:0 6px;font-family:var(--mono)}
@media(max-width:820px){.demos{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;gap:12px;margin:24px -20px 0;padding:0 20px 8px;scrollbar-width:none}
.demos::-webkit-scrollbar{display:none}.demo{flex:0 0 68%;scroll-snap-align:start}}
.swipe{display:none;color:var(--sub);font:13px var(--mono);margin-top:10px}
@media(max-width:820px){.swipe{display:block}}
.steps{list-style:none;margin:30px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;counter-reset:s}
.steps li{counter-increment:s;padding:22px}
.steps li::before{content:"0" counter(s);display:inline-block;font:500 13px/1 var(--mono);color:var(--rosa);padding:6px 9px;border:1px solid rgba(255,106,77,.35);border-radius:8px;margin-bottom:14px}
.steps p{color:var(--sub);margin:0;font-size:15px}
@media(max-width:820px){.steps{grid-template-columns:1fr;gap:10px}.steps li{padding:16px 18px}}
.faq{padding:6px 22px}
details{border-bottom:1px solid var(--line);padding:16px 0}
details:last-child{border-bottom:0}
summary{cursor:pointer;font-weight:600;font-size:16px;min-height:32px;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:16px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font:400 22px/1 var(--mono);color:var(--rosa);transition:transform .2s ease}
details[open] summary::after{transform:rotate(45deg)}
details p{color:var(--sub);margin:8px 0 0;max-width:70ch;font-size:15px}
.contact .box{padding:clamp(28px,5vw,56px);background:radial-gradient(80% 120% at 100% 0%,rgba(255,106,77,.22),transparent 60%),radial-gradient(60% 100% at 0% 100%,rgba(139,123,255,.2),transparent 60%),var(--glass)}
.contact p{color:var(--sub);font-size:17px;max-width:52ch}
.contact .num{font-family:var(--head);font-weight:600;font-size:clamp(30px,5vw,56px);letter-spacing:-.03em;display:block;
margin:8px 0 24px;text-decoration:none;font-variant-numeric:tabular-nums}
footer{padding:24px 0 36px;color:var(--sub);font-size:13px;font-family:var(--mono)}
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
            f'<path d="M{line} L{W},{H} L0,{H} Z" fill="rgba(19,28,49,.85)"/>'
            f'<path class="edge" d="M{line}" pathLength="1" fill="none" stroke="var(--rosa)" stroke-width="2.5" '
            f'stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')


def stars_svg(seed="stelle"):
    rnd = random.Random(seed)
    dots = "".join(f'<circle cx="{rnd.uniform(0, 1440):.0f}" cy="{rnd.uniform(0, 260):.0f}" r="{rnd.choice([.8, 1, 1.2, 1.6])}" '
                   f'style="animation-delay:{rnd.uniform(-3.4, 0):.1f}s"/>' for _ in range(46))
    return (f'<svg class="stars" viewBox="0 0 1440 320" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false" '
            f'style="position:absolute;inset:0;width:100%;height:100%">{dots}</svg>')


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
    facts = "".join(f"<div class='glass'><strong>{e(v)}</strong><span>{e(l)}</span></div>" for v, l in a["facts"])
    prices = "".join(
        f"<li class='glass{' top' if p.get('top') else ''}{' wide' if p.get('wide') else ''}'>"
        f"<h3>{e(p['name'])}{'<span class=tag>' + e(p['tag']) + '</span>' if p.get('tag') else ''}</h3>"
        f"<span class='eur{'' if any(ch.isdigit() for ch in p['price']) else ' txt'}'>{e(p['price'])}</span><span class='for'>{e(p['for'])}</span>"
        f"<ul>{''.join('<li>' + e(i) + '</li>' for i in p['items'])}</ul></li>" for p in a["packages"])
    demo_cards = "".join(
        f"<a class='demo glass' href='{e(d['slug'])}/index.html'>"
        f"{'<img src=shots/' + e(d['slug']) + '.jpg alt=\"\" loading=lazy width=390 height=600>' if d in shots else ''}"
        f"<b>{e(d['name'])}</b><span>{e(d.get('kicker', ''))}</span></a>" for d in demos)
    steps = "".join(f"<li class='glass'><h3>{e(s[0])}</h3><p>{e(s[1])}</p></li>" for s in a["steps"])
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(r)}</p></details>" for q, r in a["faq"])
    tel = "+" + digits(a["phone"])
    hl = e(a["headline"])
    headline = hl  # niente parola evidenziata in gradiente: è un segno tipico delle pagine generate

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0a0f1c">
<title>{e(a['brand'])}: siti web per attività di Bolzano</title>
<meta name="claude:search" content="Landing page di un servizio che crea siti web e menu digitali con QR code per ristoranti, barbieri, B&B, artigiani e centri estetici. Mostra pacchetti con prezzi, esempi di siti su telefono, passaggi e domande frequenti, con contatto WhatsApp. Pagina per web agency o freelance.">
<meta name="description" content="{e(a['description'])}">
<style>{font_css(fonts)}{CSS}</style>
</head>
<body>
<header><div class="wrap"><b>{e(a['brand'])}</b><nav><a href="#prezzi">Prezzi</a><a href="#esempi">Esempi</a>
<a href="#come">Come funziona</a><a href="#faq">Domande</a><a class="btn go" href="{e(wa)}">WhatsApp</a></nav></div></header>
<section class="hero">{stars_svg()}{ridge_svg()}<div class="wrap">
<div class="txt"><span class="kick">Siti web per attività di Bolzano e dintorni</span><h1>{headline}</h1><p>{e(a['sub'])}</p>
<div class="acts"><a class="btn go" href="{e(wa)}">Scrivimi su WhatsApp</a><a class="btn" href="#esempi">Guarda gli esempi</a></div></div>
<div class="phones">{phones}</div></div></section>
<div class="wrap"><div class="facts reveal">{facts}</div></div>
<section id="prezzi"><div class="wrap"><h2>Prezzi chiari, pagamento unico</h2>
<p class="lead">{e(a['prices_intro'])}</p>
<ul class="plist reveal">{prices}</ul><p class="note">{e(a['prices_note'])}</p></div></section>
<section id="esempi" style="padding-top:8px"><div class="wrap"><h2>Esempi di siti</h2>
<p class="lead">Attività di fantasia, create per mostrare il risultato. Aprili dal telefono.</p>
<div class="demos reveal">{demo_cards}</div><p class="swipe">Scorri di lato per vederli tutti</p></div></section>
<section id="come" style="padding-top:8px"><div class="wrap"><h2>Come funziona</h2><ol class="steps reveal">{steps}</ol></div></section>
<section id="faq" style="padding-top:0"><div class="wrap"><h2>Domande frequenti</h2><div class="faq glass">{faq}</div></div></section>
<section class="contact" id="contatti"><div class="wrap"><div class="box glass"><h2>Vuoi vedere la bozza del tuo sito?</h2>
<p>{e(a['contact_line'])}</p><a class="num" href="tel:{e(tel)}">{e(a['phone'])}</a>
<a class="btn go" href="{e(wa)}">Scrivimi su WhatsApp</a>
{'<p style="margin-top:20px">' + e(a['email']) + '</p>' if a.get('email') else ''}</div></div></section>
<footer><div class="wrap"><span>{e(a['brand'])}</span><span>{e(a['owner'])}</span><span>{e(a['area'])}</span>
{'<span>' + e(a['legal']) + '</span>' if a.get('legal') else ''}</div></footer>
</body></html>"""
    (dist / "index.html").write_text(page, encoding="utf-8")
    print(f"  ok landing  ->  dist/index.html")
