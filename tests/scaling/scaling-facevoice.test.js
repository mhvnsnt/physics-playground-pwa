'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function loadLab() {
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-facevoice.js'), 'utf8');
  function makeEl(tag) {
    return {
      tagName: tag || 'div',
      children: [],
      textContent: '',
      value: '',
      type: '',
      min: '',
      max: '',
      step: '',
      style: {},
      classList: { add() {} },
      appendChild(c) { this.children.push(c); return c; },
      addEventListener() {},
      setAttribute() {},
      querySelector() { return null; },
    };
  }
  const container = makeEl('div');
  const sandbox = {
    window: { PhysicsLab: { labs: {} } },
    document: { createElement: makeEl },
    console,
    Math,
  };
  sandbox.window.document = sandbox.document;
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return { sandbox, container, Logic: sandbox.window.PhysicsLab.ScalingFaceLogic };
}

test('lab registers with title and no Lab.ui fallback path works', () => {
  const { sandbox, container } = loadLab();
  const lab = sandbox.window.PhysicsLab.labs.scalingface;
  assert.ok(lab, 'scalingface lab registered');
  assert.equal(lab.title, 'Face & Voice');
  assert.equal(lab.onPointerDown(), false);
  assert.doesNotThrow(() => lab.buildControls(container, {}));
  assert.ok(container.children.length > 0, 'controls rendered');
});

test('exactly 52 blendshape names, unique, ARKit-style', () => {
  const { Logic } = loadLab();
  assert.equal(Logic.BLENDSHAPES.length, 52);
  assert.equal(new Set(Logic.BLENDSHAPES).size, 52);
  for (const name of ['eyeBlinkLeft', 'eyeBlinkRight', 'jawOpen', 'mouthSmileLeft', 'mouthSmileRight', 'browInnerUp', 'cheekPuff', 'tongueOut']) {
    assert.ok(Logic.BLENDSHAPES.includes(name), 'includes ' + name);
  }
});

test('all blendshape values clamp 0-1', () => {
  const { Logic } = loadLab();
  const state = Logic.createFaceState();
  assert.equal(Logic.setBlendshape(state, 'jawOpen', 2), true);
  assert.equal(state.values.jawOpen, 1);
  assert.equal(Logic.setBlendshape(state, 'jawOpen', -5), true);
  assert.equal(state.values.jawOpen, 0);
  assert.equal(Logic.setBlendshape(state, 'jawOpen', 0.5), true);
  assert.equal(state.values.jawOpen, 0.5);
  assert.equal(Logic.setBlendshape(state, 'notARealSlider', 1), false);
  assert.equal(Logic.clamp01(NaN), 0);
});

test('blink timing stays in 3-6 s range and 150 ms close logic', () => {
  const { Logic } = loadLab();
  assert.equal(Logic.blinkNextDelay(0), 3000);
  assert.equal(Logic.blinkNextDelay(1), 6000);
  const mid = Logic.blinkNextDelay(0.5);
  assert.ok(mid >= 3000 && mid <= 6000, 'mid delay in range: ' + mid);
  assert.equal(Logic.blinkDue(3000, 3000), true);
  assert.equal(Logic.blinkDue(2999, 3000), false);
  assert.equal(Logic.blinkClosed(100), true);
  assert.equal(Logic.blinkClosed(150), false);
  assert.equal(Logic.blinkClosed(200), false);
});

test('gaze saccades stay in range', () => {
  const { Logic } = loadLab();
  const moved = Logic.gazeSaccade({ x: 0.9, y: 0 }, 0.5, 0);
  assert.equal(moved.x, 1);
  const back = Logic.gazeSaccade({ x: 0, y: 0 }, -0.3, 0.3);
  assert.equal(back.x, -0.3);
  assert.equal(back.y, 0.3);
});

test('emotion decays to ~0 within its decay window', () => {
  const { Logic } = loadLab();
  assert.equal(Logic.emotionDecay(1, 2, 2), 0);
  assert.equal(Logic.emotionDecay(1, 3, 2), 0);
  const half = Logic.emotionDecay(1, 0.5, 2);
  assert.ok(half > 0 && half < 1, 'partial decay: ' + half);
  assert.equal(Logic.emotionDecay(0.8, 0.5, 1), 0.4);
});

test('phoneme-to-viseme mapping returns a viseme for sample phonemes', () => {
  const { Logic } = loadLab();
  assert.equal(Logic.phonemeToViseme('P'), 'PP');
  assert.equal(Logic.phonemeToViseme('F'), 'FF');
  assert.equal(Logic.phonemeToViseme('S'), 'SS');
  assert.equal(Logic.phonemeToViseme('AA'), 'aa');
  assert.equal(Logic.phonemeToViseme('OH'), 'oh');
  assert.equal(Logic.phonemeToViseme('K'), 'kk');
  assert.equal(Logic.phonemeToViseme('UNKNOWN'), 'silence');
  assert.equal(Logic.phonemeToViseme(''), 'silence');
});

test('dialogue choice sets its flag and moves to the next node', () => {
  const { Logic } = loadLab();
  const state = Logic.createDialogueState(Logic.SAMPLE_NODES);
  assert.equal(state.currentId, 'hello');
  Logic.dialogueChoose(state, 'choice1', 0);
  assert.equal(state.flags.greeted, true);
  assert.equal(state.currentId, 'warm');
  assert.equal(state.relationship, 1);
  assert.ok(state.history.length >= 1);
  const state2 = Logic.createDialogueState(Logic.SAMPLE_NODES);
  Logic.dialogueChoose(state2, 'choice1', 1);
  assert.equal(state2.flags.nodded, true);
  assert.equal(state2.currentId, 'calm');
  assert.equal(state2.relationship, 0);
});

test('dialogue sample nodes are labelled samples, clips are labels only', () => {
  const { Logic } = loadLab();
  assert.ok(Logic.SAMPLE_NODES.length >= 3);
  const hello = Logic.SAMPLE_NODES.find((n) => n.id === 'hello');
  assert.ok(hello.voiceClip.includes('label only'));
});

test('camera default state is off, never fake-live', () => {
  const { Logic } = loadLab();
  const off = Logic.cameraState({});
  assert.equal(off.on, false);
  assert.equal(off.live, false);
  assert.match(off.label, /camera off/);
  // Even "on requested" without a real stream is never live.
  const requested = Logic.cameraState({ on: true, permission: 'not asked', streamActive: false });
  assert.equal(requested.live, false);
  assert.match(requested.label, /not live yet/);
  const real = Logic.cameraState({ on: true, permission: 'granted', streamActive: true });
  assert.equal(real.live, true);
});
