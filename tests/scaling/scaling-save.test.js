'use strict';
const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function makeElement(tag) {
  const el = {
    tagName: tag || 'div',
    children: [],
    textContent: '',
    value: '',
    placeholder: '',
    type: '',
    innerHTML: '',
    style: {},
    classList: { add() {}, remove() {}, toggle() {} },
    appendChild(child) { this.children.push(child); return child; },
    addEventListener() {},
    setAttribute() {},
    querySelector() { return null; },
  };
  return el;
}

function loadLab() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-save.js'), 'utf8');
  const labs = {};
  const sandbox = {
    console,
    window: { PhysicsLab: { labs } },
    document: { createElement: (tag) => makeElement(tag) },
  };
  // localStorage is intentionally absent here: the lab must not crash without it.
  sandbox.window.PhysicsLab.labs = labs;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return sandbox.window.PhysicsLab;
}

const Lab = loadLab();
const Logic = Lab.ScalingSaveLogic;
// Values built inside the vm sandbox carry that realm's Array prototype,
// so compare them through plain JSON copies.
const plain = (v) => JSON.parse(JSON.stringify(v));

describe('scaling save logic', () => {
  it('save format string is exactly physique-lab.save/1', () => {
    assert.equal(Logic.FORMAT, 'physique-lab.save/1');
    const save = Logic.makeSave({ character: 'Ada', pose: 'idle', sliders: { a: 1 }, settings: {} });
    assert.equal(save.format, 'physique-lab.save/1');
    assert.equal(save.character, 'Ada');
    assert.equal(save.pose, 'idle');
  });

  it('version increments on re-save of the same slot', () => {
    const first = Logic.makeSave({ slot: 'slot-1', character: 'Ada' });
    const second = Logic.makeSave({ slot: 'slot-1', character: 'Ada' }, first);
    assert.equal(first.version, 1);
    assert.equal(second.version, 2);
    const other = Logic.makeSave({ slot: 'slot-2', character: 'Ada' }, first);
    assert.equal(other.version, 1);
  });

  it('validation names a missing asset and never silently substitutes', () => {
    const save = Logic.makeSave({ character: 'Ada', pose: 'sunset-pose', scene: 'beach-scene' });
    const check = Logic.validateSave(save, ['Ada', 'beach-scene']);
    assert.equal(check.ok, false);
    assert.deepEqual(plain(check.missing), ['sunset-pose']);
    const okCheck = Logic.validateSave(save, ['Ada', 'sunset-pose', 'beach-scene']);
    assert.equal(okCheck.ok, true);
    assert.deepEqual(plain(okCheck.missing), []);
  });

  it('pose, face, scene, and character saves are separate records', () => {
    const pose = Logic.savePose({ character: 'Ada', pose: 'idle' });
    const face = Logic.saveFace({ character: 'Ada', face: 'smile' });
    const scene = Logic.saveScene({ character: 'Ada', scene: 'garden' });
    const character = Logic.saveCharacter({ character: 'Ada' });
    assert.equal(pose.kind, 'pose');
    assert.equal(face.kind, 'face');
    assert.equal(scene.kind, 'scene');
    assert.equal(character.kind, 'character');
    assert.notEqual(pose, face);
    assert.equal(pose.face, '');
    assert.equal(face.pose, '');
  });

  it('collection filters and search work', () => {
    const items = [
      { name: 'Ada', favorite: true, served: false, deviceOnly: true, downloaded: true },
      { name: 'Bea', favorite: false, served: true, deviceOnly: false, downloaded: true },
      { name: 'Cleo', favorite: false, served: false, deviceOnly: false, downloaded: false },
    ];
    assert.deepEqual(Logic.filterCollection(items, 'All', '').map((i) => i.name), ['Ada', 'Bea', 'Cleo']);
    assert.deepEqual(Logic.filterCollection(items, 'Favorites', '').map((i) => i.name), ['Ada']);
    assert.deepEqual(Logic.filterCollection(items, 'Served', '').map((i) => i.name), ['Bea']);
    assert.deepEqual(Logic.filterCollection(items, 'Device-only', '').map((i) => i.name), ['Ada']);
    assert.deepEqual(Logic.filterCollection(items, 'Not yet downloaded', '').map((i) => i.name), ['Cleo']);
    assert.deepEqual(Logic.filterCollection(items, 'All', 'be').map((i) => i.name), ['Bea']);
    assert.deepEqual(Logic.filterCollection(items, 'All', 'ADA').map((i) => i.name), ['Ada']);
  });

  it('recent list returns newest first', () => {
    const saves = [
      Logic.makeSave({ character: 'Old', time: 1000 }),
      Logic.makeSave({ character: 'New', time: 3000 }),
      Logic.makeSave({ character: 'Mid', time: 2000 }),
    ];
    assert.deepEqual(Logic.recentList(saves, 2).map((s) => s.character), ['New', 'Mid']);
  });

  it('first goal completes only when all five steps are ticked', () => {
    assert.equal(Logic.firstGoalSteps.length, 5);
    assert.deepEqual(plain(Logic.firstGoalSteps.map((s) => s.id)), ['move', 'poke', 'jiggle', 'camera', 'save-pose']);
    assert.equal(Logic.firstGoalComplete(['move', 'poke', 'jiggle', 'camera']), false);
    assert.equal(Logic.firstGoalComplete(['move', 'poke', 'jiggle', 'camera', 'save-pose']), true);
  });

  it('milestones fire on their real events', () => {
    const none = Logic.milestoneCheck([]);
    assert.deepEqual(plain(none.map((m) => m.earned)), [false, false, false]);
    const poseOnly = Logic.milestoneCheck(['pose-saved']);
    assert.deepEqual(plain(poseOnly.map((m) => m.earned)), [true, false, false]);
    const all = Logic.milestoneCheck(['pose-saved', 'scene-saved', 'character-collected']);
    assert.deepEqual(plain(all.map((m) => m.earned)), [true, true, true]);
    assert.deepEqual(plain(all.map((m) => m.label)), ['First pose saved', 'First scene saved', 'First character collected']);
  });

  it('panel builds with the plain-DOM fallback when Lab.ui is missing', () => {
    assert.equal(Lab.ui, undefined);
    assert.equal(Lab.labs.scalingsave.title, 'Saves & Collection');
    assert.equal(typeof Lab.labs.scalingsave.buildControls, 'function');
    assert.equal(Lab.labs.scalingsave.onPointerDown(), false);
    const container = makeElement('div');
    Lab.labs.scalingsave.buildControls(container, { collection: [], knownAssets: [] });
    assert.ok(container.children.length > 0, 'panel should render controls');
    const text = JSON.stringify(container.children);
    assert.ok(text.includes('200'), 'panel should state the under-200 ms save target');
  });
});
