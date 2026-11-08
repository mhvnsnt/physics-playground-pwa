const puppeteer = require('/home/hatch/workspace/five-other-v2/chrome-test/pw/node_modules/puppeteer-core');
(async () => {
  const browser = await puppeteer.launch({ executablePath: '/home/hatch/workspace/five-other-v2/chrome-test/chrome-linux64/chrome', args: ['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--user-data-dir=/home/hatch/workspace/favorites-boot-work/chrome-profile4'], headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 844, height: 390, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await page.goto('http://127.0.0.1:8903/', { waitUntil: 'networkidle0', timeout: 90000 });
  await page.waitForFunction('window.__boot', { timeout: 30000 });
  await page.evaluate(() => window.__boot.hideAll());
  await page.waitForFunction('document.querySelectorAll("#modelList .model-chip").length > 5', { timeout: 30000 });
  await page.evaluate(() => { const chips = document.querySelectorAll('#modelList .model-chip'); for (const c of chips) { const n = c.querySelector('.mc-name'); if (n && n.textContent.trim() === 'Pond') { c.click(); break; } } });
  try { await page.waitForFunction('window.__viewerTest && window.__viewerTest.current() && window.__viewerTest.current().entry.name === "Pond"', { timeout: 90000 }); console.log('POND_LOADED'); } catch (e) { console.log('POND_TIMEOUT'); }
  await new Promise(r => setTimeout(r, 2000));
  const dims = await page.evaluate(() => { const cv = document.getElementById('viewer'); const w = document.getElementById('viewerWrap'); return { canvas: [cv.clientWidth, cv.clientHeight], wrap: [w.clientWidth, w.clientHeight] }; });
  console.log('DIMS', JSON.stringify(dims));
  await page.screenshot({ path: '/home/hatch/workspace/favorites-boot-work/shots/05-pond-model-landscape.png' });
  await browser.close();
})().catch(e => { console.error('FATAL ' + e.stack); process.exit(1); });
