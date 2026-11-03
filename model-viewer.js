/* Physics Playground — 3D model viewer (Three.js r147 UMD).
 * Separate IIFE from the Matter demos. Hammer.js is NOT attached here;
 * OrbitControls (r147 UMD) owns touch: 1-finger rotate, 2-finger dolly+pan. */
(function () {
'use strict';

var toastEl = document.getElementById('modelToast');
var toastTimer = 0;
function mtoast(msg) {
  if (!toastEl) return;
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1600);
}

if (!window.THREE) { mtoast('3D engine failed to load.'); return; }

/* ---- path config -------------------------------------------------------
 * Staging (this dir): models live at examples/quaternius/
 * Repo (PWA at mobile/): change to '../examples/quaternius/'
 * ------------------------------------------------------------------------ */
var MODELS_BASE = 'examples/quaternius/';
var TERABOX_URL = 'https://www.terabox.com';
var TERABOX_FOLDER = '/blend-physics-playground/grey-area/wrestling-moves/';

var MODELS = (window.MODELS_DATA && window.MODELS_DATA.models) || [];
// Refresh from models.json when fetch works (http hosting); file:// falls back to embedded data.
try {
  fetch('content/models.json').then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (d && d.models && d.models.length) {
        MODELS = d.models;
        renderModelList();
      }
    }).catch(function () {});
} catch (e) {}

/* ---- three setup ---- */
var canvas = document.getElementById('viewer');
var wrap = document.getElementById('viewerWrap');
var renderer, scene, camera, controls, mixer = null, clock = null;
var currentGroup = null, currentEntry = null, playing = true, actions = [], idle = null;

function initThree() {
  try { renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: !(window.matchMedia && window.matchMedia('(pointer:coarse)').matches) }); }
  catch (e) {
    if (window.__perfError) window.__perfError('3D could not start on this device', String(e && e.message || e));
    else { var d = document.createElement('div'); d.textContent = '3D could not start: ' + (e && e.message || e); document.body.appendChild(d); }
    return;
  }
  canvas.addEventListener('webglcontextlost', function (ev) {
    ev.preventDefault();
    if (window.__perfError) window.__perfError('3D paused — graphics context lost', 'The phone reclaimed graphics memory. Tap Retry to reload the 3D view.');
  });
  canvas.addEventListener('webglcontextrestored', function () { if (window.__viewerFit) window.__viewerFit(); });
  renderer.setPixelRatio(window.__perfPixelRatio ? window.__perfPixelRatio() : Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  scene = new THREE.Scene();
  if (window.ModelPrep) {
    scene.environment = ModelPrep.env(renderer); // procedural room, instant fallback (no download)
    // perf v44: the 1.7 MB HDRI loads AFTER the first frame, never on boot.
    // The procedural room above is the instant fallback; it stays if HDRI can't load.
    setTimeout(function () {
      ModelPrep.envHDRI(renderer, 'content/env/blue_photo_studio_1k.hdr').then(function (t) {
        if (t) { scene.environment = t; scene.userData.hdriEnv = true; }
      });
    }, 1500);
  }
  scene.background = new THREE.Color(0xdfe8f2); // perf v44: bright canvas, never a black screen
  camera = new THREE.PerspectiveCamera(45, 1, 0.1, 1000);
  camera.position.set(0, 1.6, 4.5);
  controls = new THREE.OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.target.set(0, 1, 0);
  // r147 UMD OrbitControls touch defaults: ONE finger = ROTATE, TWO = DOLLY_PAN.
  scene.add(new THREE.HemisphereLight(0xbfd4ff, 0x1a2030, 0.9));
  var key = new THREE.DirectionalLight(0xffffff, 1.1);
  key.position.set(3, 6, 4);
  scene.add(key);
  var rim = new THREE.DirectionalLight(0x58a6ff, 0.5);
  rim.position.set(-4, 3, -3);
  scene.add(rim);
  var grid = new THREE.GridHelper(12, 24, 0x2a3342, 0x1a2230);
  grid.position.y = 0.002;
  scene.add(grid);
  // perf v44: brick floor textures (4.4 MB+ colour map alone) load AFTER the
  // first frame. The grid above is the instant surface until they arrive.
  // Top-50 wiring: ambientCG Bricks113A PBR floor (CC0) under the grid —
  // a real material/light probe surface for the HDRI environment.
  setTimeout(function addBrickFloor() {
    var tl = new THREE.TextureLoader();
    function tex(path, srgb) {
      var t = tl.load(path);
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3);
      if (srgb) t.encoding = THREE.sRGBEncoding;
      t.anisotropy = 4;
      return t;
    }
    var floor = new THREE.Mesh(
      new THREE.CircleGeometry(6, 48),
      new THREE.MeshStandardMaterial({
        map: tex('content/env/bricks/color.jpg', true),
        roughnessMap: tex('content/env/bricks/roughness.jpg'),
        normalMap: tex('content/env/bricks/normal.jpg'),
        roughness: 1, metalness: 0
      }));
    floor.rotation.x = -Math.PI / 2;
    floor.name = 'ambientcg-bricks-floor';
    scene.add(floor);
  }, 1500);
  clock = new THREE.Clock();
  fitViewer();
  animate();
}
function fitViewer() {
  if (!renderer) return;
  var w = wrap.clientWidth, h = wrap.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
function animate() {
  requestAnimationFrame(animate);
  if (!window.__viewerReady) window.__viewerReady = true; // perf v44: first frame done
  var dt = clock ? Math.min(clock.getDelta(), 0.05) : 0;
  if (mixer && playing) mixer.update(dt);
  if (idle && playing) idle.apply(clock.elapsedTime);
  if (controls) controls.update();
  if (renderer) renderer.render(scene, camera);
}
if ('ResizeObserver' in window) new ResizeObserver(fitViewer).observe(wrap);
window.addEventListener('resize', fitViewer);
window.addEventListener('orientationchange', function () { setTimeout(fitViewer, 250); });

/* ---- model list ---- */
var listEl = document.getElementById('modelList');
var clipSel = document.getElementById('clipSelect');
var btnPlay = document.getElementById('btnModelPlay');
var loadEl = document.getElementById('modelLoading');
var loadBar = document.getElementById('modelLoadBar');
var loadPct = document.getElementById('modelLoadPct');
var teraboxCard = document.getElementById('teraboxCard');
var tbName = document.getElementById('teraboxName');
var tbNotes = document.getElementById('teraboxNotes');
var viewerHead = document.getElementById('viewerName');

function renderModelList() {
  if (!listEl) return;
  listEl.innerHTML = '';
  MODELS.forEach(function (m, i) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'model-chip' + (m.source === 'terabox' ? ' is-remote' : '');
    b.innerHTML = '<span class="mc-name"></span>' +
      (m.source === 'terabox' ? '<span class="mc-badge">TeraBox</span>' : m.local ? '<span class="mc-badge is-device">Device</span>' : '<span class="mc-badge is-local">3D</span>');
    b.querySelector('.mc-name').textContent = m.name;
    b.setAttribute('aria-label', m.name + (m.source === 'terabox' ? ' (in TeraBox)' : ' (3D model)'));
    b.addEventListener('click', function () { selectModel(i); });
    listEl.appendChild(b);
  });
}

function clearScene() {
  if (currentGroup) {
    currentGroup.traverse(function (o) {
      if (o.geometry) { try { o.geometry.dispose(); } catch (e) {} }
      if (o.material) {
        var mats = Array.isArray(o.material) ? o.material : [o.material];
        mats.forEach(function (m) { if (m.map) { try { m.map.dispose(); } catch (e) {} } try { m.dispose(); } catch (e) {} });
      }
    });
    scene.remove(currentGroup); currentGroup = null;
  }
  if (idle) idle.reset();
  mixer = null; actions = []; idle = null;
  clipSel.innerHTML = '';
  clipSel.disabled = true;
}

function frameObject(obj) {
  obj.updateMatrixWorld(true);
  var box = (window.PhysicsLab && PhysicsLab.boxOf) ? PhysicsLab.boxOf(obj) : new THREE.Box3().setFromObject(obj);
  var size = box.getSize(new THREE.Vector3());
  var center = box.getCenter(new THREE.Vector3());
  var maxDim = Math.max(size.x, size.y, size.z) || 1;
  var dist = Math.max(size.y * 1.6, maxDim * 1.2);
  camera.position.set(center.x + dist * 0.55, center.y + dist * 0.35, center.z + dist);
  controls.target.copy(center);
  controls.update();
}

function playClip(idx) {
  if (!mixer || !actions.length) return;
  actions.forEach(function (a) { a.stop(); });
  var a = actions[idx] || actions[0];
  if (a) { a.reset().play(); }
  clipSel.selectedIndex = actions.indexOf(a);
}

function onModelLoaded(obj, entry) {
  clearScene();
  currentGroup = obj;
  currentEntry = entry;
  var meshes = 0, bones = 0;
  obj.traverse(function (o) { if (o.isMesh) { meshes++; o.castShadow = false; if (o.isSkinnedMesh) o.frustumCulled = false; } if (o.isBone) bones++; });
  if (!obj.userData.vprep) {
    obj.userData.vprep = true;
    if (window.ModelRestore) ModelRestore.restore(obj, { ModelPrep: window.ModelPrep });
    else if (window.ModelPrep) ModelPrep.fixMaterials(obj);
    if (window.__normalizeScale) window.__normalizeScale(obj);
  }
  scene.add(obj);
  frameObject(obj);
  var clips = window.ModelPrep ? ModelPrep.realClips(obj) : (obj.animations || []);
  if (!clips.length && window.ModelPrep) {
    idle = new ModelPrep.IdlePose(obj);
    var opt0 = document.createElement('option');
    opt0.value = 0; opt0.textContent = idle.ok ? 'Idle (procedural)' : 'Rest pose';
    clipSel.appendChild(opt0);
    if (!idle.ok) idle = null;
  }
  if (clips.length && window.THREE.AnimationMixer) {
    mixer = new THREE.AnimationMixer(obj);
    actions = clips.map(function (c) { return mixer.clipAction(c); });
    clips.forEach(function (c, i) {
      var opt = document.createElement('option');
      opt.value = i; opt.textContent = c.name.replace(/^.*\|/, '');
      clipSel.appendChild(opt);
    });
    clipSel.disabled = false;
    var idleIdx = clips.findIndex(function (c) { return /idle/i.test(c.name); });
    playClip(idleIdx >= 0 ? idleIdx : 0);
  }
  playing = true;
  btnPlay.textContent = 'Pause';
  btnPlay.setAttribute('aria-pressed', 'true');
  if (viewerHead) viewerHead.textContent = entry.name + ' — ' + meshes + ' meshes, ' + clips.length + ' clips';
  loadEl.classList.add('is-hidden');
  mtoast(entry.name + ' loaded');
}

function selectModel(i) {
  var entry = MODELS[i];
  if (!entry) return;
  /* CHAIN 2026-11-03: a row tapped in the Models screen is a pick too,
   * so the Lab world carries the same character forward. */
  try { window.localStorage.setItem('physiqueLabSelectedCharacter', entry.name); } catch (e) {}
  Array.prototype.forEach.call(listEl.children, function (c, j) {
    c.classList.toggle('is-active', j === i);
  });
  if (entry.lazy) return; /* device model: local-models.js opens it from IndexedDB */
  if (entry.deviceOnly) { /* on-disk collection: phone GLB is local only, not in the repo — never fetch a missing repo path */
    if (viewerHead) viewerHead.textContent = entry.name + ' — load ' + entry.file + ' from this device';
    mtoast(entry.name + ': load ' + entry.file + ' from this device (not in the repo)');
    loadEl.classList.add('is-hidden');
    return;
  }
  if (entry.source === 'terabox') {
    clearScene();
    if (viewerHead) viewerHead.textContent = entry.name;
    tbName.textContent = entry.name + '.' + entry.kind;
    tbNotes.textContent = entry.notes + ' Folder: ' + TERABOX_FOLDER;
    teraboxCard.classList.remove('is-hidden');
    loadEl.classList.add('is-hidden');
    return;
  }
  teraboxCard.classList.add('is-hidden');
  loadEl.classList.remove('is-hidden');
  loadBar.style.width = '0%'; loadPct.textContent = '0%';
  if (viewerHead) viewerHead.textContent = 'Loading ' + entry.name + '…';
  var modelURL = entry.url || ((entry.base || MODELS_BASE) + entry.file);
  var loader, isGLB = /\.(glb|gltf)$/i.test(entry.file);
  /* local multi-file models (glTF + .bin + textures, FBX + textures): resolve by file name */
  var mgr = new THREE.LoadingManager();
  if (entry.files) mgr.setURLModifier(function (u) {
    if (/^(blob:|data:)/.test(u) && u === entry.url) return u;
    var nm = decodeURIComponent(u.split(/[\\/]/).pop().split('?')[0]).toLowerCase();
    return entry.files[nm] || u;
  });
  if (isGLB && window.THREE.GLTFLoader) { loader = new THREE.GLTFLoader(mgr); }
  if (isGLB && loader && window.MeshoptDecoder) { try { loader.setMeshoptDecoder(window.MeshoptDecoder); } catch (e) {} }
  else { loader = new THREE.FBXLoader(mgr); }
  loader.load(modelURL,
    function (obj) {
      if (isGLB && obj && obj.scene) { obj.scene.animations = obj.animations || []; obj = obj.scene; }
      onModelLoaded(obj, entry);
    },
    function (xhr) {
      if (xhr.total) {
        var p = Math.round(xhr.loaded / xhr.total * 100);
        loadBar.style.width = p + '%'; loadPct.textContent = p + '%';
      }
    },
    function (err) {
      loadEl.classList.add('is-hidden');
      if (viewerHead) viewerHead.textContent = 'Load failed';
      window.__viewerLastError = { name: entry.name, message: String((err && err.message) || err || 'unknown error') };
      if (window.__perfError) window.__perfError('Could not load ' + entry.name,
        'The file failed to load (' + window.__viewerLastError.message + '). Tap Retry to try again, or load the file from this device.');
      else mtoast('Could not load ' + entry.name);
    });
  /* Retry helper, used by the Play path and the error panel: */
  window.__viewerRetry = function () { if (currentEntry) { var i = MODELS.indexOf(currentEntry); if (i >= 0) selectModel(i); } };
}

btnPlay.addEventListener('click', function () {
  if (!mixer && !idle) return;
  playing = !playing;
  btnPlay.textContent = playing ? 'Pause' : 'Play';
  btnPlay.setAttribute('aria-pressed', String(playing));
});
clipSel.addEventListener('change', function () { playClip(parseInt(clipSel.value, 10) || 0); });
document.getElementById('btnTerabox').addEventListener('click', function () {
  window.open(TERABOX_URL, '_blank', 'noopener');
});

/* headless test hook: parse an ArrayBuffer, report counts */
window.__viewerTest = {
  parseBuffer: function (buffer, name) {
    try {
      var loader = new THREE.FBXLoader();
      var obj = loader.parse(buffer, '');
      var meshes = 0, bones = 0;
      obj.traverse(function (o) { if (o.isMesh) meshes++; if (o.isBone) bones++; });
      var clips = (obj.animations || []).map(function (c) { return c.name; });
      return { ok: true, meshes: meshes, bones: bones, clips: clips };
    } catch (e) {
      return { ok: false, error: String((e && e.message) || e) };
    }
  },
  showBuffer: function (buffer, name) {
    try {
      var loader = new THREE.FBXLoader();
      var obj = loader.parse(buffer, '');
      onModelLoaded(obj, { name: name, kind: 'fbx', source: 'local', file: name });
      return { ok: true };
    } catch (e) {
      return { ok: false, error: String((e && e.message) || e) };
    }
  },
  modelCount: function () { return MODELS.length; },
  /* used by local-models.js: add a device-only entry and show it */
  addLocal: function (entry, noSelect) {
    var i = MODELS.findIndex(function (m) { return m.local && m.name === entry.name; });
    if (i >= 0) MODELS[i] = entry; else { MODELS.push(entry); i = MODELS.length - 1; }
    renderModelList(); if (!noSelect) selectModel(i); return i;
  },
  removeLocal: function (name) {
    var i = MODELS.findIndex(function (m) { return m.local && m.name === name; });
    if (i >= 0) { MODELS.splice(i, 1); renderModelList(); if (currentEntry && currentEntry.name === name && MODELS.length) selectModel(0); }
  },
  current: function () { return currentGroup ? { entry: currentEntry, obj: currentGroup } : null; }
};

initThree();
renderModelList();
// perf v44: NOTHING loads until you pick it. Before this patch the viewer
// auto-loaded the first model on boot (Scarlett, 19.9 MB / ~10 MB on the
// wire), which is a large part of why the first load felt so slow and why
// a slow/failed model download left a dark, empty canvas. The list is
// shown, the bright grid scene renders immediately, and a model only
// downloads when its row is tapped. Plain text only — never a placeholder figure.
if (viewerHead) viewerHead.textContent = 'Pick a model — nothing loads until you pick it.';
window.__viewerFit = fitViewer;
})();
