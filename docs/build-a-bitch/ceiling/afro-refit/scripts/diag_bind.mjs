// Where are the bind-inside verts (v1 vs v2 bakes)? Bucket by height band and
// horizontal radius from the body axis. Plus v2 guide-length / fringe stats,
// and the torso profile: SDF zero-crossing radius per height (the clearance
// the afro's low bands must respect).
import { readFileSync, writeFileSync } from 'node:fs';
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const S1 = await import('/home/hatch/workspace/_collision-20261109/work-afro/hair-strands-afro.js');
const S2 = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v2.js');
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
function loadBake(prefix) { const header = JSON.parse(readFileSync(prefix + '.json', 'utf8')); const b = readFileSync(prefix + '.bin'); return { header, bin: b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; }

for (const [tag, Solver, prefix] of [['v1', S1, CB + 'megami-afro-strands'], ['v2', S2, '/home/hatch/workspace/_afro-refit-20261110/work/bake/megami-afro-v2-strands']]) {
  const bake = loadBake(prefix);
  const sys = new Solver.StrandHairSystem(bake.header, bake.bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true });
  sys.setAnchor(IDENT(), IDENT());
  const nv = bake.header.counts.verts;
  const out = new Float32Array(nv * 3);
  sys.deform(out);
  const bands = {};
  let inside = 0;
  for (let v = 0; v < nv; v++) {
    const x = out[v * 3], y = out[v * 3 + 1], z = out[v * 3 + 2];
    const d = sdf.sample(x, y, z);
    if (d >= 0) continue;
    inside++;
    const h = y - 1.4802, r = Math.hypot(x, z + 0.0025);
    const key = `h ${h < -0.15 ? '<-0.15' : h < -0.05 ? '-0.15..-0.05' : h < 0.05 ? '-0.05..0.05' : h < 0.15 ? '0.05..0.15' : '>0.15'} r ${r < 0.10 ? '<0.10' : r < 0.15 ? '0.10..0.15' : r < 0.20 ? '0.15..0.20' : '>0.20'}`;
    bands[key] = (bands[key] || 0) + 1;
  }
  console.log(tag, 'bind inside', inside, JSON.stringify(bands, null, 0));
  if (tag === 'v2') {
    const lens = bake.header.guides.map(g => { let s = 0; for (let i = 1; i < g.points.length; i++) s += Math.hypot(g.points[i][0] - g.points[i-1][0], g.points[i][1] - g.points[i-1][1], g.points[i][2] - g.points[i-1][2]); return s; });
    const np_ = bake.header.guides.map(g => g.points.length);
    const fr = np_.filter(n => n <= 3).length;
    console.log('v2 guides: len p10 %.1fmm p50 %.1fmm p90 %.1fmm; particles/guide ≤3: %d, =4: %d, ≥5: %d'.replace('%.1f', (lens.sort((a,b)=>a-b)[100]*1000).toFixed(1)).replace('%.1f', (lens[500]*1000).toFixed(1)).replace('%.1f', (lens[900]*1000).toFixed(1)), fr, np_.filter(n => n === 4).length, np_.filter(n => n >= 5).length);
  }
}
// torso profile: for heights below the head joint, scan radial rays for the
// SDF zero crossing (max over azimuth = the clearance radius hair must clear)
console.log('torso profile (y, h rel head joint, max skin radius over azimuth):');
for (let y = 1.46; y >= 1.16; y -= 0.03) {
  let rmax = 0;
  for (let a = 0; a < 360; a += 6) {
    const th = a * Math.PI / 180, dx = Math.sin(th), dz = Math.cos(th);
    let prev = sdf.sample(0, y, -0.0025);
    for (let r = 0.01; r < 0.45; r += 0.005) {
      const d = sdf.sample(dx * r, y, -0.0025 + dz * r);
      if (prev < 0 && d >= 0) { if (r > rmax) rmax = r; break; }
      prev = d;
    }
  }
  console.log(`  y ${y.toFixed(2)} h ${(y - 1.4802).toFixed(3)} rmax ${rmax.toFixed(3)}`);
}
