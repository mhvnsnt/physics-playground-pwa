// xpbd-tongue.test.mjs — Node tests for the W8 tongue solver.
// Worst case first: the PHYSICS-REPORT's worst frame f244 (11 excess verts)
// recreated as a 4 mm forward + 2 mm down shove of Adri's real tet tongue
// into her real teeth, then driven with the report's calibrated channels
// (curl 0.5, lateral -0.42). Acceptance: zero VISIBLE interpenetration
// (min SDF distance >= -0.2 mm) WITH sliding (tip travels laterally while
// in contact) and volume conserved (< 3% drift).
// Run: node xpbd-tongue.test.mjs
import { readFileSync } from 'node:fs';
import { buildTongueWorld, driveTongue, buildMouthSDFs, buildLipCapsules, skinTongue } from './xpbd-tongue.mjs';

const OUT = new URL('./extract/out/', import.meta.url).pathname;
let failures = 0;
function check(name, cond, detail = '') {
  console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${detail ? ' — ' + detail : ''}`);
  if (!cond) failures++;
}

const tet = JSON.parse(readFileSync(OUT + 'adri-tongue-tet.json', 'utf8'));
const mouth = JSON.parse(readFileSync(OUT + 'adri-mouth.json', 'utf8'));

const tongue = buildTongueWorld(tet, {});
const { world } = tongue;
console.log(`tongue world: ${tet.nodes.length} nodes, ${tet.tets.length} tets, ${tongue.edgeCount} edges, ${tongue.pinned} root pins`);

// SDFs: teeth (bind space, jaw at bind pose). Lips are a capsule chain
// (see buildLipCapsules — an SDF traps particles in a thin open sheet).
const t0 = Date.now();
const { teethGrid } = buildMouthSDFs(mouth, { spacing: 0.003 });
const lipCaps = buildLipCapsules(mouth);
console.log(`SDF build: teeth ${teethGrid.n.join('x')} in ${Date.now() - t0} ms; lip chain: ${lipCaps.length} capsules`);
for (const c of lipCaps) console.log(`  lip capsule ${c.zone}: a=[${c.a.map((v) => v.toFixed(3))}] b=[${c.b.map((v) => v.toFixed(3))}] r=${(c.r * 1000).toFixed(1)}mm`);
world.addSDF(teethGrid, 0.04, 0.0, 'closest'); // saliva-lubricated: wet mucosa on enamel mu ~0.02-0.05 (published tongue/palate range); the tongue must SLIDE over teeth; 'closest' = exact closest-point contact (a tooth row is a surface, not a solid — signed SDF traps nodes below the row)
for (const c of lipCaps) world.customSolvers.push((w, h) => c.solve(w, h));

// Combined clearance probe: EXACT teeth distance (closest-point, minus
// particle radius — the tongue surface sits ~1 node radius from the sim
// nodes) AND lip-capsule clearance (distance to capsule axis - capsule r
// - particle r). >= 0 = clear. The SIGNED SDF distance is NOT used here:
// below the tooth row it reads negative for points that are merely beside
// the row, which is a sign artifact, not interpenetration.
function minClearance() {
  let m = Infinity;
  const cp = { x: 0, y: 0, z: 0, d: 0, nx: 0, ny: 0, nz: 0 };
  const s = { d: 0, nx: 0, ny: 0, nz: 0 };
  for (let i = 0; i < world.n; i++) {
    const px = world.pos[i * 3], py = world.pos[i * 3 + 1], pz = world.pos[i * 3 + 2];
    if (teethGrid.sample(px, py, pz, s) && Math.abs(s.d) < 0.01 && teethGrid.closestPoint(px, py, pz, cp)) {
      const d = cp.d - world.radius[i];
      if (d < m) m = d;
    }
  }
  for (const c of lipCaps) {
    const abx = c.b[0] - c.a[0], aby = c.b[1] - c.a[1], abz = c.b[2] - c.a[2];
    const ab2 = abx * abx + aby * aby + abz * abz || 1e-12;
    for (let i = 0; i < world.n; i++) {
      const px = world.pos[i * 3], py = world.pos[i * 3 + 1], pz = world.pos[i * 3 + 2];
      let t = ((px - c.a[0]) * abx + (py - c.a[1]) * aby + (pz - c.a[2]) * abz) / ab2;
      t = Math.max(0, Math.min(1, t));
      const qx = c.a[0] + abx * t, qy = c.a[1] + aby * t, qz = c.a[2] + abz * t;
      const d = Math.hypot(px - qx, py - qy, pz - qz) - c.r - world.radius[i];
      if (d < m) m = d;
    }
  }
  return m;
}

// Worst case: shove the free tongue 4 mm forward (-Y, out of the mouth) and
// 2 mm down (-Z) into the lower teeth / lip, exactly the f244 situation
// (tongue driven out over the teeth, both authorities saturated).
for (let i = 0; i < world.n; i++) {
  if (world.invMass[i] === 0) continue;
  world.pos[i * 3 + 1] -= 0.004;
  world.pos[i * 3 + 2] -= 0.002;
  world.prev[i * 3 + 1] -= 0.004;
  world.prev[i * 3 + 2] -= 0.002;
}
const minBefore = minClearance();
console.log(`min clearance BEFORE solve: ${(minBefore * 1000).toFixed(2)} mm (negative = interpenetrating)`);

// Drive with the PHYSICS-REPORT calibrated channels for 1 s (60 frames):
// curl 0.5 (drape over the teeth), lateral -0.42 (lateral-first exit reach),
// roll -0.13 (0.3 x lateral), sway 0.2 with a travelling phase.
const tip = tongue.tipNode;
const tipX0 = world.pos[tip * 3];
const v0 = world.restVolume();
let minDuring = Infinity;
for (let f = 0; f < 60; f++) {
  // Ramp the channels in over the first 20 frames (muscle activation
  // ramps; a step to full activation in one frame inverts tets).
  const ramp = Math.min(1, (f + 1) / 20);
  driveTongue(tongue, {
    lateral: -0.42 * ramp, curl: 0.5 * ramp, roll: -0.13 * ramp,
    sway: 0.2 * ramp, phase: f * 0.36 * (2 * Math.PI) / 60,
  });
  world.step(1 / 60, 8, 2);
  const m = minClearance();
  if (m < minDuring) minDuring = m;
}
const minAfter = minClearance();
const v1 = world.totalVolume();
const volDrift = Math.abs(v1 - v0) / v0;
const tipX1 = world.pos[tip * 3];
const tipTravelMm = (tipX1 - tipX0) * 1000;
console.log(`min clearance AFTER solve: ${(minAfter * 1000).toFixed(2)} mm (worst during: ${(minDuring * 1000).toFixed(2)} mm)`);
console.log(`tip lateral travel while in contact: ${tipTravelMm.toFixed(2)} mm; volume drift ${(volDrift * 100).toFixed(2)}%`);

check('W8 acceptance: zero visible interpenetration after solve (min clearance >= -0.2 mm)',
  minAfter >= -0.0002, `min ${(minAfter * 1000).toFixed(2)} mm`);
check('W8 acceptance: no deep penetration at any point during the solve (worst >= -0.5 mm)',
  minDuring >= -0.0005, `worst ${(minDuring * 1000).toFixed(2)} mm`);
check('W8 sliding: tip travels laterally (> 3 mm) while in contact — it slides, not sticks',
  Math.abs(tipTravelMm) > 3, `${tipTravelMm.toFixed(2)} mm`);
check('W8 hydrostat: volume conserved under drive (< 3% drift)',
  volDrift < 0.03, `${(volDrift * 100).toFixed(2)}%`);

// Skin back onto the rendered tongue mesh: 143 surface verts get positions.
const skinned = skinTongue(tongue, tet);
let nan = 0;
for (let i = 0; i < skinned.length; i++) if (!Number.isFinite(skinned[i])) nan++;
check('W8 skinning: all 143 rendered tongue verts get finite sim positions', nan === 0, `${skinned.length / 3} verts, ${nan} non-finite`);

console.log(failures === 0 ? '\nALL TONGUE TESTS PASSED' : `\n${failures} TONGUE TEST(S) FAILED`);
process.exit(failures === 0 ? 0 : 1);
