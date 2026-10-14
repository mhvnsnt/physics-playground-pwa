import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const X = createRequire(import.meta.url)('../lab/core/xpbd.js');

test('pinned pendulum keeps its length', () => {
  const b = new X.Body([0,1,0, 1,1,0]); b.pin(0); X.addEdges(b, [0,1], 0);
  const s = new X.Solver(); s.add(b);
  for (let i = 0; i < 120; i++) s.step(1/60);
  const d = Math.hypot(b.x[3]-b.x[0], b.x[4]-b.x[1], b.x[5]-b.x[2]);
  assert.ok(Math.abs(d - 1) < 0.01, `len ${d}`);
  assert.ok(b.x[4] < 0.5, 'swung down');
});
test('tet volume preserved under ground squash', () => {
  const pos = [0,1,0, 1,1,0, 0,1,1, 0,2,0];
  const b = new X.Body(pos); X.addEdges(b,[0,1,0,2,0,3,1,2,1,3,2,3],1e-4); X.addTets(b,[0,1,2,3],0);
  const s = new X.Solver({ ground: 0 }); s.add(b);
  for (let i = 0; i < 180; i++) s.step(1/60);
  const v = X.Volume.rest6(b.x,0,1,2,3), v0 = X.Volume.rest6(new Float32Array(pos),0,1,2,3);
  assert.ok(Math.abs(v - v0) / Math.abs(v0) < 0.05, `vol ${v} vs ${v0}`);
  for (let i = 0; i < 4; i++) assert.ok(b.x[i*3+1] >= -1e-6);
});
test('stays finite (no blowup)', () => {
  const b = new X.Body([0,0,0, 0.1,0,0, 0.2,0,0]); b.pin(0);
  b.constraints.push(new X.ShapeMatch([0,1,2], 0.3)); X.addEdges(b,[0,1,1,2],0);
  const s = new X.Solver(); s.add(b);
  for (let i = 0; i < 600; i++) s.step(1/30);
  assert.ok(Array.from(b.x).every(Number.isFinite));
});
