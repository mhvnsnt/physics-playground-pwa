// Studio v1 pure-logic tests (no DOM, no THREE). Run: node --test tests/studio-v1.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { LIGHT_PRESETS, CAMERA_PRESETS, pickPoseClip, photoFilename, applyLightPreset, applyCameraPreset } from '../../tools/toolchain/studio-v1.js';

test('light presets: bright/warm/cool all present', () => {
  assert.deepEqual(Object.keys(LIGHT_PRESETS).sort(), ['bright', 'cool', 'warm']);
});

test('camera presets: front/threeQuarter/side/closeFace all present', () => {
  assert.deepEqual(Object.keys(CAMERA_PRESETS).sort(), ['closeFace', 'front', 'side', 'threeQuarter']);
});

test('pickPoseClip prefers idle/life over a generic clip', () => {
  assert.equal(pickPoseClip([{ name: 'Walk' }, { name: 'AUTHORED_idle_60' }]), 'AUTHORED_idle_60');
});

test('pickPoseClip never returns a T-pose/bind clip', () => {
  assert.equal(pickPoseClip([{ name: 'T-Pose' }, { name: 'BindPose' }]), null);
  assert.equal(pickPoseClip([]), null);
});

test('photoFilename is safe and model-specific', () => {
  const f = photoFilename('Kiriko Original', new Date('2026-11-04T00:00:00.000Z'));
  assert.ok(f.startsWith('physique-lab-kiriko-original-'));
  assert.ok(f.endsWith('.png'));
});

test('applyLightPreset walks lights by type', () => {
  const hemi = { isHemisphereLight: true, intensity: 0 };
  const sun = { isDirectionalLight: true, intensity: 0, color: { setHex(v) { this.v = v; } } };
  const scene = { traverse(fn) { [hemi, sun].forEach(fn); } };
  assert.equal(applyLightPreset(scene, 'warm'), 'Warm');
  assert.equal(hemi.intensity, 0.9);
  assert.equal(sun.intensity, 1.0);
  assert.equal(sun.color.v, 0xffd9a0);
  assert.equal(applyLightPreset(scene, 'nope'), null);
});

test('applyCameraPreset sets position and target', () => {
  const camera = { position: { set(x, y, z) { this.v = [x, y, z]; } } };
  const controls = { target: { set(x, y, z) { this.v = [x, y, z]; } }, update() { this.updated = true; } };
  assert.equal(applyCameraPreset(camera, controls, 'front'), 'front');
  assert.deepEqual(camera.position.v, [0, 1.1, 3.4]);
  assert.equal(controls.updated, true);
  assert.equal(applyCameraPreset(null, controls, 'front'), null);
});
