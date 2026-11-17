// fsmp.test.mjs — W10 FSMP port tests (Node, no browser needed).
// Run: node --test fsmp.test.mjs  (from build/w10-fsmp/port/)
// The Ammo integration test loads the vendored ammo.wasm.js next door.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

import {
  parsePhysicsXml, convertFloat, convertInt, convertBool,
  readQuaternion, readAxisAngle, readVector3, readTransform,
} from './fsmp-xml.mjs';
import {
  RESET_PHYSICS, createFrameState, frameGate, splitSubsteps,
  advanceWindTime, windForceForBone, smoothWind,
} from './fsmp-frame.mjs';
import { stiffSpringStep, scaleStiffSpring, scaleFactor } from './fsmp-spring.mjs';
import { attachCbpc } from './fsmp-cbpc.mjs';
import { quatRotate } from './fsmp.mjs';

const HERE = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// S3 converters
// ---------------------------------------------------------------------------

test('convertFloat: comma, leading +, strict full consumption', () => {
  assert.equal(convertFloat('1,5'), 1.5);
  assert.equal(convertFloat('  +2.5  '), 2.5);
  assert.equal(convertFloat('-0.25'), -0.25);
  assert.equal(convertFloat('1e3'), 1000);
  assert.throws(() => convertFloat('1,5,2'), /not a float/);
  assert.throws(() => convertFloat('1.5 junk'), /not a float/);
  assert.throws(() => convertFloat('inf'), /not a float/);
  assert.throws(() => convertFloat('nan'), /not a float/);
  assert.throws(() => convertFloat(''), /not a float/);
});

test('convertInt: hex/octal/decimal + the +0x10 quirk', () => {
  assert.equal(convertInt('10'), 10);
  assert.equal(convertInt('0x10'), 16);
  assert.equal(convertInt('010'), 8);
  assert.equal(convertInt('0'), 0);
  assert.equal(convertInt('+7'), 7);
  assert.throws(() => convertInt('08'), /not a int/);
  assert.throws(() => convertInt('0X10'), /not a int/);
  assert.throws(() => convertInt('+0x10'), /not a int/);
  assert.throws(() => convertInt('12x'), /not a int/);
});

test('convertBool: exact spellings only', () => {
  assert.equal(convertBool('true'), true);
  assert.equal(convertBool('1'), true);
  assert.equal(convertBool('false'), false);
  assert.equal(convertBool('0'), false);
  assert.throws(() => convertBool('True'), /not a boolean/);
  assert.throws(() => convertBool('yes'), /not a boolean/);
  assert.throws(() => convertBool(''), /not a boolean/);
});

test('readQuaternion: zero -> identity, else normalised', () => {
  assert.deepEqual(readQuaternion({ attrs: { x: '0', y: '0', z: '0', w: '0' } }), { x: 0, y: 0, z: 0, w: 1 });
  const q = readQuaternion({ attrs: { x: '0', y: '0', z: '0', w: '2' } });
  assert.deepEqual(q, { x: 0, y: 0, z: 0, w: 1 });
  assert.throws(() => readQuaternion({ attrs: { x: '0', y: '0', z: '0' } }), /missing attribute/);
});

test('readAxisAngle: zero axis -> (1,0,0), angle 0', () => {
  assert.deepEqual(readAxisAngle({ attrs: { x: '0', y: '0', z: '0', angle: '1.2' } }), { axis: { x: 1, y: 0, z: 0 }, angle: 0 });
});

test('readVector3 / readTransform: defaults + unknown children skipped', () => {
  assert.deepEqual(readVector3({ attrs: { x: '1', y: '2', z: '3' } }), { x: 1, y: 2, z: 3 });
  const t = readTransform({
    children: [
      { type: 'element', name: 'basis', attrs: { x: '0', y: '0', z: '0', w: '1' }, children: [] },
      { type: 'element', name: 'origin', attrs: { x: '0.1', y: '0.2', z: '0.3' }, children: [] },
      { type: 'element', name: 'unknown-thing', attrs: {}, children: [] },
    ],
  });
  assert.deepEqual(t, { basis: { x: 0, y: 0, z: 0, w: 1 }, origin: { x: 0.1, y: 0.2, z: 0.3 } });
});

// ---------------------------------------------------------------------------
// S3 templates / bone naming / collision replace / frame last-wins
// ---------------------------------------------------------------------------

test('parsePhysicsXml: tassel example — templates, groups, first-mention bones', () => {
  const xml = readFileSync(join(HERE, 'study', 'fsmp-example-tassel.xml'), 'utf8');
  const sys = parsePhysicsXml(xml);
  // Bones: tassel_0..tassel_4 (first mention in document order).
  assert.deepEqual(sys.bones.map((b) => b.name), ['tassel_0', 'tassel_1', 'tassel_2', 'tassel_3', 'tassel_4']);
  // The unnamed bone-default flows into every bone: mass 0.5, damping 0.65.
  for (const b of sys.bones) {
    assert.equal(b.fields.mass.value, 0.5);
    assert.equal(b.fields.linearDamping.value, 0.65);
    assert.equal(b.fields.friction.value, 0.2);
    assert.equal(b.fields.restitution.value, 0);
    assert.equal(b.fields['gravity-factor'].value, 1);
    assert.equal(b.fields['margin-multiplier'].value, 0.2);
  }
  // 4 generic constraints chained 1->0, 2->1, 3->2, 4->3.
  assert.equal(sys.constraints.length, 4);
  assert.deepEqual(sys.constraints.map((c) => [c.bodyA, c.bodyB]), [
    ['tassel_1', 'tassel_0'], ['tassel_2', 'tassel_1'], ['tassel_3', 'tassel_2'], ['tassel_4', 'tassel_3'],
  ]);
  // Generic-default: linear limits 0/0, angular -1/1, linearDamping 2/2/2.
  for (const c of sys.constraints) {
    assert.deepEqual(c.fields.linearLowerLimit.value, { x: 0, y: 0, z: 0 });
    assert.deepEqual(c.fields.angularLowerLimit.value, { x: -1, y: -1, z: -1 });
    assert.deepEqual(c.fields.linearDamping.value, { x: 2, y: 2, z: 2 });
    assert.equal(c.fields.useLinearReferenceFrameA.value, false);
    assert.equal(c.frame.kind, 'frameInB');
  }
  assert.equal(sys.groups.length, 1);
  assert.equal(sys.groups[0].constraints.length, 4);
});

test('parsePhysicsXml: duplicate bone inert, template override wins, collision replace', () => {
  const xml = `<?xml version="1.0"?>
<system>
  <bone-default name="base"><mass>1</mass><linearDamping>0.5</linearDamping></bone-default>
  <bone-default><mass>2</mass></bone-default>
  <bone name="A" template="base"><mass>3</mass></bone>
  <bone name="a" />
  <per-vertex-shape>
    <can-collide-with-bone>A</can-collide-with-bone>
    <no-collide-with-bone>B</no-collide-with-bone>
  </per-vertex-shape>
  <conetwist-constraint bodyA="A" bodyB="B">
    <frameInA><basis x="0" y="0" z="0" w="1"/><origin x="0" y="0" z="0"/></frameInA>
    <frameInB><basis x="0" y="0" z="0" w="1"/><origin x="1" y="0" z="0"/></frameInB>
    <limitZ>0.6</limitZ><coneLimit>0.9</coneLimit>
  </conetwist-constraint>
</system>`;
  const sys = parsePhysicsXml(xml);
  // 'a' duplicate (case-folded) is inert; B created by first mention (shape ref).
  assert.deepEqual(sys.bones.map((b) => b.name), ['A', 'B']);
  // Concrete mass 3 wins over template 1; unnamed default mass 2 never applies (named template used).
  assert.equal(sys.bones[0].fields.mass.value, 3);
  assert.equal(sys.bones[0].fields.linearDamping.value, 0.5);
  // B has no fields of its own (created by mention, no <bone> element).
  assert.deepEqual(Object.keys(sys.bones[1].fields), []);
  // Collision replace semantics on the shape.
  assert.deepEqual(sys.shapes[0].collision['can-collide-with-bone'], ['A']);
  assert.deepEqual(sys.shapes[0].collision['no-collide-with-bone'], ['B']);
  // Frame: last one wins (frameInB). Cone aliases canonicalise (limitZ 0.9 wins — same field, later child).
  const c = sys.constraints[0];
  assert.equal(c.frame.kind, 'frameInB');
  assert.equal(c.fields.limitZ.value, 0.9);
});

test('parsePhysicsXml: non-system root throws; unknown template throws', () => {
  assert.throws(() => parsePhysicsXml('<foo/>'), /root element must be <system>/);
  assert.throws(() => parsePhysicsXml('<system><bone name="A" template="nope"/></system>'), /unknown template/);
});

// ---------------------------------------------------------------------------
// S1 frame pipeline
// ---------------------------------------------------------------------------

test('frameGate: skips below half a tick, caps at maxSubSteps, zeroes after step', () => {
  const s = createFrameState({ timeTick: 1 / 60, maxSubSteps: 4 });
  // First frame at 60fps: accumulated 1/60, avg 1/60, tick 1/60 -> 2*acc > tick, proceed.
  let g = frameGate(s, 1 / 60);
  assert.equal(g.proceed, true);
  assert.ok(Math.abs(g.remaining - 1 / 60) < 1e-9);
  s.accumulated = 0;
  // Tiny interval: accumulated 1/600 < tick/2 -> skip.
  g = frameGate(s, 1 / 600);
  assert.equal(g.proceed, false);
  // Huge interval (2s stall): remaining capped at tick*4.
  g = frameGate(s, 2);
  assert.equal(g.proceed, true);
  assert.ok(Math.abs(g.remaining - (1 / 60) * 4) < 1e-9);
});

test('splitSubsteps: fixed chunks + 1/300s tail rule', () => {
  assert.deepEqual(splitSubsteps(1 / 60, 1 / 60), [1 / 60]);
  const steps = splitSubsteps(0.05, 1 / 60);
  assert.equal(steps.length, 3); // 2 full chunks + remainder 0.05-2/60=0.0167 > 1/300
  assert.ok(Math.abs(steps[0] - 1 / 60) < 1e-12);
  assert.ok(Math.abs(steps[2] - (0.05 - 2 / 60)) < 1e-12);
  // Remainder <= 1/300 dropped.
  const steps2 = splitSubsteps(1 / 60 + 1 / 1000, 1 / 60);
  assert.deepEqual(steps2, [1 / 60]);
  assert.equal(RESET_PHYSICS, -10.0);
});

test('wind: force is finite, gust scale clamps, smoothing weights', () => {
  const r = windForceForBone({
    wind: { x: 2, y: 0, z: 0 }, windTime: 12.5,
    origin: { x: 0.1, y: 1.5, z: 0.2 }, velocity: { x: 0, y: 0, z: 0 },
    boneWindFactor: 1, systemWindFactor: 1,
  });
  assert.ok(r && Number.isFinite(r.force.x) && Number.isFinite(r.force.y) && Number.isFinite(r.force.z));
  assert.ok(Number.isFinite(r.pressureOffset.x));
  assert.equal(windForceForBone({
    wind: { x: 0, y: 0, z: 0 }, windTime: 0, origin: { x: 0, y: 0, z: 0 },
    velocity: { x: 0, y: 0, z: 0 }, boneWindFactor: 1, systemWindFactor: 1,
  }), null);
  const s = smoothWind({ x: 0, y: 0, z: 0 }, { x: 8, y: 0, z: 0 }, 8);
  assert.ok(Math.abs(s.x - 1) < 1e-12);
  assert.deepEqual(smoothWind({ x: 5, y: 0, z: 0 }, { x: 9, y: 0, z: 0 }, 0), { x: 5, y: 0, z: 0 });
  assert.ok(Math.abs(advanceWindTime(4095.95, 0.1) - 0.0) < 1e-9 || advanceWindTime(4095.95, 0.1) < 4096);
});

// ---------------------------------------------------------------------------
// S2 stiff spring
// ---------------------------------------------------------------------------

test('stiffSpringStep: in-range trapezoidal Hooke + damping clamp', () => {
  // delta=0.01, oldDiff=0, stiffness=100, damping=0, fps=60:
  // force = (0.01+0)/2*100 = 0.5; vel = (0.01-0)*60 = 0.6; friction 0.
  const r = stiffSpringStep({
    distance: 1.01, minDistance: 0.9, maxDistance: 1.1, equilibriumPoint: 1.0,
    stiffness: 100, damping: 0, oldDiff: 0, fps: 60, erp: 0.15,
  });
  assert.equal(r.inRange, true);
  assert.ok(Math.abs(r.force - 0.5) < 1e-12);
  assert.ok(Math.abs(r.newOldDiff - 0.01) < 1e-12);
  // Damping that would reverse the force is clamped to |force|.
  const r2 = stiffSpringStep({
    distance: 1.01, minDistance: 0.9, maxDistance: 1.1, equilibriumPoint: 1.0,
    stiffness: 100, damping: 1000, oldDiff: 0, fps: 60, erp: 0.15,
  });
  // vel = 0.6, friction = 600, force*friction > 0 so force += friction -> 600.5.
  assert.ok(Math.abs(r2.force - 600.5) < 1e-9);
  const r3 = stiffSpringStep({
    distance: 0.99, minDistance: 0.9, maxDistance: 1.1, equilibriumPoint: 1.0,
    stiffness: 100, damping: 1000, oldDiff: 0, fps: 60, erp: 0.15,
  });
  // delta=-0.01, force=-0.5, vel=-0.6, friction=-600, force*friction>0 -> force=-600.5.
  assert.ok(Math.abs(r3.force + 600.5) < 1e-9);
  // Damping opposing the spring (force>0, friction<0): shrinks but never reverses.
  const r4 = stiffSpringStep({
    distance: 1.01, minDistance: 0.9, maxDistance: 1.1, equilibriumPoint: 1.0,
    stiffness: 100, damping: 1000, oldDiff: 0.02, fps: 60, erp: 0.15,
  });
  // delta=0.01, oldDiff=0.02: force=(0.03)/2*100=1.5; vel=(0.01-0.02)*60=-0.6; friction=-600;
  // force*friction<0 -> force += clamp(-600,-1.5,1.5) = 1.5-1.5 = 0.
  assert.ok(Math.abs(r4.force - 0) < 1e-9);
});

test('stiffSpringStep: out-of-range hard ERP clamp, one-sided', () => {
  const r = stiffSpringStep({
    distance: 1.2, minDistance: 0.9, maxDistance: 1.1, equilibriumPoint: 1.0,
    stiffness: 100, damping: 5, oldDiff: 0, fps: 60, erp: 0.15,
  });
  assert.equal(r.inRange, false);
  assert.ok(Math.abs(r.err - 0.1) < 1e-12);
  assert.ok(Math.abs(r.clampImpulse - 60 * 0.15 * 0.1) < 1e-12);
  assert.equal(r.newOldDiff, 0); // oldDiff updated only in-range
});

test('scaleStiffSpring / scaleFactor: factor^3 on stiffness/damping', () => {
  const r = scaleStiffSpring({ minDistance: 1, maxDistance: 2, equilibriumPoint: 1.5, stiffness: 10, damping: 2 }, 2);
  assert.deepEqual(r, { minDistance: 2, maxDistance: 4, equilibriumPoint: 3, stiffness: 80, damping: 16 });
  assert.ok(Math.abs(scaleFactor(2, 1, 2, 1, 1, 1) - 2) < 1e-12);
  assert.ok(Math.abs(scaleFactor(2, 1, 1, 1, 1, 3) - 1.25) < 1e-12); // (2*1 + 1*3)/4
});

// ---------------------------------------------------------------------------
// Ammo integration: build a 2-bone chain, step it, benchmark it
// ---------------------------------------------------------------------------

test('ammo integration: kinematic root follows pose, dynamic bone falls + spring holds', async () => {
  const { default: AmmoFactory } = await import('./vendor/ammo/ammo.wasm.js');
  const Ammo = await AmmoFactory();
  const { createFsmpSystem, loadSystem, stepFrame, resetSystem } = await import('./fsmp.mjs');

  const xml = `<?xml version="1.0"?>
<system>
  <bone-default>
    <mass>0.5</mass><inertia x="20" y="20" z="20"/>
    <linearDamping>0.65</linearDamping><angularDamping>0.65</angularDamping>
    <friction>0.2</friction><restitution>0</restitution>
    <gravity-factor>1</gravity-factor><margin-multiplier>0.2</margin-multiplier>
  </bone-default>
  <bone name="root"><mass>0</mass></bone>
  <bone name="tip"/>
  <generic-constraint-default>
    <frameInB><basis x="0" y="0" z="0" w="1"/><origin x="0" y="0" z="0"/></frameInB>
    <useLinearReferenceFrameA>false</useLinearReferenceFrameA>
    <linearLowerLimit x="0" y="0" z="0"/><linearUpperLimit x="0" y="0" z="0"/>
    <angularLowerLimit x="-1" y="-1" z="-1"/><angularUpperLimit x="1" y="1" z="1"/>
    <linearStiffness x="0" y="0" z="0"/><angularStiffness x="0" y="0" z="0"/>
    <linearDamping x="2" y="2" z="2"/><angularDamping x="0" y="0" z="0"/>
    <linearEquilibrium x="0" y="0" z="0"/><angularEquilibrium x="0" y="0" z="0"/>
  </generic-constraint-default>
  <constraint-group>
    <generic-constraint bodyA="tip" bodyB="root"/>
  </constraint-group>
  <stiffspring-constraint bodyA="tip" bodyB="root">
    <minDistanceFactor>0.9</minDistanceFactor><maxDistanceFactor>1.1</maxDistanceFactor>
    <stiffness>50</stiffness><damping>2</damping><equilibrium>0.5</equilibrium>
  </stiffspring-constraint>
</system>`;
  const parsed = parsePhysicsXml(xml);
  assert.equal(parsed.bones.length, 2);

  // Mock skeleton: root at origin, tip 0.1 m below (hanging chain).
  const poses = new Map([
    ['root', { q: { x: 0, y: 0, z: 0, w: 1 }, p: { x: 0, y: 1.0, z: 0 }, scale: 1 }],
    ['tip', { q: { x: 0, y: 0, z: 0, w: 1 }, p: { x: 0, y: 0.9, z: 0 }, scale: 1 }],
  ]);
  const skeleton = {
    getBonePose: (n) => poses.get(n.toLowerCase()) || poses.get(n),
    setBonePose: (n, pose) => poses.set(n.toLowerCase(), pose),
  };
  const sys = createFsmpSystem(Ammo);
  loadSystem(sys, parsed, skeleton);
  assert.equal(sys.boneList.length, 2);
  assert.equal(sys.stiffSprings.length, 1);
  assert.equal(sys.constraints.length, 1);
  // Root is kinematic (mass 0), tip is dynamic (mass 0.5).
  assert.equal(sys.bones.get('root').isKinematic(), true);
  assert.equal(sys.bones.get('tip').isKinematic(), false);

  // Reset, then step 60 frames at 60 Hz. The tip must fall below its rest
  // pose under gravity but stay attached (spring + 6DoF hold it near 0.1 m
  // from the root, not in free fall, not NaN, not exploded).
  resetSystem(sys);
  const t0 = performance.now();
  let stepped = 0;
  for (let f = 0; f < 60; f++) {
    const r = stepFrame(sys, 1 / 60);
    if (r.stepped) stepped++;
  }
  const elapsed = performance.now() - t0;
  assert.ok(stepped > 0, 'at least one frame stepped');
  const tipPose = poses.get('tip');
  assert.ok(Number.isFinite(tipPose.p.x) && Number.isFinite(tipPose.p.y) && Number.isFinite(tipPose.p.z), 'tip pose finite');
  const rootPose = poses.get('root');
  // Root follows the animated pose exactly (kinematic).
  assert.ok(Math.abs(rootPose.p.y - 1.0) < 1e-6, `root y ${rootPose.p.y}`);
  // Tip hangs below the root and stays within a sane band (0.05–0.30 m).
  const dist = Math.hypot(tipPose.p.x - rootPose.p.x, tipPose.p.y - rootPose.p.y, tipPose.p.z - rootPose.p.z);
  assert.ok(dist > 0.05 && dist < 0.30, `tip-root distance ${dist.toFixed(4)} m (expected 0.05..0.30)`);
  assert.ok(tipPose.p.y < 0.95, `tip fell under gravity (y=${tipPose.p.y.toFixed(4)})`);
  console.log(`    benchmark: 60 frames in ${elapsed.toFixed(1)} ms (${(elapsed / 60).toFixed(3)} ms/frame, 2-bone chain)`);
});

// ---------------------------------------------------------------------------
// Naturalis rules (fsmp-naturalis.mjs) — pure helpers + integration
// ---------------------------------------------------------------------------
import {
  tetraVolume, patchVolume, distortionScale, depthScale, attachNaturalis,
} from './fsmp-naturalis.mjs';
import { createFsmpSystem, loadSystem, stepFrame, resetSystem } from './fsmp.mjs';
import AmmoFactory from './vendor/ammo/ammo.wasm.js';

test('naturalis: tetraVolume of a unit right tetra is 1/6', () => {
  const v = tetraVolume([0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]);
  assert.ok(Math.abs(v - 1 / 6) < 1e-12, `tetra volume ${v}`);
  assert.equal(tetraVolume([0, 0, 0], [0, 0, 0], [0, 1, 0], [0, 0, 1]), 0);
});

test('naturalis: patchVolume of a flat quad is ~0, of a tented quad > 0', () => {
  const flat = [
    { row: 0, col: 0, pos: [0, 0, 0] }, { row: 0, col: 1, pos: [1, 0, 0] },
    { row: 1, col: 0, pos: [0, 1, 0] }, { row: 1, col: 1, pos: [1, 1, 0] },
  ];
  assert.ok(Math.abs(patchVolume(flat, 2, 2)) < 1e-12, 'flat patch has no volume');
  const tented = flat.map((p) => ({ ...p, pos: p.row === 1 && p.col === 1 ? [1, 1, 0.5] : p.pos }));
  // Fixed reference (the flat centroid): the raised corner now encloses volume.
  assert.ok(patchVolume(tented, 2, 2, [0.5, 0.5, 0]) > 0.01, `tented patch volume ${patchVolume(tented, 2, 2, [0.5, 0.5, 0])}`);
});

test('naturalis: distortionScale rises with compression only', () => {
  assert.equal(distortionScale(0.01, 0.01, 2), 1);
  assert.equal(distortionScale(0.01, 0.005, 2), 2); // 50% compression -> 2x
  assert.equal(distortionScale(0.01, 0.02, 2), 1); // stretched -> no rise
});

test('naturalis: depthScale rises with inward push, clamps at 1+gain', () => {
  assert.equal(depthScale(0, 0.01, 3), 1);
  assert.equal(depthScale(0.005, 0.01, 3), 2.5);
  assert.equal(depthScale(0.02, 0.01, 3), 4); // clamped at 1+3
});

test('naturalis integration: Mesh Pressure reduces volume loss under a poke', async () => {
  const Ammo = await AmmoFactory();
  const grid = JSON.parse(readFileSync('./cheek-grid.json', 'utf8'));
  const parsed = parsePhysicsXml(readFileSync('./adri-fsmp.xml', 'utf8'));
  function buildSystem(withNaturalis) {
    const poses = new Map();
    const identQ = { x: 0, y: 0, z: 0, w: 1 };
    const setPose = (name, p) => poses.set(name.toLowerCase(), { q: { ...identQ }, p: { x: p[0], y: p[1], z: p[2] }, scale: 1 });
    for (const [name, p] of Object.entries(grid.anchorsWorld)) setPose(name, p);
    for (const vb of grid.virtualBones) setPose(vb.name, vb.world);
    const skeleton = { getBonePose: (n) => poses.get(n.toLowerCase()), setBonePose: (n, pose) => poses.set(n.toLowerCase(), pose) };
    const sys = createFsmpSystem(Ammo);
    loadSystem(sys, parsed, skeleton);
    if (withNaturalis) attachNaturalis(sys, grid);
    resetSystem(sys);
    return sys;
  }
  function patchVol(sys, side) {
    const bones = grid.virtualBones.filter((b) => b.side === side);
    const positions = bones.map((b) => {
      const bone = sys.bones.get(b.name.toLowerCase());
      const p = bone.rig.getWorldTransform().getOrigin();
      return { row: b.row, col: b.col, pos: [p.x(), p.y(), p.z()] };
    });
    // Same reference as the module: the head anchor.
    return patchVolume(positions, 4, 5, grid.anchorsWorld.head);
  }
  function poke(sys) {
    // Push the hook bone inward with a FORCE (0.2 N toward the head) for
    // 30 frames — a finger pressing in. 0.2 N is small enough that the
    // 6DoF spring (not the +/-10 mm limit) is the binding restore, so the
    // Depth Physics stiffness rise is measurable: at 5 mm in, k rises
    // 20 -> 50 and the equilibrium displacement roughly halves.
    const bone = sys.bones.get('fsmp_cheek_r_r0_c2');
    const rest = bone.rig.getWorldTransform().getOrigin();
    const restPos = [rest.x(), rest.y(), rest.z()];
    const head = grid.anchorsWorld.head;
    const inward = [head[0] - restPos[0], head[1] - restPos[1], head[2] - restPos[2]];
    const l = Math.hypot(...inward);
    const dir = inward.map((v) => v / l);
    for (let f = 0; f < 30; f++) {
      bone.rig.applyCentralForce(new Ammo.btVector3(dir[0] * 0.2, dir[1] * 0.2, dir[2] * 0.2));
      stepFrame(sys, 1 / 60);
    }
    const cur = bone.rig.getWorldTransform().getOrigin();
    const disp = [cur.x() - restPos[0], cur.y() - restPos[1], cur.z() - restPos[2]];
    // dir points toward the head, so inward displacement is +disp.dir.
    const inwardDisp = disp[0] * dir[0] + disp[1] * dir[1] + disp[2] * dir[2];
    return { inwardDisp };
  }
  const sysOff = buildSystem(false);
  const volOff0 = patchVol(sysOff, 'R');
  const pokeOff = poke(sysOff);
  const volOff1 = patchVol(sysOff, 'R');
  const lossOff = (volOff0 - volOff1) / volOff0;
  const sysOn = buildSystem(true);
  const volOn0 = patchVol(sysOn, 'R');
  const pokeOn = poke(sysOn);
  const volOn1 = patchVol(sysOn, 'R');
  const lossOn = (volOn0 - volOn1) / volOn0;
  console.log(`    naturalis poke 0.2N x30f: inward disp off ${(pokeOff.inwardDisp * 1000).toFixed(2)} mm, on ${(pokeOn.inwardDisp * 1000).toFixed(2)} mm; volume loss off ${(lossOff * 100).toFixed(1)}%, on ${(lossOn * 100).toFixed(1)}%`);
  assert.ok(pokeOn.inwardDisp < pokeOff.inwardDisp * 0.8, `Depth Physics should cut inward displacement by ~half (off ${pokeOff.inwardDisp}, on ${pokeOn.inwardDisp})`);
  assert.ok(lossOn < lossOff, `Mesh Pressure should reduce volume loss (off ${lossOff}, on ${lossOn})`);
});

// ---------------------------------------------------------------------------
// CBPC spheres
// ---------------------------------------------------------------------------

// Rest-gap check (pure, no Ammo): no dynamic bone may overlap any
// non-excluded sphere at rest — an at-rest overlap would shove the flesh
// off the body before any motion (the bug the first centroid fit had).
test('cbpc: no dynamic bone overlaps a non-excluded sphere at rest', () => {
  const grid = JSON.parse(readFileSync('./cheek-grid.json', 'utf8'));
  const cbpc = JSON.parse(readFileSync('./adri-cbpc.json', 'utf8'));
  // Rest world position of every dynamic bone: virtual lattice bones +
  // breast chain, both in cheek-grid.json (virtualBones + anchorsWorld).
  const restPos = {};
  for (const vb of grid.virtualBones) restPos[vb.name.toLowerCase()] = vb.world;
  for (const [name, p] of Object.entries(grid.anchorsWorld)) restPos[name.toLowerCase()] = p;
  let worst = { gap: Infinity, pair: '' };
  let checked = 0;
  for (const [name, radius] of Object.entries(cbpc.dynamicRadii)) {
    const pos = restPos[name.toLowerCase()];
    if (!pos) { console.log(`    cbpc rest-gap: no rest position for ${name} (skipped)`); continue; }
    const excluded = new Set((cbpc.excludes || {})[name] || []);
    for (const s of cbpc.spheres) {
      if (excluded.has(s.bone)) continue;
      const c = quatRotate(s.restPose.quat, { x: s.center[0], y: s.center[1], z: s.center[2] });
      const wc = [s.restPose.pos[0] + c.x, s.restPose.pos[1] + c.y, s.restPose.pos[2] + c.z];
      const d = Math.hypot(pos[0] - wc[0], pos[1] - wc[1], pos[2] - wc[2]);
      const gap = d - (radius + s.radius);
      checked++;
      if (gap < worst.gap) worst = { gap, pair: `${name} vs ${s.bone}` };
      assert.ok(gap > 0, `rest overlap: ${name} vs ${s.bone} (gap ${(gap * 1000).toFixed(1)} mm)`);
    }
  }
  console.log(`    cbpc rest-gap: ${checked} pairs checked, worst gap ${(worst.gap * 1000).toFixed(1)} mm (${worst.pair})`);
});

test('cbpc integration: a breast bone swung into the arm sphere is pushed out, and the breast does not drift at rest', async () => {
  const Ammo = await AmmoFactory();
  const grid = JSON.parse(readFileSync('./cheek-grid.json', 'utf8'));
  const cbpc = JSON.parse(readFileSync('./adri-cbpc.json', 'utf8'));
  const parsed = parsePhysicsXml(readFileSync('./adri-fsmp.xml', 'utf8'));
  function buildSystem(withCbpc) {
    const poses = new Map();
    const identQ = { x: 0, y: 0, z: 0, w: 1 };
    const setPose = (name, p) => poses.set(name.toLowerCase(), { q: { ...identQ }, p: { x: p[0], y: p[1], z: p[2] }, scale: 1 });
    for (const [name, p] of Object.entries(grid.anchorsWorld)) setPose(name, p);
    for (const vb of grid.virtualBones) setPose(vb.name, vb.world);
    const skeleton = { getBonePose: (n) => poses.get(n.toLowerCase()), setBonePose: (n, pose) => poses.set(n.toLowerCase(), pose) };
    const sys = createFsmpSystem(Ammo);
    loadSystem(sys, parsed, skeleton);
    // Pose provider: the CBPC sphere bones are NOT physics bones, so
    // their world transforms come from the asset's restPose (static pose
    // in this test; the runtime reads the animated skeleton).
    const provider = {
      getWorld: (name) => {
        const s = cbpc.spheres.find((x) => x.bone === name);
        return s ? { pos: [...s.restPose.pos], quat: { ...s.restPose.quat } } : null;
      },
    };
    let handle = null;
    if (withCbpc) handle = attachCbpc(sys, cbpc, provider);
    resetSystem(sys);
    return { sys, handle, provider };
  }
  function bonePos(sys, name) {
    const p = sys.bones.get(name.toLowerCase()).rig.getWorldTransform().getOrigin();
    return [p.x(), p.y(), p.z()];
  }
  function armSphereCenter(name) {
    const s = cbpc.spheres.find((x) => x.bone === name);
    const c = quatRotate(s.restPose.quat, { x: s.center[0], y: s.center[1], z: s.center[2] });
    return [s.restPose.pos[0] + c.x, s.restPose.pos[1] + c.y, s.restPose.pos[2] + c.z];
  }
  // (a) Rest stability with CBPC on: the breast must not be shoved.
  const { sys: sysRest } = buildSystem(true);
  const breastRest = bonePos(sysRest, 'lBreast');
  for (let f = 0; f < 60; f++) stepFrame(sysRest, 1 / 60);
  const breastAfter = bonePos(sysRest, 'lBreast');
  const restDrift = Math.hypot(breastAfter[0] - breastRest[0], breastAfter[1] - breastRest[1], breastAfter[2] - breastRest[2]);
  console.log(`    cbpc rest drift (60f, CBPC on): ${(restDrift * 1000).toFixed(2)} mm`);
  assert.ok(restDrift < 0.005, `CBPC must not shove the breast at rest (drift ${restDrift})`);

  // (b) Clip: teleport the lBreast bone deep inside the L upper-arm
  // sphere and step; the pass must push it out to the sphere surface.
  const { sys } = buildSystem(true);
  const armC = armSphereCenter('DEF-upper_arm.L');
  const armR = cbpc.spheres.find((x) => x.bone === 'DEF-upper_arm.L').radius;
  const breastR = cbpc.dynamicRadii.lBreast;
  const bone = sys.bones.get('lbreast');
  const t = new Ammo.btTransform();
  t.setIdentity();
  // Put the breast bone at the arm sphere centre (maximum overlap).
  t.setOrigin(new Ammo.btVector3(armC[0], armC[1], armC[2]));
  t.setRotation(bone.rig.getWorldTransform().getRotation());
  bone.rig.setWorldTransform(t);
  bone.rig.setInterpolationWorldTransform(t);
  bone.rig.getMotionState().setWorldTransform(t);
  bone.rig.setLinearVelocity(new Ammo.btVector3(0, 0, 0));
  let minDist = Infinity;
  for (let f = 0; f < 30; f++) {
    stepFrame(sys, 1 / 60);
    const p = bonePos(sys, 'lBreast');
    const d = Math.hypot(p[0] - armC[0], p[1] - armC[1], p[2] - armC[2]);
    if (d < minDist) minDist = d;
  }
  const finalDist = Math.hypot(...bonePos(sys, 'lBreast').map((v, i) => v - armC[i]));
  const minAllowed = armR + breastR;
  console.log(`    cbpc clip: arm r ${(armR * 1000).toFixed(1)} mm + breast r ${(breastR * 1000).toFixed(1)} mm = ${(minAllowed * 1000).toFixed(1)} mm; final distance ${(finalDist * 1000).toFixed(1)} mm (min over run ${(minDist * 1000).toFixed(1)} mm)`);
  assert.ok(finalDist >= minAllowed - 0.001, `breast must end outside the arm sphere (final ${finalDist}, need ${minAllowed})`);
});

// ---------------------------------------------------------------------------
// Tongue sliding (W8W9 teeth SDF)
// ---------------------------------------------------------------------------
import { loadTeethSdf, threeToBlender, blenderToThree, attachTongue } from './fsmp-tongue.mjs';

test('tongue: SDF sampler returns probe values exactly, gradient points away from the teeth', () => {
  const sdf = loadTeethSdf(JSON.parse(readFileSync('./adri-teeth-sdf-probes.json', 'utf8')));
  // Exact probe values (trilinear at a grid node == the node value).
  // [-0.02,-0.075,1.615] is one of the 8 negative-sdf probes (inside the
  // teeth); [0,-0.065,1.6] is outside. (Earlier draft had 0.00684 for
  // [0,-0.065,1.608] — that value belongs to [-0.01,-0.065,1.608].)
  assert.ok(Math.abs(sdf.sample([-0.02, -0.075, 1.615]) - (-0.00148)) < 1e-9, 'inside-teeth probe');
  assert.ok(Math.abs(sdf.sample([0.0, -0.065, 1.6]) - 0.01601) < 1e-9, 'outside-teeth probe');
  assert.ok(Math.abs(sdf.sample([0.0, -0.065, 1.608]) - 0.01617) < 1e-9, 'z-uneven-spacing probe');
  // Frame conversion round-trips (DEF-spine.007 head == the W10 head anchor).
  assert.deepEqual(blenderToThree([-0.0001, 0.0188, 1.6245]).map((v) => +v.toFixed(4)), [-0.0001, 1.6245, -0.0188]);
  assert.deepEqual(threeToBlender([-0.0001, 1.6245, -0.0188]).map((v) => +v.toFixed(4)), [-0.0001, 0.0188, 1.6245]);
  // Gradient: moving along it increases the sdf (away from the teeth).
  // Use the inside-teeth probe point [-0.02,-0.075,1.615] (sdf -1.48 mm);
  // [0,-0.075,1.615] is OUTSIDE the teeth (sdf +10.94 mm).
  const p = [-0.02, -0.075, 1.615]; // inside the teeth (sdf < 0)
  assert.ok(sdf.sample(p) < 0, `probe point inside teeth (sdf ${sdf.sample(p)})`);
  const g = sdf.gradient(p);
  const gl = Math.hypot(...g);
  assert.ok(gl > 0, 'gradient is non-zero inside the teeth');
  const step = 0.005; // 5 mm along the unit gradient
  const p2 = [p[0] + (g[0] / gl) * step, p[1] + (g[1] / gl) * step, p[2] + (g[2] / gl) * step];
  assert.ok(sdf.sample(p2) > sdf.sample(p), `sdf rises along the gradient (${sdf.sample(p)} -> ${sdf.sample(p2)})`);
});

test('tongue integration: a tongue bone driven into the teeth is pushed back out and slides sideways', async () => {
  const Ammo = await AmmoFactory();
  const grid = JSON.parse(readFileSync('./cheek-grid.json', 'utf8'));
  const tongueJson = JSON.parse(readFileSync('./tongue-anchors.json', 'utf8'));
  const sdf = loadTeethSdf(JSON.parse(readFileSync('./adri-teeth-sdf-probes.json', 'utf8')));
  const parsed = parsePhysicsXml(readFileSync('./adri-fsmp.xml', 'utf8'));
  const poses = new Map();
  const identQ = { x: 0, y: 0, z: 0, w: 1 };
  const setPose = (name, p) => poses.set(name.toLowerCase(), { q: { ...identQ }, p: { x: p[0], y: p[1], z: p[2] }, scale: 1 });
  for (const [name, p] of Object.entries(grid.anchorsWorld)) setPose(name, p);
  for (const vb of grid.virtualBones) setPose(vb.name, vb.world);
  const skeleton = { getBonePose: (n) => poses.get(n.toLowerCase()), setBonePose: (n, pose) => poses.set(n.toLowerCase(), pose) };
  const sys = createFsmpSystem(Ammo);
  loadSystem(sys, parsed, skeleton);
  const handle = attachTongue(sys, sdf, tongueJson);
  resetSystem(sys);
  const bone = sys.bones.get('tongue03');
  // Rest baseline: record the rest sdf for the assertion.
  const restP = bone.rig.getWorldTransform().getOrigin();
  const restSdf = sdf.sample(threeToBlender([restP.x(), restP.y(), restP.z()]));
  console.log(`    tongue03 rest sdf ${(restSdf * 1000).toFixed(2)} mm, radius ${(tongueJson.bones.tongue03.radius * 1000).toFixed(1)} mm (rest contact ${(tongueJson.bones.tongue03.radius - restSdf) * 1000 > 0 ? ((tongueJson.bones.tongue03.radius - restSdf) * 1000).toFixed(1) + ' mm overlap' : 'no overlap'})`);
  // (a) Rest stability with the tongue pass on: the tongue must not be
  // shoved off the teeth at rest (the baseline absorbs the rest contact).
  const restPos = [restP.x(), restP.y(), restP.z()];
  for (let f = 0; f < 60; f++) stepFrame(sys, 1 / 60);
  const afterP = bone.rig.getWorldTransform().getOrigin();
  const restDrift = Math.hypot(afterP.x() - restPos[0], afterP.y() - restPos[1], afterP.z() - restPos[2]);
  console.log(`    tongue rest drift (60f, pass on): ${(restDrift * 1000).toFixed(2)} mm`);
  assert.ok(restDrift < 0.005, `tongue pass must not shove the tongue at rest (drift ${restDrift})`);

  // (b) Clip + slide: teleport tongue03 deep into the teeth (Blender
  // [-0.02, -0.075, 1.615] is inside, sdf -1.48 mm — [0,-0.075,1.615]
  // is OUTSIDE at +10.94 mm, an earlier draft's wrong target) and give
  // it a lateral (x, tangential to the teeth) velocity. Step 30 frames:
  // it must end back at/above its rest sdf (pushed out) AND displaced
  // sideways (it slid, not stuck).
  const targetThree = blenderToThree([-0.02, -0.075, 1.615]);
  const t = new Ammo.btTransform();
  t.setIdentity();
  t.setOrigin(new Ammo.btVector3(targetThree[0], targetThree[1], targetThree[2]));
  t.setRotation(bone.rig.getWorldTransform().getRotation());
  bone.rig.setWorldTransform(t);
  bone.rig.setInterpolationWorldTransform(t);
  bone.rig.getMotionState().setWorldTransform(t);
  bone.rig.setLinearVelocity(new Ammo.btVector3(0.3, 0, 0)); // 0.3 m/s lateral
  const startX = targetThree[0];
  let minSdf = Infinity;
  for (let f = 0; f < 30; f++) {
    stepFrame(sys, 1 / 60);
    const p = bone.rig.getWorldTransform().getOrigin();
    const s = sdf.sample(threeToBlender([p.x(), p.y(), p.z()]));
    if (s < minSdf) minSdf = s;
  }
  const endP = bone.rig.getWorldTransform().getOrigin();
  const endSdf = sdf.sample(threeToBlender([endP.x(), endP.y(), endP.z()]));
  const slideX = endP.x() - startX;
  console.log(`    tongue clip: end sdf ${(endSdf * 1000).toFixed(2)} mm (rest ${(restSdf * 1000).toFixed(2)} mm, min over run ${(minSdf * 1000).toFixed(2)} mm); slide x ${(slideX * 1000).toFixed(1)} mm; collisions ${handle.lastCollisions}`);
  assert.ok(endSdf >= restSdf - 0.001, `tongue must end back at/above its rest sdf (end ${endSdf}, rest ${restSdf})`);
  assert.ok(slideX > 0.001, `tongue must slide sideways along the teeth (slide ${slideX})`);
});

// ---------------------------------------------------------------------------
// Kiriko generalization (L1b ceiling-completion 2026-11-17): the W10 port +
// lab/core/fsmp.js is the GLB bridge (C-36 close-out); the Kiriko XML +
// cheek grid, generated from the served Kiriko.glb by
// gen-cheek-grid-kiriko.mjs, is the generalization evidence. The XML has
// NO tongue chain (the tongue pass needs a Kiriko teeth SDF + anchors;
// Adri's are bind-pose Adri geometry) and no CBPC fit yet.
// ---------------------------------------------------------------------------

function readGlbJson(path) {
  const buf = readFileSync(path);
  if (buf.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB: ' + path);
  const jsonLen = buf.readUInt32LE(12);
  return JSON.parse(buf.toString('utf8', 20, 20 + jsonLen));
}

test('kiriko xml: parses with 0 warnings, 47 bones / 146 constraints', () => {
  const parsed = parsePhysicsXml(readFileSync(join(HERE, 'kiriko-fsmp.xml'), 'utf8'));
  assert.equal(parsed.warnings.length, 0, `warnings: ${JSON.stringify(parsed.warnings)}`);
  const names = new Set(parsed.bones.map((b) => b.name));
  assert.equal(parsed.bones.length, 47);
  assert.equal(parsed.constraints.length, 146);
  // No tongue chain: tongue01-04 must NOT be in the Kiriko XML.
  for (const n of ['tongue01', 'tongue02', 'tongue03', 'tongue04']) {
    assert.ok(!names.has(n), `Kiriko XML must not carry ${n} (no Kiriko SDF yet)`);
  }
  // Genesis roots, not Rigify pectoral.L/R.
  assert.ok(names.has('lPectoral') && names.has('rPectoral'));
  assert.ok(!names.has('pectoral.L') && !names.has('pectoral.R'));
});

test('kiriko xml: every real bone exists in the served Kiriko.glb', () => {
  const glbPath = join(HERE, '..', '..', '..', '..', 'examples', 'kiriko', 'Kiriko.glb');
  const json = readGlbJson(glbPath);
  const joints = new Set(json.skins[0].joints.map((j) => json.nodes[j].name));
  assert.equal(joints.size, 246, 'served Kiriko.glb must carry the 246-joint Genesis 8 rig');
  const parsed = parsePhysicsXml(readFileSync(join(HERE, 'kiriko-fsmp.xml'), 'utf8'));
  const missing = parsed.bones.map((b) => b.name)
    .filter((n) => !n.startsWith('fsmp_cheek_') && !joints.has(n));
  assert.deepEqual(missing, [], `XML bones missing from the GLB: ${missing}`);
});

test('kiriko cheek grid: virtual bones match the XML lattice, weights sum to 1', () => {
  const grid = JSON.parse(readFileSync(join(HERE, 'kiriko-cheek-grid.json'), 'utf8'));
  assert.equal(grid.model, 'kiriko');
  assert.equal(grid.virtualBones.length, 37);
  const parsed = parsePhysicsXml(readFileSync(join(HERE, 'kiriko-fsmp.xml'), 'utf8'));
  const xmlCheek = parsed.bones.map((b) => b.name).filter((n) => n.startsWith('fsmp_cheek_')).sort();
  const gridCheek = grid.virtualBones.map((b) => b.name).sort();
  assert.deepEqual(gridCheek, xmlCheek);
  for (const [vi, ws] of Object.entries(grid.weights)) {
    const sum = ws.reduce((s, x) => s + x[1], 0);
    assert.ok(Math.abs(sum - 1) < 0.001, `vert ${vi} weights sum ${sum}`);
    assert.ok(ws.length <= 3 && ws.length >= 1, `vert ${vi} has ${ws.length} weights`);
  }
  // Head-local rest poses are finite and near the head (within 0.5 m).
  for (const b of grid.virtualBones) {
    assert.ok(b.headLocal.every(Number.isFinite), `${b.name} headLocal not finite`);
    assert.ok(Math.hypot(...b.headLocal) < 0.5, `${b.name} headLocal too far from head`);
  }
});

// C-18 verdict, empirical (L1b 2026-11-17): the vendored kripken Ammo.js
// exports NO btDeformable* class — a custom Bullet deformable build is
// DROPPED (see W10-REPORT.md). Soft-body IS present and usable.
test('ammo: vendored build has no btDeformable classes; soft-body present', async () => {
  const Ammo = await AmmoFactory();
  for (const name of ['btDeformableBody', 'btDeformableMultiBody', 'btDeformableRigidBody', 'btDeformableContactProjection']) {
    assert.equal(typeof Ammo[name], 'undefined', `${name} must be absent from the vendored build`);
  }
  assert.equal(typeof Ammo.btSoftBody, 'function');
  assert.equal(typeof Ammo.btSoftBodyHelpers, 'function');
  assert.equal(typeof Ammo.btSoftBodyWorldInfo, 'function');
  assert.equal(typeof Ammo.btGeneric6DofSpringConstraint, 'function');
  const config = new Ammo.btSoftBodyRigidBodyCollisionConfiguration();
  const world = new Ammo.btSoftRigidDynamicsWorld(
    new Ammo.btCollisionDispatcher(config),
    new Ammo.btDbvtBroadphase(), new Ammo.btSequentialImpulseConstraintSolver(), config);
  const info = new Ammo.btSoftBodyWorldInfo();
  const body = new Ammo.btSoftBodyHelpers().CreateEllipsoid(info, new Ammo.btVector3(0, 0, 0), new Ammo.btVector3(0.1, 0.1, 0.1), 10);
  assert.ok(body, 'soft-body ellipsoid must construct');
  world.addSoftBody(body, 1, -1);
});
