'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function loadLab() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-studio.js'), 'utf8');
  function makeEl(tag) {
    return {
      tagName: tag, children: [], textContent: '', value: '', checked: false,
      appendChild(c) { this.children.push(c); return c; },
      addEventListener() {}, setAttribute() {},
      classList: { add() {} }, style: {},
      querySelector() { return null; },
    };
  }
  const sandbox = {};
  sandbox.window = sandbox;
  sandbox.document = { createElement: makeEl };
  sandbox.console = console;
  sandbox.PhysicsLab = { labs: {} };
  // Lab.ui deliberately undefined to exercise the plain-DOM fallback.
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return sandbox;
}

const lab = loadLab();
const L = lab.PhysicsLab.ScalingStudioLogic;

test('lab registers with title and buildControls', () => {
  assert.equal(lab.PhysicsLab.labs.scalingstudio.title, 'Pose & Photo Studio');
  assert.equal(typeof lab.PhysicsLab.labs.scalingstudio.buildControls, 'function');
  assert.equal(lab.PhysicsLab.labs.scalingstudio.onPointerDown(), false);
});

test('buildControls runs with stubbed DOM and no Lab.ui', () => {
  function makeEl(tag) {
    return {
      tagName: tag, children: [], textContent: '', value: '', checked: false,
      appendChild(c) { this.children.push(c); return c; },
      addEventListener() {}, setAttribute() {},
      classList: { add() {} }, style: {}, querySelector() { return null; },
    };
  }
  const el = makeEl('div');
  lab.PhysicsLab.labs.scalingstudio.buildControls(el, {});
  assert.ok(el.children.length >= 6);
});

test('search filters by name', () => {
  const poses = [
    { name: 'Friendly Wave', character: 'Sample' },
    { name: 'Relaxed Sit', character: 'Sample' },
  ];
  assert.deepEqual(L.searchPoses(poses, 'wave').map(p => p.name), ['Friendly Wave']);
  assert.equal(L.searchPoses(poses, '').length, 2);
  assert.equal(L.searchPoses(poses, 'sit').length, 1);
});

test('loop check fails when only pose matches but velocity differs', () => {
  const bad = { firstPose: { spine: 0 }, lastPose: { spine: 0 }, firstVelocity: { spine: 1 }, lastVelocity: { spine: 2 } };
  const r = L.loopCheck(bad);
  assert.equal(r.poseMatch, true);
  assert.equal(r.velocityMatch, false);
  assert.equal(r.ok, false);
});

test('loop check passes when both pose and velocity match', () => {
  const good = { firstPose: { spine: 0 }, lastPose: { spine: 0 }, firstVelocity: { spine: 0 }, lastVelocity: { spine: 0 } };
  assert.equal(L.loopCheck(good).ok, true);
});

test('favourite toggle and loadout save', () => {
  assert.deepEqual(L.favouriteToggle([], 'pose-wave'), ['pose-wave']);
  assert.deepEqual(L.favouriteToggle(['pose-wave'], 'pose-wave'), []);
  const loadouts = L.loadoutSave([], 'My set', ['pose-wave']);
  assert.equal(loadouts[0].name, 'My set');
  assert.deepEqual(loadouts[0].poseIds, ['pose-wave']);
});

test('timeline interpolation for linear, smooth, stepped', () => {
  const kfs = [{ t: 0, value: 0 }, { t: 1, value: 10 }];
  assert.equal(L.timelineValue(kfs, 0.5, 'linear'), 5);
  assert.equal(L.timelineValue(kfs, 0.5, 'smooth'), 5);
  assert.equal(L.timelineValue(kfs, 0.5, 'stepped'), 0);
  assert.equal(L.timelineValue(kfs, 0.25, 'linear'), 2.5);
  assert.equal(L.timelineValue(kfs, 0, 'linear'), 0);
  assert.equal(L.timelineValue(kfs, 1, 'linear'), 10);
});

test('capture settings normalise focal and lights', () => {
  const s = L.captureSettings({ hudHidden: true, focal: 50, lights: { key: 80, fill: 40, rim: 60 }, curve: 'smooth' });
  assert.equal(s.hudHidden, true);
  assert.equal(s.focal, 50);
  assert.equal(s.lights.key, 80);
});

test('card save versions and validation names the missing asset', () => {
  const saved = L.cardSave({ height: 50, version: 2 });
  assert.equal(saved.version, 3);
  const check = L.cardValidate({ assetIds: ['missing-outfit-name'] }, ['pose-wave']);
  assert.equal(check.ok, false);
  assert.deepEqual(check.missing, ['missing-outfit-name']);
  assert.equal(L.cardValidate({ assetIds: ['pose-wave'] }, ['pose-wave']).ok, true);
});

test('prop record carries attach bone, scale and physics kind', () => {
  const p = L.propRecord({ name: 'Soft Cushion', attachBone: 'spine', scale: 1.2, physicsKind: 'soft' });
  assert.equal(p.attachBone, 'spine');
  assert.equal(p.scale, 1.2);
  assert.equal(p.physicsKind, 'soft');
});

test('environment presets carry scale, lights and camera start', () => {
  const e = L.envPreset('beach');
  assert.equal(e.name, 'beach');
  assert.ok(typeof e.scale === 'number');
  assert.ok(typeof e.lights.key === 'number');
  assert.ok(typeof e.cameraStart.z === 'number');
  assert.equal(L.envPreset('bedroom').name, 'bedroom');
  assert.equal(L.envPreset('studio').name, 'studio');
  assert.equal(L.envPreset('club').name, 'club');
});
