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
/* RESTORE-GLASS 2026-11-03 (staged, not pushed): Live World v6 first in the picker, so a phone opening Lab lands on the glass world, not on a long list ending in it. menusv3scaling is removed from the picker: its script lives only in the never-loaded menus-legacy group, and menusv4's file 404s on the live site, so both were dead picker rows. v3 itself is handled in lab-menus-v3.js (launch button removed, stub scene labelled NOT WIRED). */
Lab.order = ['menusv6', 'menusv5', 'menusv4', 'inspect', 'jiggle', 'softbody', 'fluid', 'ragdoll', 'face', 'faceparams', 'buildabitch', 'biology', 'morph', 'rig', 'mocap', 'moveset', 'fight', 'funnel', 'autonomic', 'collection', 'touch', 'save', 'exertion', 'bulge', 'glbimport', 'biomech', 'showcase', 'originalviewer', 'videodownloader', 'anatomy', 'anatomylayers', 'top5', 'liveminis', 'allmenus', 'livemenu', 'animlib', 'expansion', 'gamestart', 'laezelmodes', 'scalinglife', 'scalingworld', 'scalingadult', 'scalingstudio', 'scalingphysics', 'scalingface', 'scalingsave', 'scalingplatform', 'menusorganized'];
Lab.titles = {
  jiggle: 'Jiggle Bones',
  softbody: 'Soft Body',
  fluid: 'Fluids',
  ragdoll: 'Ragdoll',
  face: 'Face / Visemes',
  faceparams: 'Face Parameters',
  buildabitch: 'Build-A-Bitch — Identity',
  biology: 'Biology — Body State',
  morph: 'Morph Studio',
  rig: 'Rig & IK',
  mocap: 'Mocap Lab',
  showcase: 'Video Study',
  inspect: 'Model Inspector',
  moveset: 'Moveset Viewer',
  fight: 'Fight & AI',
  funnel: 'Funnel Sandbox',
  autonomic: 'Autonomic & Bio',
  collection: 'Props & Scenes',
  touch: 'Touch & Poke',
  save: 'Save & Load',
  exertion: 'Exertion & Intimacy Meter',
  bulge: 'Softbody Grab',
  glbimport: 'Mobile GLB Check',
  biomech: 'Lae\'zel Biomechanics',
  originalviewer: 'Original Viewer',
  videodownloader: 'Physique Lab Video Downloader',
  anatomy: 'Anatomy Reference',
  anatomylayers: 'Anatomy Layers',
  top5: 'Top Five Systems',
  liveminis: 'Live Minis',
  allmenus: 'All Menus',
  livemenu: 'Live Menu',
  animlib: 'Animation Library',
  expansion: 'Expansion Layers',
  gamestart: 'Game Start',
  laezelmodes: 'Lae\u2019zel Modes',
  scalinglife: 'Daily Life',
  scalingworld: 'Town & Quests',
  scalingadult: 'Relationships & Scenes',
  scalingstudio: 'Pose & Photo Studio',
  scalingphysics: 'Soft Body & Motion',
  scalingface: 'Face & Voice',
  scalingsave: 'Saves & Collection',
  scalingplatform: 'Add-ons & Worlds',
  menusorganized: 'Organized Menus',
  menusv3scaling: 'Scaling Menus',
  menusv4: 'Live World Windows',
  menusv5: 'Live World Glass',
  menusv6: 'Live World v6',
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
var renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true }); }
  catch (e) {
    if (window.__perfError) window.__perfError('3D could not start on this device', String(e && e.message || e));
    else { var d = document.createElement('div'); d.textContent = '3D could not start: ' + (e && e.message || e); document.body.appendChild(d); }
    throw e;
  }
  if (renderer && window.__perfPixelRatio) renderer.setPixelRatio(window.__perfPixelRatio());
  if (canvas && renderer) {
    canvas.addEventListener('webglcontextlost', function (ev) {
      ev.preventDefault();
      if (window.__perfError) window.__perfError('3D paused — graphics context lost', 'The phone reclaimed graphics memory. Tap Retry to reload the 3D view.');
    });
    canvas.addEventListener('webglcontextrestored', function () { if (window.__labFit) window.__labFit(); });
  }
renderer.outputEncoding = THREE.sRGBEncoding;
var scene = new THREE.Scene();
if (window.ModelPrep) {
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  scene.environment = ModelPrep.env(renderer);
  // Top-50 wiring: Poly Haven HDRI environment (CC0) when it loads.
  ModelPrep.envHDRI(renderer, 'content/env/blue_photo_studio_1k.hdr').then(function (t) {
    if (t) { scene.environment = t; scene.userData.hdriEnv = true; }
  });
}
scene.background = new THREE.Color(0xbfd4ff); /* live fix: bright lab canvas, never a black screen */
/* SCREEN-1 FIX 2026-12-31: far plane 100 -> 2000. Live World v6's
 * Invisible God camera sits at y=220, z=280 (~356 units from the
 * town), so with far=100 the whole town was clipped and the world
 * screen was empty sky behind the panels. Model labs frame their
 * subject a few units away and are unaffected. */
var camera = new THREE.PerspectiveCamera(45, 1, 0.1, 2000);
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
/* MERGE FIX 2026-11-05: content/models-data.js is a bare ARRAY
 * (window.MODELS_DATA = [52 entries]), not {models:[...]} — the old
 * .models read returned undefined, so MODELS started empty until the
 * models.json fetch resolved. Accept both shapes so the list is
 * present at boot. */
var MODELS = ((window.MODELS_DATA && (window.MODELS_DATA.models || (Array.isArray(window.MODELS_DATA) ? window.MODELS_DATA : []))) || []).slice();
/* CC0 Quaternius test characters (FBX, with animation clips) for the lab */
['Warrior', 'Rogue'].forEach(function (n) {
  MODELS.push({ name: n, kind: 'fbx', base: 'examples/quaternius/', file: n + '.fbx', license: 'CC0 (Quaternius)', cc0: true });
});
Lab.models = MODELS;
/* CHAIN 2026-11-03 — one game session, in plain words (Lyra pattern:
 * boot -> main menu -> character select -> world, with the picked
 * character carried in session state, not re-picked per screen).
 * The character name is the only thing stored: no model file, no
 * personal data. It survives a page reload so Play does not reset
 * to a default character, and the Lab world reads the same name
 * the menu and the Models screen wrote. Main menu and viewer write
 * the same key when this object is not yet loaded. */
(function () {
  var KEY = 'physiqueLabSelectedCharacter';
  function read() { try { return window.localStorage.getItem(KEY); } catch (e) { return null; } }
  function write(name) { try { if (name) window.localStorage.setItem(KEY, name); } catch (e) {} }
  window.PhysiqueLabChain = {
    key: KEY,
    getCharacter: function () { return read(); },
    setCharacter: function (name) { write(name); },
    entryFor: function (name) {
      if (!name) return null;
      for (var i = 0; i < MODELS.length; i++) if (MODELS[i].name === name) return MODELS[i];
      return null;
    },
    /* Served file path for a character name, or null when the
     * file is device-only / imported (see lab-world-save.js).
     * The world-save and switch paths both use this one rule. */
    fileFor: function (name) {
      var entry = null;
      for (var i = 0; i < MODELS.length; i++) if (MODELS[i].name === name) entry = MODELS[i];
      if (!entry) return null;
      if (window.PhysiqueLabWorldSave) return window.PhysiqueLabWorldSave.servedFileFor(entry);
      if (entry.deviceOnly || entry.local === true || entry.imported) return null;
      if (entry.url) return entry.url;
      return entry.file ? (entry.base || '') + entry.file : null;
    }
  };
  /* Exposed for the world and the menu, so they do not need to
   * re-derive the served-file rule themselves. */
  Lab.servedFileFor = function (name) { return window.PhysiqueLabChain.fileFor(name); };
})();
var modelCache = {}; // name -> Group (rest pose snapshotted in userData)
var MODEL_LABS = { jiggle: 1, ragdoll: 1, face: 1, faceparams: 1, buildabitch: 1, biology: 1, rig: 1, inspect: 1, morph: 1, mocap: 1, menusv6: 1 };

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
/* Per-character physics profiles (content/profiles/<id>.json, authored per
 * fighter build): fetched when a model becomes current; jiggle/softbody labs
 * apply the values to their params. Models without a profile keep defaults. */
function loadProfileFor(entry) {
  Lab.currentProfile = null;
  if (!entry || !entry.profile) return;
  fetch('content/profiles/' + entry.profile + '.json')
    .then(function (r) { return r.json(); })
    .then(function (p) {
      if (ctx.modelEntry !== entry) return;
      Lab.currentProfile = p;
      if (Lab.labs.jiggle && Lab.labs.jiggle.applyProfile) Lab.labs.jiggle.applyProfile(p);
      if (Lab.labs.softbody && Lab.labs.softbody.applyProfile) Lab.labs.softbody.applyProfile(p);
      /* Measured jiggle (2026-12-05): announce + chip + land it on any
       * live bone engine. Per-chain application itself lives in
       * lab/core/measured-profile.js and runs in the Live Physics lab
       * and on SquishyFX attach; here we make sure it is never silent:
       * console log, toast, and a persistent chip under the model list. */
      if (window.MeasuredProfile && window.MeasuredProfile.isMeasured(p)) {
        var mmsg = window.MeasuredProfile.summaryText(p);
        if (typeof console !== 'undefined') console.log('[profile] ' + mmsg + ' — ' + (entry.name || entry.profile));
        labToast(mmsg);
        var mchip = document.getElementById('measuredProfileChip');
        if (!mchip && modelListEl && modelListEl.parentNode) {
          mchip = document.createElement('div');
          mchip.id = 'measuredProfileChip';
          mchip.className = 'lab-note';
          modelListEl.parentNode.insertBefore(mchip, modelListEl.nextSibling);
        }
        if (mchip) mchip.textContent = mmsg;
        if (window.__squishyfx && window.__squishyfx.boneEngine) {
          window.MeasuredProfile.applyToEngine(window.__squishyfx.boneEngine, p);
        }
        if (Lab.labs.livePhysics && Lab.labs.livePhysics.applyMeasured) Lab.labs.livePhysics.applyMeasured();
      }
    })
    .catch(function () {});
}
function setModel(entry, obj) {
  ctx.modelError = null;
  if (ctx.model) scene.remove(ctx.model);
  ctx.model = obj;
  ctx.modelEntry = entry;
  loadProfileFor(entry);
  restoreModel();
  scene.add(obj);
  frameObject(obj);
  markModelChips();
}
/* PLAY FIX 2026-11-07: a failed load used to call cb() exactly
 * like a success, so callers entered the world with the previous
 * body and the menu could only guess it was wrong. cb now
 * receives the loaded object, or null when the file could not
 * be fetched — a failure is a failure, never a silent success. */
function ensureModel(entry, cb) {
  if (!entry) { if (cb) cb(null); return; }
  ctx.modelError = null;
  loadModel(entry, function (obj) { if (obj) setModel(entry, obj); if (cb) cb(obj || null); });
}
/* Load (or fetch from cache) a model without making it the current one.
 * Used by labs that stage several models (Fight). cb(obj|null). */
function loadModel(entry, cb) {
  if (modelCache[entry.name]) { cb(modelCache[entry.name]); return; }
  showLoading(true);
  var isFbx = /fbx/i.test(entry.kind || '') || /\.fbx$/i.test(entry.file || '');
  var loader = isFbx ? new THREE.FBXLoader() : new THREE.GLTFLoader();
  if (!isFbx && window.MeshoptDecoder) { try { loader.setMeshoptDecoder(window.MeshoptDecoder); } catch (e) {} }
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

/* ---------- View pack (shared by every lab) ----------
 * Camera bookmarks (3 slots, session-only), focal/FOV slider, grid /
 * wireframe / X-ray / clay material overrides, and a Cascadeur-AutoPhysics
 * style center-of-mass ground marker (green = COM over the feet support
 * box, red = off balance). EVERY override is reversible and all of them
 * are reset by exitLab() — leaving a lab or switching models always
 * restores materials, FOV and grid to defaults. */
var viewEl = document.getElementById('labView');
var view = { slots: [null, null, null], saveMode: false, wire: false, xray: false, clay: false, com: false, gridOn: true };
var matStore = new Map();   // material -> {wireframe, transparent, opacity, depthTest}
var meshStore = new Map();  // mesh -> original material (clay)
var clayMat = new THREE.MeshStandardMaterial({ color: 0x9aa3ad, roughness: 0.95, metalness: 0 });
function storeMat(m) {
  if (!matStore.has(m)) matStore.set(m, { wireframe: m.wireframe, transparent: m.transparent, opacity: m.opacity, depthTest: m.depthTest });
}
function eachModelMat(fn) {
  if (!ctx.model) return;
  ctx.model.traverse(function (o) {
    if (!o.isMesh) return;
    (Array.isArray(o.material) ? o.material : [o.material]).forEach(fn);
  });
}
function applyWire(on) { eachModelMat(function (m) { storeMat(m); m.wireframe = on; m.needsUpdate = true; }); }
function applyXray(on) {
  eachModelMat(function (m) {
    storeMat(m);
    if (on) { m.transparent = true; m.opacity = 0.35; m.depthTest = false; }
    else { var s = matStore.get(m); m.transparent = s.transparent; m.opacity = s.opacity; m.depthTest = s.depthTest; }
    m.needsUpdate = true;
  });
}
function applyClay(on) {
  if (!ctx.model) return;
  if (on) {
    ctx.model.traverse(function (o) { if (o.isMesh && !meshStore.has(o)) { meshStore.set(o, o.material); o.material = clayMat; } });
  } else {
    meshStore.forEach(function (m, mesh) { mesh.material = m; });
    meshStore.clear();
  }
}
function restoreViewMaterials() {
  meshStore.forEach(function (m, mesh) { mesh.material = m; });
  meshStore.clear();
  matStore.forEach(function (s, m) {
    m.wireframe = s.wireframe; m.transparent = s.transparent; m.opacity = s.opacity; m.depthTest = s.depthTest;
    m.needsUpdate = true;
  });
  matStore.clear();
}
/* COM marker */
var comGroup = new THREE.Group();
var comDiscMat = new THREE.MeshBasicMaterial({ color: 0x3fb950, transparent: true, opacity: 0.85, depthTest: false });
var comLineMat = new THREE.LineBasicMaterial({ color: 0x3fb950, transparent: true, opacity: 0.85, depthTest: false });
var comDisc = new THREE.Mesh(new THREE.CircleGeometry(0.09, 24), comDiscMat);
comDisc.rotation.x = -Math.PI / 2; comDisc.renderOrder = 12;
var comLineGeo = new THREE.BufferGeometry();
comLineGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
var comLine = new THREE.Line(comLineGeo, comLineMat);
comLine.renderOrder = 12; comLine.frustumCulled = false;
comGroup.add(comDisc); comGroup.add(comLine);
comGroup.visible = false;
scene.add(comGroup);
var comBonesCache = { model: null, bones: [], feet: [] };
function updateCOM() {
  if (!view.com || !ctx.model) { comGroup.visible = false; return; }
  if (comBonesCache.model !== ctx.model) {
    var bones = [], feet = [];
    ctx.model.traverse(function (o) {
      if (!o.isBone) return;
      bones.push(o);
      var role = window.RigCore ? RigCore.classify(o.name) : '';
      if (/Foot$|Toes$/.test(role) || role === 'leftFoot' || role === 'rightFoot') feet.push(o);
    });
    comBonesCache = { model: ctx.model, bones: bones, feet: feet };
  }
  if (!comBonesCache.bones.length) { comGroup.visible = false; return; }
  var p = new THREE.Vector3(), com = new THREE.Vector3();
  comBonesCache.bones.forEach(function (b) { b.getWorldPosition(p); com.add(p); });
  com.multiplyScalar(1 / comBonesCache.bones.length);
  var minx = Infinity, maxx = -Infinity, minz = Infinity, maxz = -Infinity;
  if (comBonesCache.feet.length) {
    comBonesCache.feet.forEach(function (b) {
      b.getWorldPosition(p);
      minx = Math.min(minx, p.x); maxx = Math.max(maxx, p.x);
      minz = Math.min(minz, p.z); maxz = Math.max(maxz, p.z);
    });
  } else {
    var bb = boxOf(ctx.model); minx = bb.min.x; maxx = bb.max.x; minz = bb.min.z; maxz = bb.max.z;
  }
  var inside = com.x >= minx - 0.05 && com.x <= maxx + 0.05 && com.z >= minz - 0.05 && com.z <= maxz + 0.05;
  var col = inside ? 0x3fb950 : 0xf85149;
  comDiscMat.color.setHex(col); comLineMat.color.setHex(col);
  comDisc.position.set(com.x, 0.02, com.z);
  var lp = comLineGeo.attributes.position.array;
  lp[0] = com.x; lp[1] = com.y; lp[2] = com.z; lp[3] = com.x; lp[4] = 0.02; lp[5] = com.z;
  comLineGeo.attributes.position.needsUpdate = true;
  comGroup.visible = true;
  view._com = { x: com.x, y: com.y, z: com.z, balanced: inside };
}
function saveSlot(i) {
  view.slots[i] = { pos: camera.position.clone(), tgt: controls.target.clone(), fov: camera.fov };
  labToast('Camera ' + (i + 1) + ' saved');
}
function recallSlot(i) {
  var s = view.slots[i];
  if (!s) { labToast('Camera ' + (i + 1) + ' empty — arm Save, then tap a slot'); return; }
  camera.position.copy(s.pos); controls.target.copy(s.tgt);
  camera.fov = s.fov; camera.updateProjectionMatrix();
  controls.update();
}
function buildViewUI() {
  if (!viewEl) return;
  viewEl.innerHTML = '';
  var ui = Lab.ui;
  ui.note(viewEl, 'View — bookmarks: tap slot to recall, keys 1/2/3 (Shift = save)');
  Lab.ui.slider(viewEl, 'Focal / FOV', 30, 90, 1, camera.fov, function (v) {
    camera.fov = v; camera.updateProjectionMatrix();
  });
  var r1 = ui.row(viewEl);
  function tog(label, key, fn) {
    var b = ui.button(r1, label + ': off', function (on, btn) {
      view[key] = on; fn(on);
      btn.textContent = label + (on ? ': on' : ': off');
    }, true);
    b.setAttribute('aria-pressed', String(!!view[key]));
    if (view[key]) b.textContent = label + ': on';
    return b;
  }
  tog('Grid', 'gridOn', function (on) { grid.visible = on; });
  tog('Wireframe', 'wire', function (on) { applyWire(on); });
  tog('X-ray', 'xray', function (on) { applyXray(on); });
  tog('Clay', 'clay', function (on) { applyClay(on); });
  tog('COM marker', 'com', function () {});
  var r2 = ui.row(viewEl);
  var sm = ui.button(r2, 'Save cam: off', function (on, b) {
    view.saveMode = on; b.textContent = on ? 'Save cam: ON — tap a slot' : 'Save cam: off';
  }, true);
  sm.setAttribute('aria-pressed', 'false');
  [0, 1, 2].forEach(function (i) {
    ui.button(r2, 'Cam ' + (i + 1), function () {
      if (view.saveMode) { saveSlot(i); view.saveMode = false; sm.setAttribute('aria-pressed', 'false'); sm.textContent = 'Save cam: off'; }
      else recallSlot(i);
    });
  });
}
function resetView() {
  restoreViewMaterials();
  view.wire = view.xray = view.clay = view.com = false;
  view.gridOn = true; grid.visible = true;
  view.saveMode = false;
  camera.fov = 45; camera.updateProjectionMatrix();
  comGroup.visible = false;
  buildViewUI();
}
window.addEventListener('keydown', function (e) {
  if (!panel.classList.contains('is-active') || !activeLabName) return;
  var tag = document.activeElement && document.activeElement.tagName;
  if (/INPUT|TEXTAREA|SELECT/.test(tag || '')) return;
  var i = ['1', '2', '3'].indexOf(e.key);
  if (i < 0) return;
  if (e.shiftKey) saveSlot(i); else recallSlot(i);
});

/* ---------- lab switching ---------- */
var pickerEl = document.getElementById('labPicker');
var activeEl = document.getElementById('labActive');
var titleEl = document.getElementById('labTitle');
var controlsEl = document.getElementById('labControls');
var modelListEl = document.getElementById('labModelList');
var activeLab = null, activeLabName = null;

function exitLab() {
  /* SCREEN-1 FIX 2026-12-31 (audit Change 4): leaving a lab always
   * restores the normal Lab tab chrome (see enterLab). */
  var tabLabEl = document.getElementById('tab-lab');
  if (tabLabEl) tabLabEl.classList.remove('tab-lab--world');
  if (activeLab && activeLab.exit) { try { activeLab.exit(ctx); } catch (e) {} }
  activeLab = null; activeLabName = null;
  resetView();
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
    /* SCREEN-1 FIX 2026-12-31 (audit Change 4): Live World v6 gets
     * the full-height canvas in portrait (styles.css
     * .tab-lab--world); every other lab keeps the normal sheet.
     * Gated strictly on menusv6, removed in exitLab above. */
    var tabLabEl2 = document.getElementById('tab-lab');
    if (tabLabEl2) tabLabEl2.classList.toggle('tab-lab--world', name === 'menusv6');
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
    /* ENTER HOOK IS OPTIONAL (2026-11-19): panel-only labs (all 8
     * scaling labs, Animation Library, Expansion Layers, Lae'zel
     * Modes, Organized Menus, Scaling Menus) define buildControls
     * and no enter function — their whole UI is the panel. Calling
     * lab.enter unconditionally threw a TypeError for every one of
     * them and popped a "Lab failed to start" toast over a lab that
     * had in fact opened fine. Only a lab that HAS an enter hook
     * which throws is a failed start. Same shape as the
     * buildControls guard above. */
    if (lab.enter) { try { lab.enter(ctx); } catch (e) { labToast('Lab failed to start'); } }
    fitLab();
  }
  if (name === 'menusv6') {
    /* CHAIN: the world is not an empty stage. If the menu/Models screen
     * picked a character, that character's file is loaded into THIS
     * lab scene before the world opens, so the D-pad moves that
     * character, not only a gold capsule. Without a pick, the world
     * still opens with its capsule figures. */
    var chainName = window.PhysiqueLabChain ? window.PhysiqueLabChain.getCharacter() : null;
    var chainEntry = chainName ? window.PhysiqueLabChain.entryFor(chainName) : null;
    if (chainEntry && (!ctx.modelEntry || ctx.modelEntry !== chainEntry)) {
      /* PLAY FIX 2026-11-07: never open the world when the picked
       * file failed to load — the old body is not the picked
       * character. Record the failure (with a timestamp, so a
       * stale error from an earlier attempt is never mistaken
       * for this one) so the menu guard can say so at once
       * instead of waiting out the 30 s clock. */
      ensureModel(chainEntry, function (obj) {
        if (obj) { go(); return; }
        ctx.modelError = { name: chainName, reason: 'load-failed', at: Date.now() };
      });
      return;
    }
  }
  if (MODEL_LABS[name] && !ctx.model && MODELS.length) {
    ensureModel(MODELS[0], function (obj) {
      if (obj) { go(); return; }
      ctx.modelError = { name: MODELS[0].name, reason: 'load-failed', at: Date.now() };
    });
  }
  else go();
}
if (document.getElementById('labBack')) {
  document.getElementById('labBack').addEventListener('click', exitLab);
}

/* ---------- picker + model chips ---------- */
function buildPicker() {
  if (!pickerEl) return;
  pickerEl.innerHTML = '';
  var added = 0;
  Lab.order.forEach(function (name) {
    if (!Lab.labs[name]) return; // script not loaded yet: skip, refreshPicker re-runs after lazy load
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn lab-pick';
    b.textContent = Lab.titles[name] || name;
    b.addEventListener('click', function () { enterLab(name); });
    pickerEl.appendChild(b);
    added++;
  });
  if (!added) {
    /* CHAIN 2026-11-03: never a silent empty list. Before this fix
     * buildPicker ran once at boot, before any lazy lab script registered,
     * and nothing ever re-ran it — so the Lab picker stayed empty forever
     * even after v5/v6 loaded. The note below is the readable fallback;
     * refreshPicker (called after every lazy Lab load) is the real fix. */
    var note = document.createElement('div');
    note.className = 'lab-picker-empty';
    note.textContent = 'Labs are still loading. If this stays, tap Retry.';
    var retry = document.createElement('button');
    retry.type = 'button';
    retry.className = 'btn lab-pick-retry';
    retry.textContent = 'Retry loading labs';
    retry.addEventListener('click', function () {
      if (window.PerfLoad && window.PerfLoad.loadGroup) {
        /* RETRY 2026-11-19: reload every lab group, not just the three
         * the picker used to need — a failed lazy load can strand
         * any group, and the retry must recover all of them. */
        ['lab-menus', 'physics', 'biology', 'capture', 'face', 'anatomy', 'scaling', 'extras', 'menus-legacy'].forEach(function (g) { window.PerfLoad.loadGroup(g); });
        setTimeout(buildPicker, 500);
      } else { buildPicker(); }
    });
    pickerEl.appendChild(note);
    pickerEl.appendChild(retry);
  }
}
function markModelChips() {
  if (!modelListEl) return;
  Array.prototype.forEach.call(modelListEl.children, function (c, i) {
    if (i < MODELS.length) c.classList.toggle('is-active', !!(ctx.modelEntry && MODELS[i] === ctx.modelEntry));
  });
}
function buildModelChips() {
  if (!modelListEl) return;
  /* LIVE-FIX 2026-11-05 (P2-1): rebuilding the list wiped its scroll
   * position (same bug the viewer fixed in renderModelList). Save and
   * restore it across the rebuild. */
  var savedScrollTop = modelListEl.scrollTop, savedScrollLeft = modelListEl.scrollLeft;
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
  modelListEl.scrollTop = savedScrollTop; modelListEl.scrollLeft = savedScrollLeft;
}
function selectModel(i) {
  var entry = MODELS[i];
  if (!entry || ctx.modelEntry === entry) return;
  if (window.PhysiqueLabChain) window.PhysiqueLabChain.setCharacter(entry.name);
  var labName = activeLabName;
  exitLab();
  /* PLAY FIX 2026-11-07: only re-enter the lab when the new body
   * actually loaded — a failed swap must not re-open the lab
   * with the previous body in her name. */
  ensureModel(entry, function (obj) { if (obj && labName) enterLab(labName); });
  markModelChips();
}

/* ---------- in-world character switch (REAL-SYSTEMS 2026-11-03) ----------
 * Loads a neighbour's served file into THIS Lab scene on demand
 * and swaps the controlled body, without reframing the camera
 * and without moving the player (the v6 update loop snaps the
 * new body to the player position each frame). A name with no
 * served file, or a file that fails to load, reports plainly
 * and leaves the current body untouched — never a capsule
 * pretending to be that character. cb(res) always runs. */
function switchCharacter(name, cb) {
  function done(res) { if (cb) cb(res); }
  var entry = window.PhysiqueLabChain ? window.PhysiqueLabChain.entryFor(name) : null;
  if (!entry) { done({ ok: false, reason: 'unknown-character', name: name }); return; }
  var file = window.PhysiqueLabChain ? window.PhysiqueLabChain.fileFor(name) : null;
  if (!file) {
    done({ ok: false, reason: 'no-served-file', name: name,
           message: 'No served file for ' + name + ' — load from device' });
    return;
  }
  loadModel(entry, function (obj) {
    if (!obj) { done({ ok: false, reason: 'load-failed', name: name, file: file }); return; }
    if (ctx.model) scene.remove(ctx.model);
    ctx.model = obj;
    ctx.modelEntry = entry;
    loadProfileFor(entry);
    restoreModel();
    scene.add(obj);
    markModelChips();
    if (window.PhysiqueLabChain) window.PhysiqueLabChain.setCharacter(name);
    done({ ok: true, name: name, file: file });
  });
}
Lab.switchCharacter = switchCharacter;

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

/* ---------- main loop ---------- */
/* LIVE-FIX 2026-11-05 (P0-2/P1-7): the old loop returned early unless
 * the Lab tab was the active tab, so once the player flipped to the
 * Models tab (the default tab) the world froze: no tick, no clock,
 * no NPC walks, no 15–30 s swap. A lab that was explicitly entered
 * keeps simulating ("off-screen life still ticks"); only the RENDER
 * is gated on the tab being visible. */
function isActive() { return panel.classList.contains('is-active'); }
function animate() {
  requestAnimationFrame(animate);
  var dt = Math.min(clock.getDelta(), 0.05);
  if (activeLab && activeLab.update) { try { activeLab.update(dt); } catch (e) {} }
  if (!isActive()) return;
  updateCOM();
  controls.update();
  renderer.render(scene, camera);
}

/* CHAIN 2026-11-03: the picker must be rebuildable after lazy
 * registration. PerfLoad calls this after lab-menus/physics finish loading,
 * and the main menu calls it before entering the world. */
Lab.refreshPicker = buildPicker;
window.__labPickerRefresh = buildPicker;
function initLabUI() {
  buildPicker();
  buildModelChips();
  buildViewUI();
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
  refreshPicker: buildPicker,
  selectModel: function (i) { selectModel(i); },
  model: function () { return ctx.modelEntry && ctx.modelEntry.name; },
  /* PLAY FIX 2026-11-07: the last Lab-scene load failure, or null.
   * { name, reason, at } — the menu guard fails fast on an error
   * recorded after Play started, instead of waiting 30 s. */
  modelError: function () { return ctx.modelError || null; },
  modelFile: function () { return ctx.modelEntry ? window.PhysiqueLabChain.fileFor(ctx.modelEntry.name) : null; },
  switchCharacter: switchCharacter,
  servedFileFor: function (name) { return window.PhysiqueLabChain.fileFor(name); },
  view: function () {
    return { fov: camera.fov, grid: grid.visible, wire: view.wire, xray: view.xray, clay: view.clay,
      com: view.com, comState: view._com || null, slots: view.slots.map(function (s) { return !!s; }) };
  },
  viewSet: function (patch) {
    if (!patch) return;
    if (patch.fov) { camera.fov = patch.fov; camera.updateProjectionMatrix(); }
    if (patch.grid !== undefined) { view.gridOn = patch.grid; grid.visible = patch.grid; }
    if (patch.wire !== undefined) { view.wire = patch.wire; applyWire(patch.wire); }
    if (patch.xray !== undefined) { view.xray = patch.xray; applyXray(patch.xray); }
    if (patch.clay !== undefined) { view.clay = patch.clay; applyClay(patch.clay); }
    if (patch.com !== undefined) { view.com = patch.com; updateCOM(); }
    if (patch.saveSlot !== undefined) saveSlot(patch.saveSlot);
    if (patch.recallSlot !== undefined) recallSlot(patch.recallSlot);
  }
};
})();

