// Runtime census of every registry model through the game's own loader stack
// (GLTFLoader + vendored meshopt decoder + ModelPrep.realClips + AnimStack.build),
// i.e. the exact gate the Models viewer uses to decide 'animated' vs 'named gap'.
// Usage: python3 -m http.server 18931 (repo root) ; BASE=http://localhost:18931/ [ONLY=6,23] node tools/runtime-census/census.mjs > census.json
// Needs: npm i playwright (chromium).
import { chromium } from 'playwright';
const base = process.env.BASE || 'http://localhost:8765/';
const only = process.env.ONLY ? process.env.ONLY.split(',').map(Number) : null;
const b = await chromium.launch({ args: ['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist'] });
const p = await b.newPage();
p.on('pageerror', e => console.error('PAGEERR', e.message));
await p.goto(base + 'index.html', { waitUntil: 'load' });
await p.waitForFunction(() => window.THREE && THREE.GLTFLoader && window.MeshoptDecoder && window.AnimStack && window.ModelPrep && window.MODELS_DATA, null, { timeout: 60000 });
const res = await p.evaluate(async (only) => {
  const M = window.MODELS_DATA.models || window.MODELS_DATA; const out = [];
  for (let i = 0; i < M.length; i++) {
    if (only && !only.includes(i)) continue;
    const e = M[i]; const url = e.url || ((e.base || 'examples/quaternius/') + e.file);
    const L = new THREE.GLTFLoader(); L.setMeshoptDecoder(window.MeshoptDecoder);
    try {
      const g = await new Promise((r, j) => L.load(url, r, null, j));
      const obj = g.scene; obj.animations = g.animations || [];
      let bones = 0; obj.traverse(o => { if (o.isBone) bones++; });
      const clips = ModelPrep.realClips(obj);
      const st = clips.length ? AnimStack.build(clips) : null;
      const gap = bones > 0 && (!clips.length || !st.armMotion);
      out.push({ i, name: e.name, bones, all: obj.animations.map(c => c.name + ':' + c.duration.toFixed(2)), real: clips.length, armMotion: st ? st.armMotion : null, gap });
    } catch (err) { out.push({ i, name: e.name, error: String(err && err.message || err) }); }
  }
  return out;
}, only);
console.log(JSON.stringify(res, null, 1));
await b.close();
