// Integration smoke: modified lab.js order/titles + all 8 scaling labs register
// and buildControls runs without throwing (stub DOM, Lab.ui undefined -> fallback).
const fs = require('fs'), vm = require('vm'), path = require('path');
const assert = require('assert');
const stage = path.join(__dirname, '..', '..'); // repo root (labs live in lab/)
const labJs = fs.readFileSync(path.join(stage, 'lab/lab.js'), 'utf8');
const KEYS = ['scalinglife','scalingworld','scalingadult','scalingstudio','scalingphysics','scalingface','scalingsave','scalingplatform'];
const TITLES = {'scalinglife':'Daily Life','scalingworld':'Town & Quests','scalingadult':'Relationships & Scenes','scalingstudio':'Pose & Photo Studio','scalingphysics':'Soft Body & Motion','scalingface':'Face & Voice','scalingsave':'Saves & Collection','scalingplatform':'Add-ons & Worlds'};
for (const k of KEYS) {
  assert.ok(labJs.includes("'" + k + "'"), 'lab.js order missing ' + k);
  assert.ok(labJs.includes(TITLES[k]), 'lab.js titles missing ' + TITLES[k]);
}
function el(tag) {
  const o = { tagName: (tag||'div').toUpperCase(), children: [], style: {}, className: '',
    classList: { add(){}, remove(){}, toggle(){}, contains(){ return false; } },
    textContent: '', value: '', innerHTML: '',
    appendChild(c){ this.children.push(c); return c; },
    addEventListener(){}, setAttribute(){}, getAttribute(){ return null; },
    querySelector(){ return null; }, querySelectorAll(){ return []; } };
  return o;
}
const sandbox = { window: {}, document: { createElement: el, getElementById: () => null, querySelector: () => null },
  console, setTimeout, clearTimeout };
sandbox.window = sandbox;
vm.createContext(sandbox);
sandbox.window.PhysicsLab = { labs: {} };
// NOTE: lab.js itself needs THREE + full lab-tab DOM, so it is checked by text
// above (order/titles/script wiring), while the 8 new labs load and run here.
const files = { scalinglife:'lab-scaling-life.js', scalingworld:'lab-scaling-world.js', scalingadult:'lab-scaling-adult.js', scalingstudio:'lab-scaling-studio.js', scalingphysics:'lab-scaling-physics.js', scalingface:'lab-scaling-facevoice.js', scalingsave:'lab-scaling-save.js', scalingplatform:'lab-scaling-platform.js' };
for (const [key, file] of Object.entries(files)) {
  vm.runInContext(fs.readFileSync(path.join(stage, 'lab', file), 'utf8'), sandbox, { filename: file });
  const lab = sandbox.window.PhysicsLab.labs[key];
  assert.ok(lab, key + ' did not register');
  assert.strictEqual(lab.title, TITLES[key], key + ' title mismatch');
  assert.strictEqual(typeof lab.buildControls, 'function', key + ' buildControls missing');
  assert.strictEqual(lab.onPointerDown(), false, key + ' onPointerDown must not claim gestures');
  const host = el('div');
  lab.buildControls(host, {});
  assert.ok(host.children.length > 0, key + ' buildControls rendered nothing');
  console.log('OK', key, '-', lab.title, '(' + host.children.length + ' top-level nodes)');
}
console.log('SMOKE PASS: 8/8 scaling labs registered, titled, and rendered');
