/* Physics Playground — LAB tab controller.
 * Vanilla port hub for the physics-lab systems (jiggle / soft-body / fluids /
 * ragdoll / face). One three.js scene + renderer on #labCanvas. Labs register
 * as window.PhysicsLab.labs.<name> = { title, hint, enter(ctx), exit(ctx),
 * update(dt), onPointerDown/Move/Up, buildControls(el, ctx) }.
 * ctx = { THREE, scene, camera, renderer, controls, canvas, wrap,
 *         model, modelEntry, toast(), setHint(), frameObject() }.
 * Touch model: OrbitControls owns the camera. Labs claim a gesture by
 * returning true from onPointerDown (capture-phase on the wrap div stops
 * OrbitControls from ever seeing it). Labs that never claim (fluids) use
 * controls.enableRotate=false instead so one finger can paint emitters.
 * The rAF loop only renders while #tab-lab is active (battery). */
(function () {
'use strict';

if (!window.THREE) return;

var Lab = window.PhysicsLab = window.PhysicsLab || {};
Lab.labs = Lab.labs || {};
Lab.order = ['inspect', 'jiggle', 'softbody', 'fluid', 'ragdoll', 'face', 'rig', 'moveset', 'fight', 'funnel', 'autonomic'];
Lab.titles = {
  jiggle: 'Jiggle Bones',
  softbody: 'Soft Body',
  fluid: 'Fluids',
  ragdoll: 'Ragdoll',
  face: 'Face / Visemes',
  rig: 'Rig & IK',
  inspect: 'Model Inspector',
  moveset: 'Moveset Viewer',
  fight: 'Fight & AI',
  funnel: 'Funnel Sandbox',
  autonomic: 'Autonomic & Bio'
};

var canvas = document.getElementById('labCanvas');
var wrap = document.getElementById('labWrap');
var panel = document.getElementById('tab-lab');
if (!canvas || !wrap || !panel) return; // lab tab markup missing — bail quietly

/* ---------- tiny UI kit (shared by labs) ---------- */
Lab.ui = {
  slider: function (parent, label, min, max, step, val, oninput) {
    var row = document.createElement('div');
    row.className = 'lab-row';
    var lab = document.createElement('label');
    lab.className = 'lab-label';
    var name = document.createElement('span');
    name.textContent = label;
    var v = document.createElement('span');
    v.className = 'lab-val';
    lab.appendChild(name); lab.appendChild(v);
    var input = document.createElement('input');
    input.type = 'range'; input.className = 'lab-range';
    input.min = min; input.max = max; input.step = step; input.value = val;
    function show() { v.textContent = String(input.value); }
    show();
    input.addEventListener('input', function () { show(); oninput(parseFloat(input.value)); });
    row.appendChild(lab); row.appendChild(input);
    parent.appendChild(row);
    return { row: row, input: input, set: function (nv) { input.value = nv; show(); } };
  },
  button: function (parent, label, onclick, toggle) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'btn lab-btn'; b.textContent = label;
    if (toggle) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        var on = b.getAttribute('aria-pressed') !== 'true';
        b.setAttribute('aria-pressed', String(on));
        onclick(on, b);
      });
    } else {
      b.addEventListener('click', function () { onclick(b); });
    }
    parent.appendChild(b);
    return b;
  },
  row: function (parent, cls) {
    var d = document.createElement('div');
    d.className = cls || 'control-row';
    parent.appendChild(d);
    return d;
  },
  chip: function (parent, label, active, onclick) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'model-chip' + (active ? ' is-active' : '');
    b.innerHTML = '<span class="mc-name"></span>';
    b.querySelector('.mc-name').textContent = label;
    b.addEventListener('click', function () {
      var on = !b.classList.contains('is-active');
      b.classList.toggle('is-active', on);
      onclick(on, b);
    });
    parent.appendChild(b);
    return b;
  },
  note: function (parent, text) {
    var p = document.createElement('p');
    p.className = 'lab-note';
    p.textContent = text;
    parent.appendChild(p);
    return p;
  }
};

/* ---------- three setup (mirrors model-viewer.js) ---------- */
var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputEncoding = THREE.sRGBEncoding;
var scene = new THREE.Scene();
if (window.ModelPrep) { renderer.toneMapping = THREE.ACESFilmicToneMapping; scene.environment = ModelPrep.env(renderer); }
scene.background = new THREE.Color(0x0a0e14);
var camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
camera.position.set(0, 1.6, 4.2);
var controls = new THREE.OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.target.set(0, 1.0, 0);
scene.add(new THREE.HemisphereLight(0xbfd4ff, 0x1a2030, 0.95));
var key = new THREE.DirectionalLight(0xffffff, 1.05);
key.position.set(3, 6, 4);
scene.add(key);
var rim = new THREE.DirectionalLight(0x58a6ff, 0.5);
rim.position.set(-4, 3, -3);
scene.add(rim);
var grid = new THREE.GridHelper(12, 24, 0x2a3342, 0x1a2230);
grid.position.y = 0;
scene.add(grid);
var clock = new THREE.Clock();

function fitLab() {
  if (!renderer) return;
  var w = wrap.clientWidth, h = wrap.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.__labFit = fitLab;
if ('ResizeObserver' in window) new ResizeObserver(fitLab).observe(wrap);
window.addEventListener('resize', fitLab);
window.addEventListener('orientationchange', function () { setTimeout(fitLab, 250); });

/* ---------- toast / loading / hint ---------- */
var toastEl = document.getElementById('labToast');
var toastTimer = 0;
function labToast(msg) {
  if (!toastEl) return;
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1500);
}
var loadEl = document.getElementById('labLoading');
var loadBar = document.getElementById('labLoadBar');
var loadPct = document.getElementById('labLoadPct');
function showLoading(on) {
  if (!loadEl) return;
  loadEl.classList.toggle('is-hidden', !on);
  if (on && loadBar) { loadBar.style.width = '0%'; loadPct.textContent = '0%'; }
}
var hintEl = document.getElementById('labHint');

/* ---------- models ---------- */
var MODELS = ((window.MODELS_DATA && window.MODELS_DATA.models) || []).slice();
/* CC0 Quaternius test characters (FBX, with animation clips) for the lab */
['Warrior', 'Rogue'].forEach(function (n) {
  MODELS.push({ name: n, kind: 'fbx', base: 'examples/quaternius/', file: n + '.fbx', license: 'CC0 (Quaternius)', cc0: true });
});
Lab.models = MODELS;
var modelCache = {}; // name -> Group (rest pose snapshotted in userData)
var MODEL_LABS = { jiggle: 1, ragdoll: 1, face: 1, rig: 1, inspect: 1 };

var ctx = {
  THREE: THREE,
  scene: scene, camera: camera, renderer: renderer,
  controls: controls, canvas: canvas, wrap: wrap,
  model: null, modelEntry: null,
  toast: labToast,
  setHint: function (html) { if (hintEl) hintEl.innerHTML = html; },
  frameObject: frameObject
};
Lab.ctx = ctx;
Lab.restoreModel = function () { restoreModel(); };

/* Unit-agnostic import: models exported in cm (0.01 scale) or huge units are
 * rescaled to ~1.7 m tall and stood on the grid, so cameras/physics behave. */
/* Skinned meshes render where their bones are, not where their bind-pose
 * geometry box says (cm-unit rigs differ by 100x), so measure bones. */
function boxOf(obj, box) {
  box = box || new THREE.Box3();
  box.makeEmpty();
  var p = new THREE.Vector3(), n = 0;
  obj.traverse(function (o) { if (o.isBone) { box.expandByPoint(o.getWorldPosition(p)); n++; } });
  if (n < 4) box.setFromObject(obj);
  else { var sz = box.getSize(p); box.expandByScalar(Math.max(sz.x, sz.y, sz.z) * 0.06); }
  return box;
}
Lab.boxOf = boxOf;
function normalizeScale(obj) {
  obj.updateMatrixWorld(true);
  var box = boxOf(obj);
  var h = box.max.y - box.min.y;
  if (!(h > 0) || !isFinite(h)) return;
  if (h < 0.5 || h > 5) {
    obj.scale.multiplyScalar(1.7 / h);
    obj.updateMatrixWorld(true);
    boxOf(obj, box);
  }
  obj.position.y -= box.min.y;
  obj.updateMatrixWorld(true);
}
window.__normalizeScale = normalizeScale;
function prepModel(obj) {
  obj.traverse(function (o) {
    if (o.isBone) {
      o.userData.restPos = o.position.clone();
      o.userData.restQuat = o.quaternion.clone();
    }
  });
  obj.userData.basePos = obj.position.clone();
  obj.userData.baseRot = obj.rotation.clone();
  obj.userData.baseScale = obj.scale.clone();
}
function restoreModel() {
  var m = ctx.model;
  if (!m || !m.userData.basePos) return;
  m.position.copy(m.userData.basePos);
  m.rotation.copy(m.userData.baseRot);
  m.scale.copy(m.userData.baseScale);
  m.updateMatrixWorld(true);
  m.traverse(function (o) {
    if (o.isBone && o.userData.restPos) {
      o.position.copy(o.userData.restPos);
      o.quaternion.copy(o.userData.restQuat);
    }
  });
  m.updateMatrixWorld(true);
}
function frameObject(obj) {
  obj.updateMatrixWorld(true);
  var box = boxOf(obj);
  var size = box.getSize(new THREE.Vector3());
  var center = box.getCenter(new THREE.Vector3());
  var maxDim = Math.max(size.x, size.y, size.z) || 1;
  var dist = maxDim * 2.0;
  camera.position.set(center.x + dist * 0.5, center.y + dist * 0.32, center.z + dist * 0.95);
  controls.target.copy(center);
  controls.update();
}
function setModel(entry, obj) {
  if (ctx.model) scene.remove(ctx.model);
  ctx.model = obj;
  ctx.modelEntry = entry;
  restoreModel();
  scene.add(obj);
  frameObject(obj);
  markModelChips();
}
function ensureModel(entry, cb) {
  if (!entry) { if (cb) cb(); return; }
  loadModel(entry, function (obj) { if (obj) setModel(entry, obj); if (cb) cb(); });
}
/* Load (or fetch from cache) a model without making it the current one.
 * Used by labs that stage several models (Fight). cb(obj|null). */
function loadModel(entry, cb) {
  if (modelCache[entry.name]) { cb(modelCache[entry.name]); return; }
  showLoading(true);
  var isFbx = /fbx/i.test(entry.kind || '') || /\.fbx$/i.test(entry.file || '');
  var loader = isFbx ? new THREE.FBXLoader() : new THREE.GLTFLoader();
  loader.load(
    entry.url || ((entry.base || '') + entry.file),
    function (res) {
      var obj = isFbx ? res : res.scene;
      obj.animations = (isFbx ? res.animations : res.animations) || [];
      /* skinned meshes: bind-pose bounds can be wrong (cm rigs) -> never frustum-cull */
      obj.traverse(function (o) { if (o.isMesh) { o.castShadow = false; if (o.isSkinnedMesh) o.frustumCulled = false; } });
      if (window.ModelRestore) ModelRestore.restore(obj, { ModelPrep: window.ModelPrep });
      else if (window.ModelPrep) ModelPrep.fixMaterials(obj);
      normalizeScale(obj);
      prepModel(obj);
      modelCache[entry.name] = obj;
      showLoading(false);
      labToast(entry.name + ' loaded');
      cb(obj);
    },
    function (xhr) {
      if (xhr.total && loadBar) {
        var p = Math.round(xhr.loaded / xhr.total * 100);
        loadBar.style.width = p + '%'; loadPct.textContent = p + '%';
      }
    },
    function () {
      showLoading(false);
      labToast('Could not load ' + entry.name);
      if (entry.imported) { MODELS.splice(MODELS.indexOf(entry), 1); buildModelChips(); }
      cb(null);
    }
  );
}
Lab.loadModel = loadModel;
/* restore any cached model's bones/transform to its rest snapshot */
Lab.restoreObject = function (m) {
  if (!m || !m.userData.basePos) return;
  m.position.copy(m.userData.basePos); m.rotation.copy(m.userData.baseRot); m.scale.copy(m.userData.baseScale);
  m.traverse(function (o) { if (o.isBone && o.userData.restPos) { o.position.copy(o.userData.restPos); o.quaternion.copy(o.userData.restQuat); } });
  m.updateMatrixWorld(true);
};
/* Import a user model (GLB / single-file glTF / FBX) from the device. */
function importFile(file) {
  var ext = (file.name.split('.').pop() || '').toLowerCase();
  if (['glb', 'gltf', 'fbx'].indexOf(ext) < 0) { labToast('Use .glb, .gltf or .fbx'); return; }
  var base = file.name.replace(/\.[^.]+$/, ''), name = base, n = 2;
  while (MODELS.some(function (m) { return m.name === name; })) name = base + ' ' + (n++);
  var entry = { name: name, kind: ext === 'fbx' ? 'fbx' : 'glb', url: URL.createObjectURL(file), file: file.name, imported: true, license: 'imported' };
  MODELS.push(entry);
  buildModelChips();
  selectModel(MODELS.length - 1);
}
Lab.importFile = importFile;

/* ---------- lab switching ---------- */
var pickerEl = document.getElementById('labPicker');
var activeEl = document.getElementById('labActive');
var titleEl = document.getElementById('labTitle');
var controlsEl = document.getElementById('labControls');
var modelListEl = document.getElementById('labModelList');
var activeLab = null, activeLabName = null;

function exitLab() {
  if (activeLab && activeLab.exit) { try { activeLab.exit(ctx); } catch (e) {} }
  activeLab = null; activeLabName = null;
  restoreModel();
  if (ctx.model) ctx.model.visible = true;
  controls.enabled = true;
  controls.enableRotate = true;
  if (pickerEl) pickerEl.classList.remove('is-hidden');
  if (activeEl) activeEl.classList.add('is-hidden');
  if (controlsEl) controlsEl.innerHTML = '';
  if (titleEl) titleEl.textContent = '';
  ctx.setHint('Pick a model, then a lab to begin.');
}
function enterLab(name) {
  var lab = Lab.labs[name];
  if (!lab) return;
  function go() {
    exitLab();
    activeLab = lab; activeLabName = name;
    if (pickerEl) pickerEl.classList.add('is-hidden');
    if (activeEl) activeEl.classList.remove('is-hidden');
    if (titleEl) titleEl.textContent = lab.title || Lab.titles[name] || name;
    if (controlsEl) {
      controlsEl.innerHTML = '';
      if (lab.buildControls) { try { lab.buildControls(controlsEl, ctx); } catch (e) {} }
    }
    if (modelListEl) modelListEl.style.display = MODEL_LABS[name] ? '' : 'none';
    if (ctx.model) ctx.model.visible = !!MODEL_LABS[name];
    ctx.setHint(lab.hint || '');
    try { lab.enter(ctx); } catch (e) { labToast('Lab failed to start'); }
    fitLab();
  }
  if (MODEL_LABS[name] && !ctx.model && MODELS.length) ensureModel(MODELS[0], go);
  else go();
}
if (document.getElementById('labBack')) {
  document.getElementById('labBack').addEventListener('click', exitLab);
}

/* ---------- picker + model chips ---------- */
function buildPicker() {
  if (!pickerEl) return;
  pickerEl.innerHTML = '';
  Lab.order.forEach(function (name) {
    if (!Lab.labs[name]) return; // script failed to load: skip quietly
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn lab-pick';
    b.textContent = Lab.titles[name] || name;
    b.addEventListener('click', function () { enterLab(name); });
    pickerEl.appendChild(b);
  });
}
function markModelChips() {
  if (!modelListEl) return;
  Array.prototype.forEach.call(modelListEl.children, function (c, i) {
    if (i < MODELS.length) c.classList.toggle('is-active', !!(ctx.modelEntry && MODELS[i] === ctx.modelEntry));
  });
}
function buildModelChips() {
  if (!modelListEl) return;
  modelListEl.innerHTML = '';
  MODELS.forEach(function (m, i) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'model-chip';
    b.innerHTML = '<span class="mc-name"></span><span class="mc-badge is-local">3D</span>';
    b.querySelector('.mc-name').textContent = m.name;
    b.setAttribute('aria-label', m.name);
    b.addEventListener('click', function () { selectModel(i); });
    if (m.cc0) b.querySelector('.mc-badge').textContent = 'CC0';
    if (m.imported) b.querySelector('.mc-badge').textContent = 'NEW';
    modelListEl.appendChild(b);
  });
  var imp = document.createElement('button');
  imp.type = 'button'; imp.className = 'model-chip model-chip-import'; imp.setAttribute('aria-label', 'Import model');
  imp.innerHTML = '<span class="mc-name">+ Import</span><span class="mc-badge">GLB/FBX</span>';
  var fi = document.createElement('input'); fi.type = 'file'; fi.accept = '.glb,.gltf,.fbx'; fi.hidden = true; fi.id = 'labImportFile';
  fi.addEventListener('change', function () { if (fi.files[0]) importFile(fi.files[0]); fi.value = ''; });
  imp.addEventListener('click', function () { fi.click(); });
  modelListEl.appendChild(imp); modelListEl.appendChild(fi);
  markModelChips();
}
function selectModel(i) {
  var entry = MODELS[i];
  if (!entry || ctx.modelEntry === entry) return;
  var labName = activeLabName;
  exitLab();
  ensureModel(entry, function () { if (labName) enterLab(labName); });
  markModelChips();
}

/* ---------- pointer routing ----------
 * Capture-phase on the wrap div so we can stopPropagation() before
 * OrbitControls (listening on the canvas) ever sees a claimed gesture. */
var raycaster = new THREE.Raycaster();
var ndc = new THREE.Vector2();
var claimed = false;
function setRay(e) {
  var r = canvas.getBoundingClientRect();
  ndc.x = ((e.clientX - r.left) / r.width) * 2 - 1;
  ndc.y = -((e.clientY - r.top) / r.height) * 2 + 1;
  raycaster.setFromCamera(ndc, camera);
}
wrap.addEventListener('pointerdown', function (e) {
  if (!panel.classList.contains('is-active')) return;
  if (!activeLab || !activeLab.onPointerDown) return;
  if (e.target !== canvas) return;
  setRay(e);
  var claim = false;
  try { claim = !!activeLab.onPointerDown(e, ndc, raycaster); } catch (err) {}
  if (claim) {
    claimed = true;
    controls.enabled = false;
    e.stopPropagation();
    e.preventDefault();
  }
}, true);
window.addEventListener('pointermove', function (e) {
  if (!claimed || !activeLab || !activeLab.onPointerMove) return;
  setRay(e);
  try { activeLab.onPointerMove(e, ndc, raycaster); } catch (err) {}
}, true);
function endClaim(e) {
  if (!claimed) return;
  claimed = false;
  controls.enabled = true;
  if (activeLab && activeLab.onPointerUp) { try { activeLab.onPointerUp(e); } catch (err) {} }
}
window.addEventListener('pointerup', endClaim, true);
window.addEventListener('pointercancel', endClaim, true);

/* ---------- main loop (only while tab active) ---------- */
function isActive() { return panel.classList.contains('is-active'); }
function animate() {
  requestAnimationFrame(animate);
  if (!isActive()) return;
  var dt = Math.min(clock.getDelta(), 0.05);
  if (activeLab && activeLab.update) { try { activeLab.update(dt); } catch (e) {} }
  controls.update();
  renderer.render(scene, camera);
}

function initLabUI() {
  buildPicker();
  buildModelChips();
  ctx.setHint('Pick a model, then a lab to begin.');
}
/* lab-*.js register after this script; wait for parse completion so the
 * picker sees every registered lab. */
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initLabUI);
} else {
  initLabUI();
}
fitLab();
animate();

/* headless test hook */
window.__labTest = {
  labs: function () { return Object.keys(Lab.labs); },
  enter: enterLab,
  exit: exitLab,
  modelCount: function () { return MODELS.length; },
  active: function () { return activeLabName; },
  state: function (n) { var l = Lab.labs[n || activeLabName]; return l && l._state ? l._state() : null; },
  selectModel: function (i) { selectModel(i); },
  model: function () { return ctx.modelEntry && ctx.modelEntry.name; }
};
})();
