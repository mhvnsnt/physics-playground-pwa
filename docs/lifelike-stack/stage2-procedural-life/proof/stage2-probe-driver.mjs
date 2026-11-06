// Stage 2 bone probe driver (staged diagnostic). Loads stage2-probe.html
// for one model and dumps the LOADED bone names (three.js names as the
// runtime sees them — dots may be stripped), the skinned-skeleton bones,
// meshes/morphs and clips to a JSON file. Long poll: an 85 MB GLB can
// take many minutes to parse under SwiftShader.
import { createRequire } from 'node:module';
const require = createRequire('/home/hatch/workspace/integrated-rebuild/tools/capture/package.json');
const { chromium } = require('playwright');
import fs from 'node:fs';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const model = process.argv[2] || 'adri';
const outPath = process.argv[3] || `/home/hatch/workspace/lifelike-stack/stage2-procedural-life/proof/probe-${model}.json`;
const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-extensions'] });
const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
page.on('console', (m) => { if (m.type() === 'error') console.log('[page error]', m.text().slice(0, 300)); });
page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
await page.goto(`http://localhost:8901/tools/capture/stage2-probe.html?model=${model}`, { waitUntil: 'domcontentloaded', timeout: 120000 });
let ready = false;
for (let i = 0; i < 150; i++) { // up to 15 min
  await sleep(6000);
  ready = await page.evaluate(() => window.__probe2 && window.__probe2.ready).catch(() => false);
  if (ready) break;
  if (i % 10 === 9) console.log(`[${(i + 1) * 6}s] still loading ${model}…`);
}
const inv = await page.evaluate(() => window.__probe2).catch(() => null);
console.log('ready:', ready, 'error:', inv && inv.error);
if (inv) fs.writeFileSync(outPath, JSON.stringify(inv, null, 1));
await browser.close();
process.exit(ready ? 0 : 2);
