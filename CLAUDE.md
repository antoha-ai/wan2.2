# Note per Claude

The user writes in Russian. They live in Italy and need to earn money (goal: 3000 € by 20 January 2027 for rent).
Answer in Russian; client-facing texts go in Italian. User: Anton Omelchenko, in Bolzano (bilingual IT/DE city), Italian B1–B2.

The working project is in `agenzia/` (it has nothing to do with the original Wan2.2 code):
- `agenzia/PIANO.md`: the earning plan and calendar. Update the status when the user reports results.
- `agenzia/sitegen/`: static site generator for local businesses. `python3 build.py [slug]` → `agenzia/dist/<slug>/`, then `node shots.cjs [slug]` for phone screenshots, then `python3 build.py` again so the landing page picks them up.
- Each client is a JSON file in `agenzia/sitegen/clients/`. Copy the demo with the closest theme. Real clients: `"demo": false`, real reviews only.
- `agenzia/sitegen/agency.json`: the user's landing page (name, phone, prices).
- `agenzia/vendita/script.md`: Italian sales scripts.
- `agenzia/leads/`: lead page (private artifact "Клиенты Больцано"). `estrai_overture.py` regenerates `leads.json` from Overture Maps; `leads.json` holds phone numbers and stays out of git (the repo is public).
- Free drafts for real businesses from the lead list: `python3 bozza.py "Exact name from leads.json"` → `python3 build.py bz-<slug>` → `node foto_bozze.cjs bz-<slug>` (photos in `dist/shots/`). Emails to send with them: `python3 email_bozze.py bz-<slug> ...` → `agenzia/leads/invii.json` (git-ignored; one personal email per business, sent from the user's Gmail through the Gmail connector (first emails went out with `body_no_attach`; photos can be attached with a file reference `sha256:<hash>:<absolute path>` as the attachment content, never typed base64); mark `stato`/`thread` after sending, check bounces with a Gmail search for mailer-daemon). `bz-*` files are git-ignored (phone numbers). Before building, check the business has no website (WebSearch): chain/hotel spas are not clients. Never create artifacts for drafts that carry a real business's name: send them to the user as files and photos only.
- Design: read the project skill `.claude/skills/siti-moderni/SKILL.md` before designing or restyling sites (per-niche fonts in `STYLES`, hero patterns in `patterns.py`, things to avoid). Also installed in `.claude/skills/`: `frontend-design` (Anthropic, original), `web-design-guidelines` (Vercel audit: run it on a built page before showing a client), `design-md` (fetch a DESIGN.md of a known site as a style reference), `ui-ux-pro-max`, `design-taste-frontend` + `taste-copywriting`, `impeccable`, `archify`, `diagram-design`. The order in which to use them is at the end of the siti-moderni skill.
- Multilingual sites: `"langs": ["it","de","en"]` + `"i18n": {"de": {...}}` in the client JSON (see `pizzeria-il-larice.json`).

Requirements: Python 3 + `pip install qrcode`, Node + Playwright (pre-installed in the cloud environment). The fonts are local in `sitegen/fonts/` (OFL); never use Google Fonts from a CDN on client sites (GDPR).
This environment has no GPU: Wan2.2 cannot run here.
