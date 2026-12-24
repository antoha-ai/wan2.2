// Immagine d'esempio per le email ai locali: menu IT, menu DE (telefono) e cartoncino QR, affiancati.
// Uso: node esempio_menu.cjs  ->  ../dist/shots/esempio-menu-qr.jpg  (usa la demo inventata pizzeria-il-larice)
const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs');
const d = path.join(__dirname, '..', 'dist', 'pizzeria-il-larice');
const out = path.join(__dirname, '..', 'dist', 'shots', 'esempio-menu-qr.jpg');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 390, height: 780 }, deviceScaleFactor: 2 });
  const shot = async (f, sel) => { await p.goto('file://' + path.join(d, f)); await p.waitForTimeout(300); return (await (sel ? p.locator(sel).first() : p).screenshot()).toString('base64'); };
  const it = await shot('menu.html'), de = await shot('menu-de.html');
  await p.setViewportSize({ width: 600, height: 780 });
  const card = await shot('tavolo.html', '.card');
  const img = s => `<img src="data:image/png;base64,${s}">`;
  await p.setViewportSize({ width: 1380, height: 880 });
  await p.setContent(`<style>body{margin:0;background:#efe9e1;font:600 22px system-ui;color:#333;display:flex;gap:30px;padding:30px 30px 20px;align-items:flex-start}
    figure{margin:0;text-align:center}img{width:100%;border-radius:22px;box-shadow:0 6px 24px #0003;display:block;margin-bottom:12px}
    .ph{width:390px}.cd{width:400px;margin-top:60px}</style>
    <figure class="ph">${img(it)}Italiano</figure><figure class="ph">${img(de)}Deutsch</figure><figure class="cd">${img(card)}QR sul tavolo</figure>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: out, type: 'jpeg', quality: 82, fullPage: true });
  console.log('ok', out, fs.statSync(out).size);
  await b.close();
})();
