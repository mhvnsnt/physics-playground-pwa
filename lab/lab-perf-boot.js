/* Physique Lab — performance boot (2026-11-03, staged patch, cache v45).
 * Plain words: this is the first small script on the page. It does four jobs:
 * 1. If anything breaks while loading, show a readable message and a Retry
 *    button — never a blank black screen.
 * 2. Check the phone/browser can actually do 3D (WebGL). If it cannot,
 *    say so plainly instead of showing a black canvas.
 * 3. Load the heavy extra features ONLY when you open the part that needs
 *    them (Lab, face, anatomy, scaling menus). Nothing extra loads on boot.
 * 4. Keep the phone fast: cap the sharpness multiplier at 1.5 on phones
 *    (2x costs twice the pixels for no visible gain on a small screen).
 * Vanilla JS, no build step, no new dependency. MIT-style own code.
 * Licence note: this file is our own code, written for Physique Lab.
 */
(function () {
  'use strict';

  /* ---------- 1. Readable error panel, never a black screen ---------- */
  var errorBox = null;
  function showError(title, detail) {
    if (!errorBox) {
      errorBox = document.createElement('div');
      errorBox.id = 'plError';
      errorBox.innerHTML =
        '<div class="pl-error-card"><h2>' + title + '</h2>' +
        '<p class="pl-error-detail"></p>' +
        '<button type="button" class="pl-error-retry">Retry</button> ' +
        '<button type="button" class="pl-error-dismiss">Dismiss</button></div>';
      errorBox.querySelector('.pl-error-retry').addEventListener('click', function () {
        window.location.reload();
      });
      errorBox.querySelector('.pl-error-dismiss').addEventListener('click', function () {
        errorBox.classList.add('is-hidden');
      });
      document.body.appendChild(errorBox);
    }
    errorBox.querySelector('h2').textContent = title;
    errorBox.querySelector('.pl-error-detail').textContent = detail || '';
    errorBox.classList.remove('is-hidden');
  }
  window.addEventListener('error', function (e) {
    // Only surface real load failures, not every tiny warning.
    if (e && e.message) showError('Something failed to load', String(e.message) + ' — tap Retry, or check your connection and try again.');
  });
  window.addEventListener('unhandledrejection', function (e) {
    var r = e && e.reason;
    showError('Something failed to load', (r && r.message) ? String(r.message) : 'A background task failed — tap Retry.');
  });
  window.__perfError = showError;

  /* ---------- 2. WebGL probe ---------- */
  function webglOK() {
    try {
      var c = document.createElement('canvas');
      return !!(c.getContext('webgl') || c.getContext('experimental-webgl'));
    } catch (e) { return false; }
  }
  window.__perfWebGL = webglOK();
  if (!window.__perfWebGL) {
    document.addEventListener('DOMContentLoaded', function () {
      showError('3D is not available on this device or browser',
        'Physique Lab needs WebGL to draw 3D. Try a newer browser, or turn off any setting that blocks hardware graphics, then tap Retry.');
    });
  }

  /* ---------- 3. Lazy loading: only what the open screen needs ---------- */
  // Groups are loaded ONCE, in order, and only when first needed.
  // Menus v5+v6 are the current menu sets (v6 is current, v5 loads first for order). v3 and v4 are NOT loaded on boot
  // (they are superseded; loading all three cost ~160 KB on every boot).
  var GROUPS = {
    // NOTE: matter/hammer/marked stay in boot on purpose — app.js exits
    // early if Matter is missing, so deferring them would break tab switching.
    'demos': ['vendor/zzfx/ZzFX.js', 'vendor/lil-gui/lil-gui.umd.min.js'],
    'lab-menus': ['lab/lab-panel-manager.js', 'lab/core/jiggle-engine.js', 'lab/core/xpbd.js', 'lab/lab-living-mind.js', 'lab/lab-body-loop.js', 'lab/lab-tissue-lattice.js', 'lab/lab-drive-loop.js', 'lab/core/viewer-camera.js', 'lab/lab-menus-v6-world.js'], /* v5 world menus UNREGISTERED 2026-11-08 (owner playtest rejection): v6 is the current world menu set; v5 registered a second generation of world panels that stacked with v6's. File kept in repo, out of the live path. PanelManager loads first so v6 panels open under the one-panel rule. */
    'menus-legacy': ['lab/lab-menus-v3.js', 'lab/lab-menus-v3-scaling.js',
      'lab/lab-menus-v4-world.js', 'lab/lab-menus-v4-life.js'],
    'physics': ['vendor/three/FBXLoader.js', /* FBX 2026-11-19: perf v45
       pulled FBXLoader out of boot with the same never-wired 'lazy'
       promise as capture/face — it was in NO group, so selecting any
       FBX model (Warrior, or an imported .fbx) crashed with
       'THREE.FBXLoader is not a constructor'. It loads first here so
       it exists before any lab model selection. */
      'vendor/three/RGBELoader.js', /* RGBE 2026-11-19: the same
       never-loaded status FBXLoader had — the file sat in
       vendor/three with no group loading it, so ModelPrep.envHDRI
       always fell back to the procedural room and the Collection
       lab's HDRI scenes could never relight the stage. It loads
       here, next to FBXLoader, so it exists before any lab enter
       (the v6 world and Collection call envHDRI on enter). */
      'lab/core/xpbd.js', 'lab/core/moveset.js', 'lab/core/humanoid.js',
      'lab/core/jiggle-engine.js', 'lab/core/squishyfx.js', /* SQUISHYFX-NATIVE 2026-11-16:
         surface jiggle core (extends jiggle-engine bone ropes; load after it) */
      /* 'lab/core/studio-card.js' HELD 2026-11-05 —
         branch-only file, Adult Studio card module; restore with #49 decision */
      'lab/core/measured-profile.js', 'lab/core/live-dials.js',
      'lab/core/vrm-springbone.js', 'lab/core/mediapipe-pose.js',
      'lab/core/toribash-drill.js', 'lab/core/pmx-fsmp-adapter.js',
      /* GAME-PULLS 2026-12-05: drill core + PMX adapter join the group */
      /* LIVE-PHYSICS 2026-12-05: measured-profile glue + dials + format
         adapters load with the physics group, before the labs that use
         them (live-physics lab registers below). */
      'lab/lab-jiggle.js', 'lab/lab-squishyfx.js', /* SQUISHYFX-NATIVE 2026-11-16: lab UI */
      'lab/lab-live-physics.js', /* LIVE-PHYSICS 2026-12-05: hands-on lab */
      'lab/lab-softbody.js', 'lab/lab-fluid.js', 'lab/lab-ragdoll.js',
      'lab/lab-rapier-bridge.js', 'lab/core/rapier-loader.js', 'lab/lab-morph.js',
      'lab/lab-inspect.js', 'lab/lab-rig.js', 'lab/lab-moveset.js',
      'lab/core/fight-ai.js', 'lab/lab-fight.js', /* FIGHT-ORDER 2026-11-19:
         fight-ai MUST load before lab-fight: the lab's guard returns
         early unless window.FightCore exists, and the old order
         (lab first, core second) meant the Fight & AI lab never
         registered and its picker button never appeared. */
      'lab/lab-exertion.js',
      'lab/lab-bulge.js', 'lab/lab-biomech.js'],
    /* HELD 2026-11-05 (PR #49 decision): 'studio': ['lab/lab-adult-studio.js'] —
       Adult Studio loads Madelyn with breathing-only life, which the source-first
       pin forbids. Restore this line only after Jay decides #49. */
    'face': ['lab/core/face.js', 'lab/core/face-landmarker.js',
      'lab/lab-face.js', 'lab/lab-faceparams.js', 'lab/lab-buildabitch.js', 'lab/lab-mocap.js'],
    'anatomy': ['lab/lab-anatomy.js', 'lab/lab-anatomy-layers.js'],
    'biology': ['lab/lab-biology.js'], /* BIOLOGY WIRING 2026-11-09: the body-state engine lab; it self-loads FaceCore/HumanoidCore via PerfLoad.loadScript on enter, so no group-order coupling */
    'scaling': ['lab/lab-scaling-life.js', 'lab/lab-scaling-world.js',
      'lab/lab-scaling-adult.js', 'lab/lab-scaling-studio.js',
      'lab/lab-scaling-physics.js', 'lab/lab-scaling-facevoice.js',
      'lab/lab-scaling-save.js', 'lab/lab-scaling-platform.js'],
    /* CAPTURE 2026-11-19: the Snap/Rec bar was dead — perf v45 pulled
     * capture.js + lab-capture.js out of boot into lazy loading, but
     * capture.js landed in NO group and lab-capture.js only in
     * 'extras', which nothing loads, so window.Capture never existed
     * and the bar never built. This group loads both, in order
     * (capture.js defines window.Capture; lab-capture.js needs it). */
    'capture': ['lab/core/capture.js', 'lab/lab-capture.js'],
    'extras': ['lab/lab-collection.js', 'lab/lab-touch.js', 'lab/lab-save.js',
      'lab/lab-funnel.js', 'lab/lab-autonomic.js', 'lab/lab-capture.js',
      'lab/lab-showcase.js', 'lab/lab-videodownloader.js',
      'lab/lab-original-viewer.js', 'lab/lab-glbimport.js',
      'lab/lab-animation-library.js', 'lab/lab-animlib.js',
      'lab/lab-life-systems.js', 'lab/lab-expansion.js', 'lab/lab-gamestart.js',
      'lab/lab-laezel-modes.js', 'lab/lab-immersive-menus.js',
      'lab/lab-menus-organized.js', 'lab/vendor/tween-18.0.0.js',
      'lab/lab-cleanui.js', 'lab/lab-top5.js',
      /* MAINMENU 2026-11-19: lab-mainmenu-v2.js is deliberately NOT in
       * this group — it is a boot script (index.html loads it on every
       * boot), it has no double-load guard, and it registers no lab.
       * Loading it here would rebuild the whole main menu a second
       * time: duplicate overlay nodes and double-fired handlers. */
      'lab/lab-live-minis.js', 'lab/lab-all-menus.js', 'lab/lab-livemenu.js']
  };
  var loadedGroups = {};
  /* SCRIPT-DEDUP 2026-11-19: several files sit in more than one group
   * (lab-capture.js in capture + extras, jiggle-engine/xpbd in
   * lab-menus + physics). Groups were cached, scripts were not — so a
   * file in two groups executed twice. Dedup by src: the same script
   * loads once, and concurrent requests share the in-flight promise.
   * A failed load clears the entry so a retry can run. */
  var loadedScripts = {};
  function loadScript(src) {
    if (loadedScripts[src]) return loadedScripts[src];
    var p = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = src;
      s.onload = resolve;
      s.onerror = function () { reject(new Error('Could not load ' + src)); };
      document.body.appendChild(s);
    });
    loadedScripts[src] = p;
    p.catch(function () { delete loadedScripts[src]; });
    return p;
  }
  /* FBX-ENSURE 2026-11-19: the Models-tab viewer needs FBXLoader for
   * .fbx models but must not depend on the Lab tab having been
   * clicked first (that is how the viewer crashed before the physics
   * group existed). This is the one place that knows the loader's
   * path: resolve at once when it already exists, else load just
   * that file. The physics group still lists it first, so a later
   * Lab-tab load reuses the deduped script instead of loading it
   * twice. */
  function ensureFBXLoader() {
    if (window.THREE && window.THREE.FBXLoader) return Promise.resolve();
    return loadScript('vendor/three/FBXLoader.js');
  }
  function loadGroup(name) {
    if (loadedGroups[name]) return loadedGroups[name];
    var list = GROUPS[name] || [];
    var p = list.reduce(function (chain, src) {
      return chain.then(function () { return loadScript(src); });
    }, Promise.resolve());
    loadedGroups[name] = p;
    p.catch(function (e) { showError('A feature failed to load', e.message); });
    return p;
  }
  function refreshLabPicker() {
    try {
      if (window.PhysicsLab && typeof window.PhysicsLab.refreshPicker === 'function') window.PhysicsLab.refreshPicker();
      else if (typeof window.__labPickerRefresh === 'function') window.__labPickerRefresh();
    } catch (e) {}
  }
  window.PerfLoadRefreshLabPicker = refreshLabPicker;
  window.PerfLoad = {
    loadGroup: loadGroup, loadScript: loadScript, groups: GROUPS, refreshLabPicker: refreshLabPicker,
    ensureFBXLoader: ensureFBXLoader,
    loaded: function () { return Object.keys(loadedGroups); }
  };

  /* Load Lab features the first time the Lab tab is opened, and the
   * physics/menu groups when the user actually goes there. The Models
   * tab (the default) needs none of these. */
  document.addEventListener('click', function (e) {
    var btn = e.target && e.target.closest ? e.target.closest('[data-tab]') : null;
    if (!btn) return;
    if (btn.dataset.tab === 'tab-lab') {
      /* NAV-RECOVERY 2026-11-03: loading the groups is not enough — the
       * Lab picker was built once at boot, before any lab registered, and
       * was never rebuilt. Rebuild it once the groups finish loading, so
       * Lab buttons actually appear. A script load alone is not proof. */
      /* FACE 2026-11-19: same gap as capture — the 'face' group existed
       * but nothing loaded it, so the Face / Visemes lab never
       * registered and its picker button never appeared (the e2e
       * smoke test waited 30s for a button that did not exist). */
      /* GROUPS 2026-11-19: anatomy, scaling, extras and menus-legacy
       * had the same never-loaded status — the groups existed but no
       * code path loaded them, so their 30 labs never appeared in
       * the picker even though Lab.order already listed them. They
       * load here with the rest, on the first Lab tab click; the
       * picker rebuilds once all of them finish. */
      /* SCREEN-1 FIX 2026-12-31 (audit Change 5): 'extras' and
       * 'menus-legacy' no longer load on the first Lab click. Extras
       * auto-builds the immersive-menus launch pill and the cleanui
       * HUD on load, so both ambushed the opening world screen;
       * menus-legacy is the superseded v3/v4 menu set. Neither
       * group or any file in them is deleted: both load the first
       * time the lab picker is opened (the << Labs button, see
       * loadDeferredLabGroups below), then the picker refreshes so
       * their labs appear. The world groups load here as before. */
      Promise.all([loadGroup('lab-menus'), loadGroup('physics'), loadGroup('biology'), loadGroup('capture'), loadGroup('face'), loadGroup('anatomy'), loadGroup('scaling')]) /* studio group HELD, see above */.then(function () {
        refreshLabPicker();
      });
    }
    if (btn.dataset.tab === 'tab-demos') { loadGroup('demos'); }
  }, true);

  /* SCREEN-1 FIX 2026-12-31 (audit Change 5): deferred groups.
   * Opening the lab picker (the << Labs back button) is the first
   * moment the extras / legacy labs are actually wanted, so that
   * tap loads them and refreshes the picker when they land. The
   * picker Retry button in lab/lab.js also still loads every
   * group, so there are two working paths in. loadGroup caches,
   * so repeat taps cost nothing. */
  var deferredLabGroupsStarted = false;
  function loadDeferredLabGroups() {
    if (deferredLabGroupsStarted) return;
    deferredLabGroupsStarted = true;
    Promise.all([loadGroup('extras'), loadGroup('menus-legacy')]).then(function () {
      refreshLabPicker();
    });
  }
  window.PerfLoad.loadDeferredLabGroups = loadDeferredLabGroups;
  document.addEventListener('click', function (e) {
    var back = e.target && e.target.closest ? e.target.closest('#labBack') : null;
    if (back) loadDeferredLabGroups();
  }, true);

  /* ---------- 4. Boot shell: hide it once the first frame is ready ---------- */
  function hideShell() {
    var shell = document.getElementById('plBootShell');
    if (shell) shell.classList.add('is-hidden');
  }
  function shellReady() {
    // The patched viewer sets window.__viewerReady after its first frame.
    if (window.__viewerReady) { hideShell(); return true; }
    return false;
  }
  var shellTimer = setInterval(function () {
    if (shellReady()) clearInterval(shellTimer);
  }, 250);
  // Never trap the user on the shell: 8 seconds max, even if 3D is slow.
  setTimeout(function () { clearInterval(shellTimer); hideShell(); }, 8000);
  window.addEventListener('load', function () { setTimeout(hideShell, 500); });

  /* Phone pixel-ratio cap helper, used by the patched viewer/lab. */
  window.__perfPixelRatio = function () {
    return Math.min(window.devicePixelRatio || 1, 1.5);
  };
})();
