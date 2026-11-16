// xpbd-core.test.mjs — Node tests for the shared XPBD core. Run: node xpbd-core.test.mjs
// Exit non-zero on any failure. No framework, no browser.
import { readFileSync } from 'node:fs';
import { XPBDWorld, SDFGrid } from './xpbd-core.mjs';

const OUT = new URL('./extract/out/', import.meta.url).pathname;
let failures = 0;
function check(name, cond, detail = '') {
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`);
  if (!cond) failures++;
}
function approx(a, b, tol) { return Math.abs(a - b) <= tol; }

// --- helpers: build a box SDF (closed solid, 12 tris) ----------------------
function boxTris() {
  const v = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
  const f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
    [2, 3, 7], [2, 7, 6], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]];
  const verts = new Float32Array(v.flat());
  return { verts, tris: f };
}

// --- Test 1: SDF cross-check vs Blender ground truth (Adri teeth) ----------
{
  const mouth = JSON.parse(readFileSync(OUT + 'adri-mouth.json', 'utf8'));
  const probes = JSON.parse(readFileSync(OUT + 'adri-teeth-sdf-probes.json', 'utf8')).probes;
  // Teeth in bind space (upper + lower together, as the Blender probe saw them).
  const lower = mouth.teeth_lower_jaw_local; // jaw-local; jaw is identity-ish in bind? NO — jaw matrix is rotated. Use bind-space rebuild:
  // Rebuild bind-space teeth verts from jaw-local lower + bind upper via the stored jaw matrix.
  const J = mouth.lowerJaw_matrix_local;
  function jawToBind(p) {
    return [
      J[0][0] * p[0] + J[0][1] * p[1] + J[0][2] * p[2] + J[0][3],
      J[1][0] * p[0] + J[1][1] * p[1] + J[1][2] * p[2] + J[1][3],
      J[2][0] * p[0] + J[2][1] * p[1] + J[2][2] * p[2] + J[2][3],
    ];
  }
  const verts = [];
  const tris = [];
  const up = mouth.teeth_upper_bind;
  up.verts.forEach((v) => verts.push(...v));
  up.tris.forEach((t) => tris.push(t));
  const off = up.verts.length;
  lower.verts.forEach((v) => verts.push(...jawToBind(v)));
  lower.tris.forEach((t) => tris.push(t.map((i) => i + off)));
  const t0 = Date.now();
  const grid = new SDFGrid(new Float32Array(verts), tris, 0.003, 0.006);
  const buildMs = Date.now() - t0;
  const s = { d: 0, nx: 0, ny: 0, nz: 0 };
  const errs = [];
  let signFlip = 0, sampled = 0;
  for (const pr of probes) {
    const r = grid.sample(pr.p[0], pr.p[1], pr.p[2], s);
    if (!r) continue;
    sampled++;
    errs.push(Math.abs(s.d - pr.sdf_m));
    if (Math.sign(s.d) !== Math.sign(pr.sdf_m) && Math.abs(pr.sdf_m) > 0.0005) signFlip++;
  }
  errs.sort((a, b) => a - b);
  const med = errs[Math.floor(errs.length / 2)];
  const p90 = errs[Math.floor(errs.length * 0.9)];
  const max = errs[errs.length - 1];
  console.log(`  SDF build: ${grid.n.join('x')} nodes, ${buildMs} ms; sampled ${sampled}/${probes.length} probes`);
  check('SDF vs Blender probes: median abs err < 1.5 mm', med < 0.0015, `median ${(med * 1000).toFixed(2)} mm, p90 ${(p90 * 1000).toFixed(2)} mm, max ${(max * 1000).toFixed(2)} mm, sign flips ${signFlip}/${sampled}`);
}

// --- Test 2: tet volume conservation (Adri tongue tet mesh) -----------------
{
  const tet = JSON.parse(readFileSync(OUT + 'adri-tongue-tet.json', 'utf8'));
  const n = tet.nodes.length;
  const pos = new Float32Array(n * 3);
  tet.nodes.forEach((p, i) => { pos[i * 3] = p[0]; pos[i * 3 + 1] = p[1]; pos[i * 3 + 2] = p[2]; });
  const invMass = new Float32Array(n).fill(1);
  // Pin the tongue root (nodes within 6 mm of the most-posterior plane,
  // MAX Y in Adri bind space — tip is forward/min Y, root is back/max Y).
  const maxY = Math.max(...tet.nodes.map((p) => p[1]));
  for (let i = 0; i < n; i++) if (tet.nodes[i][1] > maxY - 0.006) invMass[i] = 0;
  const w = new XPBDWorld(pos, invMass, new Float32Array(n).fill(0.0015));
  const edgeSet = new Set();
  for (const t of tet.tets) {
    w.addTet(t[0], t[1], t[2], t[3], 1.0);
    for (const [a, b] of [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]]) {
      const k = Math.min(t[a], t[b]) + ':' + Math.max(t[a], t[b]);
      if (!edgeSet.has(k)) { edgeSet.add(k); w.addEdge(t[a], t[b], 0.9); }
    }
  }
  w.gravity = [0, 0, -9.81];
  const v0 = w.restVolume();
  const t0 = Date.now();
  for (let f = 0; f < 60; f++) w.step(1 / 60, 8, 2);
  const stepMs = (Date.now() - t0) / 60;
  const v1 = w.totalVolume();
  const change = Math.abs(v1 - v0) / v0;
  check('Tongue hydrostat: volume conserved under gravity (< 3% drift, 60 frames)', change < 0.03,
    `V0 ${(v0 * 1e6).toFixed(1)} cm^3 -> V ${(v1 * 1e6).toFixed(1)} cm^3 (${(change * 100).toFixed(2)}%), ${w.tets.length} tets, ${w.edges.length} edges, ${stepMs.toFixed(1)} ms/frame @8 substeps`);
  check('Tongue step cost < 16 ms/frame on this VM (60 fps budget)', stepMs < 16, `${stepMs.toFixed(1)} ms/frame`);
}

// --- Test 3: SDF contact push-out (no penetration after settle) ------------
{
  const { verts, tris } = boxTris();
  const grid = new SDFGrid(verts, tris, 0.05, 0.1);
  // Particle 5 cm above the box top (box top at z = 1 in local units; scale: use metres, box is 2 m — drop from z=1.3).
  const w = new XPBDWorld(new Float32Array([0, 0, 1.3]), new Float32Array([1]), new Float32Array([0.01]));
  w.gravity = [0, 0, -9.81];
  w.addSDF(grid, 0.5, 0.0);
  for (let f = 0; f < 120; f++) w.step(1 / 60, 10, 1);
  const s = { d: 0, nx: 0, ny: 0, nz: 0 };
  grid.sample(w.pos[0], w.pos[1], w.pos[2], s);
  check('SDF contact: particle rests ON the surface (d >= -0.1 mm), never inside', s.d >= -0.0001,
    `final z ${w.pos[2].toFixed(4)} m, SDF d ${(s.d * 1000).toFixed(2)} mm, contacts ${w.contacts}`);
}

// --- Test 4: sliding friction — mu=0 slides, mu=0.8 sticks ----------------
function slideRun(mu) {
  const { verts, tris } = boxTris();
  const grid = new SDFGrid(verts, tris, 0.05, 0.1);
  const w = new XPBDWorld(new Float32Array([0, 0, 1.02]), new Float32Array([1]), new Float32Array([0.01]));
  w.gravity = [0, 0, -9.81];
  w.addSDF(grid, mu, 0.0);
  // Give it tangential velocity +X by offsetting prev (Verlet velocity:
  // the offset is v * SUBSTEP h, not v * frame dt — prev is read per substep).
  w.prev[0] = w.pos[0] - 0.5 * (1 / 600);
  for (let f = 0; f < 60; f++) w.step(1 / 60, 8, 2);
  return w.pos[0]; // travelled in +X
}
{
  const xFree = slideRun(0.0);
  const xGrip = slideRun(0.8);
  check('Friction mu=0: particle SLIDES (travels > 0.25 m in 1 s at 0.5 m/s)', xFree > 0.25, `travel ${(xFree).toFixed(3)} m`);
  check('Friction mu=0.8: particle STICKS (travels < 30% of the free slide)', xGrip < 0.3 * xFree,
    `grip travel ${(xGrip).toFixed(3)} m vs free ${(xFree).toFixed(3)} m`);
}

// --- Test 5: vertex-ball self-collision separates overlap ------------------
{
  const w = new XPBDWorld(new Float32Array([0, 0, 0, 0.001, 0, 0]), new Float32Array([1, 1]), new Float32Array([0.002, 0.002]));
  w.selfCollide = true;
  w.step(1 / 60, 1, 1);
  const d = Math.hypot(w.pos[3] - w.pos[0], w.pos[4] - w.pos[1], w.pos[5] - w.pos[2]);
  check('Self-collision: overlapping vertex-balls separate to >= 0.95*(r1+r2)', d >= 0.95 * 0.004, `separation ${(d * 1000).toFixed(2)} mm`);
}

console.log(failures === 0 ? '\nALL TESTS PASSED' : `\n${failures} TEST(S) FAILED`);
process.exit(failures === 0 ? 0 : 1);
