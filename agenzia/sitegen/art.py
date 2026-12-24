"""Illustrazioni SVG per l'hero quando il cliente non ha ancora foto."""
import math


def pizza(t):
    blobs = [(150, 140, 30, 22), (245, 130, 26, 20), (290, 215, 28, 22), (230, 280, 30, 20),
             (140, 255, 26, 22), (200, 200, 30, 24), (110, 190, 20, 16), (300, 150, 18, 14)]
    leaves = [(175, 175, -30), (265, 175, 40), (255, 245, -20), (165, 225, 60), (205, 120, 10), (200, 300, -50)]
    cuts = "".join(
        f"<line x1='200' y1='200' x2='{200 + 175 * math.cos(a):.0f}' y2='{200 + 175 * math.sin(a):.0f}'/>"
        for a in [i * math.pi / 4 for i in range(8)])
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Pizza margherita vista dall'alto">
<rect width="400" height="400" rx="28" fill="{t['soft']}"/>
<circle cx="200" cy="200" r="178" fill="#e1a55a"/><circle cx="200" cy="200" r="178" fill="none" stroke="#c98a3f" stroke-width="6"/>
<circle cx="200" cy="200" r="152" fill="#c62f22"/>
{''.join(f"<ellipse cx='{x}' cy='{y}' rx='{rx}' ry='{ry}' fill='#fff3d1'/>" for x, y, rx, ry in blobs)}
{''.join(f"<ellipse cx='{x}' cy='{y}' rx='16' ry='8' fill='#2e7d3a' transform='rotate({r} {x} {y})'/>" for x, y, r in leaves)}
<g stroke="#e1a55a" stroke-width="4" opacity=".55">{cuts}</g></svg>"""


def pole(t):
    stripes = "".join(f"<rect x='{i * 30}' width='30' height='120' fill='{c}'/>"
                      for i, c in enumerate(["#d62828", "#ffffff", "#1f4aa8", "#ffffff"]))
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Insegna da barbiere a strisce">
<rect width="400" height="400" rx="28" fill="#2a2a2e"/>
<defs><clipPath id="g"><rect x="160" y="80" width="80" height="240" rx="10"/></clipPath>
<pattern id="s" width="120" height="120" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">{stripes}</pattern></defs>
<rect x="190" y="20" width="20" height="30" fill="#9c9ca3"/>
<rect x="140" y="44" width="120" height="40" rx="20" fill="#c9c9cf"/>
<rect x="160" y="80" width="80" height="240" fill="url(#s)" clip-path="url(#g)"/>
<rect x="160" y="80" width="80" height="240" rx="10" fill="none" stroke="#e6e6ea" stroke-width="4"/>
<rect x="166" y="86" width="16" height="228" rx="8" fill="#fff" opacity=".35"/>
<rect x="140" y="316" width="120" height="40" rx="20" fill="#c9c9cf"/>
<rect x="190" y="352" width="20" height="26" fill="#9c9ca3"/></svg>"""


def _window(x, y, w=56, h=78):
    slats = "".join(f"<line x1='{x + 2}' y1='{y + i}' x2='{x + w / 2 - 2}' y2='{y + i}'/>"
                    f"<line x1='{x + w / 2 + 2}' y1='{y + i}' x2='{x + w - 2}' y2='{y + i}'/>"
                    for i in range(8, h, 9))
    return (f"<rect x='{x - 4}' y='{y - 4}' width='{w + 8}' height='{h + 8}' fill='#f6ead0'/>"
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' fill='#2f7a4e'/>"
            f"<g stroke='#1f5a37' stroke-width='3'>{slats}</g>"
            f"<line x1='{x + w / 2}' y1='{y}' x2='{x + w / 2}' y2='{y + h}' stroke='#1f5a37' stroke-width='3'/>")


def facade(t):
    wins = "".join(_window(x, 130) for x in (92, 172, 252))
    wins += _window(92, 250) + _window(252, 250)
    pots = "".join(f"<rect x='{x}' y='332' width='26' height='22' fill='#b5532c'/>"
                   f"<circle cx='{x + 13}' cy='322' r='17' fill='#3d8b3d'/><circle cx='{x + 6}' cy='316' r='5' fill='#e2366b'/>"
                   for x in (150, 226))
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Facciata di una casa italiana con persiane verdi">
<rect width="400" height="400" rx="28" fill="#cfe3f5"/>
<circle cx="335" cy="62" r="34" fill="#f5c344"/>
<rect x="60" y="100" width="280" height="270" fill="#e9b949"/>
<rect x="48" y="84" width="304" height="22" fill="#b5532c"/>
<g fill="#9c4524">{''.join(f"<rect x='{x}' y='84' width='10' height='22'/>" for x in range(52, 352, 22))}</g>
{wins}
<rect x="176" y="250" width="48" height="120" rx="24" fill="#6b3a22"/>
<circle cx="214" cy="315" r="3" fill="#f5c344"/>
{pots}
<rect x="0" y="370" width="400" height="30" fill="#8f8f8f"/></svg>"""


def wrench(t):
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Chiave inglese e tubo idraulico">
<rect width="400" height="400" rx="28" fill="#1c1c1c"/>
<path d="M40 300 H210 a40 40 0 0 0 40 -40 V60" fill="none" stroke="#9aa3ad" stroke-width="44"/>
<path d="M40 300 H210 a40 40 0 0 0 40 -40 V60" fill="none" stroke="#c4ccd4" stroke-width="20" opacity=".5"/>
<rect x="120" y="272" width="26" height="56" rx="4" fill="#d9a400"/>
<rect x="222" y="140" width="56" height="26" rx="4" fill="#d9a400"/>
<path d="M300 320 q-14 -22 0 -40 q14 18 0 40z" fill="#4aa3ff"/>
<g transform="rotate(-38 210 210)">
<rect x="192" y="150" width="36" height="220" rx="18" fill="#ffcc00"/>
<circle cx="210" cy="118" r="62" fill="#ffcc00"/>
<rect x="190" y="40" width="40" height="76" rx="6" fill="#1c1c1c"/>
<rect x="200" y="200" width="20" height="130" rx="10" fill="#e0b400"/></g></svg>"""


def lotus(t):
    petals = "".join(
        f"<ellipse cx='200' cy='210' rx='34' ry='96' fill='{c}' transform='rotate({a} 200 300)'/>"
        for a, c in [(-60, "#e7a3b8"), (60, "#e7a3b8"), (-32, "#d9789a"), (32, "#d9789a"), (0, "#c2577a")])
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Fiore di loto stilizzato">
<rect width="400" height="400" rx="28" fill="{t['soft']}"/>
<circle cx="200" cy="190" r="140" fill="#fff" opacity=".7"/>
{petals}
<ellipse cx="200" cy="320" rx="150" ry="22" fill="#7fb39a"/>
<path d="M300 110 q-12 -20 0 -36 q12 16 0 36z" fill="#b3d4f0"/>
<path d="M96 140 q-9 -15 0 -27 q9 12 0 27z" fill="#b3d4f0"/></svg>"""


def shop(t):
    stripes = "".join(f"<rect x='{x}' y='120' width='28' height='60' fill='{c}'/>"
                      for x, c in zip(range(60, 340, 28), ["#ffffff", t["accent"]] * 6))
    scallops = "".join(f"<circle cx='{x + 14}' cy='180' r='14' fill='{c}'/>"
                       for x, c in zip(range(60, 340, 28), ["#ffffff", t["accent"]] * 6))
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Vetrina di un negozio con tenda a strisce">
<rect width="400" height="400" rx="28" fill="{t['soft']}"/>
<rect x="50" y="60" width="300" height="310" fill="{t['main']}"/>
<rect x="70" y="76" width="260" height="34" fill="#fff"/>
{stripes}{scallops}
<rect x="80" y="210" width="140" height="120" fill="#dceff0"/>
<rect x="240" y="210" width="80" height="160" fill="#13363a"/>
<circle cx="306" cy="292" r="4" fill="#fff"/>
<rect x="100" y="250" width="40" height="80" fill="#fff" opacity=".6"/>
<rect x="150" y="280" width="50" height="50" fill="#fff" opacity=".4"/>
<rect x="0" y="370" width="400" height="30" fill="#8f8f8f"/></svg>"""


def hair(t):
    teeth = "".join(f"<rect x='{x}' y='352' width='5' height='26' rx='2' fill='{t['main']}'/>" for x in range(82, 320, 11))
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Forbici da parrucchiere e pettine">
<rect width="400" height="400" rx="28" fill="{t['soft']}"/>
<circle cx="200" cy="175" r="130" fill="#fff" opacity=".65"/>
<polygon points="192,206 296,52 310,60 214,214" fill="#c9ccd3" stroke="#8b8f99" stroke-width="3"/>
<polygon points="208,206 104,52 90,60 186,214" fill="#dfe2e8" stroke="#8b8f99" stroke-width="3"/>
<line x1="200" y1="208" x2="160" y2="262" stroke="{t['accent']}" stroke-width="16" stroke-linecap="round"/>
<line x1="200" y1="208" x2="240" y2="262" stroke="{t['accent']}" stroke-width="16" stroke-linecap="round"/>
<circle cx="146" cy="290" r="36" fill="none" stroke="{t['accent']}" stroke-width="16"/>
<circle cx="254" cy="290" r="36" fill="none" stroke="{t['accent']}" stroke-width="16"/>
<circle cx="200" cy="208" r="9" fill="#8b8f99"/>
<rect x="76" y="334" width="248" height="22" rx="6" fill="{t['main']}"/>{teeth}</svg>"""


def nails(t):
    return f"""<svg viewBox="0 0 400 400" role="img" aria-label="Smalto per unghie">
<rect width="400" height="400" rx="28" fill="{t['soft']}"/>
<circle cx="200" cy="200" r="140" fill="#fff" opacity=".65"/>
<rect x="172" y="70" width="56" height="110" rx="10" fill="#2b2b2b"/>
<rect x="160" y="172" width="80" height="20" rx="6" fill="#3a3a3a"/>
<rect x="130" y="188" width="140" height="150" rx="36" fill="{t['accent']}"/>
<rect x="150" y="206" width="22" height="104" rx="11" fill="#fff" opacity=".35"/>
<path d="M300 120 l8 18 18 8 -18 8 -8 18 -8 -18 -18 -8 18 -8z" fill="{t['main']}"/>
<path d="M96 250 l6 12 12 6 -12 6 -6 12 -6 -12 -12 -6 12 -6z" fill="{t['main']}" opacity=".7"/></svg>"""


ART = {"hair": hair, "nails": nails, "pizza": pizza, "pole": pole, "facade": facade, "wrench": wrench, "lotus": lotus, "shop": shop}
