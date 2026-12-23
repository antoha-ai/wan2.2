"""Motivi grafici per l'apertura dei siti: uno per mestiere, unico per ogni attività (seme = nome).

Ogni funzione riceve il tema t (colori) e un random.Random già inizializzato col nome
e restituisce un <svg> che riempie il pannello dell'apertura (preserveAspectRatio slice).
Animazione: una sola, al caricamento (classi .pat-*), disattivata con prefers-reduced-motion.
"""
import random

W, H = 600, 760


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    """Colore tra a e b: k=0 -> a, k=1 -> b."""
    ra, rb = _rgb(a), _rgb(b)
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * k) for x, y in zip(ra, rb))


def _svg(body, cls):
    return (f'<svg class="pat-{cls}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" '
            f'aria-hidden="true" focusable="false">{body}</svg>')


def strands(t, rnd):
    """Parrucchiere: ciocche pettinate, linee parallele che ondeggiano come capelli in movimento."""
    on, acc = t["on_main"], t["accent"]
    sway, n, out = rnd.uniform(120, 190), 38, []
    for i in range(n):
        x = -60 + i * (W + 120) / n + rnd.uniform(-6, 6)
        j = lambda: rnd.uniform(-18, 18)
        d = (f"M{x:.0f},-30 C{x + sway + j():.0f},{H * .28:.0f} {x - sway + j():.0f},{H * .62:.0f} "
             f"{x + sway * .35 + j():.0f},{H + 30}")
        hot = rnd.random() < .12
        col, op, sw = (acc, .95, rnd.uniform(2.4, 3.6)) if hot else (on, rnd.uniform(.14, .55), rnd.uniform(.8, 2.2))
        out.append(f'<path d="{d}" pathLength="1" fill="none" stroke="{col}" stroke-opacity="{op:.2f}" '
                   f'stroke-width="{sw:.1f}" stroke-linecap="round" style="animation-delay:{i * 28}ms"/>')
    return _svg("".join(out), "strands")


def swatches(t, rnd):
    """Nail studio: il ventaglio dei colori degli smalti, che si apre al caricamento."""
    main, acc, soft = t["main"], t["accent"], t["soft"]
    cols = [acc, soft, "#ffffff", mix(acc, "#ffffff", .4), mix(acc, main, .45), mix(soft, acc, .55),
            mix(main, "#ffffff", .7), mix(acc, "#000000", .25), mix(soft, "#ffffff", .5)]
    rnd.shuffle(cols)
    n, spread, px, py, out = 9, 100, W * .55, H * 1.02, []
    for i, col in enumerate(cols[:n]):
        r = -spread / 2 + i * spread / (n - 1)
        out.append(
            f'<g class="stick" style="--r:{r:.1f}deg;animation-delay:{i * 45}ms;transform-origin:{px:.0f}px {py:.0f}px">'
            f'<rect x="{px - 34:.0f}" y="{py - 700:.0f}" width="68" height="690" rx="34" fill="{col}"/>'
            f'<rect x="{px - 18:.0f}" y="{py - 670:.0f}" width="9" height="150" rx="4.5" fill="#ffffff" fill-opacity=".35"/>'
            f'</g>')
    return _svg("".join(out), "swatches")


def ripples(t, rnd):
    """Centro estetico: cerchi sull'acqua che si allargano, con due sassi lisci."""
    on, acc, soft = t["on_main"], t["accent"], t["soft"]
    centers = [(W * rnd.uniform(.55, .75), H * rnd.uniform(.35, .5), 17), (W * rnd.uniform(.1, .3), H * rnd.uniform(.75, .9), 9)]
    out = []
    for cx, cy, n in centers:
        for k in range(n):
            out.append(f'<circle class="rp" cx="{cx:.0f}" cy="{cy:.0f}" r="{24 + k * 24}" fill="none" stroke="{on}" '
                       f'stroke-opacity="{max(.08, .5 - k * .025):.2f}" stroke-width="{1.6 if k % 3 else 2.4}" '
                       f'style="animation-delay:{k * 70}ms;transform-origin:{cx:.0f}px {cy:.0f}px"/>')
    sx, sy = centers[0][0], centers[0][1]
    for k in range(3):  # onde che continuano ad allargarsi, come un piccolo video in loop
        out.append(f'<circle class="wave" cx="{sx:.0f}" cy="{sy:.0f}" r="260" fill="none" stroke="{on}" stroke-width="2" '
                   f'style="animation-delay:{k * 1.5:.1f}s;transform-origin:{sx:.0f}px {sy:.0f}px"/>')
    out.append(f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="26" ry="19" fill="{acc}"/>')
    out.append(f'<ellipse cx="{sx + 34:.0f}" cy="{sy + 22:.0f}" rx="15" ry="11" fill="{soft}"/>')
    return _svg("".join(out), "ripples")


def weave(t, rnd):
    """Ristorante: la tovaglia di lino a righe, bande che si incrociano come una trama."""
    on, acc = t["on_main"], t["accent"]
    out, x = [], rnd.uniform(-20, 10)
    while x < W:  # bande verticali
        w = rnd.choice([6, 6, 10, 18, 34]); hot = rnd.random() < .14
        out.append(f'<rect class="v" x="{x:.0f}" y="0" width="{w}" height="{H}" fill="{acc if hot else on}" '
                   f'fill-opacity="{.9 if hot else rnd.uniform(.08, .26):.2f}" style="animation-delay:{x * 1.4:.0f}ms"/>')
        x += w + rnd.choice([10, 16, 26, 44])
    y = rnd.uniform(-20, 10)
    while y < H:  # bande orizzontali
        h = rnd.choice([6, 6, 10, 18, 34]); hot = rnd.random() < .1
        out.append(f'<rect class="h" x="0" y="{y:.0f}" width="{W}" height="{h}" fill="{acc if hot else on}" '
                   f'fill-opacity="{.75 if hot else rnd.uniform(.06, .2):.2f}" style="animation-delay:{300 + y * 1.1:.0f}ms"/>')
        y += h + rnd.choice([12, 18, 30, 52])
    return _svg("".join(out), "weave")


def stripes(t, rnd):
    """Barbiere: le righe oblique dell'insegna, astratte, con una sola riga accesa."""
    on, acc = t["on_main"], t["accent"]
    out, x, k, slope = [], -H * .7, 0, H * .62
    while x < W + 40:
        w = rnd.choice([14, 22, 40, 64]); hot = rnd.random() < .16
        col, op = (acc, .95) if hot else (on, rnd.uniform(.05, .2))
        pts = f"{x:.0f},{H} {x + w:.0f},{H} {x + w + slope:.0f},0 {x + slope:.0f},0"
        out.append(f'<polygon class="s" points="{pts}" fill="{col}" fill-opacity="{op:.2f}" style="animation-delay:{k * 40}ms"/>')
        x += w + rnd.choice([10, 18, 30]); k += 1
    return _svg("".join(out), "stripes")


def shutters(t, rnd):
    """B&B: una parete di persiane, alcune socchiuse con la luce accesa dietro."""
    on, acc = t["on_main"], t["accent"]
    out, cols, rows, gap = [], 3, 4, 22
    pw, ph = (W - gap * (cols + 1)) / cols, (H - gap * (rows + 1)) / rows
    lit = {rnd.randrange(cols * rows) for _ in range(2)}
    tilt = rnd.choice([i for i in range(cols * rows) if i not in lit])
    for r in range(rows):
        for c in range(cols):
            x0, y0, i = gap + c * (pw + gap), gap + r * (ph + gap), r * cols + c
            if i in lit:
                out.append(f'<rect class="lit" x="{x0:.0f}" y="{y0:.0f}" width="{pw:.0f}" height="{ph:.0f}" fill="{acc}" fill-opacity=".9"/>')
            out.append(f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{pw:.0f}" height="{ph:.0f}" fill="none" stroke="{on}" '
                       f'stroke-opacity=".35" stroke-width="2"/>')
            out.append(f'<line x1="{x0 + pw / 2:.0f}" y1="{y0:.0f}" x2="{x0 + pw / 2:.0f}" y2="{y0 + ph:.0f}" stroke="{on}" stroke-opacity=".3" stroke-width="2"/>')
            n = 11
            if i == tilt:
                out.append('<g class="tilt">')
            for s in range(n):
                sy = y0 + 8 + s * (ph - 16) / n
                out.append(f'<rect class="sl" x="{x0 + 6:.0f}" y="{sy:.0f}" width="{pw - 12:.0f}" height="{(ph - 16) / n * .55:.1f}" '
                           f'fill="{on}" fill-opacity="{.5 if i in lit else rnd.uniform(.14, .26):.2f}" '
                           f'style="animation-delay:{i * 60 + s * 18}ms"/>')
            if i == tilt:
                out.append('</g>')
    return _svg("".join(out), "shutters")


def blueprint(t, rnd):
    """Artigiano: il disegno tecnico, griglia millimetrata e tubi che si tracciano da soli."""
    on, acc = t["on_main"], t["accent"]
    out = []
    for g in range(0, max(W, H) + 1, 30):
        op = .2 if g % 150 == 0 else .08
        if g <= W:
            out.append(f'<line x1="{g}" y1="0" x2="{g}" y2="{H}" stroke="{on}" stroke-opacity="{op}" stroke-width="1"/>')
        if g <= H:
            out.append(f'<line x1="0" y1="{g}" x2="{W}" y2="{g}" stroke="{on}" stroke-opacity="{op}" stroke-width="1"/>')
    for k in range(4):
        x, y = rnd.choice(range(60, W - 60, 30)), -20
        d, horiz = f"M{x},{y}", False
        while y < H + 20:
            if horiz:
                x = min(W - 30, max(30, x + rnd.choice([-150, -90, 90, 150])))
            else:
                y += rnd.choice([120, 150, 210])
            d += f" L{x},{y}"; horiz = not horiz
        col, sw = (acc, 9) if k == 0 else (on, rnd.choice([5, 7]))
        out.append(f'<path class="pp" d="{d}" pathLength="1" fill="none" stroke="{col}" stroke-width="{sw}" '
                   f'stroke-linejoin="round" stroke-linecap="round" stroke-opacity="{.95 if k == 0 else .8}" style="animation-delay:{k * 220}ms"/>')
        if k == 0:
            out.append(f'<path class="flow" d="{d}" fill="none" stroke="#ffffff" stroke-opacity=".9" stroke-width="3" '
                       f'stroke-dasharray="10 22" stroke-linecap="round"/>')
    y = rnd.choice(range(150, H - 150, 30))  # quota
    out.append(f'<g stroke="{on}" stroke-opacity=".7" stroke-width="1.5"><line x1="60" y1="{y}" x2="300" y2="{y}"/>'
               f'<line x1="60" y1="{y - 10}" x2="60" y2="{y + 10}"/><line x1="300" y1="{y - 10}" x2="300" y2="{y + 10}"/></g>'
               f'<text x="180" y="{y - 10}" text-anchor="middle" font-family="ui-monospace,monospace" font-size="15" fill="{on}" fill-opacity=".75">240</text>')
    return _svg("".join(out), "blueprint")


PATTERNS = {"hair": strands, "nails": swatches, "lotus": ripples,
            "pizza": weave, "pole": stripes, "facade": shutters, "wrench": blueprint}

CSS = """
.pat-strands path{stroke-dasharray:1;stroke-dashoffset:0}
.pat-swatches .stick{transform:rotate(var(--r))}
.pat-blueprint .pp{stroke-dasharray:1;stroke-dashoffset:0}
.pat-weave rect,.pat-shutters .sl,.pat-stripes .s{transform-box:fill-box}
.pat-shutters .lit{transform-box:fill-box}
@media(prefers-reduced-motion:no-preference){
.pat-strands path{stroke-dashoffset:1;animation:pdraw 2.4s cubic-bezier(.3,.6,.2,1) forwards}
.pat-swatches .stick{animation:pfan 1.1s cubic-bezier(.2,.8,.2,1) both}
.pat-ripples .rp{animation:pgrow 1.6s cubic-bezier(.2,.7,.2,1) both}
.pat-weave .v{transform-origin:top;animation:psy 1.2s cubic-bezier(.3,.7,.2,1) both}
.pat-weave .h{transform-origin:left;animation:psx 1.2s cubic-bezier(.3,.7,.2,1) both}
.pat-stripes .s{animation:pslide 1s cubic-bezier(.2,.8,.2,1) both}
.pat-shutters .sl{transform-origin:center;animation:psy 0.9s cubic-bezier(.3,.7,.2,1) both}
.pat-blueprint .pp{stroke-dashoffset:1;animation:pdraw 2s cubic-bezier(.4,.2,.2,1) forwards}}
@media(prefers-reduced-motion:no-preference){
.pat-strands{transform-origin:50% 0;animation:psway 9s ease-in-out 2.4s infinite alternate both}
.pat-swatches .stick{animation:pfan 1.1s cubic-bezier(.2,.8,.2,1) both,pbreathe 5s ease-in-out 1.2s infinite alternate}
.pat-ripples .wave{animation:pwave 4.5s cubic-bezier(.2,.6,.3,1) infinite}
.pat-weave{animation:pdrift 16s ease-in-out 1.4s infinite alternate both}
.pat-stripes{animation:proll 9s ease-in-out 1s infinite alternate both}
.pat-shutters .lit{animation:pglow 3.2s ease-in-out infinite alternate}
.pat-shutters .tilt .sl{animation:psy .9s cubic-bezier(.3,.7,.2,1) both,ptilt 3.6s ease-in-out 1.6s infinite alternate}
.pat-blueprint .flow{animation:pflow 1.3s linear infinite,pshow .4s ease 2.2s forwards}}
.pat-ripples .wave{opacity:0}
.pat-blueprint .flow{opacity:0}
@keyframes psway{to{transform:skewX(-3deg) translateX(14px)}}
@keyframes pbreathe{to{transform:rotate(calc(var(--r) * 1.15))}}
@keyframes pwave{from{transform:scale(.12);opacity:.7}to{transform:scale(1.5);opacity:0}}
@keyframes pdrift{from{transform:scale(1.12) translate(0,0)}to{transform:scale(1.12) translate(-3%,2%)}}
@keyframes proll{from{transform:scale(1.18) translateY(0)}to{transform:scale(1.18) translateY(-7%)}}
@keyframes pglow{to{opacity:.5}}
@keyframes ptilt{to{transform:scaleY(.3)}}
@keyframes pflow{to{stroke-dashoffset:-32}}
@keyframes pshow{to{opacity:1}}
@keyframes psy{from{transform:scaleY(.08)}}
@keyframes psx{from{transform:scaleX(0)}}
@keyframes pslide{from{transform:translateX(-60px);opacity:0}}
@keyframes pdraw{to{stroke-dashoffset:0}}
@keyframes pfan{from{transform:rotate(0)}to{transform:rotate(var(--r))}}
@keyframes pgrow{from{transform:scale(.5);opacity:0}to{transform:scale(1);opacity:1}}
"""


def pattern(t, seed):
    fn = PATTERNS.get(t.get("art"))
    return fn(t, random.Random(seed)) if fn else ""
