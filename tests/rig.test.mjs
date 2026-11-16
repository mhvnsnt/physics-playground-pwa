import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
const R = createRequire(import.meta.url)('../lab/core/rig.js');
test('classifies common naming schemes', () => {
  assert.equal(R.classify('mixamorig:LeftUpLeg'), 'leftUpperLeg');
  assert.equal(R.classify('DEF-thigh.L'), 'leftUpperLeg');
  assert.equal(R.classify('DEF-shin.R'), 'rightLowerLeg');
  assert.equal(R.classify('mixamorig:Hips'), 'hips');
  assert.equal(R.classify('Head'), 'head');
  assert.equal(R.classify('LowerArm.L'), 'leftLowerArm');
  assert.equal(R.classify('Ponytail_02'), 'accessory');
});
test('analyze prefers DEF- bones', () => {
  const m = R.analyze(['ORG-thigh.L', 'DEF-thigh.L', 'hips']);
  assert.equal(m.leftUpperLeg, 'DEF-thigh.L'); assert.equal(m.hips, 'hips');
});
test('two-bone IK preserves lengths and reaches target', () => {
  const a=[0,1,0], b=[0,0.5,0.05], c=[0,0,0], t=[0.3,0.3,0];
  const r = R.twoBoneIK(a, b, c, t, [0,0.5,1]);
  const d=(u,v)=>Math.hypot(u[0]-v[0],u[1]-v[1],u[2]-v[2]);
  assert.ok(Math.abs(d(a,r.mid)-d(a,b))<1e-6); assert.ok(Math.abs(d(r.mid,r.end)-d(b,c))<1e-6);
  assert.ok(d(r.end,t)<1e-5); assert.ok(r.mid[2]>0, 'bends toward pole');
});

test('Auto-Rig Pro .x names and sided pelvis', () => {
  assert.equal(R.classify('head.x'), 'head');
  assert.equal(R.classify('root.x'), 'hips');
  assert.equal(R.classify('DEF-pelvis.L'), 'accessory');
  assert.equal(R.analyze(['c_thigh_b.l', 'thigh.l']).leftUpperLeg, 'thigh.l');
});

test('three.js-sanitized names (dots stripped)', () => {
  assert.equal(R.classify('DEF-thighL'), 'leftUpperLeg');
  assert.equal(R.classify('DEF-shinR'), 'rightLowerLeg');
  assert.equal(R.classify('thighl'), 'leftUpperLeg');
  assert.equal(R.classify('headx'), 'head');
  assert.equal(R.classify('DEF-thighL001'), 'accessory');
  assert.equal(R.analyze(['root', 'hips']).hips, 'hips');
});
