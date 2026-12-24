#!/usr/bin/env python3
"""Estrae dalla base aperta Overture Maps (places) le attività senza sito in una zona.

Uso:  pip install pyarrow requests
      python3 estrai_overture.py            # Alto Adige -> leads.json (non va su git: ci sono telefoni)
Legge solo i row group utili con richieste HTTP Range: scarica pochi MB, non i 13 GB del dataset.
Cambia RELEASE con l'ultima cartella in https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/
"""
import io, json, re
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq, requests

BASE = "https://overturemaps-us-west-2.s3.amazonaws.com/"
RELEASE = "release/2026-12-16.0/"
BBOX = (10.38, 12.48, 46.21, 47.10)  # lon min, lon max, lat min, lat max: tutto l'Alto Adige
# (prima era solo Bolzano, Laives, Appiano: 11.25, 11.42, 46.40, 46.54)
GOOD_LOC = {"bolzano", "bozen", "laives", "leifers", "bronzolo", "branzoll"}
NICHE = {
    "hair_salon": ("Parrucchiere", "Bellezza"), "barber": ("Barbiere", "Bellezza"), "beauty_salon": ("Estetista", "Bellezza"),
    "nail_salon": ("Unghie", "Bellezza"), "spa": ("Benessere/spa", "Bellezza"), "massage_therapy": ("Massaggi", "Bellezza"),
    "restaurant": ("Ristorante", "Ristorazione"), "pizza_restaurant": ("Pizzeria", "Ristorazione"), "italian_restaurant": ("Ristorante", "Ristorazione"),
    "bar": ("Bar", "Ristorazione"), "cafe": ("Caffè", "Ristorazione"), "coffee_shop": ("Caffè", "Ristorazione"), "wine_bar": ("Enoteca/wine bar", "Ristorazione"),
    "pub": ("Pub", "Ristorazione"), "ice_cream_shop": ("Gelateria", "Ristorazione"), "bakery": ("Panificio/pasticceria", "Ristorazione"),
    "fast_food_restaurant": ("Fast food/kebab", "Ristorazione"),
    "plumbing": ("Idraulico", "Artigiani"), "electrician": ("Elettricista", "Artigiani"), "painting": ("Imbianchino", "Artigiani"),
    "carpenter": ("Falegname", "Artigiani"), "building_contractor": ("Impresa edile", "Artigiani"), "contractor": ("Impresa edile", "Artigiani"),
    "hvac_service": ("Climatizzazione/caldaie", "Artigiani"), "cleaning_service": ("Pulizie", "Artigiani"), "flooring_contractor": ("Pavimenti", "Artigiani"),
    "auto_body_shop": ("Carrozzeria", "Artigiani"), "automotive_repair": ("Officina auto", "Artigiani"), "tailor": ("Sartoria", "Artigiani"),
    "laundry_service": ("Lavanderia", "Artigiani"),
    "bed_and_breakfast": ("Alloggio/B&B", "Alloggi"), "cabin": ("Baita/chalet", "Alloggi"), "lodge": ("Alloggio/B&B", "Alloggi"),
    "gastropub": ("Pub", "Ristorazione"), "sports_bar": ("Bar", "Ristorazione"),
    "gym": ("Palestra", "Sport"), "yoga_studio": ("Yoga/pilates", "Sport"), "pilates_studio": ("Yoga/pilates", "Sport"),
    "fitness_trainer": ("Personal trainer", "Sport"), "dance_studio": ("Scuola di danza", "Sport"),
    "tattoo_and_piercing": ("Tatuaggi", "Servizi"), "pet_groomer": ("Toelettatura", "Servizi"), "taxi_service": ("Taxi/NCC", "Servizi"),
    "party_and_event_planning": ("Eventi", "Servizi"), "photographer": ("Fotografo", "Servizi"), "driving_school": ("Autoscuola", "Servizi"),
    "flowers_and_gifts_store": ("Fiorista", "Negozi"), "butcher_shop": ("Macelleria", "Negozi"), "produce_store": ("Frutta e verdura", "Negozi"),
    "grocery_store": ("Alimentari", "Negozi"), "clothing_store": ("Abbigliamento", "Negozi"), "womens_clothing_store": ("Abbigliamento", "Negozi"),
    "shoe_store": ("Calzature", "Negozi"), "jewelry_store": ("Gioielleria", "Negozi"), "farm": ("Maso/vendita diretta", "Negozi"),
    "hotel": ("Hotel/pensione", "Alloggi"), "holiday_rental_home": ("Appartamenti vacanza", "Alloggi"), "lodging": ("Alloggio/B&B", "Alloggi"), "agritourism": ("Agriturismo", "Alloggi"),
}
PACK = {"Sport": "Sito vetrina 390 €", "Servizi": "Sito vetrina 390 €", "Negozi": "Sito vetrina 390 €", "Bellezza": "Sito vetrina 390 €", "Ristorazione": "Menu QR 3 lingue 179 € + sito", "Artigiani": "Sito vetrina 390 €", "Alloggi": "Sito completo IT/DE 690 €"}
DE = re.compile(r"[äöüß]|\b(friseur|gasthof|gasthaus|stube|keller|hof|haus|elektro|malerei|tischlerei|konditorei|schneiderei|wirtshaus|hütte|bau|gmbh|kg|des|der|die|und|zum|zur)\b", re.I)
COLS = ["id", "names", "basic_category", "taxonomy", "confidence", "websites", "socials", "emails", "phones", "addresses", "bbox", "operating_status", "brand"]
S = requests.Session()


class RangeFile(io.RawIOBase):
    """File remoto letto a pezzi con HTTP Range (pyarrow legge solo footer e row group richiesti)."""
    def __init__(self, url):
        self.url, self.pos = url, 0
        self.size = int(S.head(url).headers["Content-Length"])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b""
        end = min(self.pos + n, self.size) - 1
        r = S.get(self.url, headers={"Range": f"bytes={self.pos}-{end}"}, timeout=120)
        r.raise_for_status()
        self.pos += len(r.content)
        return r.content
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)


def scan():
    x0, x1, y0, y1 = BBOX
    listing = S.get(BASE + "?list-type=2&prefix=" + RELEASE + "theme=places/type=place/").text
    keys = [c.split("<Key>")[1].split("</Key>")[0] for c in listing.split("<Contents>")[1:]]
    rows = []
    for k in keys:
        pf = pq.ParquetFile(RangeFile(BASE + k), buffer_size=0)
        md = pf.metadata
        names = [md.schema.column(i).path for i in range(md.num_columns)]
        ix = {n: names.index("bbox." + n) for n in ("xmin", "xmax", "ymin", "ymax")}
        for g in range(md.num_row_groups):
            s = {n: md.row_group(g).column(i).statistics for n, i in ix.items()}
            if s["xmin"].min <= x1 and s["xmax"].max >= x0 and s["ymin"].min <= y1 and s["ymax"].max >= y0:
                t = pf.read_row_group(g, columns=[c for c in COLS if c in pf.schema_arrow.names])
                b = t.column("bbox").combine_chunks()
                x, y = b.field("xmin").to_numpy(), b.field("ymin").to_numpy()
                rows += t.filter(pa.array((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1))).to_pylist()
        print(k.split("/")[-1][:10], "->", len(rows), "luoghi finora", flush=True)
    return rows


def leads(rows):
    out, seen = [], set()
    for r in rows:
        cat = (r.get("taxonomy") or {}).get("primary") or r.get("basic_category")
        if cat not in NICHE or r.get("websites") or not r.get("phones") or r.get("brand"): continue
        if (r.get("confidence") or 0) < 0.5 or r.get("operating_status") not in (None, "open"): continue
        name = (r.get("names") or {}).get("primary") or ""
        phone = r["phones"][0].replace(" ", "")
        if phone[:1] in "03": phone = "+39" + phone
        if (name.lower(), phone) in seen: continue
        seen.add((name.lower(), phone))
        a = (r.get("addresses") or [{}])[0] or {}
        loc = (a.get("locality") or "").title()
        cap, reg = (a.get("postcode") or "").strip(), (a.get("region") or "").upper()
        # solo la regione Trentino-Alto Adige: CAP 39xxx (Alto Adige) e 38xxx (Trentino), o prefisso fisso 047x / 046x
        prov = ("BZ" if cap.startswith("39") or reg in ("BZ", "BOLZANO", "SÜDTIROL", "SOUTH TYROL") or phone.startswith(("+39047", "+390471"))
                else "TN" if cap.startswith("38") or reg in ("TN", "TRENTO", "TRENTINO") or phone.startswith("+39046") else "")
        if not prov: continue
        socials = r.get("socials") or []
        mobile, de = phone.startswith("+393"), bool(DE.search(name))
        nic, group = NICHE[cat]
        score = (3 if group in ("Bellezza", "Ristorazione", "Sport") else 2) + mobile + bool(socials) + (loc.lower() in GOOD_LOC) + (prov == "BZ") - de  # il tedesco ora si gestisce: email e bozze anche in tedesco
        out.append(dict(score=score, gruppo=group, nicchia=nic, nome=name, indirizzo=a.get("freeform") or "", localita=loc, cap=cap, provincia=prov,
                        telefono=phone, whatsapp=mobile, social=socials[0] if socials else "", email=(r.get("emails") or [""])[0], lingua="DE" if de else "IT",
                        pacchetto=PACK[group]))
    out.sort(key=lambda o: (-o["score"], o["gruppo"], o["nome"]))
    return out


def cached_scan():
    """Una sola lettura da Overture: i luoghi della zona restano in luoghi.parquet (fuori da git)."""
    cache = Path(__file__).with_name("luoghi.parquet")
    if cache.exists():
        return pq.read_table(cache).to_pylist()
    rows = scan()
    pq.write_table(pa.Table.from_pylist(rows), cache)
    return rows


if __name__ == "__main__":
    result = leads(cached_scan())
    with open("leads.json", "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in result) + "\n]\n")
    print(len(result), "attività senza sito -> leads.json")
