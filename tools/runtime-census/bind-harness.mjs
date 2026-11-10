// Plain three.js harness (vendored three r147 + meshopt) that renders one GLB at bind pose or at
// clip time t, framed on the skeleton. Used for before/after stills of the SAME frame.
// Usage: BASE=http://localhost:18931/ node tools/runtime-census/bind-harness.mjs '[{"f":"../../examples/megami/Megami.glb","clip":"MegamiWalk","t":"0.25","side":"1","out":"/tmp/a.png"}]'
import { chromium } from 'playwright';
const b = await chromium.launch({ args: ['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 480, height: 640 } });
for (const job of JSON.parse(process.argv[2])) {
  const q = new URLSearchParams(job).toString();
  await p.goto((process.env.BASE || 'http://localhost:18931/') + 'tools/runtime-census/bind-harness.html?' + q);
  await p.waitForFunction(() => window.__done, null, { timeout: 300000 });
  const d = await p.evaluate(() => window.__done);
  await p.locator('#c').screenshot({ path: job.out });
  console.log(job.out, JSON.stringify(d));
}
await b.close();
