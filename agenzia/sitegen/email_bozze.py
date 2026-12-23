#!/usr/bin/env python3
"""Prepara le email (in italiano) che accompagnano le bozze gratuite.

Uso:  python3 email_bozze.py bz-slug1 bz-slug2 ...
Scrive ../leads/invii.json (in .gitignore: contiene indirizzi email di attività reali) e stampa l'anteprima.
L'email del destinatario viene da ../leads/leads.json (campo "email"), cercata per numero di telefono.
Una sola email per attività, personale, con la frase "non le scriverò più": niente invii di massa.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEADS = ROOT.parent / "leads" / "leads.json"
OUT = ROOT.parent / "leads" / "invii.json"
AG = json.loads((ROOT / "agency.json").read_text(encoding="utf-8"))
PRICE = 390
RU = re.compile(r"\b(oxana|oksana|olga|irina|natalia|svetlana|tatiana|yulia|ekaterina|marina|galina|ludmila|anastasia|elena\s+\w+ova)\b", re.I)

ATT = {True: "Le allego due foto: la prima pagina vista dal telefono e il sito completo.",
       False: "Se vuole vederla, mi risponda a questa email e gliela mando subito in foto."}


def body(name, attach):
    ps = "\n\nP.S. Parlo anche russo." if RU.search(name) else ""
    return f"""Buongiorno,

mi chiamo {AG['owner']}, vivo a Bolzano e creo siti web per le attività della città.

Cercando {name} su Google non ho trovato un vostro sito, così ho preparato una bozza gratuita in italiano e in tedesco, con i vostri dati, i servizi e un pulsante per prenotare su WhatsApp. {ATT[attach]}

Se le piace, la completo con i vostri prezzi, orari e foto e la metto online con un indirizzo internet a vostro nome in 3 giorni. A gennaio il prezzo di lancio è {PRICE} €, una volta sola, versione in tedesco inclusa.

Se non le interessa, nessun problema: non le scriverò più.

Cordiali saluti,
{AG['owner']}
Tel. e WhatsApp: {AG['phone']}{ps}"""


if __name__ == "__main__":
    by_phone = {l["telefono"]: l for l in json.loads(LEADS.read_text(encoding="utf-8"))}
    old = {m["slug"]: m for m in json.loads(OUT.read_text(encoding="utf-8"))} if OUT.exists() else {}
    for slug in sys.argv[1:]:
        c = json.loads((ROOT / "clients" / f"{slug}.json").read_text(encoding="utf-8"))
        lead = by_phone.get("+" + re.sub(r"\D", "", c["phone"]), {})
        to = lead.get("email", "")
        if not to or to.endswith("qq.com"):
            print(f"  - {slug}: nessuna email utilizzabile ({to or 'manca'}), solo WhatsApp")
            continue
        prev = old.get(slug, {})
        old[slug] = {"slug": slug, "to": to, "name": c["name"], "subject": f"Bozza gratuita del sito per {c['name']}",
                     "body": body(c["name"], True), "body_no_attach": body(c["name"], False),
                     "photos": [f"dist/shots/{slug}-telefono.jpg", f"dist/shots/{slug}-completo.jpg"],
                     "stato": prev.get("stato", "da inviare")}
        print(f"  ok {slug} -> {to}")
    OUT.write_text(json.dumps(list(old.values()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(m['stato'] == 'da inviare' for m in old.values())} email da inviare in {OUT.name}")
