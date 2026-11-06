// One-off: rotate the eyes to +/-60 deg and screenshot, to measure how
// much of a bone rotation reaches the visible iris (skin-weight check).
import { createRequire } from 'node:module';
const require = createRequire('/home/hatch/workspace/integrated-rebuild/tools/capture/package.json');
const { chromium } = require('playwright');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const out = '/home/hatch/workspace/lifelike-stack/stage2-procedural-life/proof/adri-calib3';
const browser = await chromium.launch({ headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--disable-dev-shm-usage'] });
const page = await (await browser.newContext({ viewport: { width: 390, height: 700 } })).newPage();
await page.goto('http://localhost:8901/stage2-demo.html?model=adri&view=face&seed=1234&lust=0', { waitUntil: 'domcontentloaded', timeout: 120000 });
let ready = false;
for (let i = 0; i < 150 && !ready; i++) { await sleep(6000); ready = await page.evaluate(() => !!window.__stage2Ready).catch(() => false); }
console.log('ready:', ready);
for (const [name, yaw, pitch] of [['yaw-plus60', 60, 0], ['yaw-minus60', -60, 0], ['pitch-plus30', 0, 30], ['pitch-minus30', 0, -30]]) {
  await page.evaluate(([y, p]) => window.__stage2.setGaze(y, p), [yaw, pitch]);
  await sleep(900);
  await page.screenshot({ path: `${out}/${name}.png` });
  console.log(name, 'done');
}
await browser.close();
