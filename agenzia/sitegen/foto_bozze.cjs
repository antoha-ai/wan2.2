// Foto per WhatsApp delle bozze: primo schermo e pagina intera, telefono 390 px a risoluzione doppia.
// Uso: node foto_bozze.cjs bz-slug1 bz-slug2 ...   ->   ../dist/shots/<slug>-telefono.jpg, <slug>-completo.jpg
const { chromium } = require('playwright');
const path = require('node:path');
const dist = path.join(__dirname, '..', 'dist');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, reducedMotion: 'reduce' });
  const problems = []; p.on('pageerror', e => problems.push(e.message));
  for (const s of process.argv.slice(2)) {
    const fs = require('node:fs');
    for (const f of ['index.html', 'index-de.html', 'index-it.html'].filter(f => fs.existsSync(path.join(dist, s, f)))) {
      await p.goto('file://' + path.join(dist, s, f)); await p.waitForTimeout(300);
      const w = await p.evaluate(() => document.documentElement.scrollWidth);
      if (w > 390) problems.push(`${s}/${f}: pagina più larga dello schermo (${w}px)`);
    }
    await p.goto('file://' + path.join(dist, s, 'index.html')); await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(dist, 'shots', `${s}-telefono.jpg`), type: 'jpeg', quality: 85 });
    await p.evaluate(() => { const bar = document.querySelector('.bar'); if (bar) bar.style.display = 'none'; });
    await p.screenshot({ path: path.join(dist, 'shots', `${s}-completo.jpg`), type: 'jpeg', quality: 80, fullPage: true });
    console.log('  foto', s);
  }
  console.log(problems.length ? 'PROBLEMI: ' + problems.join(' | ') : 'nessun problema');
  await b.close();
})();
