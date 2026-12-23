// Screenshot "da telefono" di ogni sito in dist/, per la landing e per i messaggi ai clienti.
// Uso: node shots.cjs            (tutti)   |   node shots.cjs slug1 slug2
// Se playwright non è nel progetto: NODE_PATH=$(npm root -g) node shots.cjs
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');

const dist = path.join(__dirname, '..', 'dist');
const args = process.argv.slice(2);
const slugs = args.length ? args : fs.readdirSync(dist).filter(d => fs.existsSync(path.join(dist, d, 'index.html')));
fs.mkdirSync(path.join(dist, 'shots'), { recursive: true });

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 800 }, deviceScaleFactor: 1, reducedMotion: 'reduce' });
  for (const s of slugs) {
    await page.goto('file://' + path.join(dist, s, 'index.html'));
    await page.waitForTimeout(300);
    await page.screenshot({ path: path.join(dist, 'shots', `${s}.jpg`), type: 'jpeg', quality: 82 });
    console.log('  shot', s);
  }
  await browser.close();
})();
