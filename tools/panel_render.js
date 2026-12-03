// Converte le SVG generate da tools/panel.py in PNG (anteprime) e PDF 1:1 (dime).
// Uso: node tools/panel_render.js   (serve Playwright con Chromium)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const png = ['docs/img/pannello-superiore.svg', 'docs/img/pannello-posteriore.svg'];
const pdf = ['fab/pannello/dima-superiore.svg', 'fab/pannello/dima-posteriore.svg'];

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  for (const f of png) {
    const svg = fs.readFileSync(path.join(root, f), 'utf8');
    await page.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    const el = await page.$('svg');
    await el.screenshot({ path: path.join(root, f.replace(/\.svg$/, '.png')) });
    console.log('scritto', f.replace(/\.svg$/, '.png'));
  }
  for (const f of pdf) {
    const svg = fs.readFileSync(path.join(root, f), 'utf8');
    await page.setContent(`<html><head><style>@page{size:297mm 210mm;margin:0}body{margin:0}</style></head><body>${svg}</body></html>`);
    const out = path.join(root, f.replace(/\.svg$/, '.pdf'));
    await page.pdf({ path: out, width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
    console.log('scritto', path.relative(root, out));
  }
  await browser.close();
})();
