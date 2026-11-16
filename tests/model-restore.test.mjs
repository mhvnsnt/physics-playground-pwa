import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url);
const THREE = req('../vendor/three/three.min.js');
const MR = req('../lab/core/model-restore.js')(THREE);

/* two-bone vertical strip skinned to bones at y=0 and y=1 */
function rig(weights) {
  const g = new THREE.BufferGeometry();
  const pos = [], idx = [], si = [], sw = [];
  for (let r = 0; r <= 4; r++) for (let c = 0; c < 2; c++) {
    pos.push(c * 0.2, r * 0.5, 0);
    si.push(0, 1, 0, 0); const w = weights(r); sw.push(...w);
  }
  for (let r = 0; r < 4; r++) { const a = r * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4));
  g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4));
  g.setIndex(idx);
  const b0 = new THREE.Bone(), b1 = new THREE.Bone(); b0.name = 'hips'; b1.name = 'spine'; b1.position.y = 1; b0.add(b1);
  const m = new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial());
  const root = new THREE.Group(); root.add(b0); root.add(m);
  root.updateMatrixWorld(true);
  m.bind(new THREE.Skeleton([b0, b1]));
  return { root, m, b0, b1 };
}
test('renormalizes weights and fixes unweighted / NaN influences', () => {
  const { m } = rig(r => r === 0 ? [0, 0, 0, 0] : r === 1 ? [NaN, 0.5, 0, 0] : [0.5, 0.25, 0, 0]);
  const w = MR.fixWeights(m);
  assert.ok(w.unweighted >= 2 && w.bad >= 2 && w.renormalized >= 6, JSON.stringify(w));
  const sw = m.geometry.attributes.skinWeight;
  for (let i = 0; i < sw.count; i++) assert.ok(Math.abs(sw.getX(i) + sw.getY(i) + sw.getZ(i) + sw.getW(i) - 1) < 1e-5);
});
test('rebuilds singular bind inverses', () => {
  const { m } = rig(() => [1, 0, 0, 0]);
  m.skeleton.boneInverses[1].set(0,0,0,0, 0,0,0,0, 0,0,0,0, 0,0,0,0);
  assert.equal(MR.fixBind(m), 1);
  assert.ok(Math.abs(m.skeleton.boneInverses[1].determinant()) > 0.5);
});
test('clean rig at rest: no stretch, no issues', () => {
  const { root } = rig(r => r < 2 ? [1, 0, 0, 0] : [0, 1, 0, 0]);
  const rep = MR.restore(root);
  assert.equal(rep.skinned, 1); assert.equal(rep.issues.length, 0, rep.issues.join());
  assert.ok(rep.stretchAfter < 1.01);
});
test('detects stretch from a stale bind pose and fixes it by re-binding to rest', () => {
  const { root, b1, m } = rig(r => r < 2 ? [1, 0, 0, 0] : [0, 1, 0, 0]);
  b1.position.y = 3; root.updateMatrixWorld(true);       /* rest no longer matches bind: strip tears */
  const rep = MR.restore(root);
  assert.ok(rep.stretchBefore > 1.5, JSON.stringify(rep));
  assert.equal(rep.rebindToRest, 1);
  assert.ok(rep.stretchAfter < 1.01, JSON.stringify(rep));
});
test('rigid posing is not flagged as a deformation bug', () => {
  const { root, b0 } = rig(r => r < 2 ? [1, 0, 0, 0] : [0, 1, 0, 0]);
  b0.rotation.z = 0.7; root.updateMatrixWorld(true);
  const rep = MR.restore(root);
  assert.equal(rep.rebindToRest, 0); assert.ok(rep.stretchAfter < 1.01, JSON.stringify(rep));
});
test('checkDeformation measures runtime stretch', () => {
  const { root, b1 } = rig(r => r < 2 ? [1, 0, 0, 0] : [0, 1, 0, 0]);
  assert.ok(MR.checkDeformation(root).worstRatio < 1.01);
  b1.position.y = 2.5; assert.ok(MR.checkDeformation(root).worstRatio > 1.5);
});
