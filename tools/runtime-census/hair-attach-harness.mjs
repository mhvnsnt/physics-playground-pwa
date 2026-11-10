// Driver for hair-attach-harness.html (body + head-rooted hair part, close views, shoulder-contact sweep).
// Jobs: {body, hair?, dx,dy,dz, clip, t, view(front|side|back|q34|shoulder), d, sweep?, out}
// Usage: BASE=http://localhost:18931/ node tools/runtime-census/hair-attach-harness.mjs jobs.json-string
import { chromium } from 'playwright';
const b = await chromium.launch({ args: ['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 640, height: 640 } });
for (const job of JSON.parse(process.argv[2])) {
  const q = new URLSearchParams(job).toString();
  await p.goto((process.env.BASE || 'http://localhost:18931/') + 'tools/runtime-census/hair-attach-harness.html?' + q);
  await p.waitForFunction(() => window.__done, null, { timeout: 300000 });
  const d = await p.evaluate(() => window.__done);
  await p.locator('#c').screenshot({ path: job.out });
  console.log(job.out, JSON.stringify(d));
}
await b.close();
