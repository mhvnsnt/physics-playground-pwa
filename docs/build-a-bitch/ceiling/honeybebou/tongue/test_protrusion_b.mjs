// LANE B — seed-free protrusion test, three variants (isolate the cause).
// Diagnosis to test: Lane 3's seed-free negative result (tip UP, width +68%)
// may be confounded by TWO separate defects:
//   (1) COMPOUNDING: honeybebou-tongue-drive.mjs multiplies the CURRENT
//       edge rest by the factor every frame (world.edges[i].rest *= next),
//       which is only correct when driveTongue resets the rest from bind
//       each frame first (as the full runner does). In a standalone test
//       WITHOUT driveTongue, the rest compounds: bind x f1 x f2 x ... x f60
//       -> transverse rests collapse toward ~0 and the volume constraint
//       can only answer by bulging the tet outward.
//   (2) MISSING LONGITUDINAL LENGTHENING: even with correct rests, the old
//       formula only shortens transverse edges while longitudinal rests stay
//       at bind length, so the volume constraint cannot extend the tongue
//       along Y — it restores volume by WIDENING instead.
// Variants (from bind, no seed, no anchors, ramp ext 0->1 over 60 frames,
// 8 substeps x 2 iterations, same as the full runner):
//   A: OLD as Lane 3 ran it (createProtrusionDriver per frame, no
//      driveTongue) — control, should reproduce the negative result.
//   B: OLD formula, ABSOLUTE rests (transverse x s only, rest set from
//      bind each frame) — isolates defect (1).
//   C: NEW hydrostat-consistent rests: transverse x s AND longitudinal
//      x 1/s^2, via the exact per-edge length ratio under the
//      volume-preserving deformation:
//        target = sqrt(s^2*wCross + lam^2*wLong), s = 1-GAIN*e,
//        lam = 1/s^2, wCross = dx^2+dz^2, wLong = dy^2.
//      Absolute rests from bind each frame — isolates defect (2).
// Measures: tip displacement (forward = -Y, up = +Z), free-node width
// (X extent), total volume vs bind.
import { readFileSync } from 'node:fs';
import { buildTongueWorld } from './w8w9/xpbd-tongue.mjs';
import { createProtrusionDriver } from './honeybebou-tongue-drive.mjs';

const tet = JSON.parse(readFileSync('./w8w9/adri-tongue-tet.json', 'utf8'));
const GAIN = 0.20, SLEW = 0.02;

function measure(world, tip, tipRest, v0) {
  let mn = Infinity, mx = -Infinity;
  for (let i = 0; i < world.n; i++) {
    if (world.invMass[i] === 0) continue;
    mn = Math.min(mn, world.pos[i * 3]); mx = Math.max(mx, world.pos[i * 3]);
  }
  const t = [world.pos[tip * 3], world.pos[tip * 3 + 1], world.pos[tip * 3 + 2]];
  return {
    tipFwdMm: -((t[1] - tipRest[1]) * 1000),   // forward = -Y
    tipUpMm: (t[2] - tipRest[2]) * 1000,
    widthMm: (mx - mn) * 1000,
    volPct: ((world.totalVolume() - v0) / v0) * 100,
  };
}

function runVariant(name, mode) {
  const tongue = buildTongueWorld(tet, {});
  const { world, edgeList } = tongue;
  const { drive: protrudeOld } = createProtrusionDriver(tongue);
  const scales = new Float32Array(edgeList.length).fill(1);
  const v0 = world.restVolume();
  const tip = tongue.tipNode;
  const tipRest = [world.pos[tip * 3], world.pos[tip * 3 + 1], world.pos[tip * 3 + 2]];
  const m0 = measure(world, tip, tipRest, v0);
  const rows = [];
  for (let f = 0; f <= 60; f++) {
    const ext = Math.min(1, f / 60);
    if (mode === 'A') {
      protrudeOld({ ext }); // compounds: no driveTongue reset in this test
    } else if (mode === 'B') {
      const s = 1 - GAIN * ext;
      for (let e = 0; e < edgeList.length; e++) {
        const [dx, , dz] = edgeList[e].dir;
        const wCross = dx * dx + dz * dz;
        const target = Math.max(0.55, 1 - GAIN * ext * wCross);
        const cur = scales[e];
        const next = cur + Math.max(-SLEW, Math.min(SLEW, target - cur));
        scales[e] = next;
        world.edges[e].rest = edgeList[e].rest * next; // absolute from bind
      }
    } else { // C: hydrostat-consistent
      const s = 1 - GAIN * ext;
      const lam = 1 / (s * s);
      for (let e = 0; e < edgeList.length; e++) {
        const [dx, dy, dz] = edgeList[e].dir;
        const wCross = dx * dx + dz * dz, wLong = dy * dy;
        const target = Math.max(0.55, Math.min(2.0, Math.sqrt(s * s * wCross + lam * lam * wLong)));
        const cur = scales[e];
        const next = cur + Math.max(-SLEW, Math.min(SLEW, target - cur));
        scales[e] = next;
        world.edges[e].rest = edgeList[e].rest * next; // absolute from bind
      }
    }
    world.step(1 / 30, 8, 2);
    world.step(1 / 30, 8, 2);
    if (f % 15 === 0 || f === 60) rows.push({ f, ext: +ext.toFixed(2), ...measure(world, tip, tipRest, v0) });
  }
  const last = rows[rows.length - 1];
  console.log(`\n== ${name} ==`);
  console.log(`  bind width ${m0.widthMm.toFixed(2)} mm, bind volume ${(v0 * 1e6).toFixed(3)} cm^3`);
  for (const r of rows) {
    console.log(`  f${r.f} ext=${r.ext}: tipFwd ${r.tipFwdMm.toFixed(2)} mm, tipUp ${r.tipUpMm.toFixed(2)} mm, width ${r.widthMm.toFixed(2)} mm, vol ${r.volPct.toFixed(2)}%`);
  }
  console.log(`  FINAL: tip forward ${last.tipFwdMm.toFixed(2)} mm, tip up ${last.tipUpMm.toFixed(2)} mm, ` +
    `width ${last.widthMm.toFixed(2)} mm (${(((last.widthMm - m0.widthMm) / m0.widthMm) * 100).toFixed(1)}% vs bind), vol ${last.volPct.toFixed(2)}%`);
  return { name, mode, last, width0: m0.widthMm };
}

const A = runVariant('A: OLD as Lane 3 ran it (compounding)', 'A');
const B = runVariant('B: OLD formula, absolute rests', 'B');
const C = runVariant('C: NEW hydrostat-consistent rests', 'C');
console.log('\n== VERDICT ==');
for (const r of [A, B, C]) {
  console.log(`${r.name}: tipFwd ${r.last.tipFwdMm.toFixed(1)} mm, tipUp ${r.last.tipUpMm.toFixed(1)} mm, ` +
    `width ${(((r.last.widthMm - r.width0) / r.width0) * 100).toFixed(1)}%, vol ${r.last.volPct.toFixed(1)}%`);
}
console.log('Hydrostat target at ext=1 (GAIN 0.20, s=0.80): width -20%, tip forward > 0, vol ~0%.');
console.log('Full -29% thinning needs s = 1/sqrt(2) = 0.707, i.e. GAIN ~0.29 — a GAIN change, not a new mechanism.');
