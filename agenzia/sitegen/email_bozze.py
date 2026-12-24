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

DIST = Path(__file__).resolve().parent.parent / "dist"

ROOT = Path(__file__).resolve().parent
LEADS = ROOT.parent / "leads" / "leads.json"
OUT = ROOT.parent / "leads" / "invii.json"
AG = json.loads((ROOT / "agency.json").read_text(encoding="utf-8"))
PRICE = 390
RU = re.compile(r"\b(oxana|oksana|olga|irina|natalia|svetlana|tatiana|yulia|ekaterina|marina|galina|ludmila|anastasia|elena\s+\w+ova)\b", re.I)

ATT = {True: "Le allego una foto: a sinistra la prima pagina, a destra la prenotazione, come la vedono i clienti sul telefono.",
       False: "Se vuole vederla, mi risponda a questa email e gliela mando subito in foto."}


# Germanofoni: località dove si scrive in tedesco
DE_PLACES = re.compile(r"jenesien|san genesio|renon|ritten|sarentino|sarntal|piazza gries 4", re.I)

ATT_DE = {True: "Im Anhang ein Foto: links die Startseite, rechts die Online-Buchung, so wie Ihre Kunden sie auf dem Handy sehen.",
          False: "Wenn Sie ihn sehen möchten, antworten Sie einfach auf diese E-Mail und ich schicke Ihnen ein Foto."}


def street_de(street):
    """"in der Via Roma 3", ma "am Grieser Platz 4" e "an der Piazza Erbe 1"."""
    if street.startswith("Piazza Gries"):
        return "am Grieser Platz" + street[len("Piazza Gries"):]
    first = re.sub(r"\s+\d.*$", "", street).lower()
    if street.startswith("Piazza"):
        return "an der " + street
    if first.endswith(("platz", "weg", "ring", "hof")):
        return "am " + street
    return "in der " + street


def body_de(name, street, attach):
    return f"""Guten Tag,

mein Name ist {AG['owner']}, ich wohne in Bozen und erstelle Websites für Betriebe in der Umgebung.

Ich habe {name} {street_de(street)} gesucht und keine eigene Website gefunden. Deshalb habe ich einen Entwurf auf Deutsch und Italienisch vorbereitet, mit Ihren Daten und Leistungen. Ihre Kunden können direkt auf der Seite einen Termin buchen: Leistung, Tag und Uhrzeit auswählen, fertig. {ATT_DE[attach]}

Wenn er Ihnen gefällt, ergänze ich Preise, Öffnungszeiten und Fotos und stelle ihn in 3 Tagen unter einer eigenen Adresse online. Der Preis beträgt einmalig {PRICE} €, beide Sprachen inklusive.

Falls kein Interesse besteht, ist das völlig in Ordnung: Ich schreibe Ihnen nicht mehr.

Freundliche Grüße
{AG['owner']}
Tel. und WhatsApp: {AG['phone']}"""


def body(name, attach, street=""):
    ps = "\n\nP.S. Parlo anche russo." if RU.search(name) else ""
    where = f" in {street}" if street else ""
    return f"""Buongiorno,

mi chiamo {AG['owner']}, vivo a Bolzano e creo siti web per le attività della zona.

Ho cercato {name}{where} su Google e non ho trovato un vostro sito, così ho preparato una bozza in italiano e in tedesco, con i vostri dati e i servizi. I clienti possono prenotare direttamente dal sito: scelgono il servizio, il giorno e l'ora, e la richiesta arriva a voi. {ATT[attach]}

Se le piace, la completo con i vostri prezzi, orari e foto e la metto online con un indirizzo a vostro nome in 3 giorni. Il prezzo è {PRICE} € una volta sola, versione in tedesco inclusa.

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
        same = [k for k, m in old.items() if m["to"].lower() == to.lower() and k != slug]
        if same:
            print(f"  - {slug}: stesso indirizzo di {same[0]}, una sola email per indirizzo")
            continue
        prev = old.get(slug, {})
        if prev.get("stato") and prev["stato"] != "da inviare":
            print(f"  = {slug}: già {prev['stato']}, non la riscrivo")
            continue
        street = c["address"].split(",")[0]
        de = bool(DE_PLACES.search(c["address"]))
        # oggetto personale, senza parole da volantino ("gratis", "offerta", "€"): passa meglio i filtri antispam
        subj = f"{c['name']}: Entwurf für Ihre Website" if de else f"{c['name']}: ho preparato una bozza del vostro sito"
        old[slug] = {"slug": slug, "tipo": "bozza", "lang": "de" if de else "it", "to": to, "name": c["name"], "subject": subj,
                     "body": body_de(c["name"], street, True) if de else body(c["name"], True, street),
                     "body_no_attach": body_de(c["name"], street, False) if de else body(c["name"], False, street),
                     "photos": [f"dist/shots/{slug}-email.jpg" if (DIST / "shots" / f"{slug}-email.jpg").exists() else f"dist/shots/{slug}-telefono.jpg"],
                     "stato": "da inviare"}
        print(f"  ok {slug} -> {to}")
    OUT.write_text(json.dumps(list(old.values()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(m['stato'] == 'da inviare' for m in old.values())} email da inviare in {OUT.name}")
