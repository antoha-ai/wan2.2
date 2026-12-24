// Foto della prenotazione online (già compilata a metà), da affiancare alla prima pagina nell'email.
// Uso: node foto_prenota.cjs bz-slug ...  ->  ../dist/shots/<slug>-prenota.jpg
const { chromium } = require('playwright');
const path = require('node:path');
const dist = path.join(__dirname, '..', 'dist');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, reducedMotion: 'reduce', locale: 'it-IT' });
  for (const s of process.argv.slice(2)) {
    await p.goto('file://' + path.join(dist, s, 'index.html'));
    const ok = await p.evaluate(() => {
      const f = document.querySelector('form.bk'); if (!f) return false;
      const r = f.querySelector('input[type=radio]'); if (r) r.click();
      const d = [...f.querySelectorAll('.days button:not(:disabled)')][1]; if (d) d.click();
      const t = [...f.querySelectorAll('.slots button')][2]; if (t) t.click();
      document.querySelector('.bar').style.display = 'none';
      document.querySelector('#prenota').scrollIntoView(); window.scrollBy(0, -8); return true;
    });
    if (!ok) { console.log('  nessuna prenotazione', s); continue; }
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(dist, 'shots', `${s}-prenota.jpg`), type: 'jpeg', quality: 85 });
    console.log('  foto', s);
  }
  await b.close();
})();
