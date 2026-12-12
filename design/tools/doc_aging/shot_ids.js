// Снимок отдельных элементов вёрстки по id: node shot_ids.js <html> <папка> <scale> <id…>
const path = require('path'), fs = require('fs');
const rel = 'game/node_modules/.pnpm/playwright@1.65.0/node_modules/playwright';
const root = ['../../..', '../../../../../..'].map(r => path.resolve(__dirname, r, rel)).find(fs.existsSync);
const { chromium } = require(root);
(async () => {
  const [html, out, scale, ...ids] = process.argv.slice(2);
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1100, height: 2000 }, deviceScaleFactor: +scale });
  await p.goto('file:///' + path.resolve(html).replace(/\\/g, '/')); await p.evaluate(() => document.fonts.ready);
  for (const id of ids) await p.locator('#' + id).screenshot({ path: path.join(out, id + '.png') });
  await b.close();
})();
