// End-to-end acceptance test for the real character -> world path.
// The first Qhala request is deliberately failed once to prove Retry is real.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';

const base = process.argv[2] || 'http://127.0.0.1:8123/';
const shots = process.argv[3] || 'e2e-shots';
mkdirSync(shots, { recursive: true });
const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || undefined,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
});
const context = await browser.newContext({
  viewport: { width: 412, height: 915 },
  deviceScaleFactor: 2, isMobile: true, hasTouch: true,
  serviceWorkers: 'block'
});
const page = await context.newPage();
const pageErrors = [];
page.on('pageerror', e => pageErrors.push(String(e)));
let failedFirstQhalaRequest = false;
await page.route('**/examples/qhala/Qhala.glb', async route => {
  if (!failedFirstQhalaRequest) {
    failedFirstQhalaRequest = true;
    await route.abort('failed');
  } else {
    await route.continue();
  }
});
const checks = [];
function check(name, ok, detail = '') {
  checks.push({ name, ok: !!ok, detail: String(detail || '') });
  console.log((ok ? 'PASS' : 'FAIL') + ' | ' + name + (detail ? ' | ' + detail : ''));
}
const state = () => page.evaluate(() => {
  const lab = window.PhysicsLab && window.PhysicsLab.labs && window.PhysicsLab.labs.menusv6;
  return lab && lab._state ? lab._state() : null;
});

try {
  await page.goto(base, { waitUntil: 'load' });
  await page.waitForSelector('#pl2-boot-start', { timeout: 15000 });
  check('bright boot screen is the first entry', await page.isVisible('#pl2-screen-boot'));
  await page.click('#pl2-boot-start');
  await page.waitForSelector('#pl2-screen-menu:not(.is-hidden)');
  check('main menu opens from bright entry', await page.isVisible('#pl2-m-select'));

  await page.click('#pl2-m-select');
  await page.waitForSelector('#pl2-screen-select:not(.is-hidden)');
  await page.click('.pl2-card[data-name="Qhala"]');
  check('Qhala is selected from the real character catalog',
    await page.locator('#pl2-select-hero-name').textContent() === 'Qhala');
  check('Qhala is marked as an app-served character',
    (await page.locator('#pl2-select-hero-status').textContent()).includes('In the app'));

  await page.click('#pl2-s-play');
  await page.waitForFunction(() => {
    const s = document.getElementById('pl2-status');
    return s && s.textContent.includes('Could not prepare Qhala');
  }, null, { timeout: 30000 });
  check('failed character load shows a real Retry action',
    await page.locator('#pl2-status button').filter({ hasText: 'Retry' }).count() === 1);
  const qhalaResponse = page.waitForResponse(
    r => r.url().includes('/examples/qhala/Qhala.glb') && r.status() === 200,
    { timeout: 120000 }
  );
  await page.locator('#pl2-status button').filter({ hasText: 'Retry' }).click();
  const modelResponse = await qhalaResponse;
  check('Retry downloads the actual Qhala GLB', modelResponse.status() === 200, modelResponse.url());
  await page.waitForSelector('#pl2-screen-hud:not(.is-hidden)', { timeout: 120000 });
  check('Play waits until Qhala is loaded into the Lab runtime',
    await page.evaluate(() => window.PhysicsLabRuntime.getState().modelName === 'Qhala'));

  await page.click('#pl2-hud-openworld');
  await page.waitForSelector('#menusV6Root', { timeout: 30000 });
  await page.waitForFunction(() => {
    const lab = window.PhysicsLab && window.PhysicsLab.labs && window.PhysicsLab.labs.menusv6;
    if (!lab || !lab._state) return false;
    const s = lab._state();
    return s.renderState === 'ready' && s.playerModelAttached &&
      s.playerModelName === 'Qhala' && s.frameCount > 0 && s.npcs.length > 0;
  }, null, { timeout: 30000 });

  const ready = await state();
  check('Lab picker contains Live World v6',
    await page.locator('#labPicker [data-lab="menusv6"]').count() === 1);
  check('Open Lab world enters Live World v6',
    await page.locator('#labTitle').textContent() === 'Live World v6');
  check('town renders figures and the actual selected Qhala rig',
    ready.playerModelAttached && ready.playerModelName === 'Qhala' &&
      ready.npcCount >= 5 && ready.figureCount >= 6,
    'player rig=' + ready.playerModelName + ', NPCs=' + ready.npcCount + ', figures=' + ready.figureCount);
  check('world has rendered frames before it is called ready',
    ready.renderState === 'ready' && ready.frameCount > 0, String(ready.frameCount));

  const right = page.locator('#menusV6Root .v6-dpad button[aria-label="Right"]');
  check('D-pad right control is present and touch-sized',
    await right.count() === 1 && await right.evaluate(el => el.getBoundingClientRect().width >= 48));
  const before = ready.player.x;
  await right.dispatchEvent('pointerdown', { pointerId: 17, button: 0 });
  await page.waitForFunction(x => {
    const lab = window.PhysicsLab.labs.menusv6;
    return lab._state().player.x > x + 0.25;
  }, before, { timeout: 8000 });
  await right.dispatchEvent('pointerup', { pointerId: 17, button: 0 });
  await page.waitForFunction(() => !window.PhysicsLab.labs.menusv6._state().player.moving, null, { timeout: 5000 });
  const moved = await state();
  check('held D-pad moves the actual player continuously',
    moved.player.x > before + 0.25 && moved.playerModelWorldPosition.x === moved.player.x,
    before.toFixed(2) + ' -> ' + moved.player.x.toFixed(2));
  check('releasing D-pad stops movement', !moved.player.moving);

  await page.screenshot({ path: shots + '/game-flow-qhala-live-world-v6.png', timeout: 120000 });
  check('no uncaught browser errors', pageErrors.length === 0, pageErrors.slice(0, 3).join(' | '));
} catch (e) {
  check('gameplay flow completed without test exception', false, String(e));
  await page.screenshot({ path: shots + '/game-flow-failure.png', timeout: 30000 }).catch(() => {});
} finally {
  await browser.close();
}
if (checks.some(x => !x.ok)) process.exit(1);
