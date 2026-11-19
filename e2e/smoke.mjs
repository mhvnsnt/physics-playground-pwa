// Headless end-to-end check of the Lab tab. Usage:
//   node e2e/smoke.mjs [baseUrl] [screenshotDir]
// Needs `playwright` (chromium). Fails (exit 1) on any console error or broken control.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
const base = process.argv[2] || 'http://127.0.0.1:8123/';
const shots = process.argv[3] || 'e2e-shots';
mkdirSync(shots, { recursive: true });
const errors = [], results = [];
const ok = (name, cond, info = '') => { results.push([cond ? 'PASS' : 'FAIL', name, info]); };

const browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, acceptDownloads: true });
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', e => errors.push(String(e)));
const T = (fn, arg) => page.evaluate(fn, arg);
const wait = ms => page.waitForTimeout(ms);
const shot = n => page.screenshot({ path: `${shots}/${n}.png`, timeout: 120000 }).catch(e => console.log("WARN | screenshot " + n + " | " + String(e).slice(0, 80)));

await page.goto(base, { waitUntil: 'load' });
// BOOT GATE (lab-mainmenu-v2.js): the v2 boot screen sits over the
// top-left of the viewport until a user dismisses it, covering the Lab
// canvas's capture bar — the Snap button is untappable while it is up.
// Dismiss it like a real user ("Go to the app" hides the menu root
// entirely) before doing anything. Absent = already dismissed or v2
// failed to load; proceed either way.
if (await page.locator('#pl2-boot-app').count()) {
  await page.click('#pl2-boot-app');
  await wait(300);
}
await page.click('.tab-btn[data-tab="tab-lab"]');
await wait(500);
// GLASS ENTRY (lab/lab-glass-entry.js): the first Lab tab click
// auto-enters the Live World v6 lab (menusv6), which hides the picker —
// the lab buttons stay in the DOM but are display:none until you step
// back. Wait for that entry to land, then go back to the picker before
// choosing labs. If menusv6 never enters (lazy load failed), the picker
// stays visible and the labBack step is skipped.
await page.waitForFunction(() => window.__labTest && window.__labTest.active() === 'menusv6', null, { timeout: 10000 }).catch(() => {});
await wait(300);
if (await page.locator('#labPicker.is-hidden').count()) {
  await page.click('#labBack');
  await wait(300);
}
const labs = await T(() => window.__labTest.labs());
ok('all labs registered', ['jiggle','softbody','fluid','ragdoll','face','rig','moveset'].every(l => labs.includes(l)), labs.join(','));
// The capture bar loads async with the 'capture' group on the Lab tab
// click — wait for it instead of sampling the instant after the click.
await page.waitForSelector('.cap-btn[data-cap="snap"]', { timeout: 15000 }).catch(() => {});
ok('capture bar present', await page.locator('.cap-btn[data-cap="snap"]').isVisible());
await shot('00-lab-picker');

// Soft body on XPBD — exact text match: the scaling group adds a
// 'Soft Body & Motion' lab, so a substring match would hit two buttons
// and Playwright's strict mode would refuse the click.
await page.click('.lab-pick >> text="Soft Body"');
await wait(400);
const s0 = await T(() => window.__labTest.state('softbody'));
await page.click('#labControls button:has-text("Poke!")');
await page.waitForFunction(y => window.__labTest.state('softbody').y < y - 0.05, s0.y, { timeout: 20000 }).catch(() => {});
const s1 = await T(() => window.__labTest.state('softbody'));
ok('softbody uses XPBD by default', s0.engine === 'xpbd', s0.engine);
ok('softbody simulates + stays finite', s1.finite && s1.y < s0.y - 0.05, `${s0.y} -> ${s1.y}`);
await shot('01-softbody-xpbd');
await page.click('#labControls [data-engine="verlet"]');
await wait(500);
const s2 = await T(() => window.__labTest.state('softbody'));
ok('engine switch to verlet', s2.engine === 'verlet' && s2.finite);
await page.click('#labControls [data-engine="xpbd"]');
await page.click('#labBack');

// Capture: snapshot + record
// 30 s download wait: the snapshot renders a fresh frame then PNG-encodes
// the canvas in software (SwiftShader on the runner), which can take
// several seconds under load — the old 8 s wait flaked (passed 3 runs,
// timed out once with no error, only a late download).
const [dl1] = await Promise.all([page.waitForEvent('download', { timeout: 30000 }).catch(() => null), page.click('.cap-btn[data-cap="snap"]')]);
ok('snapshot downloads PNG', !!dl1 && /\.png$/.test(dl1.suggestedFilename()), dl1 && dl1.suggestedFilename());
const hasRec = await page.locator('.cap-btn[data-cap="rec"]').count();
if (hasRec) {
  await page.click('.cap-btn[data-cap="rec"]');
  await wait(1500);
  ok('recording indicator', await page.locator('.cap-btn.is-rec').count() === 1);
  await shot('02-recording');
  const [dl2] = await Promise.all([page.waitForEvent('download', { timeout: 10000 }).catch(() => null), page.click('.cap-btn[data-cap="rec"]')]);
  ok('recording downloads clip', !!dl2 && /\.(webm|mp4)$/.test(dl2.suggestedFilename()), dl2 && dl2.suggestedFilename());
}

// Moveset viewer
await page.click('.lab-pick >> text=Moveset Viewer');
await wait(1200);
let m = await T(() => window.__labTest.state('moveset'));
ok('moveset loaded', m.sets >= 1 && m.move === 'jab', JSON.stringify(m));
await page.click('#labControls button:has-text("⏭")');
m = await T(() => window.__labTest.state('moveset'));
ok('frame step', m.frame === 1);
await page.click('#labControls .model-chip:has-text("Body Hook")');
await page.click('#labControls button:has-text("Play")');
await page.waitForFunction(() => window.__labTest.state('moveset').frame > 0, null, { timeout: 20000 }).catch(() => {});
m = await T(() => window.__labTest.state('moveset'));
ok('play advances', m.playing && m.frame > 0 && m.move === 'body', JSON.stringify(m));
ok('stats shown', (await page.locator('.mv-stats dt').count()) >= 5);
await shot('03-moveset');
await page.click('#labBack');

// Model labs on each model
const models = await T(() => window.__labTest.modelCount());
for (let i = 0; i < Math.min(models, 2); i++) {
  await T(i => window.__labTest.selectModel(i), i);
  await page.click('.lab-pick >> text=Jiggle Bones');
  await page.waitForFunction(() => window.__labTest.active() === 'jiggle' && window.__labTest.model(), null, { timeout: 120000 });
  await wait(800);
  const name = await T(() => window.__labTest.model());
  ok(`${name}: jiggle size sliders`, await page.locator('#labControls .lab-label:has-text("Glutes size")').count() === 1 && await page.locator('#labControls .lab-label:has-text("Belly size")').count() === 1);
  const sl = page.locator('#labControls .lab-row:has-text("Chest size") input');
  await sl.fill('2.5'); await sl.dispatchEvent('input');
  await page.click('#labControls button:has-text("Impulse!")');
  await wait(800);
  ok(`${name}: chest size applied`, await T(() => window.PhysicsLab.labs.jiggle.sizes.breast) === 2.5);
  await shot(`10-jiggle-${name}`);
  await page.click('#labBack');

  await page.click('.lab-pick >> text=Ragdoll');
  await wait(600);
  const g0 = await T(() => window.__labTest.state('ragdoll'));
  ok(`${name}: ragdoll maps skeleton`, g0.mapped && g0.particles >= 14, JSON.stringify(g0));
  ok(`${name}: flattened-rig warning matches rig`, (await page.locator('#labControls .lab-warn:visible').count()) === (g0.flatRig ? 1 : 0));
  await page.click('#labControls [data-engine="rapier"]');
  await page.waitForFunction(() => window.__labTest.state('ragdoll').bodies > 0, null, { timeout: 30000 }).catch(() => {});
  const g1 = await T(() => window.__labTest.state('ragdoll'));
  await page.waitForFunction(y => window.__labTest.state('ragdoll').hipsY < y - 1, g1.hipsY, { timeout: 30000 }).catch(() => {});
  await wait(500);
  const g2 = await T(() => window.__labTest.state('ragdoll'));
  ok(`${name}: Rapier ragdoll falls + stays finite`, g1.bodies >= 14 && g2.finite && g2.hipsY < g1.hipsY - 0.3 && g2.hipsY > -0.2, `${g1.bodies} bodies, hips ${g1.hipsY && g1.hipsY.toFixed(2)} -> ${g2.hipsY && g2.hipsY.toFixed(2)}`);
  await shot(`12-ragdoll-rapier-${name}`);
  await page.click('#labControls button:has-text("Drop")');
  await wait(300);
  const g3 = await T(() => window.__labTest.state('ragdoll'));
  ok(`${name}: Rapier drop resets`, g3.hipsY > g2.hipsY + 0.3, `${g3.hipsY.toFixed(2)}`);
  await page.click('#labBack');

  await page.click('.lab-pick >> text=Face / Visemes');
  await wait(600);
  const f0 = await T(() => window.__labTest.state('face'));
  ok(`${name}: face rig found (morphs or bones)`, f0.morphChannels > 0 || f0.bones.length > 0, JSON.stringify(f0));
  const explicitShown = await page.locator('#labControls .lab-label').evaluateAll(ls => ls.filter(l => /puss|anus|nipple/i.test(l.textContent)).length);
  ok(`${name}: no explicit shape keys exposed`, explicitShown === 0);
  await page.click('#labControls [data-expr="Surprise"]');
  await page.waitForFunction(() => window.__labTest.state('face').jaw > 0.3, null, { timeout: 15000 }).catch(() => {});
  const f1 = await T(() => window.__labTest.state('face'));
  ok(`${name}: expression drives channels`, f1.expression === 'Surprise' && f1.jaw > 0.3, JSON.stringify(f1));
  await page.click('#labControls [data-expr="Neutral"]');
  await page.click('#labControls [data-src="demo"]');
  await page.waitForFunction(() => { const s = window.__labTest.state('face'); return s.audio === 'demo' && s.viseme !== 'sil' && s.level > 0.1; }, null, { timeout: 15000 }).catch(() => {});
  const f2 = await T(() => window.__labTest.state('face'));
  ok(`${name}: demo voice -> live visemes`, f2.audio === 'demo' && f2.viseme !== 'sil', JSON.stringify(f2));
  const seen = new Set();
  for (let k = 0; k < 60 && seen.size < 3; k++) { seen.add((await T(() => window.__labTest.state("face"))).viseme); await wait(150); }
  ok(`${name}: visemes vary with audio`, seen.size >= 2, [...seen].join(','));
  await shot(`13-face-${name}`);
  await page.click('#labControls button:has-text("Reset face")');
  ok(`${name}: reset stops audio`, (await T(() => window.__labTest.state('face'))).audio === null);
  await page.click('#labBack');

  await page.click('.lab-pick >> text=Rig & IK');
  await wait(800);
  const r0 = await T(() => window.__labTest.state('rig'));
  ok(`${name}: rig roles mapped`, r0.roles >= 10, JSON.stringify(r0));
  if (r0.legs === 2) {
    const lift = page.locator('#labControls .lab-row:has-text("Left foot lift") input');
    await lift.fill('1'); await lift.dispatchEvent('input');
    await page.waitForFunction(y => window.__labTest.state('rig').feet.left > y + 0.05, r0.feet.left, { timeout: 15000 }).catch(() => {});
    const r1 = await T(() => window.__labTest.state('rig'));
    ok(`${name}: foot IK lifts left foot`, r1.feet.left > r0.feet.left + 0.05 && Math.abs(r1.feet.right - r0.feet.right) < 0.02, `${r0.feet.left.toFixed(3)} -> ${r1.feet.left.toFixed(3)}`);
    await page.click('#labControls button:has-text("Skeleton")');
    await wait(300);
    await shot(`11-rig-ik-${name}`);
    await page.click('#labControls button:has-text("Reset feet")');
    await page.waitForFunction(y => Math.abs(window.__labTest.state('rig').feet.left - y) < 0.01, r0.feet.left, { timeout: 15000 }).catch(() => {});
    const r2 = await T(() => window.__labTest.state('rig'));
    ok(`${name}: reset feet`, Math.abs(r2.feet.left - r0.feet.left) < 0.01);
  } else {
    ok(`${name}: IK explains missing leg chain`, r0.noChain > 0 && await page.locator('#labControls .lab-note:has-text("IK unavailable")').count() === 1);
    await page.click('#labControls button:has-text("Skeleton")');
    await wait(300);
    await shot(`11-rig-${name}`);
  }
  await page.click('#labBack');
}
// Model Inspector: Scarlett segments, CC0 FBX clip playback, file import
await T(() => window.__labTest.selectModel(0));
await page.click('.lab-pick >> text=Model Inspector');
await page.waitForFunction(() => window.__labTest.model() === 'Scarlett' && window.__labTest.state('inspect'), null, { timeout: 120000 });
let ins = await T(() => window.__labTest.state('inspect'));
ok('inspector stats', ins.stats.bones > 100 && ins.stats.tris > 1000, JSON.stringify(ins.stats));
await page.click('#labControls [data-seg="toggle"]');
await page.waitForFunction(() => window.__labTest.state('inspect').seg, null, { timeout: 30000 }).catch(() => {});
ins = await T(() => window.__labTest.state('inspect'));
ok('segments split body into parts', ins.counts && ['head','torso','armL','armR','legL','legR'].filter(k => ins.counts[k] > 0).length >= 5, JSON.stringify(ins.counts));
await page.click('#labControls [data-part="head"]');
ins = await T(() => window.__labTest.state('inspect'));
ok('hide a part', ins.hidden.includes('head'));
await shot('14-inspect-segments-Scarlett');
await page.click('#labBack');
const fbxIdx = await T(() => window.PhysicsLab.models.findIndex(m => m.name === 'Warrior'));
await T(i => window.__labTest.selectModel(i), fbxIdx);
await page.click('.lab-pick >> text=Model Inspector');
await page.waitForFunction(() => window.__labTest.model() === 'Warrior' && window.__labTest.state('inspect'), null, { timeout: 120000 });
ins = await T(() => window.__labTest.state('inspect'));
ok('CC0 FBX loads with clips + scale fix', ins.stats.clips > 0 && ins.stats.height > 1 && ins.stats.height < 3, JSON.stringify(ins.stats));
if (ins.stats.clips > 0) {
  await page.selectOption('#labControls select.clip-select', '0');
  await page.waitForFunction(() => window.__labTest.state('inspect').time > 0.05, null, { timeout: 20000 }).catch(() => {});
  ins = await T(() => window.__labTest.state('inspect'));
  ok('clip plays', ins.clip === 0 && ins.time > 0.05, String(ins.time));
}
await shot('15-inspect-fbx-clip');
await page.click('#labBack');
await page.setInputFiles('#labImportFile', 'examples/quaternius/Rogue.fbx');
await page.waitForFunction(() => /^Rogue/.test(window.__labTest.model() || '') && window.PhysicsLab.models.some(m => m.imported), null, { timeout: 120000 }).catch(() => {});
ok('import file adds + loads model', await T(() => window.PhysicsLab.models.some(m => m.imported) && /^Rogue/.test(window.__labTest.model())));
await shot('16-imported-model');

// Fight & AI
await page.click('#labBack').catch(() => {});
await page.click('.lab-pick >> text=Fight & AI');
await page.waitForFunction(() => { const s = window.__labTest.state('fight'); return s && s.frame > 90; }, null, { timeout: 120000 }).catch(() => {});
let fs = await T(() => window.__labTest.state('fight'));
ok('fight: two clip-driven fighters simulate', fs && fs.clipsA && fs.clipsB && fs.frame > 90 && fs.xB > fs.xA, JSON.stringify(fs));
await page.waitForFunction(() => window.__labTest.state('fight').events > 2, null, { timeout: 60000 }).catch(() => {});
fs = await T(() => window.__labTest.state('fight'));
ok('fight: AI attacks happen', fs.events > 2, String(fs.events));
await shot('17-fight-quaternius');
await page.click('#labControls [data-act="batch"]');
fs = await T(() => window.__labTest.state('fight'));
ok('AI harness runs 200 sims', fs.batch && fs.batch.n === 200 && fs.batch.A + fs.batch.B + fs.batch.draw === 200, JSON.stringify(fs.batch));
await shot('18-ai-harness');
await page.selectOption('#labControls .fight-sel:has-text("Fighter B") select', 'Scarlett');
await page.waitForFunction(() => { const s = window.__labTest.state('fight'); return s && !s.clipsB && s.frame > 30; }, null, { timeout: 120000 }).catch(() => {});
fs = await T(() => window.__labTest.state('fight'));
ok('fight: clipless rig uses procedural moves', fs && fs.clipsA && !fs.clipsB && fs.frame > 30, JSON.stringify(fs));
await shot('19-fight-procedural');
await page.click('#labBack');

// desktop layout shot
await page.setViewportSize({ width: 1280, height: 800 });
await page.click('.lab-pick >> text=Moveset Viewer'); await wait(600);
await shot('20-desktop-moveset');
await browser.close();

for (const e of errors) results.push(['FAIL', 'console error', e]);
for (const r of results) console.log(r.join(' | '));
process.exit(results.some(r => r[0] === 'FAIL') ? 1 : 0);
