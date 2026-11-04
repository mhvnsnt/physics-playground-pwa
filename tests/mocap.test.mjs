// Mocap Lab core: BVH parser + FK sanity against the shipped flip clip.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const MocapCore = require('../lab/lab-mocap.js');
const THREE = require('../vendor/three/three.min.js');

const parsed = MocapCore.parseBVH(readFileSync('content/mocap/flip.bvh', 'utf8'));

test('flip BVH parses: 19 joints, 513 frames, 60 channels', () => {
  assert.equal(parsed.joints.length, 19);
  assert.equal(parsed.frames, 513);
  assert.equal(parsed.channels, 60);
  assert.ok(Math.abs(parsed.frameTime - 1 / 30) < 1e-4);
  assert.equal(parsed.joints[0].name, 'Hips');
  assert.equal(parsed.joints[0].parent, -1);
});

test('every BVH joint has a canonical retarget mapping', () => {
  for (const j of parsed.joints) assert.ok(MocapCore.JOINT2CANON[j.name], j.name);
});

function worldY(frame, name) {
  const skel = MocapCore.buildSkeleton(THREE, parsed);
  MocapCore.poseSkeleton(THREE, parsed, skel, frame);
  return skel.byName[name].getWorldPosition(new THREE.Vector3()).y;
}

test('FK: standing at frame 0 (head above hips)', () => {
  assert.ok(worldY(0, 'Head') > worldY(0, 'Hips') + 0.3, `${worldY(0, 'Head')} vs ${worldY(0, 'Hips')}`);
});

test('FK: upside down at the inversion frame (f247)', () => {
  assert.ok(worldY(247, 'Head') < worldY(247, 'Hips'), `${worldY(247, 'Head')} vs ${worldY(247, 'Hips')}`);
});

test('FK: full inversion arc — torso up-vector flips +0.94 -> -0.94 (matches landmark study)', () => {
  // Root position channels in this export are hip-centred (~0): the motion
  // is rotational. Landmarks from the source study measure the same arc.
  const skel = MocapCore.buildSkeleton(THREE, parsed);
  const upAt = f => {
    MocapCore.poseSkeleton(THREE, parsed, skel, f);
    const q = skel.byName.Hips.getWorldQuaternion(new THREE.Quaternion());
    return new THREE.Vector3(0, 1, 0).applyQuaternion(q).y;
  };
  assert.ok(upAt(0) > 0.8, `up(0)=${upAt(0)}`);
  assert.ok(upAt(247) < -0.9, `up(247)=${upAt(247)}`);
  assert.ok(Math.abs(upAt(180)) < 0.35, `up(180)=${upAt(180)} (horizontal mid-rotation)`);
});

test('FK: feet near the ground at landing (f288)', () => {
  const skel = MocapCore.buildSkeleton(THREE, parsed);
  MocapCore.poseSkeleton(THREE, parsed, skel, 288);
  const l = skel.byName.LeftFoot.getWorldPosition(new THREE.Vector3()).y;
  const r = skel.byName.RightFoot.getWorldPosition(new THREE.Vector3()).y;
  assert.ok(Math.min(l, r) < 0.3, `feet at ${l}, ${r}`);
});
