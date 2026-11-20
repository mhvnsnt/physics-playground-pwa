const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function makeEl(tag) {
  const el = {
    tagName: String(tag).toUpperCase(),
    children: [],
    textContent: '',
    value: '',
    type: '',
    _listeners: {},
    appendChild(child) { this.children.push(child); return child; },
    addEventListener(type, fn) { this._listeners[type] = fn; },
    setAttribute(k, v) { this[k] = v; },
    classList: { add() {}, remove() {} },
    style: {},
    querySelector() { return null; },
  };
  return el;
}

function loadLab() {
  const document = { createElement: makeEl, createTextNode: (t) => ({ textContent: t }) };
  const window = { PhysicsLab: { labs: {} }, document };
  const sandbox = { window, document, console };
  sandbox.window = window;
  vm.createContext(sandbox);
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-adult.js'), 'utf8');
  vm.runInContext(code, sandbox);
  return { window, document };
}

const { window } = loadLab();
const Logic = window.PhysicsLab.ScalingAdultLogic;
const lab = window.PhysicsLab.labs.scalingadult;

test('lab is registered with plain title and pointer handler', () => {
  assert.ok(lab, 'scalingadult lab registered');
  assert.equal(lab.title, 'Relationships & Scenes');
  assert.equal(typeof lab.buildControls, 'function');
  assert.equal(lab.onPointerDown(), false);
});

test('tracks clamp to -100..+100', () => {
  assert.equal(Logic.trackMove(90, 50), 100);
  assert.equal(Logic.trackMove(-90, -50), -100);
  assert.equal(Logic.trackMove(10, 5), 15);
  const obj = { value: 95 };
  assert.equal(Logic.trackMove(obj, 10), 100);
  assert.equal(obj.value, 100);
});

test('decay only after grace period', () => {
  assert.equal(Logic.trackDecay(50, 2, 3), 50);
  assert.equal(Logic.trackDecay(50, 3, 3), 50);
  assert.equal(Logic.trackDecay(50, 7, 3), 46);
  assert.equal(Logic.trackDecay(-50, 7, 3), -46);
  assert.equal(Logic.trackDecay(2, 10, 3), 0);
});

test('consent transitions and gating', () => {
  assert.equal(Logic.consentSet('not set', 'given'), 'given');
  assert.equal(Logic.consentSet('given', 'paused'), 'paused');
  assert.equal(Logic.consentSet('given', 'withdrawn'), 'withdrawn');
  assert.equal(Logic.consentSet('given', 'bogus'), 'given');
  assert.equal(Logic.consentCanProceed('given'), true);
  assert.equal(Logic.consentCanProceed('paused'), false);
  assert.equal(Logic.consentCanProceed('withdrawn'), false);
  assert.equal(Logic.consentCanProceed('not set'), false);
});

test('outfit save and swap round-trip', () => {
  const outfits = {};
  Logic.outfitSave(outfits, 'Party look', { 'Body shape': 0.7, Height: 0.3 });
  assert.equal(JSON.stringify(outfits['Party look']), JSON.stringify({ 'Body shape': 0.7, Height: 0.3 }));
  const got = Logic.outfitSwap(outfits, 'Party look');
  assert.equal(JSON.stringify(got), JSON.stringify({ 'Body shape': 0.7, Height: 0.3 }));
  assert.equal(Logic.outfitSwap(outfits, 'Missing'), null);
  // Clamping on save
  Logic.outfitSave(outfits, 'Clamped', { 'Body shape': 2 });
  assert.equal(outfits.Clamped['Body shape'], 1);
});

test('scene steps save and play in order', () => {
  const scene = [];
  Logic.sceneAddStep(scene, 'Character: Ana at centre');
  Logic.sceneAddStep(scene, 'Prop: chair');
  Logic.sceneAddStep(scene, 'Camera path: slow orbit');
  assert.equal(scene.length, 3);
  assert.equal(Logic.scenePlayStep(scene, 0), 'Character: Ana at centre');
  assert.equal(Logic.scenePlayStep(scene, 1), 'Prop: chair');
  assert.equal(Logic.scenePlayStep(scene, 2), 'Camera path: slow orbit');
  assert.equal(Logic.scenePlayStep(scene, 3), null);
  const objScene = { steps: [] };
  Logic.sceneAddStep(objScene, 'Light: warm');
  assert.equal(Logic.scenePlayStep(objScene, 0), 'Light: warm');
});

test('poke response stays in 0-1 with lag and settle', () => {
  const r = Logic.pokeResponse(0.5);
  assert.equal(r.intensity, 0.5);
  assert.ok(r.lagMs > 0 && r.settleMs > r.lagMs);
  assert.equal(Logic.pokeResponse(2).intensity, 1);
  assert.equal(Logic.pokeResponse(-1).intensity, 0);
});

test('frame advantage arithmetic', () => {
  assert.equal(Logic.frameAdvantage(12, 20), 8);
  assert.equal(Logic.frameAdvantage(20, 12), -8);
  assert.equal(Logic.frameAdvantage(10, 10), 0);
});

test('combo rule: next startup less than hitstun', () => {
  assert.equal(Logic.isCombo(8, 20), true);
  assert.equal(Logic.isCombo(20, 20), false);
  assert.equal(Logic.isCombo(25, 20), false);
});

test('camp talk counts talks per member', () => {
  const state = {};
  assert.equal(JSON.stringify(Logic.campTalk(state, 'Alex')), JSON.stringify({ memberId: 'Alex', talks: 1 }));
  assert.equal(JSON.stringify(Logic.campTalk(state, 'Alex')), JSON.stringify({ memberId: 'Alex', talks: 2 }));
  assert.equal(JSON.stringify(Logic.campTalk(state, 'Sam')), JSON.stringify({ memberId: 'Sam', talks: 1 }));
});

test('buildControls works with stub DOM and Lab.ui missing', () => {
  const container = makeEl('div');
  assert.doesNotThrow(() => lab.buildControls(container, {}));
  assert.ok(container.children.length > 10, 'many controls rendered, got ' + container.children.length);
  // Consent section is first: find a readout mentioning Consent
  const texts = [];
  (function walk(el) {
    if (el.textContent) texts.push(el.textContent);
    (el.children || []).forEach(walk);
  })(container);
  assert.ok(texts.some((t) => t.includes('Consent')), 'consent readout present');
  assert.ok(texts.some((t) => t.includes('VR') || t.includes('future')), 'WebXR future note present');
  assert.ok(texts.some((t) => t.includes('Sample only')), 'fight sample label present');
  assert.ok(texts.some((t) => t.includes('tap = poke') || t.includes('tap')), 'phone gesture list present');
});
