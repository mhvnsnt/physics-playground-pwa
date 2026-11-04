'use strict';
// Tests for the Yarn-pattern runner, Smart Objects pattern, MediaPipe map,
// retarget maps, GLB inspector, and the HS2 build-on adapter.
// Run: node --test yarn-smart-mediapipe.test.js  (+ the other *.test.js here)
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { parseScript, YarnRunner } = require('./yarn-runner');
const { SmartObjectWorld } = require('./smart-objects');
const { mapPoseToBones } = require('./mediapipe-pose-map');
const { inspectGlb } = require('./glb-inspect');
const { ModManager } = require('../hs2-modding/mod-manager');
const { PluginLoader } = require('../hs2-modding/plugin-loader');

const SCRIPT = `title: Greet
---
Mia: Hello.
-> Nice to meet you.
    <<set $met to true>>
    Mia: Likewise.
    <<jump End>>
-> Bye.
    <<jump End>>
===
title: End
---
Mia: See you.
===
`;

test('yarn-pattern: line, choice, set, jump all work; variable is remembered', () => {
  const r = new YarnRunner(parseScript(SCRIPT), 'Greet');
  assert.deepEqual(r.step(), { type: 'line', speaker: 'Mia', text: 'Hello.' });
  const ch = r.step();
  assert.equal(ch.type, 'choices');
  assert.deepEqual(ch.options, ['Nice to meet you.', 'Bye.']);
  const after = r.choose(0);
  assert.equal(r.vars.$met, true);
  assert.deepEqual(after, { type: 'line', speaker: 'Mia', text: 'Likewise.' });
  assert.deepEqual(r.step(), { type: 'line', speaker: 'Mia', text: 'See you.' });
  assert.equal(r.step().type, 'end');
});

test('smart-objects: nearest free slot wins, a claimed slot is hidden, release frees it', () => {
  const w = new SmartObjectWorld();
  w.addSlot({ id: 'chair-a', tags: ['sit'], pos: [0, 0, 0] });
  w.addSlot({ id: 'chair-b', tags: ['sit'], pos: [10, 0, 0] });
  w.addSlot({ id: 'stage', tags: ['perform'], pos: [1, 0, 0] });
  assert.equal(w.findNearest([0.5, 0, 0], 'sit').id, 'chair-a');
  assert.equal(w.findNearest([0.5, 0, 0], 'perform').id, 'stage');
  assert.equal(w.claim('chair-a', 'mia'), true);
  assert.equal(w.claim('chair-a', 'other'), false); // already claimed
  assert.equal(w.findNearest([0.5, 0, 0], 'sit').id, 'chair-b');
  assert.equal(w.release('chair-a', 'other'), false); // only the owner releases
  assert.equal(w.release('chair-a', 'mia'), true);
  assert.equal(w.findNearest([0.5, 0, 0], 'sit').id, 'chair-a');
});

test('mediapipe map: 33 landmarks map to bones, low-visibility drops out, wrong count throws', () => {
  const lms = Array.from({ length: 33 }, (_, i) => ({ x: i / 33, y: 0.5, z: 0, visibility: 0.9 }));
  const bones = mapPoseToBones(lms);
  assert.equal(bones.shoulder_L.x, 11 / 33);
  assert.equal(bones.hand_R.x, 16 / 33);
  assert.ok(bones.hips.x > 0.6 && bones.hips.x < 0.8); // midpoint of hips 23/24
  lms[15].visibility = 0.1;
  assert.equal(mapPoseToBones(lms).hand_L, null);
  assert.throws(() => mapPoseToBones(lms.slice(0, 10)), /33 pose landmarks/);
});

test('retarget maps: Mixamo and Manny cover the same 21 core bones; extra chains are jiggle-only', () => {
  const maps = JSON.parse(fs.readFileSync(path.join(__dirname, 'retarget-maps.json'), 'utf8'));
  assert.deepEqual(Object.keys(maps.maps.Mixamo).sort(), Object.keys(maps.maps.Unreal_Manny_Quinn).sort());
  assert.equal(Object.keys(maps.maps.Mixamo).length, 21);
  for (const extra of maps.extra_chains) {
    assert.ok(!maps.maps.Mixamo[extra], `${extra} must not be in the Mixamo map`);
  }
  assert.ok(maps.extra_chains.includes('breast_L') && maps.extra_chains.includes('tail'));
});

test('glb inspect: real phone GLB parses, header size matches file size', () => {
  const info = inspectGlb(path.join(__dirname, '..', 'phone-glbs', 'goldenthumbs_phone.glb'));
  assert.equal(info.assetVersion, '2.0');
  assert.equal(info.matchesFileSize, true);
  assert.ok(info.meshes >= 1 && info.estimatedTriangles > 0);
});

test('hs2 build-on (no duplication): HS2 mod manager + plugin loader accept a Physique Lab physics pack', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'pl-hs2-'));
  fs.mkdirSync(path.join(dir, 'physics-pack'));
  fs.writeFileSync(path.join(dir, 'physics-pack', 'manifest.json'), JSON.stringify(
    { id: 'physics-pack', name: 'Physique Lab Physics Pack', version: '1.0.0', files: ['labs/jiggle.json'] }));
  const { mods, errors } = new ModManager(dir).scan();
  assert.equal(errors.length, 0);
  assert.equal(mods.find((m) => m.id === 'physics-pack').kind, 'folder');
  const loader = new PluginLoader();
  loader.register({ id: 'pl-jiggle', name: 'PL Jiggle', version: '1.0.0' });
  assert.equal(loader.enable('pl-jiggle').ok, true);
});
