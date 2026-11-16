const puppeteer = require('/home/hatch/workspace/five-other-v2/chrome-test/pw/node_modules/puppeteer-core');
const fs = require('fs');
(async () => {
  const out = '/home/hatch/workspace/favorites-boot-work/shots';
  const browser = await puppeteer.launch({ executablePath: '/home/hatch/workspace/five-other-v2/chrome-test/chrome-linux64/chrome', args: ['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--user-data-dir=/home/hatch/workspace/favorites-boot-work/chrome-profile3'], headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await page.goto('http://127.0.0.1:8903/', { waitUntil: 'networkidle0', timeout: 90000 });
  await page.waitForFunction('window.__boot', { timeout: 30000 });
  await page.evaluate(() => window.__boot.hideAll());
  // The viewer renders the list from models.json but does not auto-select
  // after that fetch, so tap Pond's chip explicitly.
  await page.waitForFunction('document.querySelectorAll("#modelList .model-chip").length > 5', { timeout: 30000 });
  await page.evaluate(() => { const chips = document.querySelectorAll('#modelList .model-chip'); for (const c of chips) { const n = c.querySelector('.mc-name'); if (n && n.textContent.trim() === 'Pond') { c.click(); break; } } });
  try { await page.waitForFunction('window.__viewerTest && window.__viewerTest.current() && window.__viewerTest.current().entry && window.__viewerTest.current().entry.name === "Pond"', { timeout: 90000 }); console.log('POND_LOADED'); } catch (e) { console.log('POND_LOAD_TIMEOUT'); }
  await page.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 2000));
  await page.screenshot({ path: out + '/05-pond-model.png' }); console.log('shot 05 pond');
  const cur = await page.evaluate(() => { try { const c = window.__viewerTest.current(); return c ? c.entry.name : null; } catch (e) { return 'ERR'; } });
  console.log('CURRENT_MODEL', cur);
  // Check the canvas is not all black: sample centre pixels via canvas data? Use a screenshot pixel check in node later. Here just report viewer state.
  await browser.close();
})().catch(e => { console.error('FATAL ' + e.stack); process.exit(1); });
