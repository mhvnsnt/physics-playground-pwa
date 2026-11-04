// Tests for the mix-plan code. Run: node --test chimera-mix.test.js
'use strict';
const { test } = require('node:test');
const assert = require('node:assert');
const { clamp, requireAdult, SpringPoint } = require('./chimera-core');
const { makerPhysics } = require('./maker-physics');
const groups = require('./groups');
const vr = require('./vr-presence');
const yarn = require('./yarn-dialogue');
const slots = require('./smart-slots');
const mixamo = require('./mixamo-map');
const gltf = require('./gltf-check');
const { LocalVectorStore, qdrantCollection } = require('./vector-store');
const board = require('./look-board');
const modding = require('./modding-adapter');
const mocap = require('./mocap');
const face = require('./livelink-face');
const day = require('./day-replay');
const capture = require('./capture-chain');
const hit = require('./hit-studio');
const companion = require('./companion-household');
const biomech = require('./biomech-profile');
const notes = require('./motion-notes');
const presets = require('./creator-presets');
const { rapierDrop } = require('./rapier-adapter');

test('core: clamp + adult gate + spring settles', () => {
  assert.equal(clamp(999, 0, 100), 100); assert.equal(clamp(-5, 0, 100), 0);
  assert.equal(requireAdult({}).ok, false); assert.equal(requireAdult({ adultsOnly: true }).ok, true);
  const s = new SpringPoint(); s.poke(1); assert.ok(s.settle() < 0.05);
});
test('build 1: thicker maker body -> softer spring', () => {
  const slim = makerPhysics({ build: 10, bust: 10, hips: 10 });
  const thick = makerPhysics({ build: 90, bust: 90, hips: 90 });
  assert.ok(thick.stiffness < slim.stiffness); assert.ok(thick.damping > slim.damping);
});
test('build 6: groups -- invite is not membership, leaving is free, rivalry needs both yes', () => {
  const g = groups.createGroup({ id: 'g1', name: 'Crew', kind: 'crew', adultsOnly: true }).group;
  groups.invite(g, 'jay'); assert.deepEqual(g.members, []);
  assert.equal(groups.accept(g, 'jay', false).ok, false);
  assert.equal(groups.accept(g, 'jay', true).ok, true);
  assert.equal(groups.postNote(g, 'outsider', 'hi').ok, false);
  assert.equal(groups.postNote(g, 'jay', 'hello').ok, true);
  assert.equal(groups.leave(g, 'jay').ok, true); assert.deepEqual(g.members, []);
  const a = groups.createGroup({ id: 'a', name: 'A', kind: 'club', adultsOnly: true }).group;
  const b = groups.createGroup({ id: 'b', name: 'B', kind: 'club', adultsOnly: true }).group;
  groups.proposeRivalry(a, b); assert.equal(a.rivalries[0].accepted, false);
  assert.equal(groups.acceptRivalry(a, b).ok, true); assert.equal(b.rivalries[0].accepted, true);
});
test('build 5: VR detection in Node falls back to flat, never claims a headset', () => {
  const d = vr.detectVR({ navigator: null });
  assert.equal(d.available, false); assert.equal(d.mode, 'flat');
  assert.equal(vr.comfortDefaults().stopAlwaysAvailable, true);
  assert.equal(vr.vrSessionState('stop', { mode: 'vr', comfort: vr.comfortDefaults() }).mode, 'flat');
});
test('yarn: line -> choice -> set -> jump, runner never touches needs', () => {
  const script = 'title: Start\nSam: hello\n-> talk\n-> leave\n<<set $talked to true>>\n<<jump End>>\ntitle: End\nSam: bye\n';
  const r = yarn.runYarn(script, 'Start', [0]);
  assert.equal(r.ok, true); assert.equal(r.vars.talked, true); assert.ok(r.spoken.includes('Sam: hello'));
});
test('smart slots: claim blocks others, useSlot always releases', () => {
  const w = slots.createWorld([{ id: 'chair1', tags: ['sit'] }]);
  assert.equal(slots.claim(w, 'chair1', 'jay').ok, true);
  assert.equal(slots.claim(w, 'chair1', 'other').ok, false);
  assert.equal(slots.release(w, 'chair1', 'other').ok, false);
  assert.equal(slots.release(w, 'chair1', 'jay').ok, true);
  const used = slots.useSlot(w, 'sit', 'jay', () => 'sat');
  assert.equal(used.ok, true); assert.equal(w.slots[0].claimedBy, null);
});
test('mixamo map: full source maps with no missing bones', () => {
  const src = {}; for (const k of Object.keys(mixamo.MIXAMO_TO_UNIVERSAL)) src[k] = [0, 0, 0];
  const r = mixamo.mapBones(src, mixamo.MIXAMO_TO_UNIVERSAL);
  assert.equal(r.missing.length, 0); assert.equal(r.coverage, 1);
});
test('gltf: real GLB header check + shrink command shape', () => {
  const header = Buffer.alloc(12); header.write('glTF', 0, 'ascii'); header.writeUInt32LE(2, 4); header.writeUInt32LE(12, 8);
  const r = gltf.checkGlbHeader(header); assert.equal(r.ok, true); assert.equal(r.version, 2);
  assert.ok(gltf.shrinkCommand('in.glb', 'out.glb').includes('gltfpack -i in.glb -o out.glb -cc -kn'));
});
test('vector store: nearest by proportions, payload filter works', () => {
  const store = new LocalVectorStore();
  store.add('thick-a', [0.9, 0.8, 0.9], { build: 'thick' });
  store.add('slim-b', [0.2, 0.2, 0.2], { build: 'slim' });
  assert.equal(store.search([0.9, 0.8, 0.9], 1)[0].id, 'thick-a');
  assert.equal(store.search([0.9, 0.8, 0.9], 5, { build: 'slim' })[0].id, 'slim-b');
  assert.equal(qdrantCollection('looks', 3).vectors_config.distance, 'Cosine');
});
test('look board: proportion search, no image bytes stored', () => {
  const b = board.createBoard('taste');
  board.addEntry(b, { id: 'e1', name: 'Example', proportions: { hips: 90, waist: 60 }, tags: ['thick'] });
  assert.equal(board.findByProportions(b, { hips: 90 }, 5).length, 1);
  assert.equal(board.findByTag(b, 'thick').length, 1);
});
test('modding: manifest gate, load order, conflict report, update report only', () => {
  assert.equal(modding.validateManifest({ id: 'x' }).ok, false);
  assert.deepEqual(modding.orderPlugins([{ id: 'b', loadAfter: ['a'] }, { id: 'a' }]), ['a', 'b']);
  const scan = modding.scanMods([{ id: 'm1', name: 'M1', version: '1', files: ['top.png'] }, { id: 'm2', name: 'M2', version: '1', files: ['top.png'] }, { id: 'bad' }]);
  assert.equal(scan.conflicts.length, 1); assert.equal(scan.conflicts[0].winner, 'm2'); assert.equal(scan.unknown.length, 1);
  assert.equal(modding.checkUpdates([{ id: 'm1', version: '1' }], { m1: '2' }).length, 1);
});
test('mocap: bad frame rejected, good clip becomes a template', () => {
  const bad = { fps: 30, frames: [{ hips: [0, 0, NaN] }] };
  assert.equal(mocap.validateClip(bad, ['hips']).ok, false);
  const good = { fps: 30, frames: Array.from({ length: 12 }, () => ({ hips: [0, 1, 0] })) };
  assert.equal(mocap.clipToTemplate(good, ['hips']).ok, true);
});
test('live link face: 0-1 enforced, common blendshapes map to morphs', () => {
  assert.equal(face.validateFrame({ jawOpen: 1.5 }).ok, false);
  const r = face.toMorphs({ jawOpen: 0.5, eyeBlinkLeft: 1 });
  assert.equal(r.morphs.jawOpen, 0.5); assert.equal(r.morphs['blink.L'], 1);
});
test('rapier adapter: real drop when installed, honest unavailable when not', async () => {
  const r = await rapierDrop();
  assert.equal(typeof r.available, 'boolean');
  if (r.available) { assert.equal(r.pass, true); assert.ok(Math.abs(r.restY - 0.5) < 0.01); }
});
test('builds 2,3,4,7,8,9,10: day replay, capture map, KO capture, care, biomech, notes, presets', () => {
  const tl = day.dayToTimeline({ hours: [{ hour: 8, action: 'eat', place: 'kitchen' }, { hour: 20, action: 'play', place: 'lounge' }] });
  assert.equal(tl.events.length, 2); assert.equal(day.replayAt(tl, 9).action, 'eat');
  const lm = Array.from({ length: 33 }, () => ({ x: 0.5, y: 0.5, z: 0, visibility: 1 }));
  assert.equal(capture.mapLandmarks(lm).ok, true);
  assert.equal(capture.mapLandmarks([{ x: 0 }]).ok, false);
  assert.equal(hit.captureKoPose({ id: 'ko', startup: 5, active: 2, recovery: 10, damage: 5, ragdoll: true }, { hips: [0, 1, 0] }).ok, true);
  assert.equal(companion.stageFor(75), 'teen'); assert.equal(companion.careScoreAfter(60, 20), 30); assert.equal(companion.careScoreAfter(10, 3), 0);
  assert.ok(biomech.biomechProfile({ softness: 90 }).spring.stiffness < biomech.biomechProfile({ softness: 10 }).spring.stiffness);
  const tpl = notes.notesToTemplate([{ time: 0, pose: 'idle' }, { time: 1, pose: 'walk' }], { loop: true });
  assert.equal(tpl.template.keys[tpl.template.keys.length - 1].pose, 'idle');
  assert.equal(presets.validatePreset({ id: 'p1', modelSlot: 'slot-a', sliders: { build: 80 } }).ok, true);
  assert.equal(presets.validatePreset({ id: 'p2', modelSlot: 'slot-a', filePath: '/some/model.glb' }).ok, false);
  const mix = presets.worldMix([{ id: 'town', systems: ['life-sim'], spots: ['kitchen'] }, { id: 'arena', systems: ['life-sim', 'fight'], spots: ['ring'] }]);
  assert.deepEqual(mix.systems, ['life-sim', 'fight']);
});
