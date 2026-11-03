// Full phone-sized acceptance path for the bright-menu -> Qhala -> Live World v6 journey.
// Run: node e2e/world-flow.mjs [baseUrl] [screenshotDir]
import { chromium } from 'playwright';
import { mkdirSync, readFileSync } from 'node:fs';

const base = process.argv[2] || 'http://127.0.0.1:8123/';
const shots = process.argv[3] || 'e2e-shots';
mkdirSync(shots, { recursive: true });

const errors = [], results = [], nonGetRequests = [];
const ok = (name, condition, detail = '') => results.push([condition ? 'PASS' : 'FAIL', name, detail]);
const browser = await chromium.launch({
  executablePath: process.env.CHROME_PATH || undefined,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required']
});
const page = await browser.newPage({
  viewport: { width: 390, height: 844 },
  deviceScaleFactor: 2,
  isMobile: true,
  hasTouch: true
});
page.setDefaultTimeout(30000);
// Exercise the normal HTML file-input fallback deterministically in headless CI.
await page.addInitScript(() => {
  Object.defineProperty(window, 'showOpenFilePicker', { value: undefined, configurable: true });
  Object.defineProperty(window, 'showDirectoryPicker', { value: undefined, configurable: true });
});
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
page.on('pageerror', e => errors.push(String(e)));
page.on('request', req => { if (!['GET', 'HEAD'].includes(req.method())) nonGetRequests.push(req.method() + ' ' + req.url()); });
const shot = name => page.screenshot({ path: `${shots}/world-${name}.png`, fullPage: true, timeout: 120000 });

try {
  await page.goto(base, { waitUntil: 'load' });
  await page.waitForSelector('#pl2-boot-start:visible', { timeout: 15000 });
  ok('bright menu is the startup entry', await page.locator('#pl2-root').isVisible());
  await shot('00-bright-menu');

  await page.locator('#pl2-boot-start').click();
  await page.waitForSelector('#pl2-screen-menu:not(.is-hidden)');
  await page.locator('#pl2-m-select').click();
  await page.waitForSelector('#pl2-screen-select:not(.is-hidden)');
  await page.locator('.pl2-card[data-name="Qhala"]').click();
  await page.waitForFunction(() => {
    const name = document.getElementById('pl2-select-hero-name');
    return !!name && name.textContent.trim() === 'Qhala';
  });
  ok('Qhala selected in Character Select', (await page.locator('#pl2-select-hero-name').textContent()).trim() === 'Qhala');
  await shot('01-qhala-selected');

  await page.locator('#pl2-s-play').click();
  await page.waitForFunction(() => {
    const status = document.getElementById('pl2-status');
    return !!status && status.textContent.includes('Qhala loaded') && status.textContent.includes('Open Lab world');
  }, null, { timeout: 45000 });
  ok('Play loads the selected Qhala preview', (await page.locator('#pl2-status').textContent()).includes('Qhala loaded'));
  ok('bright menu remains the active screen while the model loads', await page.locator('#pl2-root').isVisible());
  await shot('02-qhala-loaded');

  // Simulate the user's private phone GLB being selected from the device.
  // The fixture bytes are read by Playwright and supplied through the file
  // input; the app stores and parses them locally and never uploads them.
  await page.locator('#pl2-status button').filter({ hasText: 'Load final file from this device' }).click();
  await page.locator('#llInput').setInputFiles({
    name: 'qhala_phone_complete.glb',
    mimeType: 'model/gltf-binary',
    buffer: readFileSync('examples/qhala/Qhala.glb')
  });
  await page.waitForFunction(() => {
    const local = window.PhysiqueLabLocalModels;
    const status = document.getElementById('pl2-status');
    return local && local.isCurrentMatch('Qhala') && status && status.textContent.includes('device-only file ready');
  }, null, { timeout: 30000 });
  ok('final character file stays device-only',
    await page.evaluate(() => window.PhysiqueLabLocalModels.isCurrentMatch('Qhala')));
  ok('device-only import makes no network upload', nonGetRequests.length === 0, nonGetRequests.join(' | '));
  await shot('02b-qhala-device-only');

  await page.locator('#pl2-status button').filter({ hasText: 'Open Lab world' }).click();
  await page.waitForSelector('#menusV6Root', { timeout: 30000 });
  await page.waitForSelector('.v6-dpad .v6-btn', { timeout: 15000 });
  await page.waitForFunction(() => {
    const state = window.__labTest && window.__labTest.state('menusv6');
    return state && state.renderState === 'ready' && state.frameCount > 0 &&
      state.playerModelName === 'Qhala' && state.playerModelAttached &&
      state.playerModelMeshes > 0 && state.playerModelBones > 0 &&
      state.npcFigureCount >= 1 && state.townObjectCount >= 20;
  }, null, { timeout: 30000 });

  const world = await page.evaluate(() => window.__labTest.state('menusv6'));
  ok('Live World v6 is running', world.renderState === 'ready' && world.frameCount > 0);
  ok('Qhala is the selected 3D player in the Lab scene',
    world.playerModelName === 'Qhala' && world.playerModelAttached &&
    world.playerModelMeshes > 0 && world.playerModelBones > 0 && world.playerModelLocalOnly,
    JSON.stringify({ name: world.playerModelName, meshes: world.playerModelMeshes, bones: world.playerModelBones, localOnly: world.playerModelLocalOnly }));
  ok('town and figures are populated',
    world.townObjectCount >= 20 && world.npcFigureCount >= 1 && world.figureCount >= 2,
    JSON.stringify({ townObjects: world.townObjectCount, npcFigures: world.npcFigureCount, figures: world.figureCount }));
  await shot('03-live-world');

  // Verify the retained Library, Archive and About are actual v6 windows.
  await page.evaluate(() => window.PhysicsLabMenusV6.openWindow('main'));
  for (const [id, title] of [['library', 'Library'], ['archive', 'Archive'], ['about', 'About']]) {
    await page.locator('.v6-window-body button').filter({ hasText: title }).click();
    await page.waitForFunction(expected => {
      const node = document.querySelector('.v6-window-title');
      return !!node && node.textContent.trim() === expected;
    }, title);
    ok(title + ' opens as a separate world window',
      (await page.locator('.v6-window-title').textContent()).trim() === title);
  }
  const legacySections = await page.evaluate(() =>
    ['tab-library', 'tab-archive', 'tab-about'].every(id => !!document.getElementById(id))
  );
  ok('original Library, Archive and About sections remain in the app', legacySections);
  await shot('04-library-archive-about');

  // Creator and physics panels expose real range inputs, but clearly label
  // their values as preview state until rig/solver bindings are implemented.
  await page.evaluate(() => window.PhysicsLabMenusV6.openWindow('maker'));
  const makerRange = page.locator('.v6-window-body input[type="range"]').first();
  const makerKey = (await page.locator('.v6-slider-label span').first().textContent()).trim();
  const makerBefore = await page.evaluate(key => window.PhysicsLabMenusV6.MAKER[key], makerKey);
  const makerNext = makerBefore >= 100 ? 99 : makerBefore + 1;
  await makerRange.evaluate((el, value) => {
    el.value = String(value);
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }, makerNext);
  const makerAfter = await page.evaluate(key => window.PhysicsLabMenusV6.MAKER[key], makerKey);
  const makerNote = await page.locator('.v6-window-body .v6-card').first().textContent();
  ok('Maker slider updates preview state and says it is not a rig edit',
    makerAfter === makerNext && makerNote.includes('Preview values only'));

  await page.evaluate(() => window.PhysicsLabMenusV6.openWindow('physics'));
  const physicsNote = await page.locator('.v6-window-body .v6-card').first().textContent();
  ok('Physics panel states that it is not yet wired to the world solver',
    physicsNote.includes('not yet connected') && await page.locator('.v6-window-body input[type="range"]').count() > 0);
  await shot('04b-preview-controls');

  // Return to the live-world D-pad and prove a real UI press moves the player model.
  await page.evaluate(() => window.PhysicsLabMenusV6.openWindow('worldpreview'));
  await page.waitForSelector('.v6-dpad button');
  const beforeX = await page.evaluate(() => window.__labTest.state('menusv6').player.x);
  await page.locator('.v6-dpad button').filter({ hasText: 'Right' }).click();
  await page.waitForFunction(before => window.__labTest.state('menusv6').player.x > before + 0.1, beforeX, { timeout: 5000 });
  const afterX = await page.evaluate(() => window.__labTest.state('menusv6').player.x);
  ok('on-screen D-pad moves Qhala in the world', afterX > beforeX + 0.1, `${beforeX} -> ${afterX}`);
  await shot('05-dpad-moved');

  // Back to the Lab picker and verify Live World v6 is discoverable there.
  await page.locator('#labBack').click();
  await page.waitForFunction(() => {
    const picker = document.getElementById('labPicker');
    return picker && !picker.classList.contains('is-hidden') &&
      Array.from(picker.querySelectorAll('.lab-pick')).some(b => b.textContent.includes('Live World v6'));
  }, null, { timeout: 10000 });
  const labLabels = await page.locator('#labPicker .lab-pick').allTextContents();
  ok('Lab list contains Live World v6', labLabels.some(x => x.includes('Live World v6')), labLabels.join(' | '));
  await shot('06-lab-list');

  ok('no browser console or page errors', errors.length === 0, errors.slice(0, 5).join(' | '));
} catch (e) {
  errors.push(String(e));
  ok('acceptance flow completed without exception', false, String(e));
  await page.screenshot({ path: `${shots}/world-failure.png`, fullPage: true, timeout: 120000 }).catch(() => {});
} finally {
  console.log(JSON.stringify({ results, errors: errors.slice(0, 10) }, null, 2));
  await browser.close();
}
if (results.some(x => x[0] === 'FAIL') || errors.length) process.exit(1);
