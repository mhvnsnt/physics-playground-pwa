// Which labs' enter() throws? v2: re-wraps each lab's enter right
// before entering it (labs register late — a one-time wrap missed 17
// of 48), and records the toast TEXT, not just visibility (some
// toasts are info like "Rogue loaded", not failures).
//   node probe-enter.mjs http://127.0.0.1:8124/
import { chromium } from 'playwright';
const base = process.argv[2] || 'http://127.0.0.1:8124/';
const NEW_LABS = ['anatomy', 'anatomylayers', 'scalinglife', 'scalingworld',
  'scalingadult', 'scalingstudio', 'scalingphysics', 'scalingface',
  'scalingsave', 'scalingplatform', 'collection', 'touch', 'save', 'funnel',
  'autonomic', 'showcase', 'videodownloader', 'originalviewer', 'glbimport',
  'animlib', 'expansion', 'gamestart', 'laezelmodes', 'menusorganized',
  'top5', 'liveminis', 'allmenus', 'livemenu', 'menusv3scaling', 'menusv4'];
const CONTROLS = ['softbody', 'fight', 'menusv6'];
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
await page.goto(base, { waitUntil: 'load' });
await wait(1500);
if (await page.locator('#pl2-boot-app').count()) { await page.click('#pl2-boot-app'); await wait(1000); }
await page.waitForFunction(() => window.PerfLoad && window.PerfLoad.loaded &&
  window.PerfLoad.loaded().length >= 9, null, { timeout: 60000 }).catch(() => {});
// Let the glass-world chain settle (it re-enters menusv6 async) and
// the late labs register before measuring anything.
await page.waitForFunction(() => window.__labTest && window.__labTest.active() === 'menusv6', null, { timeout: 20000 }).catch(() => {});
await wait(5000);
console.log('labs registered at start: ' + await page.evaluate(() => window.__labTest.labs().length));
await page.evaluate(() => { window.__enterErrors = []; });
for (const id of [...NEW_LABS, ...CONTROLS]) {
  const wrapped = await page.evaluate((labId) => {
    const labs = window.PhysicsLab && window.PhysicsLab.labs;
    const lab = labs && labs[labId];
    if (!lab) return 'not-registered';
    if (typeof lab.enter !== 'function') return 'no-enter-fn';
    if (!lab.enter.__wrapped) {
      const orig = lab.enter;
      const fn = function (ctx) {
        try { return orig.call(this, ctx); }
        catch (e) {
          window.__enterErrors.push((e && e.message ? e.message : String(e)) +
            ' :: ' + ((e && e.stack ? e.stack.split('\n')[1] : '') || '').trim().slice(0, 160));
          throw e;
        }
      };
      fn.__wrapped = true;
      lab.enter = fn;
    }
    return 'wrapped';
  }, id);
  await page.evaluate(() => { window.__enterErrors = []; });
  await page.evaluate((labId) => window.__labTest.enter(labId), id);
  await wait(800);
  const errs = await page.evaluate(() => window.__enterErrors.slice());
  const active = await page.evaluate(() => window.__labTest.active());
  const toastText = await page.locator('#labToast.show').count()
    ? await page.locator('#labToast').textContent()
    : '';
  console.log((errs.length ? 'THROWS' : 'ok    ') + ' | ' + id + ' | ' + wrapped +
    ' | active=' + active + (toastText ? ' | toast="' + toastText + '"' : ' | toast=-') +
    (errs.length ? ' | ERR: ' + errs.join(' ;; ') : ''));
  await page.evaluate(() => { try { window.__labTest.exit(); } catch (e) {} });
  await wait(400);
}
console.log('labs registered at end: ' + await page.evaluate(() => window.__labTest.labs().length));
await browser.close();
