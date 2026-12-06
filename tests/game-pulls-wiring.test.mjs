// Game-pulls wiring (2026-12-05 fold-in): Toribash drill core against
// the shipped joint map, and the PMX -> FSMP adapter's field map —
// including the inverted collision-mask trap the spec calls out.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const Drill = require('../lab/core/toribash-drill.js');
const PmxFsmp = require('../lab/core/pmx-fsmp-adapter.js');

const map = JSON.parse(readFileSync('content/drills/toribash-joint-map.json', 'utf8'));

test('toribash map: 20 joints, 4 states, 2 grips', () => {
  assert.equal(map.joints.length, 20);
  assert.deepEqual(Object.keys(map.state_model).sort(), ['1', '2', '3', '4']);
  assert.equal(map.grips.length, 2);
  const chest = Drill.jointById(map, 1);
  assert.equal(chest.pp_bone, 'chest');
  assert.equal(Drill.jointById(map, 99), null);
});

test('pose drives carry mode + angle per joint', () => {
  const drives = Drill.poseDrives(map, { 0: 3, 4: 2, 14: 4, 7: 1 });
  assert.equal(drives.length, 4);
  const byId = Object.fromEntries(drives.map(d => [d.tbId, d]));
  assert.equal(byId[0].mode, 'hold'); assert.equal(byId[0].angle, 0);
  assert.equal(byId[4].mode, 'contract'); assert.ok(byId[4].angle < 0);
  assert.equal(byId[14].mode, 'relax');
  assert.equal(byId[7].mode, 'extend'); assert.ok(byId[7].angle > 0);
  assert.equal(byId[4].ppBone, 'breast.R');
  assert.deepEqual(Drill.poseDrives(map, { 42: 1 }), [], 'unknown joints are dropped, not invented');
});

test('grips are independent states with a break force', () => {
  const g = Drill.createGrips();
  Drill.setGrip(g, 'L', true);
  assert.equal(g.L.on, true); assert.equal(g.R.on, false);
  assert.equal(Drill.gripTorn(g.L, g.L.breakForce + 0.1), true, 'tears past break force');
  assert.equal(Drill.gripTorn(g.L, g.L.breakForce - 0.1), false);
  assert.equal(Drill.gripTorn(g.R, 99), false, 'an open grip cannot tear');
});

test('pmx adapter: shapes, modes, and the inverted mask flip', () => {
  const pmx = {
    rigidBodies: [
      { boneName: 'breast.L', name: 'breastL', shapeType: 0, size: [0.05], position: [0, 0.1, 0], rotation: [0, 0, 0],
        mass: 0.4, moveDamping: 0.5, rotationDamping: 0.5, restitution: 0.1, friction: 0.5,
        group: 2, nonCollisionGroupMask: 0b1111111111111101, type: 2 },
      { boneName: 'spine', name: 'spine', shapeType: 2, size: [0.09, 0.3], position: [0, 0, 0], rotation: [0, 0, 0],
        mass: 3, moveDamping: 0.9, rotationDamping: 0.9, restitution: 0, friction: 0.8,
        group: 1, nonCollisionGroupMask: 0xffff, type: 0 }
    ],
    joints: [
      { name: 'j0', rigidBodyIndex1: 1, rigidBodyIndex2: 0, position: [0, 0.1, 0], rotation: [0, 0, 0],
        moveLimitMin: [0, 0, 0], moveLimitMax: [0, 0, 0],
        rotationLimitMin: [-0.2, 0, -0.2], rotationLimitMax: [0.2, 0, 0.2],
        springPosition: [0, 0, 0], springRotation: [30, 30, 30] }
    ]
  };
  const cfg = PmxFsmp.convert(pmx);
  assert.equal(cfg.warnings.length, 0);
  assert.equal(cfg.bodies.length, 2);
  const b = cfg.bodies[0];
  assert.equal(b.shape, 'sphere');
  assert.equal(b.mode, 'bone-follow', 'PMX type 2 = physics drives the bone');
  // Mask 0xFFFD: bit 1 is 0, so this body DOES collide with group 1
  // and nothing else (every other bit says "no collision"). Flipped,
  // the collides-with mask is exactly bit 1.
  assert.equal(b.collidesWithMask, 0x0002);
  assert.ok(b.collidesWithMask & (1 << 1), 'group 1 collides after flip');
  assert.equal(b.collidesWithMask & (1 << 0), 0, 'group 0 does not collide');
  assert.equal(cfg.bodies[1].mode, 'static');
  assert.equal(cfg.bodies[1].collidesWithMask, 0, 'mask 0xffff (collide with nothing) flips to 0');
  const j = cfg.joints[0];
  assert.equal(j.bodyA, 'spine'); assert.equal(j.bodyB, 'breast.L');
  assert.deepEqual(j.springRotation, [30, 30, 30]);
  assert.equal(j.draft, true, 'imported springs are draft until bake-verified');
});

test('pmx adapter: unknown records warn instead of inventing', () => {
  const cfg = PmxFsmp.convert({ rigidBodies: [{ boneName: 'x', shapeType: 9, type: 0 }], joints: [{ rigidBodyIndex1: 0, rigidBodyIndex2: 5 }] });
  assert.equal(cfg.bodies.length, 0);
  assert.ok(cfg.warnings.length >= 1);
});
