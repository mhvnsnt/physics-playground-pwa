// Minimal probe: what loads at boot, what breaks on the Lab tab.
import { chromium } from 'playwright';
const base = process.argv[2] || 'http://127.0.0.1:8124/';
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const errs = [];
const failedReqs = [];
page.on('console', (m) => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
page.on('pageerror', (e) => errs.push('pageerror: ' + String(e)));
page.on('requestfailed', (r) => failedReqs.push(r.url() + ' :: ' + (r.failure() || {}).errorText));
page.on('response', (r) => { if (r.status() >= 400) failedReqs.push(r.status() + ' ' + r.url()); });
const T = (fn, arg) => page.evaluate(fn, arg);
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

await page.goto(base, { waitUntil: 'load' });
await wait(1500);
console.log('AT BOOT:');
console.log('  FBXLoader present:', await T(() => !!(window.THREE && window.THREE.FBXLoader)));
console.log('  RGBELoader present:', await T(() => !!(window.THREE && window.THREE.RGBELoader)));
console.log('  active tab:', await T(() => { const a = document.querySelector('.tab-btn.is-active'); return a ? a.dataset.tab : '(none)'; }));
console.log('  tab-models visible:', await page.locator('#tab-models').isVisible().catch(() => '?'));
console.log('  model chips:', await page.locator('#modelList .model-chip').count());
console.log('  first chip visible:', await page.locator('#modelList .model-chip').first().isVisible().catch(() => '?'));
console.log('  boot button present:', await page.locator('#pl2-boot-app').count());
console.log('  plError visible:', await page.locator('#plError:not(.is-hidden)').count());

if (await page.locator('#pl2-boot-app').count()) { await page.click('#pl2-boot-app'); await wait(1000); }
console.log('AFTER BOOT DISMISS:');
console.log('  FBXLoader present:', await T(() => !!(window.THREE && window.THREE.FBXLoader)));
console.log('  active tab:', await T(() => { const a = document.querySelector('.tab-btn.is-active'); return a ? a.dataset.tab : '(none)'; }));
console.log('  tab-models visible:', await page.locator('#tab-models').isVisible().catch(() => '?'));
console.log('  first chip visible:', await page.locator('#modelList .model-chip').first().isVisible().catch(() => '?'));
console.log('  viewerName:', await T(() => (document.getElementById('viewerName') || {}).textContent || ''));
// NOTE: dismiss already switched to the Lab tab and started the group
// loads, so do NOT click the Lab tab again — just wait and observe.
await wait(10000);
console.log('AFTER DISMISS +10s (Lab tab auto-opened by dismiss):');
console.log('  plError visible:', await page.locator('#plError:not(.is-hidden)').count());
if (await page.locator('#plError:not(.is-hidden)').count()) {
  console.log('  plError title:', await page.locator('#plError h2').textContent().catch(() => '?'));
  console.log('  plError detail:', await page.locator('#plError .pl-error-detail').textContent().catch(() => '?'));
}
console.log('  groups loaded:', await T(() => (window.PerfLoad && window.PerfLoad.loaded && window.PerfLoad.loaded()) || '?'));
console.log('  labs registered:', await T(() => (window.__labTest && window.__labTest.labs() || []).join(',')));
console.log('  active lab:', await T(() => (window.__labTest && window.__labTest.active()) || '(none)'));
console.log('CONSOLE/PAGE ERRORS (' + errs.length + '):');
errs.slice(0, 15).forEach((e) => console.log('  - ' + e.slice(0, 300)));
console.log('FAILED REQUESTS (' + failedReqs.length + '):');
failedReqs.slice(0, 15).forEach((e) => console.log('  - ' + e.slice(0, 200)));
await browser.close();
