/* Local-only loader + auto-restore pipeline e2e (mobile viewport). */
import { chromium } from 'playwright';
const out = process.argv[2] || 'e2e-shots', base = process.argv[3] || 'http://127.0.0.1:8123/';
const b = await chromium.launch({ executablePath: process.env.CHROME_PATH, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 } });
const p = await ctx.newPage();
const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
const r = []; const ok = (n, c, d = '') => { r.push([n, !!c]); console.log((c ? 'PASS' : 'FAIL') + ' | ' + n + ' | ' + d); };
const head = () => p.evaluate(() => document.getElementById('viewerName').textContent);
// The bright boot menu overlays the app on every load; take its explicit
// "Go to the app" escape hatch so clicks reach the legacy shell.
const enterApp = async () => {
  // After a reload the menu may not show again; only dismiss it when it is up.
  const shown = await p.waitForSelector('#pl2-boot-app:visible', { timeout: 20000 }).then(() => true, () => false);
  if (shown) {
    await p.locator('#pl2-boot-app').click();
    await p.waitForFunction(() => { const r = document.getElementById('pl2-root'); return !r || getComputedStyle(r).display === 'none'; }, null, { timeout: 5000 });
  }
  await p.waitForTimeout(250);
  // The escape hatch now lands in the glass Lab world; this test is about the Models tab.
  await p.click('.tab-btn[data-tab="tab-models"]');
  await p.waitForTimeout(250);
};
await p.goto(base);
await enterApp();
await p.waitForFunction(() => /^Scarlett —/.test(document.getElementById('viewerName').textContent), null, { timeout: 120000 }).catch(() => {});
ok('local loader visible on Models', await p.isVisible('#localLoad'));
await p.setInputFiles('#llInput', 'examples/quaternius/Monk.fbx');
await p.waitForFunction(() => /^Monk —/.test(document.getElementById('viewerName').textContent), null, { timeout: 60000 }).catch(() => {});
ok('device file loads in viewer with clips', /Monk — \d+ meshes, [1-9]\d* clips/.test(await head()), await head());
await p.waitForTimeout(1500);
await p.screenshot({ path: out + '/local-loaded.png', timeout: 120000 });
const saved = await p.evaluate(() => window.__localModels.store.all().then(a => a.map(x => x.name)));
ok('saved to IndexedDB only', saved.includes('Monk'), JSON.stringify(saved));
const net = []; p.on('request', q => { if (q.method() !== 'GET') net.push(q.method() + ' ' + q.url()); });
await p.reload();
await enterApp();
await p.waitForSelector('#modelList .is-device', { timeout: 30000 }).catch(() => {});
ok('device chip restored after reload', await p.isVisible('#modelList .model-chip:has(.is-device):has-text("Monk")'));
await p.click('#modelList .model-chip:has-text("Monk")');
await p.waitForFunction(() => /^Monk —/.test(document.getElementById('viewerName').textContent), null, { timeout: 60000 }).catch(() => {});
ok('reopens from IndexedDB', /^Monk —/.test(await head()), await head());
await p.click('#llToLab');
await p.waitForFunction(() => window.PhysicsLab && PhysicsLab.labs && document.querySelector('#tab-lab.is-active'), null, { timeout: 30000 }).catch(() => {});
await p.click('.lab-pick >> text=Model Inspector').catch(() => {});
await p.waitForFunction(() => { const s = window.__labTest && window.__labTest.state('inspect'); return s && s.stats && s.stats.clips > 0; }, null, { timeout: 60000 }).catch(() => {});
ok('Test in Lab opens it in the Inspector', await p.evaluate(() => { const s = window.__labTest.state('inspect'); return !!(s && s.stats.clips > 0); }));
ok('auto-restore report shown', await p.isVisible('.restore-report'));
await p.click('#labControls [data-act="deform"]');
ok('deformation check runs', /No stretch|stretched/.test(await p.textContent('.restore-live')), await p.textContent('.restore-live'));
await p.screenshot({ path: out + '/local-restore-report.png', timeout: 120000 });
await p.click('#labBack').catch(() => {});
await p.click('.tab-btn[data-tab="tab-models"]');
await p.click('#modelList .model-chip:has-text("Monk")');
await p.waitForSelector('#llCurrent:not(.is-hidden)', { timeout: 30000 }).catch(() => {});
await p.click('#llForget');
await p.waitForTimeout(800);
const after = await p.evaluate(() => window.__localModels.store.all().then(a => a.map(x => x.name)));
ok('remove deletes from device', !after.includes('Monk') && !(await p.isVisible('#modelList .model-chip:has-text("Monk")')), JSON.stringify(after));
ok('no uploads (no non-GET requests)', net.length === 0, net.join(','));
ok('no console errors', errs.length === 0, errs.slice(0, 3).join(' | '));
await b.close();
if (r.some(x => !x[1])) process.exit(1);
