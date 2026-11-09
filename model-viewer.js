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

/* MERGE FIX 2026-11-05: content/models-data.js is a bare ARRAY
 * (window.MODELS_DATA = [52 entries]), not {models:[...]} — the old
 * .models read returned undefined, so MODELS started empty until the
 * models.json fetch resolved. Accept both shapes so the list is
 * present at boot. */
var MODELS = (window.MODELS_DATA && (window.MODELS_DATA.models || (Array.isArray(window.MODELS_DATA) ? window.MODELS_DATA : []))) || [];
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

/* ---- poke (tap) state — P0-3 -------------------------------------------
 * A tap on the loaded model is a poke. OrbitControls owns drags, so the
 * detector below only watches pointerdown/up timing + distance and never
 * calls preventDefault / stopPropagation — rotate / zoom keep working.
 * window.__viewerPoke is the honest counter: how many pokes landed and
 * what was hit last. It never claims a deform or a jiggle — the toast
 * says "Poked" only, and the visible reaction is a scale/rotation spring
 * pulse (plus a best-effort jiggle impulse when a jiggle system is
 * actually loaded; the pulse alone is the visible reaction). */
var pokeRay = null, pokePtr = null, pokePulses = [];
window.__viewerPoke = { count: 0, last: null, lastAt: 0 };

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
  if (pokePulses.length) stepPokePulses(performance.now());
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
  /* P2-1: rebuilding the list must not wipe where the user had scrolled
   * to. Before this fix the models.json fetch arriving after boot
   * re-rendered the whole list and the scroll position snapped back to
   * the top — and the active row lost its highlight too. */
  var st = listEl.scrollTop, sl = listEl.scrollLeft;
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
  if (currentEntry) { /* match by name: a fetch re-render replaces the
                         * MODELS objects, so object identity would miss */
    var ci = -1;
    for (var k = 0; k < MODELS.length; k++) {
      if (MODELS[k].name === currentEntry.name) { ci = k; break; }
    }
    if (ci >= 0 && listEl.children[ci]) listEl.children[ci].classList.add('is-active');
  }
  listEl.scrollTop = st; listEl.scrollLeft = sl;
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
  pokePulses = []; /* a pulse on a removed model must not keep running */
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
  /* Apply the first posed frame NOW, in this same tick: a model is
   * never rendered sitting in bind pose between a clip switch and
   * the next animation frame (NO-FLAT-T-POSE LAW, 2026-11-08). */
  if (mixer) mixer.update(0);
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
  /* OWNER LAWS 2026-11-08 (NO-FLAT-T-POSE, FULL-BODY COVERAGE +
   * LAYERING, REAL-SOURCE-ONLY — repo AGENTS.md): a boned character
   * is presented only when a REAL clip moves its arm chain, played
   * through AnimStack's layered composition (real full-body base
   * layer + the picked clip's moving tracks masked over it, so no
   * bone is left dead at bind by a partial clip). The procedural
   * IdlePose is no longer presented as a model's life. The model
   * stays invisible until the first posed frame has been applied —
   * it never renders in bind/T-pose, not even for one frame. A
   * character with no real arm-moving clip gets the honest named
   * gap state below (docs/anim-audit-2026-11-08.md), never a statue. */
  var gapNoAnim = false;
  if (clips.length && window.THREE.AnimationMixer && window.AnimStack) {
    var stack = AnimStack.build(clips);
    if (bones > 0 && !stack.armMotion) {
      gapNoAnim = true;
    } else {
      obj.visible = false;
      mixer = new THREE.AnimationMixer(obj);
      actions = stack.clips.map(function (c) { return mixer.clipAction(c); });
      clips.forEach(function (c, i) {
        var opt = document.createElement('option');
        opt.value = i; opt.textContent = c.name.replace(/^.*\|/, '');
        clipSel.appendChild(opt);
      });
      clipSel.disabled = false;
      var idleIdx = clips.findIndex(function (c) { return /idle/i.test(c.name); });
      playClip(idleIdx >= 0 ? idleIdx : stack.baseIndex);
      mixer.update(0.01);
      obj.visible = true;
    }
  } else if (!clips.length && bones > 0) {
    gapNoAnim = true;
  } else if (!clips.length) {
    /* Boneless object/prop: a static display IS its real state. */
    var opt0 = document.createElement('option');
    opt0.value = 0; opt0.textContent = 'Rest pose';
    clipSel.appendChild(opt0);
  }
  if (gapNoAnim) {
    obj.visible = false;
    if (viewerHead) viewerHead.textContent = entry.name + ' — no real full-body animation yet (named gap: docs/anim-audit-2026-11-08.md)';
    btnPlay.disabled = true;
    btnPlay.setAttribute('aria-disabled', 'true');
    btnPlay.textContent = 'No clip';
    btnPlay.setAttribute('aria-pressed', 'false');
    loadEl.classList.add('is-hidden');
    mtoast(entry.name + ': no real animation yet — logged as a gap, not faked');
    return;
  }
  /* P2-2: a model with no real clips and no working procedural idle has
   * nothing to pause. Show an honest disabled "No clip" button instead
   * of a dead "Pause" that looks pressed. (idle is null here exactly
   * when there is no working idle: the "Rest pose" case, or no
   * ModelPrep at all. mixer is set only when real clips exist.) */
  var hasMotion = !!(mixer && actions.length > 0);
  playing = true;
  if (hasMotion) {
    btnPlay.disabled = false;
    btnPlay.removeAttribute('aria-disabled');
    btnPlay.textContent = 'Pause';
    btnPlay.setAttribute('aria-pressed', 'true');
  } else {
    btnPlay.disabled = true;
    btnPlay.setAttribute('aria-disabled', 'true');
    btnPlay.textContent = 'No clip';
    btnPlay.setAttribute('aria-pressed', 'false');
  }
  if (viewerHead) viewerHead.textContent = entry.name + ' — ' + meshes + ' meshes, ' + clips.length + ' clips';
  loadEl.classList.add('is-hidden');
  mtoast(entry.name + ' loaded');
}

/* ---- poke (tap on the model) — P0-3 ------------------------------------
 * Tap vs orbit-drag: pointerdown records x/y/time; pointerup within
 * 250 ms AND under 10 px of movement is a tap. Anything else is a drag
 * and OrbitControls already owns it. These listeners never preventDefault
 * or stopPropagation, so rotate / zoom / pan keep working untouched.
 * On a tap, raycast against the loaded model; on a hit, fire a VISIBLE
 * spring pulse on the hit mesh (or its nearest skinned parent), a short
 * "Poked <name>" toast, and the window.__viewerPoke counter. If a jiggle
 * system is actually loaded, a small impulse goes through it too — but
 * the toast never claims a jiggle or a deform that did not happen. */
function onPokeDown(ev) {
  if (ev.button !== undefined && ev.button !== 0) return;
  if (pokePtr) { pokePtr = null; return; } /* second finger down: a pinch, never a tap */
  pokePtr = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, t: performance.now() };
}
function onPokeUp(ev) {
  if (!pokePtr || (ev.pointerId !== undefined && ev.pointerId !== pokePtr.id)) return;
  var dt = performance.now() - pokePtr.t;
  var dx = ev.clientX - pokePtr.x, dy = ev.clientY - pokePtr.y;
  var moved = Math.sqrt(dx * dx + dy * dy);
  pokePtr = null;
  if (dt > 250 || moved >= 10) return; /* an orbit drag, not a tap */
  handlePokeTap(ev.clientX, ev.clientY);
}
function onPokeCancel(ev) {
  if (pokePtr && (ev.pointerId === undefined || ev.pointerId === pokePtr.id)) pokePtr = null;
}
function pokeTargetFor(hitObj) {
  var o = hitObj;
  while (o) { if (o.isSkinnedMesh) return o; o = o.parent; }
  return (hitObj && hitObj.isMesh) ? hitObj : currentGroup;
}
function startPokePulse(obj) {
  if (!obj) return;
  for (var i = 0; i < pokePulses.length; i++) {
    if (pokePulses[i].obj === obj) { /* re-poke mid-pulse: restart cleanly */
      obj.scale.copy(pokePulses[i].baseScale);
      obj.rotation.copy(pokePulses[i].baseRot);
      pokePulses[i].t0 = performance.now();
      return;
    }
  }
  pokePulses.push({
    obj: obj, t0: performance.now(),
    baseScale: obj.scale.clone(), baseRot: obj.rotation.clone(),
    dir: Math.random() < 0.5 ? -1 : 1
  });
}
function stepPokePulses(now) {
  for (var i = pokePulses.length - 1; i >= 0; i--) {
    var p = pokePulses[i];
    var t = (now - p.t0) / 450; /* one pulse lasts 450 ms */
    if (t >= 1) { /* done: restore the exact pre-poke transform */
      p.obj.scale.copy(p.baseScale);
      p.obj.rotation.copy(p.baseRot);
      pokePulses.splice(i, 1);
      continue;
    }
    var env = Math.sin(t * Math.PI); /* 0 -> 1 -> 0, no snap at either end */
    var s = 1 + 0.05 * env; /* +5% scale swell — visible, not a deform claim */
    p.obj.scale.set(p.baseScale.x * s, p.baseScale.y * s, p.baseScale.z * s);
    p.obj.rotation.z = p.baseRot.z + 0.04 * env * p.dir; /* small wobble */
  }
}
function fireJiggleImpulse(target) {
  /* Best effort only, and only through a system that is really loaded:
   * the Lab world's Verlet jiggle attached to the model (v6Jiggle), or a
   * window.Jiggle with an impulse/poke entry point. lab-jiggle.js is a
   * lazy-loaded Lab group, so on the Models tab this is usually absent —
   * the spring pulse above is the visible reaction either way. */
  try {
    var j = currentGroup && currentGroup.userData && currentGroup.userData.v6Jiggle;
    if (j && typeof j.impulse === 'function') { j.impulse(); return true; }
  } catch (e) {}
  try {
    var J = window.Jiggle;
    if (J) {
      if (typeof J.impulse === 'function') { J.impulse(target); return true; }
      if (typeof J.poke === 'function') { J.poke(target); return true; }
      if (typeof J.pokeAt === 'function') { J.pokeAt(target); return true; }
    }
  } catch (e) {}
  return false;
}
function handlePokeTap(clientX, clientY) {
  if (!currentGroup || !window.THREE || !camera || !renderer) return;
  var rect = canvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  if (!pokeRay) pokeRay = new THREE.Raycaster();
  var ndc = new THREE.Vector2(
    ((clientX - rect.left) / rect.width) * 2 - 1,
    -((clientY - rect.top) / rect.height) * 2 + 1);
  pokeRay.setFromCamera(ndc, camera);
  var hits = pokeRay.intersectObject(currentGroup, true);
  if (!hits.length) return; /* tapped empty space: no poke, no toast */
  var target = pokeTargetFor(hits[0].object);
  var targetName = (target && target.name) || (currentEntry && currentEntry.name) || 'model';
  startPokePulse(target);
  fireJiggleImpulse(target);
  window.__viewerPoke.count++;
  window.__viewerPoke.last = targetName;
  window.__viewerPoke.lastAt = Date.now();
  mtoast('Poked ' + (currentEntry ? currentEntry.name : targetName));
}
canvas.addEventListener('pointerdown', onPokeDown);
canvas.addEventListener('pointerup', onPokeUp);
canvas.addEventListener('pointercancel', onPokeCancel);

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
  if (btnPlay.disabled) return; /* P2-2: "No clip" state — nothing to pause */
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
