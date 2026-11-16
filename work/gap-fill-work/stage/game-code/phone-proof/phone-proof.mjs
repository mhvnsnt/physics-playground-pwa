// Phone-sized proof — STAGED, NOT RUN HERE. A generic subagent has no
// live browser, so this script is for the parent's headed browser job.
// It proves phone size + fresh service worker + glass overlay, and it
// FAILS (non-zero exit) instead of claiming a pass it did not see.
//
// Usage (parent browser job only):
//   node phone-proof.mjs <BASE_URL> [Pixel 7|iPhone 14|Galaxy S22] [outDir]
// BASE_URL is the deploy to check, passed in by the parent — it is NOT
// baked into this script, and no live link is printed by this script.
// Requires: npm i -D playwright   (then: npx playwright install chromium)
//
// What counts as proof (all of these, not a claim):
//   1. phone-proof.json with every check "pass" AND the screenshot files
//      below, taken at a phone viewport in a FRESH browser context.
//   2. A screenshot/video on Jay's real phone showing the same screens.
//   A desktop-width screenshot is NOT phone proof, and a screenshot
//   alone without the sw.js cache-name check is NOT freshness proof.
import { chromium, devices } from 'playwright';
import { writeFileSync, mkdirSync } from 'node:fs';

const base = process.argv[2];
const deviceName = process.argv[3] || 'Pixel 7';
const outDir = process.argv[4] || './phone-proof-out';
if (!base) { console.error('Usage: node phone-proof.mjs <BASE_URL> [device] [outDir]'); process.exit(2); }
mkdirSync(outDir, { recursive: true });
const device = devices[deviceName];
if (!device) { console.error('Unknown device:', deviceName, '| known examples: Pixel 7, iPhone 14, Galaxy S22'); process.exit(2); }

const checks = [];
function check(name, ok, extra = '') { checks.push({ name, ok, extra }); console.log((ok ? 'PASS' : 'FAIL') + ': ' + name, extra); }

const browser = await chromium.launch({ headless: false });
try {
  // FRESH context = no carried-over service worker, cookies or storage.
  // This is the "true cache clear" the desktop-width v53 check lacked:
  // a fresh context has never registered the old v47/v52 worker.
  const ctx = await browser.newContext({ ...device });
  const page = await ctx.newPage();
  check('phone viewport is phone-sized (width <= 500)', (device.viewport.width || 999) <= 500, String(device.viewport.width) + 'x' + device.viewport.height);
  check('touch enabled', device.hasTouch === true);

  // Freshness first: read sw.js as the browser would, and read its cache name.
  const swRes = await page.goto(base.replace(/\/$/, '') + '/sw.js');
  const swText = await page.evaluate(() => document.body.innerText);
  const m = swText.match(/physics-playground-v(\d+)/);
  check('sw.js served (HTTP 200)', swRes && swRes.status() === 200, String(swRes && swRes.status()));
  check('sw.js cache name present in served text', !!m, m ? m[0] : 'no cache name found');
  console.log('SERVED CACHE:', m ? m[0] : '(unknown — do NOT claim a version)');

  await page.goto(base, { waitUntil: 'networkidle' });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: outDir + '/01-bright-menu.png', fullPage: false });
  const bodyText = await page.evaluate(() => document.body.innerText || '');
  check('bright menu visible (not a bare shell)', /Play|Character|Lab/i.test(bodyText), bodyText.slice(0, 120));

  // Lab tab -> Live World v6. The glass entry auto-enters v6; if the
  // picker appears instead, this check fails rather than clicking on.
  const labTab = page.locator('[data-tab="tab-lab"]');
  if (await labTab.count()) await labTab.first().click();
  await page.waitForTimeout(3000);
  await page.screenshot({ path: outDir + '/02-glass-over-world.png', fullPage: false });
  const afterLab = await page.evaluate(() => document.body.innerText || '');
  check('no STUB SCENE text as the front end', !/STUB SCENE/i.test(afterLab));
  check('no pink Menus v3 launch button visible', (await page.locator('.v3-launch:visible').count()) === 0);
  check('no "Labs are still loading" as the front end', !/Labs are still loading/i.test(afterLab));
  check('Live World v6 present', /Live World|World ready|Player at/i.test(afterLab), afterLab.slice(0, 200));
  check('glass panel present (v6 root)', (await page.locator('#menusV6Root').count()) > 0);

  // Bottom nav: Home / Pick / Fight / Studio / Close, as glass windows.
  for (const label of ['Home', 'Pick', 'Fight', 'Studio', 'Close']) {
    const n = await page.locator('button', { hasText: label }).count();
    check('nav control present: ' + label, n > 0, 'found ' + n);
  }
  // Settings must be a glass panel over the world, not a full-screen shell.
  const settingsBtn = page.locator('button', { hasText: 'Settings' }).first();
  if (await settingsBtn.count()) { await settingsBtn.click(); await page.waitForTimeout(1000); }
  await page.screenshot({ path: outDir + '/03-settings-glass.png', fullPage: false });
  const settingsText = await page.evaluate(() => document.body.innerText || '');
  check('Settings opens (glass panel over world)', /Settings/i.test(settingsText));

  // In-world switch bar (gap-fill item 1): must be findable by its words.
  const switchBar = await page.locator('#v6SwitchBar').count();
  check('in-world switch bar present (#v6SwitchBar)', switchBar > 0, 'found ' + switchBar);
  const switchText = switchBar > 0 ? await page.locator('#v6SwitchLabel').innerText().catch(() => '') : '';
  check('switch bar names Playing as + Switch to', /Playing as/i.test(switchText) && /Switch to/i.test(switchText), switchText);

  // Served models: read the served models data, do not guess from the menu.
  const models = await page.evaluate(async () => {
    try { const r = await fetch('content/models-data.js'); const t = await r.text(); return { ok: r.ok, bytes: t.length, hasAdri: t.includes('Adri'), hasKiriko: t.includes('Kiriko') }; }
    catch (e) { return { ok: false, error: String(e) }; }
  });
  check('served models data fetchable', models.ok === true, JSON.stringify(models));
  console.log('NOTE: Adri/Kiriko stay honestly device-only until their GLBs are landed and verified served — a menu name alone is not served proof.');

  // Service-worker controller check: is the page actually controlled by
  // the worker whose cache name was read above?
  const controller = await page.evaluate(async () => {
    if (!navigator.serviceWorker || !navigator.serviceWorker.controller) return '(no controller)';
    const reg = await navigator.serviceWorker.getRegistration();
    return reg && reg.active ? reg.active.scriptURL : '(no active worker)';
  });
  console.log('SERVICE WORKER CONTROLLER:', controller);
  check('page controlled by a service worker', controller !== '(no controller)' && controller !== '(no active worker)', controller);
} finally { await browser.close(); }
writeFileSync(outDir + '/phone-proof.json', JSON.stringify({ device: deviceName, base: '(passed in, not printed)', checks }, null, 2));
const failed = checks.filter((c) => !c.ok);
console.log('\n' + (checks.length - failed.length) + '/' + checks.length + ' checks passed');
if (failed.length) { console.log('NOT PROVEN — failed checks above must pass in a fresh phone-viewport run.'); process.exit(1); }
console.log('PHONE PROOF COMPLETE — screenshots + phone-proof.json in ' + outDir);
