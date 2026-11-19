// Localize v2-A settled defects: deep free particles + stretched-tri guides.
const { StrandHairSystem } = await import('/home/hatch/workspace/_afro-refit-20261110/scripts/hair-strands-v2.js');
const { BodySDF } = await import('/home/hatch/workspace/_collision-20261109/build/game/js/collision.js');
import { readFileSync } from 'node:fs';
const CB = '/home/hatch/workspace/_collision-20261109/baked/megami-v5/';
const W = '/home/hatch/workspace/_afro-refit-20261110/work';
const header = JSON.parse(readFileSync(W + '/bake/megami-afro-v2-strands.json', 'utf8'));
const binBuf = readFileSync(W + '/bake/megami-afro-v2-strands.bin');
const bin = binBuf.buffer.slice(binBuf.byteOffset, binBuf.byteOffset + binBuf.byteLength);
const colData = JSON.parse(readFileSync(CB + 'megami-collision.json', 'utf8'));
const sdfHeader = JSON.parse(readFileSync(CB + 'megami-body.sdf.json', 'utf8'));
const sdfBin = readFileSync(CB + 'megami-body.sdf.bin');
const sdf = new BodySDF(BodySDF.headerFromJSON(sdfHeader), new Int16Array(sdfBin.buffer, sdfBin.byteOffset, sdfBin.byteLength / 2));
const J = { Head: [0, 1.4802, -0.0025] };
const IDENT = () => { const m = new Float64Array(16); m[0] = m[5] = m[10] = m[15] = 1; return m; };
const SPH = colData.spheres.map(s => ({ c: [J[s.bone][0] + s.offset[0], J[s.bone][1] + s.offset[1], J[s.bone][2] + s.offset[2]], r: s.radius + (s.margin || 0), friction: s.friction ?? 0.35 }));
const sys = new StrandHairSystem(header, bin, { substeps: 3, iterations: 6, bendStiffness: 0.15, collision: true });
sys.setAnchor(IDENT(), IDENT());
sys.setCollision({ spheres: SPH, capsules: [], sdf: { body: sdf, fromWorld: IDENT(), toWorld: IDENT(), margin: 0, friction: 0.35 } });
for (let f = 0; f < 200; f++) sys.step(1 / 60);
const pos = sys.particlePositions();
const clusters = {};
let nDeep = 0;
for (let i = 0; i < sys.particleCount(); i++) {
  if (sys.invMass[i] === 0) continue;
  const d = sdf.sample(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]);
  if (d < -0.003) {
    nDeep++;
    const key = `x${pos[i * 3] >= 0 ? 'R' : 'L'} y${(pos[i * 3 + 1]).toFixed(2)} z${pos[i * 3 + 2] >= 0 ? 'F' : 'B'}`;
    clusters[key] = (clusters[key] || 0) + 1;
  }
}
console.log('free particles deeper than 3mm:', nDeep, 'of', sys.particleCount());
console.log(JSON.stringify(clusters, null, 1));
// guide of the deepest particle
let di = -1, dd = 0;
for (let i = 0; i < sys.particleCount(); i++) { const d = sdf.sample(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]); if (sys.invMass[i] !== 0 && -d > dd) { dd = -d; di = i; } }
console.log('deepest free particle', di, 'depth mm', (dd * 1000).toFixed(1), 'pos', [pos[di * 3], pos[di * 3 + 1], pos[di * 3 + 2]].map(v => v.toFixed(3)).join(','));
