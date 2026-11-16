const puppeteer = require('/home/hatch/workspace/five-other-v2/chrome-test/pw/node_modules/puppeteer-core');
const fs = require('fs');
(async () => {
  const out = '/home/hatch/workspace/favorites-boot-work/shots';
  fs.mkdirSync(out, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: '/home/hatch/workspace/five-other-v2/chrome-test/chrome-linux64/chrome', args: ['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--user-data-dir=/home/hatch/workspace/favorites-boot-work/chrome-profile2'], headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  page.on('console', m => { if (m.type() === 'error') console.log('PAGEERR', m.text().slice(0, 300)); });
  page.on('pageerror', e => console.log('PAGEEXC', String(e).slice(0, 300)));
  await page.goto('http://127.0.0.1:8902/', { waitUntil: 'networkidle0', timeout: 90000 });
  await page.waitForFunction('window.__boot && document.getElementById("plBoot")', { timeout: 30000 });
  await new Promise(r => setTimeout(r, 800));
  const state0 = await page.evaluate(() => window.__boot.state());
  console.log('BOOT_STATE', JSON.stringify(state0));
  await page.screenshot({ path: out + '/01-boot.png' });
  console.log('shot 01 boot');
  // video frames helper
  let frame = 0;
  const snap = async () => { frame++; await page.screenshot({ path: out + '/frame-' + String(frame).padStart(4, '0') + '.png' }); };
  await snap();
  await page.click('#plStart'); await new Promise(r => setTimeout(r, 900)); await snap();
  await page.screenshot({ path: out + '/02-main-menu.png' }); console.log('shot 02 menu');
  await page.click('#plChars'); await new Promise(r => setTimeout(r, 900)); await snap();
  await page.screenshot({ path: out + '/03-character-select.png' }); console.log('shot 03 chars');
  // Adri row in character select -> Models tab, favorites box visible
  await page.evaluate(() => window.__boot.selectFavorite('Adri'));
  await new Promise(r => setTimeout(r, 1200)); await snap();
  await page.screenshot({ path: out + '/04-models-favorites.png' }); console.log('shot 04 models');
  // Served model already loaded at startup (Scarlett, first in list).
  // Qhala's repo file was verified at HEAD but was NOT copied into this
  // local test build, so its load would 404 here only — do not use it
  // for the render shot. Scarlett is the honest render shot.
  await page.evaluate(() => { const chips = document.querySelectorAll('#modelList .model-chip'); for (const c of chips) { const n = c.querySelector('.mc-name'); if (n && n.textContent.trim() === 'Scarlett') { c.click(); break; } } });
  try { await page.waitForFunction('window.__viewerTest && window.__viewerTest.current() && window.__viewerTest.current().entry && window.__viewerTest.current().entry.name === "Scarlett"', { timeout: 60000 }); console.log('SCARLETT_LOADED'); } catch (e) { console.log('SCARLETT_LOAD_TIMEOUT'); }
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 1500)); await snap(); await snap();
  await page.screenshot({ path: out + '/05-scarlett-model.png' }); console.log('shot 05 scarlett');
  const cur = await page.evaluate(() => { try { const c = window.__viewerTest.current(); return c ? c.entry.name : null; } catch (e) { return 'ERR:' + e.message; } });
  console.log('CURRENT_MODEL', cur);
  // Lab tab -> picker
  await page.evaluate(() => { const b = document.querySelector('.tab-btn[data-tab="tab-lab"]'); if (b) b.click(); });
  await new Promise(r => setTimeout(r, 1500)); await snap();
  await page.screenshot({ path: out + '/06-lab-picker.png' }); console.log('shot 06 lab');
  const labs = await page.evaluate(() => { try { return window.__labTest ? window.__labTest.labs() : null; } catch (e) { return 'ERR'; } });
  console.log('LABS', labs ? labs.length + ' ' + labs.slice(0, 8).join(',') : labs);
  await browser.close();
  console.log('FRAMES', frame);
})().catch(e => { console.error('FATAL ' + e.stack); process.exit(1); });
