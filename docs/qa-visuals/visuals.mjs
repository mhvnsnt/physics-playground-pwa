// Visual verification + screenshots + video for the PPP perf-groups fix.
// Usage: node visuals.mjs [baseUrl] [outDir]
// Runs against the PR-branch checkout served over HTTP. Exits 0 when
// every check passes; prints FAIL lines (and still saves the visuals)
// for anything that does not.
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';

const base = process.argv[2] || 'http://127.0.0.1:8124/';
const out = process.argv[3] || 'out';
mkdirSync(out, { recursive: true });

const NEW_LABS = [
  ['anatomy', 'Anatomy Reference', true],
  ['anatomylayers', 'Anatomy Layers', false],
  ['scalinglife', 'Daily Life', true],
  ['scalingworld', 'Town & Quests', true],
  ['scalingadult', 'Relationships & Scenes', false],
  ['scalingstudio', 'Pose & Photo Studio', false],
  ['scalingphysics', 'Soft Body & Motion', false],
  ['scalingface', 'Face & Voice', false],
  ['scalingsave', 'Saves & Collection', false],
  ['scalingplatform', 'Add-ons & Worlds', false],
  ['collection', 'Props & Scenes', true],
  ['touch', 'Touch & Poke', false],
  ['save', 'Save & Load', false],
  ['funnel', 'Funnel Sandbox', false],
  ['autonomic', 'Autonomic & Bio', false],
  ['showcase', 'Video Study', false],
  ['videodownloader', 'Physique Lab Video Downloader', false],
  ['originalviewer', 'Original Viewer', false],
  ['glbimport', 'Mobile GLB Check', false],
  ['animlib', 'Animation Library', false],
  ['expansion', 'Expansion Layers', false],
  ['gamestart', 'Game Start', false],
  ['laezelmodes', 'Lae\u2019zel Modes', false],
  ['menusorganized', 'Organized Menus', false],
  ['top5', 'Top Five Systems', false],
  ['liveminis', 'Live Minis', false],
  ['allmenus', 'All Menus', false],
  ['livemenu', 'Live Menu', false],
  ['menusv3scaling', 'Scaling Menus', true],
  ['menusv4', 'Live World Windows', true],
];

const errors = [];
const results = [];
const ok = (name, cond, info = '') => {
  results.push([(cond ? 'PASS' : 'FAIL'), name, info]);
  console.log((cond ? 'PASS' : 'FAIL') + ' | ' + name + (info ? ' | ' + String(info).slice(0, 200) : ''));
};
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

const browser = await chromium.launch({
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'],
});
const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, acceptDownloads: true });
page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', (e) => errors.push(String(e)));
const T = (fn, arg) => page.evaluate(fn, arg);
const shot = async (n) => {
  await page.screenshot({ path: `${out}/${n}.png`, timeout: 120000 }).catch((e) => console.log('WARN | screenshot ' + n + ' | ' + String(e).slice(0, 80)));
};
const dismissErrorPanel = async () => {
  if (await page.locator('#plError:not(.is-hidden)').count()) {
    const txt = await page.locator('#plError .pl-error-detail').textContent().catch(() => '');
    await page.click('#plError .pl-error-dismiss').catch(() => {});
    return txt;
  }
  return null;
};
const dismissBoot = async () => {
  if (await page.locator('#pl2-boot-app').count()) { await page.click('#pl2-boot-app'); await wait(300); }
};
const openLabPicker = async () => {
  await page.click('.tab-btn[data-tab="tab-lab"]');
  await wait(500);
  await page.waitForFunction(() => window.__labTest && window.__labTest.active() === 'menusv6', null, { timeout: 15000 }).catch(() => {});
  await wait(300);
  if (await page.locator('#labPicker.is-hidden').count()) { await page.click('#labBack'); await wait(300); }
};

/* ---------- A. Models tab: FBX loader path, no Lab tab clicked ---------- */
// FLOW (verified live 2026-11-19): at boot the Models tab is active and
// the v2 menu boot screen covers the app. Clicking "Go to the app"
// (#pl2-boot-app) auto-loads the boot pick (Adri) AND switches to the
// LAB tab, starting the group loads — so the FBX checks and the Monk
// parse happen BEFORE the dismiss, and Scarlett is clicked after
// dismissing and tapping back to the Models tab.
await page.goto(base, { waitUntil: 'load' });
await wait(2000);
const fbxBefore = await T(() => !!(window.THREE && window.THREE.FBXLoader));
ok('FBXLoader absent before Lab tab (lazy, as designed)', fbxBefore === false, String(fbxBefore));
await T(() => window.PerfLoad.ensureFBXLoader());
const fbxAfter = await T(() => !!(window.THREE && window.THREE.FBXLoader));
ok('ensureFBXLoader loads FBXLoader on the Models tab', fbxAfter === true, String(fbxAfter));
// Prove a real FBX file parses through the viewer on this tab.
const monk = await T(async () => {
  try {
    const res = await fetch('examples/quaternius/Monk.fbx');
    const buf = await res.arrayBuffer();
    const r = window.__viewerTest.showBuffer(buf, 'Monk.fbx');
    return { ok: r.ok, head: document.getElementById('viewerName') ? document.getElementById('viewerName').textContent : '' };
  } catch (e) { return { ok: false, error: String(e) }; }
});
ok('Monk.fbx parses + shows in the Models viewer', monk.ok === true, JSON.stringify(monk));
// Dismiss the boot screen (lands on the Lab tab), wait for the boot
// pick to finish loading so it cannot overwrite Scarlett, then go
// back to the Models tab and load Scarlett (GLB) for the screenshot.
await dismissBoot();
await page.waitForFunction(() => /^Adri —/.test((document.getElementById('viewerName') || {}).textContent || ''), null, { timeout: 60000 }).catch(() => {});
await page.click('.tab-btn[data-tab="tab-models"]');
await wait(1000);
await page.click('#modelList .model-chip:has-text("Scarlett")');
await page.waitForFunction(() => /^Scarlett —/.test(document.getElementById('viewerName').textContent), null, { timeout: 60000 }).catch(() => {});
await wait(1500);
ok('Scarlett loads on the Models tab', await T(() => /^Scarlett —/.test(document.getElementById('viewerName').textContent)), await T(() => document.getElementById('viewerName').textContent));
await shot('01-models-scarlett');

/* ---------- B. Lab tab: all groups load, picker shows the new labs ---------- */
await openLabPicker();
await page.waitForFunction((ids) => {
  const labs = (window.__labTest && window.__labTest.labs()) || [];
  return ids.every((id) => labs.includes(id));
}, NEW_LABS.map((l) => l[0]), { timeout: 90000 }).catch(() => {});
const labs = await T(() => window.__labTest.labs());
const missing = NEW_LABS.map((l) => l[0]).filter((id) => !labs.includes(id));
ok('all 30 newly-wired labs registered', missing.length === 0, missing.length ? ('missing: ' + missing.join(',')) : (labs.length + ' labs total'));
ok('RGBELoader present after Lab tab load', await T(() => !!(window.THREE && window.THREE.RGBELoader)));
await page.waitForSelector('.cap-btn[data-cap="snap"]', { timeout: 15000 }).catch(() => {});
ok('capture bar present', await page.locator('.cap-btn[data-cap="snap"]').isVisible());
await shot('02-lab-picker-top');
await T(() => { const p = document.getElementById('labPicker'); if (p) p.scrollTop = p.scrollHeight; });
await wait(400);
await shot('03-lab-picker-more');
await T(() => { const p = document.getElementById('labPicker'); if (p) p.scrollTop = 0; });

/* ---------- C. Every newly-wired lab opens ---------- */
for (const [id, title, snap] of NEW_LABS) {
  const errsBefore = errors.length;
  try {
    await T((labId) => window.__labTest.enter(labId), id);
    await wait(700);
    const active = await T(() => window.__labTest.active());
    const labTitle = await T(() => (document.getElementById('labTitle') || {}).textContent || '');
    const panelErr = await dismissErrorPanel();
    const newErrs = errors.slice(errsBefore);
    ok('lab opens: ' + title, active === id && !panelErr, 'active=' + active + ' title=' + labTitle + (panelErr ? ' panel=' + panelErr : '') + (newErrs.length ? ' console=' + newErrs[0] : ''));
    if (snap && active === id) await shot('lab-' + id);
  } catch (e) {
    ok('lab opens: ' + title, false, 'threw: ' + String(e).slice(0, 120));
  }
  try { await T(() => window.__labTest.exit()); } catch (e) {}
  await wait(200);
  // If a lab left the page somewhere odd, get back to the picker.
  if (!(await page.locator('#labPicker:not(.is-hidden)').count())) {
    await page.goto(base, { waitUntil: 'load' }).catch(() => {});
    await dismissBoot();
    await openLabPicker();
  }
}

/* ---------- D. Soft Body poke + Fight & AI mid-action ---------- */
await page.click('.lab-pick:text-is("Soft Body")');
await wait(400);
const s0 = await T(() => window.__labTest.state('softbody'));
await page.click('#labControls button:has-text("Poke!")').catch(() => {});
await wait(1200);
const s1 = await T(() => window.__labTest.state('softbody'));
ok('Soft Body responds to Poke', !!(s0 && s1 && s1.y < s0.y - 0.02), JSON.stringify(s1));
await shot('04-softbody-poke');
await T(() => window.__labTest.exit());
await page.click('.lab-pick:text-is("Fight & AI")');
await page.waitForFunction(() => { const s = window.__labTest.state('fight'); return s && s.frame > 30; }, null, { timeout: 90000 }).catch(() => {});
const fs = await T(() => window.__labTest.state('fight'));
ok('Fight & AI simulates', !!(fs && fs.frame > 30), JSON.stringify(fs));
await wait(800);
await shot('05-fight-action');
await T(() => window.__labTest.exit());

/* ---------- E. Capture bar: take a snapshot ---------- */
await page.waitForSelector('.cap-btn[data-cap="snap"]', { timeout: 15000 }).catch(() => {});
const dl = page.waitForEvent('download', { timeout: 30000 }).catch(() => null);
await page.locator('.cap-btn[data-cap="snap"]').click().catch(() => {});
const download = await dl;
ok('capture bar Snap downloads a snapshot', !!download, download ? await download.suggestedFilename() : 'no download in 30s');
await shot('06-capture-bar');
if (download) await download.cancel().catch(() => {});

/* ---------- F. Desktop picker shot ---------- */
await page.setViewportSize({ width: 1280, height: 800 });
await wait(500);
await shot('07-desktop-picker');
await page.close();

/* ---------- G. Video walkthrough (separate context) ---------- */
const ctx2 = await browser.newContext({
  viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true,
  recordVideo: { dir: out, size: { width: 390, height: 844 } },
});
const vp = await ctx2.newPage();
vp.on('console', (m) => { if (m.type() === 'error') errors.push('[video] ' + m.text()); });
vp.on('pageerror', (e) => errors.push('[video] ' + String(e)));
await vp.goto(base, { waitUntil: 'load' });
await wait(1200);
if (await vp.locator('#pl2-boot-app').count()) { await vp.click('#pl2-boot-app'); await wait(800); }
// Dismiss lands on the Lab tab — go back to Models for Scarlett.
await vp.waitForFunction(() => /^Adri —/.test((document.getElementById('viewerName') || {}).textContent || ''), null, { timeout: 60000 }).catch(() => {});
await vp.click('.tab-btn[data-tab="tab-models"]');
await wait(1000);
await vp.click('#modelList .model-chip:has-text("Scarlett")');
await vp.waitForFunction(() => /^Scarlett —/.test(document.getElementById('viewerName').textContent), null, { timeout: 60000 }).catch(() => {});
await wait(2500);
await vp.click('.tab-btn[data-tab="tab-lab"]');
await wait(800);
await vp.waitForFunction(() => window.__labTest && window.__labTest.active() === 'menusv6', null, { timeout: 15000 }).catch(() => {});
await wait(1500);
if (await vp.locator('#labPicker.is-hidden').count()) { await vp.click('#labBack'); await wait(800); }
await wait(1500);
await vp.click('.lab-pick:text-is("Soft Body")');
await wait(1000);
await vp.click('#labControls button:has-text("Poke!")').catch(() => {});
await wait(3000);
await vp.evaluate(() => window.__labTest.exit());
await wait(800);
await vp.click('.lab-pick:text-is("Daily Life")');
await wait(3500);
await vp.evaluate(() => window.__labTest.exit());
await wait(800);
await vp.click('.lab-pick:text-is("Fight & AI")');
await vp.waitForFunction(() => { const s = window.__labTest.state('fight'); return s && s.frame > 30; }, null, { timeout: 90000 }).catch(() => {});
await wait(4000);
await ctx2.close();
const videoPath = await vp.video().path().catch(() => null);
ok('video recorded', !!videoPath, videoPath || '');

await browser.close();

/* ---------- Summary ---------- */
for (const e of errors) results.push(['FAIL', 'console error', e]);
for (const r of results) { /* already printed live */ }
const fails = results.filter((r) => r[0] === 'FAIL');
writeFileSync(out + '/results.txt', results.map((r) => r.join(' | ')).join('\n') + '\n');
console.log('\n' + (fails.length ? fails.length + ' FAILURES' : 'ALL VISUAL CHECKS PASSED'));
process.exit(fails.length ? 1 : 0);
