// Converte le SVG generate da tools/panel.py in PNG (anteprime) e PDF 1:1 (dime).
// Uso: node tools/panel_render.js   (serve Playwright con Chromium)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const png = ['docs/img/pannello-superiore.svg', 'docs/img/pannello-posteriore.svg'];
// ogni dima è fatta di più fogli: dima-xxx-1.svg, dima-xxx-2.svg -> dima-xxx.pdf
const pdf = {
  'fab/pannello/dima-superiore.pdf': { files: ['fab/pannello/dima-superiore-1.svg', 'fab/pannello/dima-superiore-2.svg'], w: 210, h: 297 },
  'fab/pannello/dima-posteriore.pdf': { files: ['fab/pannello/dima-posteriore-1.svg', 'fab/pannello/dima-posteriore-2.svg'], w: 297, h: 210 },
};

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
  for (const [out, d] of Object.entries(pdf)) {
    const body = d.files.map(f => `<div style="page-break-after:always;line-height:0">${fs.readFileSync(path.join(root, f), 'utf8')}</div>`).join('');
    await page.setContent(`<html><head><style>@page{size:${d.w}mm ${d.h}mm;margin:0}body{margin:0}</style></head><body>${body}</body></html>`);
    await page.pdf({ path: path.join(root, out), width: `${d.w}mm`, height: `${d.h}mm`, printBackground: true, preferCSSPageSize: true });
    console.log('scritto', out);
  }
  await browser.close();
})();
