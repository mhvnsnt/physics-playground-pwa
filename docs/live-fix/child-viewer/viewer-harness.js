/* Harness: runs the REAL patched model-viewer.js in a vm context with a
 * stub DOM + stub THREE, and asserts the three fixes. No browser needed.
 * Usage: node /tmp/viewer-harness.js  (exit 0 = all pass) */
'use strict';
const fs = require('fs');
const vm = require('vm');

let failures = 0;
function check(name, cond, extra) {
  if (cond) console.log('PASS  ' + name);
  else { failures++; console.log('FAIL  ' + name + (extra !== undefined ? '  [' + extra + ']' : '')); }
}

/* ---------- fake clock ---------- */
let fakeNow = 1000;
const fakePerformance = { now: () => fakeNow };

/* ---------- stub elements ---------- */
function makeClassList() {
  const s = new Set();
  return {
    add: (c) => s.add(c), remove: (c) => s.delete(c),
    toggle: (c, f) => { if (f === undefined) f = !s.has(c); f ? s.add(c) : s.delete(c); },
    contains: (c) => s.has(c),
  };
}
function makeEl(id) {
  const el = {
    id: id || '', children: [], style: {}, dataset: {},
    textContent: '', disabled: false, selectedIndex: 0, value: '',
    clientWidth: 800, clientHeight: 600,
    classList: makeClassList(),
    _handlers: {}, _attrs: {},
    addEventListener(type, fn) { (this._handlers[type] = this._handlers[type] || []).push(fn); },
    removeEventListener() {},
    appendChild(c) { this.children.push(c); return c; },
    setAttribute(k, v) { this._attrs[k] = String(v); },
    getAttribute(k) { return this._attrs[k]; },
    removeAttribute(k) { delete this._attrs[k]; },
    querySelector() { return makeEl(); },
    getBoundingClientRect() { return { left: 0, top: 0, width: 800, height: 600 }; },
    scrollTop: 0, scrollLeft: 0,
  };
  Object.defineProperty(el, 'innerHTML', {
    get() { return ''; },
    set() { el.children.length = 0; },
  });
  return el;
}
const els = {};
['modelToast', 'viewer', 'viewerWrap', 'modelList', 'clipSelect', 'btnModelPlay',
 'modelLoading', 'modelLoadBar', 'modelLoadPct', 'teraboxCard', 'teraboxName',
 'teraboxNotes', 'viewerName', 'btnTerabox'].forEach((id) => { els[id] = makeEl(id); });
els.btnModelPlay.textContent = 'Pause';
els.btnModelPlay.setAttribute('aria-pressed', 'true');
els.modelList.scrollTop = 0;

const documentStub = {
  getElementById: (id) => els[id] || null,
  createElement: (tag) => makeEl(),
  body: { appendChild() {} },
};

/* ---------- stub THREE ---------- */
function V3(x, y, z) {
  return {
    x: x || 0, y: y || 0, z: z || 0,
    set(a, b, c) { this.x = a; this.y = b; this.z = c; return this; },
    copy(o) { this.x = o.x; this.y = o.y; this.z = o.z; return this; },
    clone() { return V3(this.x, this.y, this.z); },
  };
}
let rayHits = [];
const THREEStub = {
  sRGBEncoding: 1, ACESFilmicToneMapping: 2,
  WebGLRenderer: function () {
    this.setPixelRatio = () => {}; this.setSize = () => {}; this.render = () => {};
    this.outputEncoding = 0; this.toneMapping = 0; this.toneMappingExposure = 1;
  },
  Scene: function () { this.add = () => {}; this.remove = () => {}; this.userData = {}; },
  PerspectiveCamera: function () {
    this.position = V3(); this.aspect = 1;
    this.updateProjectionMatrix = () => {};
  },
  OrbitControls: function () {
    this.enableDamping = false; this.dampingFactor = 0; this.target = V3();
    this.target.set = function () {}; this.target.copy = function () {};
    this.update = () => {};
  },
  HemisphereLight: function () {}, DirectionalLight: function () { this.position = V3(); },
  GridHelper: function () { this.position = V3(); },
  Clock: function () { this.elapsedTime = 0; this.getDelta = () => 0.016; },
  Color: function () {},
  Vector2: function (x, y) { this.x = x; this.y = y; },
  Vector3: V3,
  Box3: function () {
    this.setFromObject = function () { return this; };
    this.getSize = function (v) { return v.set(1, 1.8, 1); };
    this.getCenter = function (v) { return v.set(0, 1, 0); };
  },
  Raycaster: function () {
    this.setFromCamera = () => {};
    this.intersectObject = () => rayHits;
  },
  AnimationMixer: function () {
    this.clipAction = () => ({ stop() {}, reset() { return this; }, play() {} });
    this.update = () => {};
  },
  LoadingManager: function () { this.setURLModifier = () => {}; },
  GLTFLoader: function () {
    this.setMeshoptDecoder = () => {};
    this.load = (url, onOk) => { onOk({ scene: fakeGroup, animations: [] }); };
  },
  FBXLoader: function () {
    this.parse = () => fakeGroup;
  },
};

/* ---------- fake model: one skinned mesh under a group ---------- */
const fakeMesh = {
  isMesh: true, isSkinnedMesh: true, name: 'Body', castShadow: false,
  frustumCulled: true, scale: V3(1, 1, 1), rotation: V3(0, 0, 0), parent: null,
};
const fakeGroup = {
  name: 'QhalaRoot', userData: {}, animations: [],
  scale: V3(1, 1, 1), rotation: V3(0, 0, 0),
  updateMatrixWorld() {},
  traverse(fn) { fn(fakeGroup); fn(fakeMesh); },
};
fakeMesh.parent = fakeGroup;

/* ---------- ModelPrep stub: 0 clips, idle NOT ok ("Rest pose") ---------- */
let realClipsResult = [];
const ModelPrepStub = {
  realClips: () => realClipsResult,
  IdlePose: function () { this.ok = false; this.apply = () => {}; this.reset = () => {}; },
  fixMaterials: () => {},
  env: () => null,
  envHDRI: () => Promise.resolve(null),
};

/* ---------- fetch stub (deferred, resolved by the test) ---------- */
let fetchResolve;
const fetchPromise = new Promise((res) => { fetchResolve = res; });
function fetchStub() { return fetchPromise; }

/* ---------- rAF stub (manual drive) ---------- */
let rafCb = null;
function rafStub(cb) { rafCb = cb; }

/* ---------- sandbox ---------- */
const sandbox = {
  console,
  setTimeout, clearTimeout,
  performance: fakePerformance,
  requestAnimationFrame: rafStub,
  ResizeObserver: function () { this.observe = () => {}; },
  fetch: fetchStub,
  document: documentStub,
  localStorage: { setItem() {}, getItem() { return null; } },
  addEventListener() {}, removeEventListener() {},
  matchMedia: () => ({ matches: false }),
  devicePixelRatio: 1,
};
sandbox.window = sandbox;
sandbox.THREE = THREEStub;
sandbox.MeshoptDecoder = {};
sandbox.ModelPrep = ModelPrepStub;
sandbox.MODELS_DATA = { models: [
  { name: 'Qhala', file: 'qhala.glb', source: 'local' },
  { name: 'Adri', file: 'adri.glb', source: 'local' },
] };
vm.createContext(sandbox);

const src = fs.readFileSync(process.env.HOME + '/workspace/live-fix/child-viewer/model-viewer.js', 'utf8');
vm.runInContext(src, sandbox);

function fire(el, type, ev) {
  (el._handlers[type] || []).forEach((fn) => fn(Object.assign({ button: 0, pointerId: 1, clientX: 0, clientY: 0 }, ev)));
}
function clickChip(i) { fire(els.modelList.children[i], 'click', {}); }
function tick(ms) { fakeNow += ms; if (rafCb) rafCb(); }

(async () => {
  /* boot: list rendered from embedded MODELS_DATA */
  check('boot renders 2 model chips', els.modelList.children.length === 2, els.modelList.children.length);

  /* ---- TEST A: Pause honesty, 0 clips + idle not ok ---- */
  rayHits = [{ object: fakeMesh }];
  clickChip(0); // Qhala
  check('A1 Qhala loads, header says 0 clips', /0 clips/.test(els.viewerName.textContent), els.viewerName.textContent);
  check('A2 clip select shows Rest pose', els.clipSelect.children[0] && els.clipSelect.children[0].textContent === 'Rest pose',
    els.clipSelect.children[0] && els.clipSelect.children[0].textContent);
  check('A3 Pause button disabled', els.btnModelPlay.disabled === true);
  check('A4 Pause button reads "No clip"', els.btnModelPlay.textContent === 'No clip', els.btnModelPlay.textContent);
  check('A5 aria-disabled true', els.btnModelPlay.getAttribute('aria-disabled') === 'true');
  check('A6 aria-pressed false', els.btnModelPlay.getAttribute('aria-pressed') === 'false');
  fire(els.btnModelPlay, 'click', {}); // dead-click guard
  check('A7 disabled button click is a no-op', els.btnModelPlay.textContent === 'No clip');

  /* ---- TEST C: poke ---- */
  const toast = els.modelToast;
  check('C0 poke counter starts at 0', sandbox.__viewerPoke.count === 0);
  fire(els.viewer, 'pointerdown', { pointerId: 1, clientX: 400, clientY: 300 });
  fakeNow += 50;
  fire(els.viewer, 'pointerup', { pointerId: 1, clientX: 402, clientY: 301 });
  check('C1 quick tap on model counts as a poke', sandbox.__viewerPoke.count === 1, sandbox.__viewerPoke.count);
  check('C2 poke records the hit target', sandbox.__viewerPoke.last === 'Body', sandbox.__viewerPoke.last);
  check('C3 toast says "Poked Qhala" only', toast.textContent === 'Poked Qhala', toast.textContent);
  tick(100); // mid-pulse: scale should be swollen, not 1
  check('C4 spring pulse visibly swells the mesh mid-pulse', fakeMesh.scale.x > 1.01, fakeMesh.scale.x.toFixed(4));
  tick(400); // past the 450 ms pulse: restored exactly
  check('C5 pulse restores exact pre-poke scale', fakeMesh.scale.x === 1 && fakeMesh.rotation.z === 0,
    'scale=' + fakeMesh.scale.x + ' rotZ=' + fakeMesh.rotation.z);
  // drag rejection: 100 px move
  fire(els.viewer, 'pointerdown', { pointerId: 1, clientX: 100, clientY: 100 });
  fakeNow += 50;
  fire(els.viewer, 'pointerup', { pointerId: 1, clientX: 200, clientY: 100 });
  check('C6 orbit drag (100 px) is NOT a poke', sandbox.__viewerPoke.count === 1, sandbox.__viewerPoke.count);
  // slow press rejection: 300 ms hold, no move
  fire(els.viewer, 'pointerdown', { pointerId: 1, clientX: 400, clientY: 300 });
  fakeNow += 300;
  fire(els.viewer, 'pointerup', { pointerId: 1, clientX: 400, clientY: 300 });
  check('C7 slow press (300 ms) is NOT a poke', sandbox.__viewerPoke.count === 1, sandbox.__viewerPoke.count);
  // two-finger cancels the tap candidate
  fire(els.viewer, 'pointerdown', { pointerId: 1, clientX: 400, clientY: 300 });
  fakeNow += 20;
  fire(els.viewer, 'pointerdown', { pointerId: 2, clientX: 500, clientY: 300 });
  fakeNow += 20;
  fire(els.viewer, 'pointerup', { pointerId: 1, clientX: 400, clientY: 300 });
  check('C8 second finger cancels the tap (pinch, not poke)', sandbox.__viewerPoke.count === 1, sandbox.__viewerPoke.count);
  // tap on empty space: no hit, no poke
  rayHits = [];
  fire(els.viewer, 'pointerdown', { pointerId: 1, clientX: 50, clientY: 50 });
  fakeNow += 40;
  fire(els.viewer, 'pointerup', { pointerId: 1, clientX: 50, clientY: 50 });
  check('C9 tap on empty space is NOT a poke', sandbox.__viewerPoke.count === 1, sandbox.__viewerPoke.count);
  rayHits = [{ object: fakeMesh }];

  /* ---- TEST B: clips exist -> Pause works again ---- */
  realClipsResult = [{ name: 'Idle_01' }];
  clickChip(1); // Adri, now with 1 clip
  check('B1 clip model: button re-enabled', els.btnModelPlay.disabled === false);
  check('B2 clip model: button reads "Pause"', els.btnModelPlay.textContent === 'Pause', els.btnModelPlay.textContent);
  check('B3 clip model: aria-disabled cleared', els.btnModelPlay.getAttribute('aria-disabled') === undefined);
  fire(els.btnModelPlay, 'click', {});
  check('B4 Pause toggles to Play', els.btnModelPlay.textContent === 'Play', els.btnModelPlay.textContent);
  fire(els.btnModelPlay, 'click', {});
  check('B5 Play toggles back to Pause', els.btnModelPlay.textContent === 'Pause', els.btnModelPlay.textContent);

  /* ---- TEST D: scroll position survives the models.json re-render ---- */
  els.modelList.scrollTop = 120;
  fetchResolve({ ok: true, json: () => Promise.resolve({ models: [
    { name: 'Qhala', file: 'qhala.glb', source: 'local' },
    { name: 'Adri', file: 'adri.glb', source: 'local' },
  ] }) });
  await new Promise((r) => setTimeout(r, 50)); // let the .then chain run
  check('D1 list re-rendered (2 chips)', els.modelList.children.length === 2, els.modelList.children.length);
  check('D2 scroll position preserved across re-render', els.modelList.scrollTop === 120, els.modelList.scrollTop);
  const active = els.modelList.children[1] && els.modelList.children[1].classList.contains('is-active');
  check('D3 active row (Adri) keeps its highlight after re-render', active === true);

  console.log(failures === 0 ? '\nALL HARNESS TESTS PASSED' : '\n' + failures + ' HARNESS TEST(S) FAILED');
  process.exit(failures === 0 ? 0 : 1);
})();
