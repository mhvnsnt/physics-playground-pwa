// CDP driver for the lust-demo x11grab capture. Own code, same pattern as
// world_x11grab_driver.cjs. Navigates to lust-demo.html, waits until the
// module has loaded (window.__lustDemoReady), clicks Start, then waits until
// the demo reports done (window.__lustDemoDone). The video comes from ffmpeg
// x11grab; this driver only starts the demo at the right moment and confirms
// it finished. Fails fast if the page target crashes.
const fs = require('fs');
const PORT = 9223;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function getTargets() {
  const res = await fetch(`http://localhost:${PORT}/json`);
  return res.json();
}
function connect(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    let id = 0;
    const pending = new Map();
    ws.onmessage = (m) => {
      const msg = JSON.parse(m.data);
      if (msg.id && pending.has(msg.id)) {
        const { resolve: res, reject: rej } = pending.get(msg.id);
        pending.delete(msg.id);
        if (msg.error) rej(new Error(JSON.stringify(msg.error)));
        else res(msg.result);
      }
    };
    ws.onerror = reject;
    ws.onopen = () => resolve({
      send: (method, params = {}) => new Promise((res, rej) => {
        const mid = ++id;
        pending.set(mid, { resolve: res, reject: rej });
        ws.send(JSON.stringify({ id: mid, method, params }));
      }),
      close: () => ws.close(),
    });
  });
}
async function evalJs(cdp, expr) {
  const r = await cdp.send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 500));
  return r.result.value;
}

(async () => {
  let targets = [];
  for (let i = 0; i < 30; i++) {
    try { targets = await getTargets(); if (targets.length) break; } catch (e) {}
    await sleep(1000);
  }
  const page = targets.find((t) => t.type === 'page');
  if (!page) throw new Error('no page target: ' + JSON.stringify(targets));
  const cdp = await connect(page.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Page.navigate', { url: 'http://localhost:8901/lust-demo.html' });
  let ready = false;
  for (let i = 0; i < 60; i++) {
    await sleep(5000);
    try {
      ready = await evalJs(cdp, "window.__lustDemoReady === true");
    } catch (e) { console.log('TARGET CRASHED at ' + ((i + 1) * 5) + 's: ' + e.message); process.exit(2); }
    console.log(`[${(i + 1) * 5}s] ready=${ready}`);
    if (ready) break;
  }
  if (!ready) { console.log('NOT READY: demo module never loaded'); process.exit(2); }
  await evalJs(cdp, "document.getElementById('startBtn').click()");
  console.log('STARTED demo');
  let done = false;
  for (let i = 0; i < 24; i++) {
    await sleep(5000);
    try {
      done = await evalJs(cdp, "window.__lustDemoDone === true");
      const dbg = await evalJs(cdp, "document.getElementById('dbg').textContent");
      console.log(`[${(i + 1) * 5}s after start] done=${done} :: ${String(dbg).split('\n')[0]}`);
    } catch (e) { console.log('TARGET CRASHED during demo: ' + e.message); process.exit(2); }
    if (done) break;
  }
  console.log(done ? 'DONE: demo finished (slow path + fast track)' : 'NOT DONE: demo did not finish in time');
  process.exit(done ? 0 : 2);
})().catch((e) => { console.error('DRIVER FAILED: ' + e.message); process.exit(2); });
