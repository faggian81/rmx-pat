// Anteprime PNG del modello 3D: docs/img/effettiera-3d.png e effettiera-3d-aperta.png
// Uso: node tools/panel_3d_render.js   (serve Playwright con Chromium)
// Senza accesso ai CDN: THREE_DIR=<cartella del pacchetto npm three@0.128.0> node tools/panel_3d_render.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const page3d = path.join(root, 'docs/3d/effettiera-3d.html');
const local = process.env.THREE_DIR;

(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 2 });
  if (local) {
    await page.route('**/three.min.js', r => r.fulfill({ body: fs.readFileSync(path.join(local, 'build/three.min.js')), contentType: 'text/javascript' }));
    await page.route('**/OrbitControls.js', r => r.fulfill({ body: fs.readFileSync(path.join(local, 'examples/js/controls/OrbitControls.js')), contentType: 'text/javascript' }));
  }
  page.on('pageerror', e => console.error('errore nella pagina:', e.message));
  const html = fs.readFileSync(page3d, 'utf8');
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"></head><body>${html}</body></html>`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  const shot = async (name) => {
    const el = await page.$('#view');
    await el.screenshot({ path: path.join(root, 'docs/img', name) });
    console.log('scritto docs/img/' + name);
  };
  await shot('effettiera-3d.png');
  await page.click('#t-open');
  await page.waitForTimeout(2500);
  await shot('effettiera-3d-aperta.png');
  await page.click('#t-open');
  await page.click('#v-rear');
  await page.waitForTimeout(2500);
  await shot('effettiera-3d-retro.png');
  await browser.close();
})();
