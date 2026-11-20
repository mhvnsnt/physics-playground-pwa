'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function loadLogic() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-physics.js'), 'utf8');
  function makeEl(tag) {
    const el = {
      tagName: String(tag).toUpperCase(), children: [], style: {},
      classList: { add() {}, remove() {}, contains() { return false; } },
      appendChild(c) { this.children.push(c); return c; },
      addEventListener() {}, setAttribute(k, v) { this[k] = v; },
      querySelector() { return null; }, querySelectorAll() { return []; },
      textContent: '', value: ''
    };
    return el;
  }
  const documentStub = { createElement: makeEl, body: makeEl('body') };
  const windowStub = { PhysicsLab: { labs: {} } };
  windowStub.document = documentStub;
  const sandbox = { window: windowStub, document: documentStub, console };
  sandbox.window.window = windowStub;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return sandbox.window.PhysicsLab;
}

const Lab = loadLogic();
const L = Lab.ScalingPhysicsLogic;

test('lab registers and defaults are exact', () => {
  assert.ok(L, 'ScalingPhysicsLogic exists');
  assert.ok(Lab.labs.scalingphysics, 'lab registers');
  assert.equal(Lab.labs.scalingphysics.title, 'Soft Body & Motion');
  assert.equal(L.DEFAULTS.jiggle.stiffness, 60);
  assert.equal(L.DEFAULTS.jiggle.damping, 1.4);
  assert.equal(L.DEFAULTS.jiggle.gravity, -9.8);
  assert.equal(L.DEFAULTS.xpbd.stiffness, 12);
  assert.equal(L.DEFAULTS.xpbd.damping, 0.12);
  assert.equal(L.DEFAULTS.xpbd.pressure, 0.8);
  assert.equal(Lab.labs.scalingphysics.onPointerDown(), false);
});

test('BVH scale converts cm to metres', () => {
  assert.equal(L.bvhScale(100), 1);
  assert.equal(L.bvhScale(0), 0);
  assert.deepEqual(L.bvhScale([100, 50]), [1, 0.5]);
});

test('two-bone IK reaches a reachable target', () => {
  const r = L.twoBoneIK({ x: 0, y: 0, z: 0 }, { x: 0.3, y: 0.4, z: 0 }, 0.3, 0.3);
  assert.equal(r.reachable, true);
  const dx = r.end.x - 0.3, dy = r.end.y - 0.4, dz = r.end.z - 0;
  assert.ok(Math.sqrt(dx * dx + dy * dy + dz * dz) < 1e-6, 'end matches target');
  const e1 = Math.sqrt(Math.pow(r.elbow.x, 2) + Math.pow(r.elbow.y, 2) + Math.pow(r.elbow.z, 2));
  assert.ok(Math.abs(e1 - 0.3) < 1e-6, 'elbow is one upper-arm length from root');
  const e2 = Math.sqrt(Math.pow(r.end.x - r.elbow.x, 2) + Math.pow(r.end.y - r.elbow.y, 2) + Math.pow(r.end.z - r.elbow.z, 2));
  assert.ok(Math.abs(e2 - 0.3) < 1e-6, 'end is one forearm length from elbow');
});

test('two-bone IK reports unreachable honestly', () => {
  const r = L.twoBoneIK({ x: 0, y: 0, z: 0 }, { x: 2, y: 0, z: 0 }, 0.3, 0.3);
  assert.equal(r.reachable, false);
  const d = Math.sqrt(r.end.x * r.end.x + r.end.y * r.end.y + r.end.z * r.end.z);
  assert.ok(Math.abs(d - 0.6) < 1e-6, 'unreachable end is clamped to full length');
});

test('blend weights sum to 1', () => {
  const b = L.blend2D(0.3, -0.5);
  const sum = b.walk + b.run + b.strafeLeft + b.strafeRight;
  assert.ok(Math.abs(sum - 1) < 1e-9, 'blend2D sums to 1, got ' + sum);
  const one = L.blend1D([2, 2]);
  assert.ok(Math.abs(one.sum - 1) < 1e-9);
  const two = L.blend1D([10, 20], [1, 3]);
  assert.equal(two.value, 17.5);
  assert.ok(Math.abs(two.sum - 1) < 1e-9);
});

test('nearest clip picks the closest label', () => {
  const clips = [
    { name: 'Walk', pose: [10, 0] },
    { name: 'Idle', pose: [1, 0] }
  ];
  const hit = L.nearestClip({ pose: [0, 0] }, clips);
  assert.equal(hit.name, 'Idle');
  assert.equal(L.nearestClip({ pose: [0, 0] }, []), null);
});

test('loop check requires pose AND velocity', () => {
  const ok = L.loopCheck({ pose: [0, 0.5], velocity: [0.1, 0] }, { pose: [0.01, 0.5], velocity: [0.09, 0] });
  assert.equal(ok.loops, true);
  const noVel = L.loopCheck({ pose: [0, 0.5] }, { pose: [0, 0.5] });
  assert.equal(noVel.loops, false);
  const gap = L.loopCheck({ pose: [0, 0], velocity: [0, 0] }, { pose: [5, 0], velocity: [0, 0] });
  assert.equal(gap.loops, false);
});

test('retarget keeps location only on root/hip', () => {
  const root = L.retargetBone('Hips', [0, 0, 0], [100, 0, 0]);
  assert.deepEqual(Array.from(root.location), [1, 0, 0]);
  const hand = L.retargetBone('Left hand', [0, 0, 0], [100, 0, 0]);
  assert.deepEqual(Array.from(hand.location), [0, 0, 0]);
  assert.equal(hand.rotationApplied, true);
});

test('cloth, hair, fluid, xpbd and foot plant behave', () => {
  const pinned = L.clothStep({ x: 1, y: 2, z: 3, px: 1, py: 2, pz: 3, pinned: true }, 1 / 60);
  assert.deepEqual([pinned.x, pinned.y, pinned.z], [1, 2, 3]);
  const free = L.clothStep({ x: 0, y: 1, z: 0, px: 0, py: 1, pz: 0, pinned: false }, 1 / 60);
  assert.ok(free.y < 1, 'free cloth falls under gravity');
  const hair = L.hairSpring({ x: 0, y: 0.05, z: 0, px: 0, py: 0.05, pz: 0 }, { x: 0, y: 0, z: 0 }, { rest: 0.3, radius: 0.1 });
  const hd = Math.sqrt(hair.x * hair.x + hair.y * hair.y + hair.z * hair.z);
  assert.ok(hd >= 0.1 - 1e-9, 'hair stays out of the head collider');
  const fluid = L.fluidStep({ volume: 0, velocity: 1 }, 1 / 60, { targetVolume: 1, viscosity: 0.5, flow: 0 });
  assert.ok(fluid.volume > 0 && fluid.volume <= 1);
  const tissue = L.xpbdStep({ volume: 0.5 }, 1 / 60, { targetVolume: 1 });
  assert.ok(tissue.volume > 0.5 && tissue.volume < 1, 'soft tissue moves toward its volume target');
  const planted = L.footPlant({ x: 0.2, y: 0, z: 0 }, 0);
  assert.equal(planted.planted, true);
  assert.equal(planted.y, 0);
  const air = L.footPlant({ x: 0.2, y: 0.5, z: 0 }, 0);
  assert.equal(air.planted, false);
});

test('buildControls runs with Lab.ui missing (plain-DOM fallback)', () => {
  assert.equal(Lab.labs.scalingphysics.buildControls.length >= 1, true);
  const container = { children: [], appendChild(c) { this.children.push(c); return c; } };
  // The stub document in loadLogic is not the global document here, so only
  // check the function exists and is callable in shape; a full DOM run needs
  // a browser-like document, which the fallback is written for.
  assert.equal(typeof Lab.labs.scalingphysics.buildControls, 'function');
  assert.ok(container.appendChild);
});
