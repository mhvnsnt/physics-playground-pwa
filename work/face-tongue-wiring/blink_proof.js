// blink_proof.js — local blink calibration + proof capture (staged only).
// Own code. Loads blink-demo.html ONCE per model (30 MB GLBs parse slowly
// in headless Chromium), then sweeps lid-rotation axis/sign WITHOUT reload
// via window.__blinkSet/__blinkHold, screenshotting open + held-closed
// states per combo. Phone-sized 390x844, SwiftShader flags (this VM's
// Chromium reports WebGL NONE without them).
//   node blink_proof.js --model qhala   (qhala|adri|kiriko)
// Outputs: ~/workspace/face-tongue-wiring/proof-blink/<model>/
import { chromium } from 'playwright';
import fs from 'node:fs';
import { spawn } from 'node:child_process';

const argv = process.argv.slice(2);
const opt = (name, dflt) => { const i = argv.indexOf('--' + name); return i >= 0 && argv[i + 1] ? argv[i + 1] : dflt; };
const model = opt('model', 'qhala');
// --only x,-1 : capture just one combo (resumable: a tab crash then
// loses one combo, not the whole sweep). Without --only, all 6 combos.
// Combos whose two PNGs already exist are skipped.
const onlyRaw = opt('only', null);
const only = onlyRaw ? { axis: onlyRaw.split(',')[0], sign: Number(onlyRaw.split(',')[1]) } : null;
// --angle 1.0 --tag _a10 : run a combo at a non-default lid angle;
// files get the tag suffix so they never overwrite the 0.5 rad shots.
const angle = opt('angle', '0.5');
const tag = opt('tag', '');
const combos = only ? [[only.axis, only.sign]] : ['x', 'y', 'z'].flatMap((a) => [[a, -1], [a, 1]]);
const OUT = `/home/hatch/workspace/face-tongue-wiring/proof-blink/${model}`;
fs.mkdirSync(OUT, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
const log = (step, ok, detail) => { results.push({ step, ok, detail }); console.log(`${ok ? 'PASS' : 'FAIL'} ${step} :: ${detail}`); };

async function portUp() {
  try { const r = await fetch('http://localhost:8901/index.html'); return r.ok; } catch { return false; }
}
async function main() {
  let server = null;
  if (!(await portUp())) {
    server = spawn('python3', ['-m', 'http.server', '8901'], { cwd: '/home/hatch/workspace/integrated-rebuild', stdio: 'ignore' });
    await sleep(2000);
  }
  log('server', await portUp(), 'localhost:8901 serves index.html');
  const browser = await chromium.launch({ headless: true, args: [
    '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
    '--no-sandbox', '--disable-dev-shm-usage', '--disable-extensions'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('PAGEEXC:', String(e).slice(0, 200)));
  page.on('console', (m) => { if (m.type() === 'error') console.log('PAGE-ERR:', m.text().slice(0, 200)); });
  // freeze=1: idle clip frozen at bind pose, so open vs held-closed
  // screenshots differ ONLY by the lid delta (no idle head-motion
  // confounding the pixel comparison).
  await page.goto(`http://localhost:8901/blink-demo.html?model=${model}&freeze=1&angle=${angle}`, { waitUntil: 'domcontentloaded', timeout: 300000 });
  // Long load budget: headless GLB parse of the 30 MB Qhala file stalled
  // at 120 s in an earlier job; Adri's 81 MB file needs up to 30 min
  // under sibling load. Wait for __blinkReady.
  let ready = false;
  for (let i = 0; i < 300 && !ready; i++) {
    await sleep(6000);
    ready = await page.evaluate(() => !!window.__blinkReady).catch(() => false);
    if (i % 10 === 9) console.log(`  waiting for model… ${(i + 1) * 6}s`);
  }
  const st = await page.evaluate(() => window.__blinkState).catch(() => null);
  log('model-load', ready, `ready=${ready} state=${JSON.stringify(st)}`);
  if (!ready) { await browser.close(); if (server) server.kill(); fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 1)); return; }
  // Poll the status line until a frame with the requested blink value
  // has actually rendered — a fixed sleep is untrustworthy at headless
  // SwiftShader frame rates (a "closed" shot can otherwise capture a
  // stale open frame). Budget 5 min per shot.
  const waitValue = async (want) => {
    for (let i = 0; i < 50; i++) {
      const st = await page.evaluate(() => document.getElementById('status')?.textContent).catch(() => '');
      if (st.includes(`value=${want}`)) return true;
      await sleep(6000);
    }
    return false;
  };
  // Screenshot with retries: headless screenshot capture itself can
  // stall past 120 s on the heavy models (fonts-loaded hang); retry
  // up to 3 times at a 300 s timeout before giving up on a shot.
  const shot = async (path) => {
    for (let t = 0; t < 3; t++) {
      try { await page.screenshot({ timeout: 300000, path }); return true; }
      catch (e) { console.log(`  shot retry ${t + 1} for ${path}: ${String(e).slice(0, 120)}`); }
    }
    return false;
  };
  for (const [axis, sign] of combos) {
    const openP = `${OUT}/${model}_axis${axis}_sign${sign}${tag}_open.png`;
    const closedP = `${OUT}/${model}_axis${axis}_sign${sign}${tag}_closed.png`;
    if (fs.existsSync(openP) && fs.existsSync(closedP)) { log(`capture-${axis}-${sign}`, true, 'skipped, both shots already exist'); continue; }
    await page.evaluate(([a, s]) => window.__blinkSet(a, s), [axis, sign]);
    await page.evaluate(() => window.__blinkHold(false));
    const okOpen = await waitValue('0.00');
    const shotOpen = await shot(openP);
    await page.evaluate(() => window.__blinkHold(true));
    const okClosed = await waitValue('1.00');
    const shotClosed = await shot(closedP);
    log(`capture-${axis}-${sign}`, shotOpen && shotClosed, `open + held-closed screenshots saved (value-rendered open=${okOpen} closed=${okClosed} shotOpen=${shotOpen} shotClosed=${shotClosed})`);
  }
  await browser.close();
  if (server) server.kill();
  fs.writeFileSync(`${OUT}/results.json`, JSON.stringify(results, null, 1));
  console.log('DONE', model);
}
main().catch((e) => { console.error('FATAL', e); process.exit(1); });
