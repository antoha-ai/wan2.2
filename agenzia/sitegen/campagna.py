#!/usr/bin/env python3
"""Rassegna quotidiana: ogni giorno feriale nuove attività della regione, mai due volte la stessa.

Uso:
  python3 campagna.py prepara 20     sceglie le prossime attività (con email, mai scritte prima) e prepara
                                     email + foto in ../leads/invii.json con stato "da controllare"
  python3 campagna.py escludi "Nome" ...   ha già un sito (o non è adatta): non la scrivo, mai più
  python3 campagna.py ok             le "da controllare" rimaste diventano "da inviare"
  python3 campagna.py oggi           quante email sono partite oggi

Tipi di email:
  Bellezza    -> bozza del sito con prenotazione (bozza.py), foto prima pagina + prenotazione
  Ristorazione-> menu digitale con QR (foto d'esempio)
  Alloggi     -> sito con richiesta date (foto dell'esempio B&B)
  Artigiani   -> sito con richiesta intervento (foto dell'esempio idraulico)
Testi in italiano o tedesco, con tre varianti di oggetto e apertura (non sempre lo stesso testo).
Solo indirizzi di posta personali (gmail, libero...): un dominio proprio di solito vuol dire che il sito c'è già.
"""
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from email_bozze import AG, PRICE, RU, street_de

ROOT = Path(__file__).resolve().parent
LEADS = ROOT.parent / "leads" / "leads.json"
OUT = ROOT.parent / "leads" / "invii.json"
SKIP = ROOT.parent / "leads" / "escluse.json"
SHOTS = ROOT.parent / "dist" / "shots"
FREE = ("gmail.", "hotmail.", "libero.it", "yahoo.", "outlook.", "rolmail.net", "alice.it", "brennercom.net", "live.", "tin.it",
        "virgilio.it", "tiscali.it", "gmx.", "web.de", "icloud.com", "me.com", "dnet.it", "email.it", "fastwebnet.it")
GERMAN_LOC = re.compile(r"bruneck|brixen|kaltern|eppan|\bst\.|sankt|ritten|jenesien|sarntal|klausen|sterzing|schlanders|naturns|"
                        r"neumarkt|tramin|deutschnofen|kastelruth|seis|wolkenstein|innichen|toblach|welsberg|taufers|mühlbach|vintl|olang|"
                        r"niederdorf|algund|tirol|schenna|partschins|latsch|mals|prad|glurns|terlan|auer|kurtatsch|margreid|montan|aldein|"
                        r"karneid|völs|tiers|welschnofen|lana\b|marling|tscherms|tisens|ulten|passeier|gais|ahrntal|enneberg|abtei|"
                        r"wengen|corvara|gröden|lajen|villnöss|feldthurns|vahrn|natz|rodeneck|pfalzen|kiens|percha|rasen|antholz|"
                        r"freienfeld|ratschings|pfitsch|brenner|franzensfeste|schnals|kastelbell|laas|schluderns|taufers|graun|"
                        r"\bdorf\b|ü|ö|ä|ß", re.I)
BEAUTY = {"Parrucchiere", "Barbiere", "Estetista", "Unghie", "Massaggi", "Benessere/spa"}
ORDER = {"Bellezza": 0, "Ristorazione": 1, "Sport": 2, "Negozi": 3, "Alloggi": 4, "Servizi": 5, "Artigiani": 6}


def pick(key, options):
    return options[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(options)]


def slugify(s):
    import unicodedata
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return "-".join(w for w in re.sub(r"[^a-z0-9]+", " ", s).split())


def german(lead):
    return lead.get("lingua") == "DE" or (lead.get("provincia") == "BZ" and bool(GERMAN_LOC.search(lead.get("localita", ""))))


def street_of(lead):
    s = (lead.get("indirizzo") or "").split(",")[0].strip()
    # solo se è davvero una via: "Tartsch" o "Loc. X" da soli suonerebbero strani nel testo
    ok = re.match(r"(via|viale|piazza|piazzetta|corso|vicolo|largo|strada|lungo|galleria|portici)\b", s, re.I) or \
        re.search(r"(stra(ss|ß)e|gasse|weg|platz|ring|allee|promenade|lauben)(\s+\d.*)?$", s, re.I)
    return s if ok else ""


OPEN_IT = ["mi chiamo {o}, vivo a Bolzano e creo siti web per le attività della regione.",
           "sono {o}, di Bolzano: faccio siti web e menu digitali per piccole attività del Trentino-Alto Adige.",
           "mi presento: sono {o} e realizzo siti per saloni, locali e artigiani qui in regione."]
OPEN_DE = ["mein Name ist {o}, ich wohne in Bozen und erstelle Websites für Betriebe in Südtirol.",
           "ich bin {o} aus Bozen und mache Websites und digitale Speisekarten für kleine Betriebe in Südtirol.",
           "darf ich mich kurz vorstellen: {o}, ich gestalte Websites für Salons, Lokale und Handwerker hier in Südtirol."]
END_IT = f"Se non le interessa, nessun problema: non le scriverò più.\n\nCordiali saluti,\n{AG['owner']}\nTel. e WhatsApp: {AG['phone']}"
END_DE = f"Falls kein Interesse besteht, ist das völlig in Ordnung: Ich schreibe Ihnen nicht mehr.\n\nFreundliche Grüße\n{AG['owner']}\nTel. und WhatsApp: {AG['phone']}"


def mail(kind, de, name, street, key, nicchia):
    o = AG["owner"]
    op = pick(key + "o", OPEN_DE if de else OPEN_IT).format(o=o)
    where_it = f" in {street}" if street else ""
    where_de = f" {street_de(street)}" if street else ""
    if kind == "bozza":
        if de:
            subj = pick(key, [f"{name}: Entwurf für Ihre Website", f"Ein Website-Entwurf für {name}", f"{name}: Ihre Website mit Online-Buchung"])
            body = (f"Ich habe {name}{where_de} gesucht und keine eigene Website gefunden. Deshalb habe ich einen Entwurf auf Deutsch und "
                    f"Italienisch vorbereitet, mit Ihren Daten und Leistungen. Ihre Kunden können direkt auf der Seite einen Termin buchen: "
                    f"Leistung, Tag und Uhrzeit auswählen, fertig. Im Anhang ein Foto: links die Startseite, rechts die Online-Buchung.\n\n"
                    f"Wenn er Ihnen gefällt, ergänze ich Preise, Öffnungszeiten und Fotos und stelle ihn in 3 Tagen unter einer eigenen "
                    f"Adresse online. Der Preis beträgt einmalig {PRICE} €, beide Sprachen inklusive.")
        else:
            subj = pick(key, [f"{name}: ho preparato una bozza del vostro sito", f"Una bozza di sito per {name}", f"{name}, il vostro sito con prenotazione online"])
            body = (f"Ho cercato {name}{where_it} su Google e non ho trovato un vostro sito, così ho preparato una bozza in italiano e in "
                    f"tedesco, con i vostri dati e i servizi. I clienti possono prenotare direttamente dal sito: scelgono il servizio, il "
                    f"giorno e l'ora, e la richiesta arriva a voi. Le allego una foto: a sinistra la prima pagina, a destra la prenotazione.\n\n"
                    f"Se le piace, la completo con i vostri prezzi, orari e foto e la metto online con un indirizzo a vostro nome in 3 giorni. "
                    f"Il prezzo è {PRICE} € una volta sola, versione in tedesco inclusa.")
    elif kind == "menu":
        if de:
            subj = pick(key, [f"{name}: Speisekarte am Handy, in drei Sprachen", f"Digitale Speisekarte für {name}", f"Eine QR-Speisekarte für {name}"])
            body = (f"Ich schlage Ihnen für {name} eine Speisekarte vor, die Ihre Gäste mit einem QR-Code am Tisch auf dem Handy öffnen: auf "
                    f"Deutsch, Italienisch und Englisch, praktisch für Touristen. Im Anhang ein Beispiel für eine Test-Pizzeria: die Karte auf "
                    f"Italienisch, auf Deutsch und das Tischkärtchen mit dem QR-Code.\n\nPreis: einmalig 179 €. Ein Foto Ihrer Papierkarte genügt: "
                    f"In 24 Stunden schicke ich Ihnen die fertige Karte und die QR-Kärtchen zum Ausdrucken. Wenn ich Gerichte und Preise für Sie "
                    f"aktualisieren soll, kostet das 19 € im Monat, freiwillig.")
        else:
            subj = pick(key, [f"Menu digitale in 3 lingue per {name}", f"{name}: il menu sul telefono, in tre lingue", f"Un menu con QR per {name}"])
            body = (f"Le propongo per {name} un menu che i clienti aprono dal telefono inquadrando un QR sul tavolo, in italiano, tedesco e "
                    f"inglese: comodo per i clienti di lingua tedesca e per i turisti. Le allego un esempio, fatto per una pizzeria di prova: "
                    f"il menu in italiano, lo stesso in tedesco e il cartoncino con il QR.\n\nPrezzo: 179 € una volta sola. Mi basta una foto "
                    f"del vostro menu cartaceo: in 24 ore le mando il menu pronto e i cartoncini con il QR da stampare. Se poi volete che "
                    f"aggiorni io piatti e prezzi, sono 19 € al mese, facoltativo.")
    elif kind == "alloggio":
        if de:
            subj = pick(key, [f"{name}: Direktanfragen ohne Provision", f"Eine eigene Website für {name}", f"{name}: Website mit Anfrage-Formular"])
            body = (f"Ich habe {name}{where_de} gesucht und keine eigene Website gefunden. Buchungsportale kosten Sie meist 15 % Provision "
                    f"oder mehr: Mit einer eigenen Seite können Gäste, die Sie schon gefunden haben, direkt bei Ihnen anfragen.\n\nIch biete "
                    f"Ihnen eine Website auf Deutsch und Italienisch mit Zimmern, Fotos, Lage und einem Formular, in dem der Gast Daten, "
                    f"Personen und Zimmer auswählt: Die Anfrage kommt direkt zu Ihnen. Im Anhang ein Beispiel für ein Test-B&B.\n\n"
                    f"Preis: einmalig 690 €, online in 3 Tagen unter einer eigenen Adresse. Wenn Sie möchten, bereite ich zuerst kostenlos "
                    f"einen Entwurf mit Ihren Daten vor.")
        else:
            subj = pick(key, [f"{name}: richieste dirette senza commissioni", f"Un sito tutto vostro per {name}", f"{name}: un sito con richiesta delle date"])
            body = (f"Ho cercato {name}{where_it} su Google e non ho trovato un vostro sito. I portali di prenotazione di solito trattengono "
                    f"il 15% o più: con un sito vostro, gli ospiti che vi hanno già trovato possono chiedere le date direttamente a voi.\n\n"
                    f"Le propongo un sito in italiano e tedesco con camere, foto, posizione e un modulo dove l'ospite sceglie date, persone e "
                    f"camera: la richiesta arriva a voi. Le allego un esempio fatto per un B&B di prova.\n\nPrezzo: 690 € una volta sola, online "
                    f"in 3 giorni con un indirizzo a vostro nome. Se vuole, prima le preparo gratis una bozza con i vostri dati.")
    elif kind in ("servizio", "negozio"):
        n = nicchia.lower().split("/")[0]
        shop = kind == "negozio"
        if de:
            subj = pick(key, [f"Eine Website für {name}", f"{name}: Ihre Kunden finden Sie am Handy", f"{name}: eine einfache Website"])
            what = ("Ihren Produkten, Öffnungszeiten, Lage und einem Knopf, mit dem Kunden per Nachricht bestellen oder eine Abholung vereinbaren können"
                    if shop else "Ihren Angeboten, Preisen und einem Formular, in dem der Kunde Leistung, Tag und Uhrzeit wählt")
            body = (f"Ich habe {name}{where_de} gesucht und keine eigene Website gefunden. Viele Kunden suchen heute am Handy, bevor sie "
                    f"vorbeikommen, und entscheiden sich für den Betrieb mit einer klaren Seite.\n\nIch biete Ihnen eine Seite auf Deutsch "
                    f"und Italienisch mit {what}. Im Anhang ein Beispiel, das ich für einen Test-Betrieb gemacht habe.\n\nPreis: einmalig "
                    f"{PRICE} €, online in 3 Tagen. Wenn Sie möchten, bereite ich zuerst kostenlos einen Entwurf mit Ihren Daten vor.")
        else:
            subj = pick(key, [f"Un sito per {name}", f"{name}: farsi trovare dal telefono", f"{name}: un sito semplice, pronto in 3 giorni"])
            what = ("i vostri prodotti, gli orari, dove siete e un pulsante per ordinare con un messaggio o prenotare il ritiro"
                    if shop else "i vostri servizi, i prezzi e un modulo dove il cliente sceglie servizio, giorno e ora")
            body = (f"Ho cercato {name}{where_it} su Google e non ho trovato un vostro sito. Oggi molti clienti, prima di decidere "
                    f"dove andare, guardano dal telefono e scelgono chi ha una pagina chiara.\n\nLe propongo una pagina in italiano e "
                    f"tedesco con {what}. Le allego un esempio che ho fatto per un'attività di prova.\n\nPrezzo: {PRICE} € una volta "
                    f"sola, online in 3 giorni. Se vuole, prima le preparo gratis una bozza con i vostri dati.")
    else:  # artigiano
        n = nicchia.lower()
        if de:
            subj = pick(key, [f"{name}: Anfragen von Kunden direkt über das Handy", f"Eine Website für {name}", f"{name}: Website mit Anfrage-Formular"])
            body = (f"Ich habe {name}{where_de} gesucht und keine eigene Website gefunden. Viele Kunden suchen heute am Handy nach einem "
                    f"Betrieb in der Nähe und rufen den ersten an, der eine klare Seite hat.\n\nIch biete Ihnen eine einfache Seite auf Deutsch "
                    f"und Italienisch mit Ihren Arbeiten, Ihrem Einsatzgebiet, einem Anruf-Knopf und einem Formular, in dem der Kunde Problem "
                    f"und Adresse angibt: Die Anfrage kommt direkt zu Ihnen. Im Anhang ein Beispiel für einen Test-Installateur.\n\n"
                    f"Preis: einmalig {PRICE} €, online in 3 Tagen. Wenn Sie möchten, bereite ich zuerst kostenlos einen Entwurf mit Ihren Daten vor.")
        else:
            subj = pick(key, [f"{name}: richieste dei clienti dal telefono", f"Un sito per {name}", f"{name}: un sito con richiesta di intervento"])
            body = (f"Ho cercato {name}{where_it} su Google e non ho trovato un vostro sito. Oggi molti clienti cercano dal telefono "
                    f"{'un\'' if n[:1] in 'aeiou' else 'un '}{n} in zona e chiamano il primo che trovano con una pagina chiara.\n\nLe propongo una "
                    f"pagina semplice, in italiano e tedesco, con i vostri lavori, la zona dove lavorate, il pulsante per chiamare e un modulo "
                    f"dove il cliente scrive il problema e l'indirizzo: la richiesta arriva a voi. Le allego un esempio fatto per un idraulico "
                    f"di prova.\n\nPrezzo: {PRICE} € una volta sola, online in 3 giorni. Se vuole, prima le preparo gratis una bozza con i vostri dati.")
    ps = "\n\nP.S. Parlo anche russo." if RU.search(name) and not de else ""
    hello = "Guten Tag," if de else "Buongiorno,"
    return subj, f"{hello}\n\n{op}\n\n{body}\n\n{END_DE if de else END_IT}{ps}"


def load(p, default):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def composite(a, b, out):
    from PIL import Image, ImageDraw
    a, b = Image.open(a).resize((390, 844)), Image.open(b).resize((390, 844))
    c = Image.new("RGB", (840, 884), "#eceff3")
    for i, im in enumerate((a, b)):
        m = Image.new("L", (390, 844), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, 389, 843), 28, fill=255)
        c.paste(im, (20 + i * 410, 20), m)
    c.save(out, quality=82, optimize=True)


def examples():
    """Foto d'esempio per alloggi e artigiani, dai siti dimostrativi."""
    for demo, out in (("bnb-le-tre-persiane", "esempio-alloggio.jpg"), ("idraulica-ferretti", "esempio-artigiano.jpg"),
                      ("centro-estetico-iris", "esempio-servizio.jpg")):
        if not (SHOTS / out).exists():
            subprocess.run(["node", "foto_bozze.cjs", demo], cwd=ROOT, check=True, capture_output=True)
            subprocess.run(["node", "foto_prenota.cjs", demo], cwd=ROOT, check=True, capture_output=True)
            composite(SHOTS / f"{demo}-telefono.jpg", SHOTS / f"{demo}-prenota.jpg", SHOTS / out)


def contacted(inv):
    return {m["to"].lower() for m in inv} | {re.sub(r"\W", "", m["name"].lower()) for m in inv}


def prepara(n):
    leads, inv, skip = load(LEADS, []), load(OUT, []), set(load(SKIP, []))
    seen = contacted(inv)
    pending = [m for m in inv if m["stato"] == "da controllare"]
    if pending:
        print(f"Ci sono ancora {len(pending)} email da controllare: prima 'escludi' o 'ok'.")
    todo = []
    # ogni giorno un po' di tutto, per capire presto quale mestiere risponde di più
    quota = {g: max(1, round(n * q)) for g, q in {"Bellezza": .3, "Ristorazione": .2, "Sport": .1, "Negozi": .15, "Alloggi": .1, "Servizi": .1, "Artigiani": .05}.items()}
    taken = {g: 0 for g in quota}
    for l in sorted(leads, key=lambda l: (-l["score"], l["provincia"] != "BZ", ORDER[l["gruppo"]])):
        if taken[l["gruppo"]] >= quota[l["gruppo"]]:
            continue
        em = (l.get("email") or "").strip().lower()
        if not em or "@" not in em or not any(f in em.split("@")[1] for f in FREE) or "pec" in em:
            continue
        if em in seen or re.sub(r"\W", "", l["nome"].lower()) in seen or l["nome"] in skip:
            continue
        seen |= {em, re.sub(r"\W", "", l["nome"].lower())}
        todo.append(l); taken[l["gruppo"]] += 1
        if len(todo) >= n:
            break
    examples()
    for l in todo:
        de, street = german(l), street_of(l)
        if l["nicchia"] in BEAUTY:
            r = subprocess.run(["python3", "bozza.py", l["nome"]], cwd=ROOT, capture_output=True, text=True)
            m = re.search(r"ok (bz-\S+)", r.stdout)
            if not m:
                print("  ! bozza non riuscita:", l["nome"], r.stdout[-200:], r.stderr[-200:])
                continue
            slug = m.group(1)
            cf = ROOT / "clients" / f"{slug}.json"
            c = json.loads(cf.read_text(encoding="utf-8"))
            if de:
                c["langs"] = ["de", "it"]
                cf.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            name = c["name"]
            for cmd in (["python3", "build.py", slug], ["node", "foto_bozze.cjs", slug], ["node", "foto_prenota.cjs", slug]):
                subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True)
            composite(SHOTS / f"{slug}-telefono.jpg", SHOTS / f"{slug}-prenota.jpg", SHOTS / f"{slug}-email.jpg")
            kind, photo = "bozza", f"dist/shots/{slug}-email.jpg"
        else:
            name = re.sub(r"\s+(Bolzano|Bozen)$", "", l["nome"]).strip()
            kind = {"Ristorazione": "menu", "Alloggi": "alloggio", "Sport": "servizio", "Servizi": "servizio",
                    "Negozi": "negozio"}.get(l["gruppo"], "artigiano")
            slug = f"{kind}-{slugify(name)}-{l['telefono'][-4:]}"
            photo = {"menu": "dist/shots/esempio-menu-qr.jpg", "alloggio": "dist/shots/esempio-alloggio.jpg",
                     "artigiano": "dist/shots/esempio-artigiano.jpg", "servizio": "dist/shots/esempio-servizio.jpg",
                     "negozio": "dist/shots/esempio-servizio.jpg"}[kind]
        subj, body = mail(kind, de, name, street, slug, l["nicchia"])
        inv.append({"slug": slug, "tipo": kind, "lang": "de" if de else "it", "to": l["email"].strip(), "name": name,
                    "lead": l["nome"], "localita": l["localita"], "provincia": l["provincia"], "subject": subj, "body": body,
                    "photos": [photo], "stato": "da controllare", "preparata": str(datetime.date.today())})
        print(f"  {kind:9} {l['nome']} | {l['localita']} | {l['nicchia']}")
    OUT.write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(todo)} preparate. Controlla che non abbiano un sito, poi: escludi \"Nome\" ... e ok")


def escludi(names):
    inv, skip = load(OUT, []), load(SKIP, [])
    keep = []
    for m in inv:
        if m["stato"] == "da controllare" and (m.get("lead") in names or m["name"] in names):
            print("  tolta:", m["name"])
            continue
        keep.append(m)
    skip += [x for x in names if x not in skip]
    SKIP.write_text(json.dumps(skip, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    OUT.write_text(json.dumps(keep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def ok():
    inv = load(OUT, [])
    k = 0
    for m in inv:
        if m["stato"] == "da controllare":
            m["stato"] = "da inviare"; k += 1
    OUT.write_text(json.dumps(inv, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(k, "pronte da inviare")


def oggi():
    today = str(datetime.date.today())
    inv = load(OUT, [])
    print(sum(1 for m in inv if m.get("inviata") == today), "inviate oggi;", sum(1 for m in inv if m["stato"] == "da inviare"), "da inviare in totale")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prepara":
        prepara(int(sys.argv[2]) if len(sys.argv) > 2 else 20)
    elif cmd == "escludi":
        escludi(sys.argv[2:])
    elif cmd == "ok":
        ok()
    elif cmd == "oggi":
        oggi()
    else:
        print(__doc__)
