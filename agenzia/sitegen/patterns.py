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
    out.append(f'<ellipse cx="{sx:.0f}" cy="{sy:.0f}" rx="26" ry="19" fill="{acc}"/>')
    out.append(f'<ellipse cx="{sx + 34:.0f}" cy="{sy + 22:.0f}" rx="15" ry="11" fill="{soft}"/>')
    return _svg("".join(out), "ripples")


PATTERNS = {"hair": strands, "nails": swatches, "lotus": ripples}

CSS = """
.pat-strands path{stroke-dasharray:1;stroke-dashoffset:0}
.pat-swatches .stick{transform:rotate(var(--r))}
@media(prefers-reduced-motion:no-preference){
.pat-strands path{stroke-dashoffset:1;animation:pdraw 2.4s cubic-bezier(.3,.6,.2,1) forwards}
.pat-swatches .stick{animation:pfan 1.1s cubic-bezier(.2,.8,.2,1) both}
.pat-ripples .rp{animation:pgrow 1.6s cubic-bezier(.2,.7,.2,1) both}}
@keyframes pdraw{to{stroke-dashoffset:0}}
@keyframes pfan{from{transform:rotate(0)}to{transform:rotate(var(--r))}}
@keyframes pgrow{from{transform:scale(.5);opacity:0}to{transform:scale(1);opacity:1}}
"""


def pattern(t, seed):
    fn = PATTERNS.get(t.get("art"))
    return fn(t, random.Random(seed)) if fn else ""
