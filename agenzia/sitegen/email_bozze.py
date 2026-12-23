#!/usr/bin/env python3
"""Prepara le email (in italiano) che accompagnano le bozze gratuite.

Uso:  python3 email_bozze.py bz-slug1 bz-slug2 ...          bozza del sito (saloni, artigiani)
      python3 email_bozze.py "Nome in leads.json=Nome pulito" ...   menu QR per bar e ristoranti (179 €),
                                                     con la foto d'esempio dist/shots/esempio-menu-qr.jpg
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


ATT_MENU = {True: "Le allego un esempio, fatto per una pizzeria di prova: il menu in italiano, lo stesso in tedesco e il cartoncino con il QR.",
            False: "Se vuole vedere un esempio, mi risponda e glielo mando subito in foto."}


def body_menu(name, attach):
    return f"""Buongiorno,

mi chiamo {AG['owner']}, vivo a Bolzano e preparo menu digitali e siti per i locali della città.

Le propongo per {name} un menu che i clienti aprono dal telefono inquadrando un QR sul tavolo, in italiano, tedesco e inglese: comodo per i clienti di lingua tedesca e per i turisti. {ATT_MENU[attach]}

Prezzo: 179 € una volta sola. Mi basta una foto del vostro menu cartaceo: in 24 ore le mando il menu pronto e i cartoncini con il QR da stampare. Se poi volete che aggiorni io piatti e prezzi, sono 19 € al mese, facoltativo.

Se non le interessa, nessun problema: non le scriverò più.

Cordiali saluti,
{AG['owner']}
Tel. e WhatsApp: {AG['phone']}"""


def slugify(t):
    return "-".join(w for w in re.sub(r"[^a-z0-9]+", " ", t.lower()).split())


if __name__ == "__main__":
    leads = json.loads(LEADS.read_text(encoding="utf-8"))
    by_phone = {l["telefono"]: l for l in leads}
    by_name = {l["nome"]: l for l in leads}
    old = {m["slug"]: m for m in json.loads(OUT.read_text(encoding="utf-8"))} if OUT.exists() else {}
    for slug in sys.argv[1:]:
        if not slug.startswith("bz-"):
            raw, _, name = slug.partition("=")
            lead = by_name.get(raw)
            if not lead or not lead.get("email") or lead["email"].endswith("qq.com"):
                print(f"  - {raw}: non trovato o senza email utilizzabile")
                continue
            name = name or raw
            key = "menu-" + slugify(name)
            same = [k for k, m in old.items() if m["to"] == lead["email"] and k != key]
            if same:
                print(f"  - {raw}: stesso indirizzo di {same[0]}, una sola email per indirizzo")
                continue
            old[key] = {"slug": key, "tipo": "menu", "to": lead["email"], "name": name,
                        "subject": f"Menu digitale in 3 lingue per {name}",
                        "body": body_menu(name, True), "body_no_attach": body_menu(name, False),
                        "photos": ["dist/shots/esempio-menu-qr.jpg"], "stato": old.get(key, {}).get("stato", "da inviare")}
            print(f"  ok {key} -> {lead['email']}")
            continue
        c = json.loads((ROOT / "clients" / f"{slug}.json").read_text(encoding="utf-8"))
        lead = by_phone.get("+" + re.sub(r"\D", "", c["phone"]), {})
        to = lead.get("email", "")
        if not to or to.endswith("qq.com"):
            print(f"  - {slug}: nessuna email utilizzabile ({to or 'manca'}), solo WhatsApp")
            continue
        prev = old.get(slug, {})
        old[slug] = {"slug": slug, "tipo": "bozza", "to": to, "name": c["name"], "subject": f"Bozza gratuita del sito per {c['name']}",
                     "body": body(c["name"], True), "body_no_attach": body(c["name"], False),
                     "photos": [f"dist/shots/{slug}-telefono.jpg", f"dist/shots/{slug}-completo.jpg"],
                     "stato": prev.get("stato", "da inviare")}
        print(f"  ok {slug} -> {to}")
    OUT.write_text(json.dumps(list(old.values()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(m['stato'] == 'da inviare' for m in old.values())} email da inviare in {OUT.name}")
