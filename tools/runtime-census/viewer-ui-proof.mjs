// Drives the REAL player path: index.html -> 'Go to the app' -> Models tab -> tap a model row ->
// screenshots of the live viewer canvas (idle, then the Walk clip picked in the clip menu).
// Usage: BASE=http://localhost:18931/ OUT=/tmp/proof NAME=Megami node tools/runtime-census/viewer-ui-proof.mjs
import { chromium } from 'playwright';
const BASE = process.env.BASE, OUT = process.env.OUT, NAME = process.env.NAME || 'Megami';
// SLUG names the output files (NAME may contain spaces/parens). A bare NAME never matches a
// variant row 'NAME (...)' — e.g. 'Megami' picks the default, not 'Megami (Parvati attire and face)'.
const SLUG = process.env.SLUG || NAME.replace(/[^A-Za-z0-9]+/g, '-');
const b = await chromium.launch({ args: ['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, serviceWorkers: 'block' });
const p = await ctx.newPage(); const errs = [];
p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
await p.goto(BASE + 'index.html', { waitUntil: 'load' });
await p.waitForFunction(() => document.querySelectorAll('#modelList > *').length > 10, null, { timeout: 60000 });
await p.waitForTimeout(1500); const skip = p.getByText('Go to the app (no menu)'); if (await skip.count()) { await skip.first().click(); await p.waitForTimeout(1500); } await p.click('button.tab-btn[data-tab="tab-models"]'); await p.waitForTimeout(1000);
await p.screenshot({ path: `${OUT}/00-boot.png`, timeout: 120000 });
const rows = await p.$$eval('#modelList > *', es => es.map(e => e.textContent.trim().slice(0,60))); const ri = rows.findIndex(r => r.startsWith(NAME) && (NAME.includes('(') || !/^\s*\(/.test(r.slice(NAME.length)))); if (ri < 0) { console.log(rows); process.exit(2); } const row = p.locator('#modelList > *').nth(ri);
await row.scrollIntoViewIfNeeded(); await row.click({ force: true });
await p.waitForFunction(() => /clips|named gap|failed/i.test(document.getElementById('viewerName').textContent), null, { timeout: 120000 });
const head = await p.locator('#viewerName').textContent();
const opts = await p.$$eval('#clipSelect option', os => os.map(o => o.textContent));
await p.locator('#viewerWrap').scrollIntoViewIfNeeded();
const shots = [];
for (const [k, t] of [['idle-a', 300], ['idle-b', 900]]) { await p.waitForTimeout(t); const f = `${OUT}/${SLUG}-${k}.png`; await p.screenshot({ path: f, clip: await p.locator('#viewerWrap').boundingBox(), timeout: 120000 }); shots.push(f); }
const wi = opts.findIndex(o => /walk/i.test(o));
if (wi >= 0) { await p.selectOption('#clipSelect', String(wi)); for (const [k, t] of [['walk-a', 400], ['walk-b', 350]]) { await p.waitForTimeout(t); const f = `${OUT}/${SLUG}-${k}.png`; await p.screenshot({ path: f, clip: await p.locator('#viewerWrap').boundingBox(), timeout: 120000 }); shots.push(f); } }
console.log(JSON.stringify({ head, opts, shots, errs: errs.slice(0, 10) }, null, 1));
await b.close();
