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

  When `art` is in `STYLES`, the page uses the `hv2` hero.
- `patterns.py` → `PATTERNS`: `strands`, `swatches`, `ripples`. Each pattern is seeded by the slug, so every business gets its own variant. The colors come from the client's `colors`.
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

## Ideas not done yet (next steps)

- Restaurants, B&B and artisans still use the old clip-art hero. Candidates:
  - **restaurants:** a tablecloth weave, or the menu itself as typography;
  - **B&B:** shutters (persiane) rhythm;
  - **artisans:** a blueprint/measurement grid.
- Real photos from the client beat any pattern. Once a client sends photos, use `hero_image` and `gallery`.
