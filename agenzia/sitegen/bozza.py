#!/usr/bin/env python3
"""Crea la bozza gratuita (IT + DE) del sito di un'attività reale presa da ../leads/leads.json.

Uso:
    python3 bozza.py "Nome esatto come in leads.json" ["Altro nome" ...]
    python3 build.py bz-<slug> ...        # costruisce i siti
    node foto_bozze.cjs bz-<slug> ...     # foto per WhatsApp in dist/shots/

I file clients/bz-*.json contengono telefoni di attività reali: sono in .gitignore (il repo è pubblico).
Testi neutri, senza prezzi né orari inventati: li completa il titolare se accetta.
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEADS = ROOT.parent / "leads" / "leads.json"
BY = "Anton Omelchenko"

KINDS = {
    "hair": dict(
        art="hair", kicker=("Parrucchiere", "Friseur"),
        tag=("Taglio, colore e piega in {via} a {city}. Prenota online: giorno e ora li scegli tu.",
             "Schnitt, Farbe und Styling in {stadt}. Termin online buchen: Tag und Uhrzeit wählen Sie selbst."),
        what=("taglio, colore e piega per donna e uomo", "Schnitt, Farbe und Styling für Damen und Herren"),
        it=[("Taglio donna", "Su misura per il tuo viso e il tuo stile"), ("Taglio uomo", "Classico o moderno"),
            ("Piega", "Liscia, mossa o raccolta"), ("Colore", "Copertura dei capelli bianchi e colori moda"),
            ("Meches e balayage", "Riflessi di luce naturali"), ("Trattamenti", "Ristrutturanti e idratanti")],
        de=[("Damenhaarschnitt", "Passend zu Gesicht und Stil"), ("Herrenhaarschnitt", "Klassisch oder modern"),
            ("Föhnen und Styling", "Glatt, gewellt oder hochgesteckt"), ("Färben", "Grauabdeckung und Modefarben"),
            ("Strähnen und Balayage", "Natürliche Lichtreflexe"), ("Pflegebehandlungen", "Aufbauend und feuchtigkeitsspendend")]),
    "nails": dict(
        art="nails", kicker=("Nail studio", "Nagelstudio"),
        tag=("Manicure, semipermanente, ricostruzione e nail art in {via} a {city}. Prenota online in un minuto.",
             "Maniküre, Shellac, Gel-Modellage und Nail Art in {stadt}. Termin online buchen: Tag und Uhrzeit wählen Sie selbst."),
        what=("manicure, semipermanente, ricostruzione in gel, nail art e pedicure",
              "Maniküre, Shellac, Gel-Modellage, Nail Art und Pediküre"),
        it=[("Manicure classica", "Mani curate e unghie in ordine"), ("Semipermanente", "Colore che dura più a lungo dello smalto"),
            ("Ricostruzione in gel", "Forma e lunghezza come le vuoi tu"), ("Refill", "Manutenzione della ricostruzione"),
            ("Nail art", "Decorazioni e disegni su richiesta"), ("Pedicure", "Piedi curati e rilassati")],
        de=[("Klassische Maniküre", "Gepflegte Hände und Nägel"), ("Shellac", "Farbe, die länger hält als Nagellack"),
            ("Gel-Modellage", "Form und Länge nach Wunsch"), ("Auffüllen", "Pflege der Modellage"),
            ("Nail Art", "Verzierungen und Motive auf Wunsch"), ("Pediküre", "Gepflegte, entspannte Füße")]),
    "beauty": dict(
        art="lotus", kicker=("Centro estetico", "Kosmetikstudio"),
        tag=("Trattamenti viso e corpo, ceretta e massaggi in {via} a {city}. Prenota online: giorno e ora li scegli tu.",
             "Gesichts- und Körperbehandlungen, Waxing und Massagen in {stadt}. Termin online buchen: Tag und Uhrzeit wählen Sie selbst."),
        what=("trattamenti viso e corpo, ceretta, manicure e massaggi",
              "Gesichts- und Körperbehandlungen, Waxing, Maniküre und Massagen"),
        it=[("Pulizia viso", "Pelle pulita e luminosa"), ("Trattamenti viso", "Idratanti, anti-age e purificanti"),
            ("Ceretta", "Viso e corpo"), ("Manicure e pedicure", "Mani e piedi curati"),
            ("Massaggi", "Rilassanti e decontratturanti"), ("Ciglia e sopracciglia", "Forma, laminazione e colore")],
        de=[("Gesichtsreinigung", "Reine, strahlende Haut"), ("Gesichtsbehandlungen", "Feuchtigkeit, Anti-Aging, Klärung"),
            ("Waxing", "Gesicht und Körper"), ("Maniküre und Pediküre", "Gepflegte Hände und Füße"),
            ("Massagen", "Entspannend und lösend"), ("Wimpern und Augenbrauen", "Form, Lifting und Farbe")]),
    "barber": dict(
        art="pole", kicker=("Barbiere", "Barbier"),
        tag=("Taglio, barba e rasatura in {via} a {city}. Prenota online in un minuto.",
             "Haarschnitt, Bart und Rasur in {stadt}. Termin online buchen, in einer Minute."),
        what=("taglio uomo, barba e rasatura tradizionale", "Herrenhaarschnitt, Bartpflege und Rasur"),
        it=[("Taglio uomo", "Classico, moderno o sfumato"), ("Barba", "Regolata e definita"),
            ("Rasatura tradizionale", "Con panno caldo e rasoio"), ("Taglio e barba", "Il servizio completo"),
            ("Sfumatura", "Fade pulito e preciso"), ("Taglio bambino", "Per i più piccoli")],
        de=[("Herrenhaarschnitt", "Klassisch, modern oder mit Fade"), ("Bart", "Getrimmt und in Form gebracht"),
            ("Nassrasur", "Mit heißem Tuch und Rasiermesser"), ("Schnitt und Bart", "Das komplette Paket"),
            ("Fade", "Sauber und präzise"), ("Kinderhaarschnitt", "Für die Kleinen")]),
}
# località: (nome italiano, nome tedesco, CAP)
LOC = {"Bolzano": ("Bolzano", "Bozen", "39100"), "Bozen": ("Bolzano", "Bozen", "39100"),
       "Laives": ("Laives", "Leifers", "39055"), "Bronzolo": ("Bronzolo", "Branzoll", "39051"),
       "Renon": ("Renon", "Ritten", "39054"), "Jenesien": ("San Genesio", "Jenesien", "39050"),
       "San Genesio Atesino": ("San Genesio", "Jenesien", "39050")}
KIND_OF = {"Parrucchiere": "hair", "Barbiere": "barber", "Unghie": "nails", "Estetista": "beauty",
           "Benessere/spa": "beauty", "Massaggi": "beauty"}
# (principale, accento, sfondo chiaro, scuro): uno per bozza, scelto in modo stabile dal nome
PALETTES = [("#1f4e5f", "#e07a5f", "#e8f1f3", "#12303a"), ("#3d2c5e", "#e8913c", "#f3eef8", "#241a38"),
            ("#1e1e1e", "#b8912f", "#f4f1ea", "#141414"), ("#a3154f", "#212121", "#fce8f0", "#2a0f1c"),
            ("#5b2a4a", "#d14d7e", "#f8e8ee", "#2b1626"), ("#2d5a3d", "#d9a441", "#eef5ef", "#17301f"),
            ("#7a2e2e", "#e3a857", "#f7ece6", "#3a1414"), ("#234a7a", "#f08a6c", "#eaf1f9", "#13284a")]


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()  # "Ästhetik" -> "asthetik": nomi file solo ASCII
    return "-".join(p for p in "".join(c.lower() if c.isalnum() else "-" for c in s).split("-") if p)


def nice_phone(p):
    d = re.sub(r"\D", "", p)
    if d.startswith("39") and len(d) == 12:
        return f"+39 {d[2:5]} {d[5:8]} {d[8:]}"
    return p


def clean_street(addr):
    addr = re.sub(r"\s+[A-ZÄÖÜ][a-zäöüß]+(allee|straße|strasse|gasse|platz|weg)\b", "", addr)  # toglie il nome tedesco
    return re.sub(r",\s*", " ", addr).strip()


def make(lead, name=None):
    k = KIND_OF.get(lead["nicchia"], "beauty")
    if re.search(r"nail|unghi", lead["nome"], re.I):        # il nome conta più della categoria della mappa
        k = "nails"
    elif re.search(r"barber|barbier", lead["nome"], re.I):
        k = "barber"
    elif re.search(r"hair|capell|parrucch", lead["nome"], re.I):
        k = "hair"
    loc = lead.get("localita", "")
    city, stadt, cap = LOC.get(loc, (loc or "Bolzano", loc or "Bozen", lead.get("cap", "") if loc else "39100"))
    kind = KINDS[k]
    name = name or re.sub(r"\s+(Bolzano|Bozen|Bz)$", "", lead["nome"]).replace("&", " & ").replace("  ", " ").strip()
    slug = "bz-" + slugify(name)
    street = clean_street(lead["indirizzo"])
    via = re.sub(r"\s+\d.*$", "", street)
    pal = PALETTES[int(hashlib.md5(slug.encode()).hexdigest(), 16) % len(PALETTES)]
    phone = nice_phone(lead["telefono"])
    facts_it = [["Online", "prenoti in pochi secondi"], [street, city]]
    facts_de = [["Online", "Termin in wenigen Sekunden"], [street, stadt]]
    if lead.get("social"):
        facts_it.append(["Facebook", "foto dei lavori e novità"])
        facts_de.append(["Facebook", "Fotos und Neuigkeiten"])
    c = {
        "bozza_di": BY, "theme": "barbiere" if k == "barber" else "estetica", "art": kind["art"],
        "colors": dict(zip(("main", "accent", "soft", "ink"), pal)),
        "langs": ["it", "de"], "name": name, "city": city,
        "kicker": f"{kind['kicker'][0]} a {city}", "tagline": kind["tag"][0].format(via=via, city=city),
        "address": f"{street}, {cap} {city}".replace(",  ", ", "), "phone": phone,
        **({"whatsapp": phone} if lead.get("whatsapp") else {}),
        **({"facebook": lead["social"]} if "facebook.com" in lead.get("social", "") else {}),
        "wa_text": "Buongiorno, vorrei prenotare un appuntamento per ",
        "cta": "Prenota su WhatsApp" if lead.get("whatsapp") else "Chiama ora", "list_title": "Servizi",
        "about": [f"{name} è un {'barbiere' if k == 'barber' else 'salone'} a {city} dove trovi {kind['what'][0]}."],
        "facts": facts_it,
        "services": [{"name": n, "desc": d} for n, d in kind["it"]],
        "i18n": {"de": {
            "city": stadt, "kicker": f"{kind['kicker'][1]} in {stadt}", "tagline": kind["tag"][1].format(stadt=stadt),
            "wa_text": "Guten Tag, ich möchte einen Termin vereinbaren für ",
            "cta": "Termin per WhatsApp" if lead.get("whatsapp") else "Jetzt anrufen", "list_title": "Leistungen",
            "about": [f"{name} ist ein {'Barbershop' if k == 'barber' else 'Salon'} in {stadt} für {kind['what'][1]}."],
            "facts": facts_de,
            "services": [{"name": n, "desc": d} for n, d in kind["de"]],
        }},
    }
    wa = bool(lead.get("whatsapp"))
    c["steps"] = {"title": "Come prenotare", "items": [
        ("Scrivi su WhatsApp o chiama" if wa else "Chiama") + ": dicci il servizio e il giorno che preferisci.",
        "Ti rispondiamo con gli orari liberi.", f"Ti aspettiamo in {street}."]}
    c["i18n"]["de"]["steps"] = {"title": "So buchen Sie", "items": [
        ("Schreiben Sie per WhatsApp oder rufen Sie an" if wa else "Rufen Sie an") + ": Leistung und Wunschtag genügen.",
        "Wir antworten mit freien Terminen.", f"Wir erwarten Sie in der {street}."]}
    (ROOT / "clients" / f"{slug}.json").write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return slug


if __name__ == "__main__":
    leads = {l["nome"]: l for l in json.loads(LEADS.read_text(encoding="utf-8"))}
    for arg in sys.argv[1:]:
        lead = leads.get(arg)
        if not lead:
            print(f"  ! non trovato in leads.json: {arg}")
            continue
        print("  ok", make(lead))
