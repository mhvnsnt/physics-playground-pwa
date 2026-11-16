// Stage 2 proof capture (staged diagnostic). Records stage2-demo.html
// with Playwright video, dumps the layer's own event log + measured
// rates, and (in --calib mode) takes face close-ups at known gaze
// angles + a blink hold, so lid/eye/head rotation SIGNS are settled
// from pixels, never guessed.
//   node stage2-capture.mjs --model adri --view full --seconds 25 --out ./proof/adri-full
//   node stage2-capture.mjs --model adri --view face --seconds 20 --out ./proof/adri-face
//   node stage2-capture.mjs --model adri --view face --calib --out ./proof/adri-calib
// Assumes the lab server is already running on http://localhost:8901.
import { createRequire } from 'node:module';
const require = createRequire('/home/hatch/workspace/integrated-rebuild/tools/capture/package.json');
const { chromium } = require('playwright');
import fs from 'node:fs';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 && argv[i + 1] ? argv[i + 1] : d; };
const has = (n) => argv.includes('--' + n);
const model = opt('model', 'adri');
const view = opt('view', 'full');
const seconds = Number(opt('seconds', '25'));
const outDir = opt('out', `/home/hatch/workspace/lifelike-stack/stage2-procedural-life/proof/${model}-${view}`);
const seed = opt('seed', '1234');
const lust = opt('lust', '0');
const calib = has('calib');
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage', '--disable-extensions'] });
const context = await browser.newContext({
  viewport: { width: 390, height: 700 }, isMobile: true, hasTouch: true,
  recordVideo: calib ? undefined : { dir: outDir, size: { width: 390, height: 700 } },
});
const page = await context.newPage();
page.on('pageerror', (e) => console.log('[pageerror]', String(e).slice(0, 300)));
page.on('console', (m) => { if (m.type() === 'error') console.log('[page error]', m.text().slice(0, 300)); });
await page.goto(`http://localhost:8901/stage2-demo.html?model=${model}&view=${view}&seed=${seed}&lust=${lust}`, { waitUntil: 'domcontentloaded', timeout: 120000 });
let ready = false;
for (let i = 0; i < 150; i++) {
  await sleep(6000);
  ready = await page.evaluate(() => !!window.__stage2Ready).catch(() => false);
  if (ready) break;
  if (i % 10 === 9) console.log(`[${(i + 1) * 6}s] still loading ${model}…`);
}
console.log('ready:', ready);
if (!ready) { await browser.close(); process.exit(2); }
const info = await page.evaluate(() => ({
  model: window.__stage2.model, clip: window.__stage2.clip,
  resolved: window.__stage2.resolved, missing: window.__stage2.missing,
}));
console.log('INFO:', JSON.stringify(info));
fs.writeFileSync(`${outDir}/info.json`, JSON.stringify(info, null, 1));

if (calib) {
  // Face calibration: gaze targets + blink hold, 2 shots each (a blink
  // lasts ~0.18 s, so two shots 0.5 s apart rarely both catch one).
  const shots = [
    ['gaze-0', () => page.evaluate(() => { window.__stage2.clearGaze(); window.__stage2.blinkHold(false); })],
    ['gaze-yaw-plus20', () => page.evaluate(() => window.__stage2.setGaze(20, 0))],
    ['gaze-yaw-minus20', () => page.evaluate(() => window.__stage2.setGaze(-20, 0))],
    ['gaze-pitch-plus15', () => page.evaluate(() => window.__stage2.setGaze(0, 15))],
    ['gaze-pitch-minus15', () => page.evaluate(() => window.__stage2.setGaze(0, -15))],
    ['blink-hold', () => page.evaluate(() => { window.__stage2.clearGaze(); window.__stage2.blinkHold(true); })],
    ['blink-open', () => page.evaluate(() => window.__stage2.blinkHold(false))],
  ];
  for (const [name, set] of shots) {
    await set();
    await sleep(900); // let the saccade (<=50 ms) + head lag (~0.3 s) settle
    const eye = await page.evaluate(() => window.__stage2.eyeState());
    await page.screenshot({ path: `${outDir}/${name}.png` });
    await sleep(500);
    await page.screenshot({ path: `${outDir}/${name}-b.png` });
    console.log(name, JSON.stringify(eye));
  }
  await page.evaluate(() => window.__stage2.blinkHold(false));
  fs.writeFileSync(`${outDir}/calib-done.txt`, 'calibration shots saved\n');
  await context.close(); await browser.close();
  process.exit(0);
}

// Live run: sample chest height + breath phase at ~10 Hz while the
// video records, so chest rise is MEASURED against the breath cycle,
// not eyeballed. Then dump the event log + rates.
const samples = [];
const t0 = Date.now();
const sampleTimer = setInterval(async () => {
  try {
    const s = await page.evaluate(() => {
      const d = window.__stage2 && window.__stage2.state ? null : null;
      const layer = window.__stage2;
      return { chestY: layer.chestY ? layer.chestY() : null, eye: layer.eyeState ? layer.eyeState() : null };
    });
    samples.push({ t: (Date.now() - t0) / 1000, ...s });
  } catch (e) { /* page busy; skip a sample */ }
}, 100);
await sleep(seconds * 1000);
clearInterval(sampleTimer);
const log = await page.evaluate(() => ({
  rates60: window.__stage2.rates(60),
  ratesAll: window.__stage2.rates(3600),
  state: window.__stage2.state(),
  events: window.__stage2.events(),
}));
fs.writeFileSync(`${outDir}/log.json`, JSON.stringify({ samples, ...log }, null, 1));
console.log('RATES(60s):', JSON.stringify(log.rates60));
console.log('RATES(all):', JSON.stringify(log.ratesAll));
console.log('STATE:', JSON.stringify(log.state));
console.log('EVENTS:', log.events.length);
await page.screenshot({ path: `${outDir}/end.png` });
await context.close();
await browser.close();
const files = fs.readdirSync(outDir).filter((f) => f.endsWith('.webm'));
console.log('VIDEO:', files);
