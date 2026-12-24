---
name: siti-moderni
description: How to make the client sites in agenzia/sitegen look modern and distinctive (not template-like). Use before designing or restyling any client site, draft (bozza) or demo, adding a new niche, or when the user says the sites look basic.
---

# Modern sites for local businesses (agenzia/sitegen)

Based on Anthropic's `frontend-design` skill (github.com/anthropics/skills, Apache-2.0), adapted to this generator and tested here.

## Principles that matter most

- **Start from the trade itself.** Typeface, palette and the hero visual come from the business's own world: hair strands, a fan of nail polish swatches, ripples on water. No clip-art icon in a box. That was the old look, and the user called it "childish".
- **Make one element bold.** For a small business site that is the hero: the business name set huge (clamp 54–128px, tight leading) over a pattern of its trade. Everything after the hero stays quiet: lists with thin dividers, plenty of white space.
- **Typography carries the personality.** Use one display face per niche plus one body face, distinct from each other, never the same default family for every niche.
- **Avoid the generated-page tells:**
  - middle dots in labels (write "Parrucchiere a Bolzano", not "Parrucchiere · Bolzano");
  - all-caps eyebrow labels;
  - one accented word in a headline;
  - identical rounded cards with soft shadows;
  - "→" in buttons;
  - fade-up animation on every section;
  - cream background with a terracotta accent.
- **Number things only when they are a real sequence.** "Come prenotare" (3 steps) is a sequence; a list of services is not.
- **Animate one moment only:** the hero pattern draws in on load. Disable it under `prefers-reduced-motion`.
- **Copy is plain and specific.** Buttons say what happens ("Prenota su WhatsApp"). Never invent reviews, prices or opening hours for real businesses.

## How it is built here

- `build.py` → `STYLES` (keyed by `art`) sets the fonts per niche:

  | Niche (`art`) | Display font | Weight | Body font |
  |---|---|---|---|
  | hair | Instrument Serif | 400 | Manrope |
  | nails | Bricolage Grotesque | 700 | Manrope |
  | lotus (beauty) | Fraunces | 300 | Manrope |
  | pizza (restaurants) | Gloock | 400 | Manrope |
  | pole (barber) | Big Shoulders Display | 800 | Manrope |
  | facade (B&B) | Young Serif | 400 | Manrope |
  | wrench (artisans) | Space Grotesk | 700 | Manrope |

  When `art` is in `STYLES`, the page uses the `hv2` hero.
- `patterns.py` → `PATTERNS`: `strands` (hair), `swatches` (nails), `ripples` (beauty), `weave` (restaurants: striped linen tablecloth), `stripes` (barber: abstract pole stripes), `shutters` (B&B: wall of persiane, two lit), `blueprint` (artisans: technical grid, pipes drawing themselves). Each pattern is seeded by the slug, so every business gets its own variant. The colors come from the client's `colors`.
- **Services** render as a price list (`ul.svc`: name in the display font, price on the right, description below).
- **Steps** come from `"steps": {"title", "items"}` in the client JSON (and in `i18n.de`). `bozza.py` fills them in.

## Adding a new niche

1. **Choose the subject's visual metaphor.** Write a seeded SVG function in `patterns.py`, viewBox 600×760 with `preserveAspectRatio="xMidYMid slice"`, animated through a `.pat-<name>` class.
2. **Pick two OFL fonts.** Download them with `npm pack @fontsource/<family>` and copy `files/<family>-latin-<w>-normal.woff2` into `sitegen/fonts/`. Never load fonts from a CDN (GDPR).
3. **Register the niche:** add an entry to `STYLES` and `PATTERNS`.
4. **Check it.** Build, then take screenshots with `reducedMotion: 'reduce'` (otherwise the screenshot catches a half-drawn animation). Look at 390px mobile and desktop.
5. **Before you call it done:**
   - no horizontal overflow;
   - text is readable over the pattern (on mobile the pattern is masked to fade out);
   - sticky bottom bar has WhatsApp highlighted;
   - German page checked too.

## Agency landing (`landing.py`)

The landing uses its own identity: an evening over the Dolomites (enrosadira).
- **Palette:** night sky `#101826` with a coral accent `#ff6a4d`. Buttons are coral with dark text, because white on coral fails contrast.
- **Fonts:** Bricolage Grotesque 700 for headings, Manrope for body text.
- **One bold element:** the seeded mountain ridge (`ridge_svg`). Its edge draws once on load. It stays low under the text (left 46%), and its peaks rise behind the phones on the right.
- **Prices:** a price list (`ul.plist`) instead of identical cards.
- **Examples:** 3 columns.
- **Steps:** numbered, because they are a real sequence.

All demos are set in Bolzano, Merano or Bressanone, because the user sells in Alto Adige.

## Next ideas

- Real photos from the client beat any pattern. Once a client sends photos, use `hero_image` and `gallery`.
- German versions of more demos (only the pizzeria has it/de/en).

## Other installed design skills (in `.claude/skills/`, all MIT or Apache-2.0)

Use them with these steps:
1. **Plan.** Run `ui-ux-pro-max` → `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<niche> <city>" --design-system -p "<Name>"`. It suggests a style, palette, font pairing and section order. Treat the output as input to your own choices, not a template.
2. **Art direction.** Use `design-taste-frontend` (Taste) and `frontend-design` (Anthropic) to pick one bold idea per client and to avoid the generic AI look.
3. **Copy.** Use `taste-copywriting` for plain, precise wording. Italian and German stay natural; no marketing filler.
4. **Critique and polish.** Use `impeccable` ("audit", "critique", "polish") on the built page in `agenzia/dist/<slug>/`.
5. **Final check.** Run `web-design-guidelines` (Vercel rules) before showing a client.
6. **References.** `design-md` fetches DESIGN.md files of known sites as structure references, never to copy a brand.
7. **Diagrams for the user** (plans, flows, not client sites): `archify`, `diagram-design`.

Our constraints override any of these skills:
- Fonts are local OFL woff2 from `@fontsource/*`. Never load them from a Google Fonts CDN.
- Pages are single-file HTML with no external JS. No GSAP or library CDNs: use CSS animations.
- No carousels or auto-rotating testimonials.
- Use real reviews only.
- Pages must stay fast on phones.

Understand-Anything (Lum1104) was not installed. It is a full plugin with a build step and auto-update hooks that call the network on every Bash command. Install it only if the user explicitly wants codebase maps.

## Prenotazione online e pagina diversa per mestiere (24.12)
- `sitegen/booking.py`: prenotazione sulla pagina, senza obbligo di WhatsApp. Tipo dal tema: `appt` (estetica, barbiere: servizio, giorno, ora), `table` (ristorante: persone, giorno, ora), `room` (bnb: date, ospiti, camera), `job` (artigiano: problema, urgenza, indirizzo). Giorni e orari dagli `hours` del cliente, festivi chiusi. Demo e bozze: conferma di prova. Cliente vero: `"booking": {"endpoint": "..."}` (Formspree o Google Apps Script → email e foglio); senza endpoint il pulsante apre WhatsApp col messaggio già scritto. Il pulsante principale dell'apertura e la barra in basso portano a `#prenota`.
- `ORDER` e `VARIANT` in build.py: ogni tema ha il suo ordine di sezioni e la sua forma. Barbiere scuro con listino a puntini; estetica con schede morbide; B&B con la scheda di prenotazione sopra l'apertura e camere da scorrere di lato; artigiano con fascia "Guasto urgente?" e riquadri numerati; ristorante con prenotazione tavolo sul colore del locale. Non tornare a un'unica pagina uguale per tutti.
- Email delle bozze: una sola foto `<slug>-email.jpg` (prima pagina + prenotazione affiancate) da `foto_prenota.cjs`.
