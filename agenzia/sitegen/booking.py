"""Prenotazione sul sito, senza WhatsApp obbligatorio.

Quattro tipi, scelti dal tema:
  appt  (estetica, barbiere, generico): servizio -> giorno -> ora -> nome e telefono
  table (ristorante): persone -> giorno -> ora -> nome e telefono
  room  (bnb): arrivo e partenza -> ospiti -> camera -> nome e contatto
  job   (artigiano): problema -> quando -> indirizzo -> nome e telefono

Giorni e orari liberi si calcolano dagli orari di apertura del cliente (nessun server).
Dove va la richiesta:
  - "booking": {"endpoint": "https://..."} nel JSON del cliente: POST dei campi (Formspree,
    Google Apps Script che scrive su un foglio e manda un'email, ecc.)
  - demo e bozze senza endpoint: schermata di conferma di prova
  - cliente vero senza endpoint: il pulsante apre WhatsApp con il messaggio già scritto
Nessun cookie, nessuno script esterno.
"""
import html
import json
import re
import urllib.parse

KIND = {"estetica": "appt", "barbiere": "appt", "generico": "appt", "ristorante": "table", "bnb": "room", "artigiano": "job"}

TXT = {
    "it": dict(
        title={"appt": "Prenota online", "table": "Prenota un tavolo", "room": "Verifica la disponibilità", "job": "Richiedi un intervento"},
        sub={"appt": "Scegli servizio, giorno e ora. Ti confermiamo con un messaggio.",
             "table": "Quanti siete, che giorno e a che ora. Ti confermiamo con un messaggio.",
             "room": "Scegli le date e la camera. Ti rispondiamo con disponibilità e prezzo.",
             "job": "Dicci cosa succede e dove. Ti richiamiamo per fissare l'intervento."},
        q_service="Cosa desideri?", q_day="Che giorno?", q_time="A che ora?", q_you="I tuoi dati", q_people="Quanti siete?",
        q_dates="Quando arrivi e quando riparti?", q_guests="Quanti ospiti?", q_room="Quale camera?", q_problem="Di cosa hai bisogno?",
        q_when="Quando?", q_where="Dove?", arrive="Arrivo", leave="Partenza", name="Nome", phone="Telefono", contact="Telefono o email",
        address="Via e paese", note="Due parole sul problema (facoltativo)",
        when=["Urgente, oggi", "Nei prossimi giorni", "Quando possibile"],
        submit="Invia la richiesta", submit_wa="Invia la richiesta su WhatsApp", alt="Preferisci WhatsApp?",
        priv="Usiamo i tuoi dati solo per rispondere a questa richiesta.",
        today="Oggi", tomorrow="Domani", wd=["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"],
        mo=["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"],
        pick="Scegli prima il giorno", none="Nessun orario libero: prova un altro giorno", miss="Manca questo passaggio",
        nights="notti", night1="notte", person1="persona", guest1="ospite", people="persone", guests="ospiti",
        done="Richiesta inviata", done_p="Ti confermiamo appena possibile. Riepilogo:",
        demo=" (Sito dimostrativo: non è una prenotazione vera.)", hello="Buongiorno, vorrei prenotare dal vostro sito:"),
    "de": dict(
        title={"appt": "Online buchen", "table": "Tisch reservieren", "room": "Verfügbarkeit prüfen", "job": "Einsatz anfragen"},
        sub={"appt": "Leistung, Tag und Uhrzeit wählen. Wir bestätigen per Nachricht.",
             "table": "Wie viele Personen, welcher Tag, welche Uhrzeit. Wir bestätigen per Nachricht.",
             "room": "Daten und Zimmer wählen. Wir antworten mit Verfügbarkeit und Preis.",
             "job": "Sagen Sie uns, was los ist und wo. Wir rufen zurück und vereinbaren den Termin."},
        q_service="Was wünschen Sie?", q_day="Welcher Tag?", q_time="Welche Uhrzeit?", q_you="Ihre Daten", q_people="Wie viele Personen?",
        q_dates="Anreise und Abreise", q_guests="Wie viele Gäste?", q_room="Welches Zimmer?", q_problem="Was brauchen Sie?",
        q_when="Wann?", q_where="Wo?", arrive="Anreise", leave="Abreise", name="Name", phone="Telefon", contact="Telefon oder E-Mail",
        address="Straße und Ort", note="Kurz zum Problem (optional)",
        when=["Dringend, heute", "In den nächsten Tagen", "Wann es passt"],
        submit="Anfrage senden", submit_wa="Anfrage per WhatsApp senden", alt="Lieber per WhatsApp?",
        priv="Wir verwenden Ihre Daten nur, um auf diese Anfrage zu antworten.",
        today="Heute", tomorrow="Morgen", wd=["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"],
        mo=["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"],
        pick="Bitte zuerst den Tag wählen", none="Keine freie Uhrzeit: bitte einen anderen Tag wählen", miss="Dieser Schritt fehlt noch",
        nights="Nächte", night1="Nacht", person1="Person", guest1="Gast", people="Personen", guests="Gäste",
        done="Anfrage gesendet", done_p="Wir bestätigen so bald wie möglich. Ihre Angaben:",
        demo=" (Demo-Website: keine echte Buchung.)", hello="Guten Tag, ich möchte über Ihre Website buchen:"),
    "en": dict(
        title={"appt": "Book online", "table": "Book a table", "room": "Check availability", "job": "Request a visit"},
        sub={"appt": "Pick a service, day and time. We confirm by message.",
             "table": "How many, which day and what time. We confirm by message.",
             "room": "Choose your dates and room. We reply with availability and price.",
             "job": "Tell us what is wrong and where. We call you back to fix a time."},
        q_service="What would you like?", q_day="Which day?", q_time="What time?", q_you="Your details", q_people="How many people?",
        q_dates="Arrival and departure", q_guests="How many guests?", q_room="Which room?", q_problem="What do you need?",
        q_when="When?", q_where="Where?", arrive="Arrival", leave="Departure", name="Name", phone="Phone", contact="Phone or email",
        address="Street and town", note="A few words about the problem (optional)",
        when=["Urgent, today", "In the next few days", "Whenever possible"],
        submit="Send request", submit_wa="Send request on WhatsApp", alt="Prefer WhatsApp?",
        priv="We use your details only to answer this request.",
        today="Today", tomorrow="Tomorrow", wd=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        mo=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        pick="Pick a day first", none="No free time left: try another day", miss="This step is missing",
        nights="nights", night1="night", person1="person", guest1="guest", people="people", guests="guests",
        done="Request sent", done_p="We will confirm as soon as possible. Summary:",
        demo=" (Demo website: not a real booking.)", hello="Hello, I'd like to book from your website:"),
}

RANGE = re.compile(r"(\d{1,2})[:.](\d{2})\s*[–-]\s*(\d{1,2})[:.](\d{2})")
DAYS_IT = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]


def open_ranges(c):
    """Per ogni giorno (lun..dom) la lista di fasce [inizio, fine] in minuti, dagli orari del cliente."""
    rows = {d: h for d, h in c.get("hours", [])}
    if not rows:  # bozze senza orari: lun-sab 9-18
        return [[[540, 1080]]] * 6 + [[]]
    out = []
    for d in DAYS_IT:
        h = rows.get(d, "")
        out.append([[int(a) * 60 + int(b), int(x) * 60 + int(y)] for a, b, x, y in RANGE.findall(h)])
    return out


def e(s):
    return html.escape(str(s or ""), quote=True)


def chips(name, items, required=True):
    return "<div class='chips'>" + "".join(
        f"<label><input type='radio' name='{name}' value='{e(v)}'{' required' if required and i == 0 else ''}>"
        f"<span>{e(v)}{'<small>' + e(p) + '</small>' if p else ''}</span></label>" for i, (v, p) in enumerate(items)) + "</div>"


def fs(n, q, body, key):
    return f"<fieldset data-k='{key}'><legend><span class='n'>{n}</span>{e(q)}</legend>{body}<p class='err'></p></fieldset>"


def booking_html(c, lang, wa_number):
    theme = c.get("theme", "generico")
    kind = KIND.get(theme, "appt")
    T = TXT[lang]
    svc = [(s["name"], s.get("price", "")) for s in c.get("services", [])]
    you = (f"<div class='two'><label>{T['name']}<input name='nome' autocomplete='name' required></label>"
           f"<label>{T['contact'] if kind == 'room' else T['phone']}<input name='tel' "
           f"{'' if kind == 'room' else 'type=tel inputmode=tel '}autocomplete='{'email' if kind == 'room' else 'tel'}' required></label></div>")
    if kind == "appt":
        steps = [fs(1, T["q_service"], chips("cosa", svc[:8]), "cosa"), fs(2, T["q_day"], "<div class='days'></div>", "giorno"),
                 fs(3, T["q_time"], f"<div class='slots'><p class='hint'>{T['pick']}</p></div>", "ora"), fs(4, T["q_you"], you, "nome")]
    elif kind == "table":
        ppl = [(str(i), "") for i in range(1, 9)]
        steps = [fs(1, T["q_people"], chips("persone", ppl), "persone"), fs(2, T["q_day"], "<div class='days'></div>", "giorno"),
                 fs(3, T["q_time"], f"<div class='slots'><p class='hint'>{T['pick']}</p></div>", "ora"), fs(4, T["q_you"], you, "nome")]
    elif kind == "room":
        dates = (f"<div class='two'><label>{T['arrive']}<input type='date' name='arrivo' required></label>"
                 f"<label>{T['leave']}<input type='date' name='partenza' required></label></div>")
        steps = [fs(1, T["q_dates"], dates, "arrivo"), fs(2, T["q_guests"], chips("ospiti", [(str(i), "") for i in range(1, 5)] + [("5+", "")]), "ospiti"),
                 fs(3, T["q_room"], chips("cosa", svc[:6]), "cosa"), fs(4, T["q_you"], you, "nome")]
    else:
        where = (f"<label class='full'>{T['address']}<input name='dove' autocomplete='street-address' required></label>"
                 f"<label class='full'>{T['note']}<input name='nota'></label>")
        steps = [fs(1, T["q_problem"], chips("cosa", svc[:8]), "cosa"), fs(2, T["q_when"], chips("quando", [(w, "") for w in T["when"]]), "quando"),
                 fs(3, T["q_where"], where, "dove"), fs(4, T["q_you"], you, "nome")]
    endpoint = (c.get("booking") or {}).get("endpoint", "")
    demo = not endpoint and (c.get("demo") or c.get("bozza_di"))
    label = T["submit"] if endpoint or demo else T["submit_wa"]
    wa = f"https://wa.me/{re.sub(r'[^0-9]', '', wa_number)}" if wa_number else ""
    js_t = {k: T[k] for k in ("today", "tomorrow", "wd", "mo", "none", "miss", "nights", "people", "guests", "night1", "person1", "guest1", "demo", "hello")}
    alt = f"<a class='btn alt' href='{e(wa)}'>{T['alt']}</a>" if wa else ""
    return f"""<section id="prenota" class="book k-{kind}"><div class="wrap"><div class="bk-in">
<div class="bk-head"><h2>{e(T['title'][kind])}</h2><p>{e(T['sub'][kind])}</p></div>
<form class="bk" data-kind="{kind}" data-h='{e(json.dumps(open_ranges(c)))}' data-t='{e(json.dumps(js_t, ensure_ascii=False))}'
 data-endpoint="{e(endpoint)}" data-demo="{'1' if demo else ''}" data-wa="{e(wa)}" novalidate>
{''.join(steps)}
<div class="sum" aria-live="polite"></div>
<div class="go"><button class="btn fill" type="submit">{e(label)}</button>{alt}</div>
<p class="priv">{e(T['priv'])}</p></form>
<div class="done" hidden tabindex="-1"><div class="tick" aria-hidden="true"></div><h3>{e(T['done'])}</h3><p>{e(T['done_p'])}</p><pre></pre></div>
</div></div></section>"""


BOOKING_JS = r"""<script>(()=>{const f=document.querySelector('form.bk');if(!f)return;
const T=JSON.parse(f.dataset.t),H=JSON.parse(f.dataset.h),K=f.dataset.kind,st=30,P=n=>String(n).padStart(2,'0');
const D=f.querySelector('.days'),S=f.querySelector('.slots'),sum=f.querySelector('.sum');let day=null,time='';
const fmt=d=>T.wd[(d.getDay()+6)%7]+' '+d.getDate()+' '+T.mo[d.getMonth()];
const nowM=()=>{const n=new Date();return n.getHours()*60+n.getMinutes()+60};
const FEST=['1-1','6-1','25-4','1-5','2-6','15-8','1-11','8-12','25-12','26-12'];
function slotsOf(d){if(FEST.includes(d.getDate()+'-'+(d.getMonth()+1)))return[];const wd=(d.getDay()+6)%7,today=d.toDateString()==new Date().toDateString(),out=[];
(H[wd]||[]).forEach(([a,z])=>{for(let m=a;m<=z-(K=='table'?60:st);m+=st)if(!today||m>=nowM())out.push(m)});return out}
function press(box,b){box.querySelectorAll('[aria-pressed]').forEach(x=>x.setAttribute('aria-pressed','false'));b.setAttribute('aria-pressed','true')}
if(D){const n=new Date();for(let k=0;k<14;k++){const d=new Date(n.getFullYear(),n.getMonth(),n.getDate()+k),b=document.createElement('button');
b.type='button';b.setAttribute('aria-pressed','false');b.disabled=!slotsOf(d).length;
b.innerHTML='<small>'+(k==0?T.today:k==1?T.tomorrow:T.wd[(d.getDay()+6)%7])+'</small><b>'+d.getDate()+'</b><small>'+T.mo[d.getMonth()]+'</small>';
b.onclick=()=>{press(D,b);day=d;time='';drawSlots();upd()};D.append(b)}}
function drawSlots(){S.innerHTML='';const s=slotsOf(day);if(!s.length){S.innerHTML='<p class=hint>'+T.none+'</p>';return}
s.forEach(m=>{const b=document.createElement('button');b.type='button';b.setAttribute('aria-pressed','false');b.textContent=Math.floor(m/60)+':'+P(m%60);
b.onclick=()=>{press(S,b);time=b.textContent;upd()};S.append(b)})}
const v=n=>{const x=f.querySelector('[name='+n+']:checked')||f.querySelector('[name='+n+']:not([type=radio])');return x?x.value.trim():''};
const iso=s=>{const [y,m,d]=s.split('-');return new Date(+y,m-1,+d)};
const ar=f.querySelector('[name=arrivo]'),pa=f.querySelector('[name=partenza]');
if(ar){const t=new Date(),i=d=>d.getFullYear()+'-'+P(d.getMonth()+1)+'-'+P(d.getDate());ar.min=i(t);pa.min=i(new Date(t.getTime()+864e5));
ar.onchange=()=>{if(ar.value){const n=new Date(iso(ar.value).getTime()+864e5);pa.min=i(n);if(!pa.value||pa.value<=ar.value)pa.value=i(n)}upd()}}
function lines(){const L=[];
if(K=='appt'){v('cosa')&&L.push(v('cosa'));day&&L.push(fmt(day)+(time?', '+time:''))}
if(K=='table'){v('persone')&&L.push(v('persone')+' '+(v('persone')=='1'?T.person1:T.people));day&&L.push(fmt(day)+(time?', '+time:''))}
if(K=='room'){if(v('arrivo')&&v('partenza')){const a=iso(v('arrivo')),b=iso(v('partenza')),n=Math.round((b-a)/864e5);L.push(fmt(a)+' – '+fmt(b)+(n>0?' ('+n+' '+(n==1?T.night1:T.nights)+')':''))}
v('ospiti')&&L.push(v('ospiti')+' '+(v('ospiti')=='1'?T.guest1:T.guests));v('cosa')&&L.push(v('cosa'))}
if(K=='job'){v('cosa')&&L.push(v('cosa'));v('quando')&&L.push(v('quando'));v('dove')&&L.push(v('dove'));v('nota')&&L.push(v('nota'))}
v('nome')&&L.push(v('nome')+(v('tel')?', '+v('tel'):''));return L}
function upd(){const L=lines();sum.textContent=L.join('  ·  ');sum.classList.toggle('on',L.length>0);
f.querySelectorAll('fieldset.miss').forEach(x=>{if(ok(x))x.classList.remove('miss')})}
function ok(x){const k=x.dataset.k;if(k=='giorno')return!!day;if(k=='ora')return!!time;if(k=='arrivo')return!!(v('arrivo')&&v('partenza')&&v('partenza')>v('arrivo'));
if(k=='nome')return!!(v('nome')&&v('tel'));return!!v(k)}
f.addEventListener('change',upd);f.addEventListener('input',upd);
const msg=()=>T.hello+'\n'+lines().join('\n');
const alt=f.querySelector('.alt');if(alt)alt.onclick=()=>{alt.href=f.dataset.wa+'?text='+encodeURIComponent(msg())};
f.onsubmit=ev=>{ev.preventDefault();let first=null;f.querySelectorAll('fieldset').forEach(x=>{const g=ok(x);x.classList.toggle('miss',!g);x.querySelector('.err').textContent=g?'':T.miss;if(!g&&!first)first=x});
if(first){first.scrollIntoView({block:'center',behavior:'smooth'});return}
const done=()=>{const d=f.nextElementSibling;d.querySelector('pre').textContent=lines().join('\n')+(f.dataset.demo?'\n'+T.demo.trim():'');f.hidden=true;d.hidden=false;d.focus()};
if(f.dataset.endpoint){const b=new URLSearchParams({richiesta:msg(),tipo:K});fetch(f.dataset.endpoint,{method:'POST',mode:'no-cors',body:b}).finally(done)}
else if(f.dataset.demo)done();else location.href=f.dataset.wa+'?text='+encodeURIComponent(msg())}})()</script>"""

BOOKING_CSS = """
.book{background:var(--bk-bg,var(--soft))}
.bk-in{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.4fr);gap:40px;align-items:start}
.bk-head p{opacity:.78;max-width:36ch;margin:0}
@media(max-width:860px){.bk-in{grid-template-columns:1fr;gap:18px}}
.bk,.done{background:var(--card,var(--bg));color:var(--ink);border-radius:var(--r,20px);padding:clamp(18px,3vw,30px);
box-shadow:0 1px 0 color-mix(in srgb,var(--ink) 8%,transparent),0 20px 50px -20px color-mix(in srgb,var(--ink) 30%,transparent)}
.bk fieldset{border:0;margin:0 0 22px;padding:0;min-width:0}
.bk legend{font-weight:700;font-size:17px;display:flex;align-items:center;gap:10px;margin-bottom:12px;padding:0}
.bk legend .n{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--main);color:var(--on);font-size:14px;flex:none}
.bk fieldset.miss legend .n{background:#c62828;color:#fff}
.bk .err{color:#c62828;font-size:14px;margin:6px 0 0;min-height:0}
.bk .err:empty{display:none}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chips label{position:relative}
.chips input{position:absolute;opacity:0;inset:0;margin:0;cursor:pointer}
.chips span{display:inline-flex;align-items:baseline;gap:8px;min-height:44px;padding:10px 16px;border-radius:var(--chip-r,999px);
border:1.5px solid color-mix(in srgb,var(--ink) 18%,transparent);font-weight:600;font-size:15px;cursor:pointer;transition:background .15s,border-color .15s,color .15s}
.chips small{font-weight:700;opacity:.7}
.chips input:checked+span{background:var(--main);border-color:var(--main);color:var(--on)}
.chips input:focus-visible+span{outline:3px solid var(--acc);outline-offset:2px}
.days{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x proximity;padding:2px 2px 8px;margin:0 -2px;scrollbar-width:thin}
.days button,.slots button{font:inherit;color:inherit;background:none;cursor:pointer;border:1.5px solid color-mix(in srgb,var(--ink) 18%,transparent);transition:background .15s,border-color .15s,color .15s}
.days button{flex:0 0 64px;display:grid;justify-items:center;gap:0;padding:8px 4px;border-radius:var(--chip-r2,16px);scroll-snap-align:start;line-height:1.2}
.days b{font-size:22px;font-family:var(--head)}
.days small{font-size:12px;opacity:.75}
.days button:disabled{opacity:.3;cursor:not-allowed;text-decoration:line-through}
.slots{display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:8px}
.slots button{min-height:44px;border-radius:var(--chip-r2,12px);font-weight:700;font-variant-numeric:tabular-nums}
.days button[aria-pressed=true],.slots button[aria-pressed=true]{background:var(--main);border-color:var(--main);color:var(--on)}
.hint{grid-column:1/-1;opacity:.6;margin:0;font-size:15px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:520px){.two{grid-template-columns:1fr}}
.two label,.bk label.full{display:grid;gap:6px;font-size:14px;font-weight:600}
.bk label.full{margin-bottom:12px}
.bk input:not([type=radio]){font:inherit;font-size:16px;color:inherit;width:100%;min-height:48px;padding:10px 14px;border-radius:var(--chip-r2,12px);
border:1.5px solid color-mix(in srgb,var(--ink) 20%,transparent);background:color-mix(in srgb,var(--bg) 70%,transparent)}
.bk input:focus-visible{outline:3px solid var(--acc);outline-offset:1px}
.sum{display:none;padding:12px 14px;border-radius:var(--chip-r2,12px);background:color-mix(in srgb,var(--main) 9%,transparent);font-weight:600;font-size:15px;margin-bottom:16px}
.sum.on{display:block}
.go{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.go .btn{border-radius:var(--btn-r,999px)}
.go .btn.fill{font:inherit;font-weight:700;cursor:pointer}
.go .alt{border-width:1.5px;font-size:15px}
.priv{font-size:13px;opacity:.6;margin:14px 0 0}
.done{text-align:center}
.done pre{font:inherit;white-space:pre-wrap;font-weight:600;background:color-mix(in srgb,var(--main) 9%,transparent);border-radius:12px;padding:14px;text-align:left}
.tick{width:64px;height:64px;border-radius:50%;background:var(--main);margin:0 auto 12px;position:relative}
.tick::after{content:"";position:absolute;left:23px;top:14px;width:14px;height:26px;border:solid var(--on);border-width:0 4px 4px 0;rotate:45deg}
@media(prefers-reduced-motion:no-preference){.tick{animation:pop .5s cubic-bezier(.2,1.4,.4,1) both}}
@keyframes pop{from{scale:.3;opacity:0}}
"""


def wa_link(number, text):
    return f"https://wa.me/{re.sub(r'[^0-9]', '', number)}?text={urllib.parse.quote(text)}"
