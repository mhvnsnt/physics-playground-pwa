'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

function makeStub(tagName) {
  const el = {
    tagName: tagName || 'div',
    children: [],
    textContent: '',
    value: '',
    type: '',
    rows: 0,
    style: {},
    classList: { add() {}, remove() {} },
    appendChild(child) { this.children.push(child); return child; },
    removeChild(child) {
      const i = this.children.indexOf(child);
      if (i >= 0) this.children.splice(i, 1);
      return child;
    },
    addEventListener() {},
    setAttribute() {},
    querySelector() { return null; },
  };
  Object.defineProperty(el, 'firstChild', {
    get() { return this.children[0] || null; },
  });
  return el;
}

function loadLab() {
  const windowStub = { PhysicsLab: { labs: {} } };
  // Lab.ui deliberately left undefined to exercise the plain-DOM fallback.
  const documentStub = { createElement: (tag) => makeStub(tag) };
  const sandbox = { window: windowStub, document: documentStub, console };
  vm.createContext(sandbox);
  const code = fs.readFileSync(path.join(__dirname, '..', '..', 'lab', 'lab-scaling-platform.js'), 'utf8');
  vm.runInContext(code, sandbox);
  return sandbox.window.PhysicsLab;
}

const Lab = loadLab();
const Logic = Lab.ScalingPlatformLogic;

test('valid manifest loads', () => {
  const parsed = Logic.parseManifest(JSON.stringify({ name: 'My poses', version: '2.0', adds: 'pose', assets: [] }));
  assert.equal(parsed.ok, true);
  const result = Logic.loadPlugin(parsed.manifest, []);
  assert.equal(result.loaded, true);
  assert.equal(result.name, 'My poses');
});

test('sample manifest loads cleanly', () => {
  const result = Logic.loadPlugin(Logic.sampleManifest, Logic.knownAssets);
  assert.equal(result.loaded, true);
  assert.equal(JSON.stringify(result.missing), '[]');
});

test('manifest naming a missing asset reports that asset by name and does not throw', () => {
  const manifest = { name: 'Chair pack', version: '1.0', adds: 'prop', assets: ['blue-chair-model'] };
  let result;
  assert.doesNotThrow(() => { result = Logic.loadPlugin(manifest, []); });
  assert.equal(result.loaded, false);
  assert.ok(result.missing.includes('blue-chair-model'));
  assert.match(result.report, /blue-chair-model/);
  assert.equal(Logic.missingAssetReport('Chair pack', ['blue-chair-model']).includes('blue-chair-model'), true);
});

test('malformed JSON is a plain error, not a crash', () => {
  let parsed;
  assert.doesNotThrow(() => { parsed = Logic.parseManifest('{not json'); });
  assert.equal(parsed.ok, false);
  assert.equal(typeof parsed.error, 'string');
  assert.ok(parsed.error.length > 0);
});

test('version is required', () => {
  const check = Logic.validateManifest({ name: 'No version pack', adds: 'pose', assets: [] });
  assert.equal(check.ok, false);
  assert.ok(check.errors.some((e) => /version/i.test(e)));
  const result = Logic.loadPlugin({ name: 'No version pack', adds: 'pose' }, []);
  assert.equal(result.loaded, false);
});

test('world add-object round-trips', () => {
  const world = Logic.makeWorld('My first world');
  const next = Logic.worldAddObject(world, { kind: 'object', name: 'Chair' });
  assert.equal(JSON.stringify(next.objects), JSON.stringify(['Chair']));
  assert.equal(next.name, 'My first world');
  const withLight = Logic.worldAddObject(next, { kind: 'light', name: 'Warm lamp' });
  assert.equal(JSON.stringify(withLight.lights), JSON.stringify(['Warm lamp']));
  assert.equal(JSON.stringify(withLight.objects), JSON.stringify(['Chair']));
  const withRule = Logic.worldAddObject(withLight, { kind: 'rule', name: 'Keep it calm' });
  assert.equal(JSON.stringify(withRule.rules), JSON.stringify(['Keep it calm']));
  assert.equal(withRule.privateOnly, true);
});

test('VRM checklist marks loading as untested', () => {
  const checklist = Logic.vrmChecklist({});
  assert.equal(checklist.tested, false);
  assert.equal(checklist.loading, 'untested');
  assert.equal(checklist.ready, false);
  assert.match(checklist.status, /UNTESTED/);
  assert.ok(checklist.carries.includes('Humanoid bone map'));
  assert.ok(checklist.carries.includes('Expressions'));
  assert.ok(checklist.carries.includes('First-person settings'));
});

test('panel builds with no Lab.ui and no model loaded', () => {
  assert.equal(Lab.labs.scalingplatform.title, 'Add-ons & Worlds');
  assert.equal(Lab.labs.scalingplatform.onPointerDown(), false);
  const root = makeStub('div');
  assert.doesNotThrow(() => Lab.labs.scalingplatform.buildControls(root, {}));
  assert.ok(root.children.length > 0);
});
