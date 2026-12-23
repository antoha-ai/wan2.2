---
name: design-md
description: Fetch a ready DESIGN.md (design system of a known website, from the VoltAgent "awesome-design-md" collection) to use as a style reference. Use when the user or a client says "make it look like <site>", wants a premium/tech look, or when you need a concrete token system (colors, type scale, spacing, buttons) to start from.
---

# DESIGN.md references (awesome-design-md)

The VoltAgent collection holds 133 DESIGN.md files: plain-text design systems extracted from real sites (colors, typography, spacing, components, layout rules). Source: github.com/VoltAgent/awesome-design-md.

The repo has no license file, so the DESIGN.md files are **not** copied into this public repo. Fetch them on demand into the scratchpad instead.

## How to use

1. Pick a name from `elenco.txt` in this folder (format: `name | brand | one-line style`).
2. Fetch the file:
   `curl -fsSL https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main/design-md/<name>/DESIGN.md -o <scratchpad>/<name>-DESIGN.md`
   GitHub raw is allowed by the network. HTTP 429 means rate limited: wait a minute and retry.
3. Read it, then take the **structure** of its token system: color roles, type scale, spacing steps, button and card rules. Apply your own palette and fonts chosen for the client's trade (see the `siti-moderni` and `frontend-design` skills).

## Rules for client sites

- **Do not reproduce another company's brand on a client site.** That means its look, logo-like elements, exact palette or proprietary fonts. A salon in Bolzano must not look like Airbnb or YSL. Use these files to learn *how* a polished system is built, not to copy it.
- **Useful starting points for local businesses:**
  - `airbnb` for warm and friendly;
  - `starbucks` for hospitality;
  - `apple` for calm premium;
  - `ysl` / `nike` for bold fashion;
  - `notion` / `linear.app` for clean structure.
- **Keep our constraints:** local OFL fonts only (no Google Fonts CDN, GDPR), single-file HTML, fast on phones, no external scripts.
