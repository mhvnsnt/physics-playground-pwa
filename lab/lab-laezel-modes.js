// Lae'zel mode switch — Female (default) / Futa (switchable).
// Plain labels only: mode "female" or "futa". No graphic detail in code or docs.
// Female file is on disk and wired. Futa file is NOT on disk at build time,
// so the switch keeps Female until a real Futa file is loaded from the device.
// It never substitutes another character, a generic model, or the female mesh
// presented as the futa mode.
(function () {
  'use strict';
  var MODES = {
    female: {
      id: 'female',
      label: 'Female',
      sourceZip: 'Laezel.zip (340.65 MB, on disk)',
      sourceBlend: "Lae'zel.blend (675,653,991 B, on disk)",
      deviceGlb: 'laezel_real.glb (device-only, 4,756,452 B)',
      rig: 'BG3 Female Rig, 417 bones in blend (418 joints in phone GLB)',
      clip: 'BG3 Female Rig.001|Scene, frames 1-501 (REAL)',
      status: 'available',
      jiggleChainsMeasured: ['Pectoral.L', 'Pectoral.R', 'Butt.L', 'Butt.R',
        'abdomenLower', 'abdomenUpper', 'ThighBend.L', 'ThighBend.R',
        'Tail0', 'Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7',
        'Tail8', 'Tail9', 'Tail10', 'Tail11', 'Tail12', 'Tail13', 'Tail14', 'Tail15']
    },
    futa: {
      id: 'futa',
      label: 'Futa',
      sourcePage: 'https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d/',
      sourceZip: 'Laezel_FUTA.zip (437.31 MB, NOT on disk at build time)',
      sourceBlend: "Lae'zel FUTA.blend (NOT on disk at build time)",
      creator: 'MuscleWomanEnjoyer',
      licence: 'CC BY-NC-ND 4.0',
      deviceGlb: 'not yet built — built only from the real FUTA blend after download',
      rig: 'NOT MEASURED — do not assume it matches the female rig',
      clip: 'NOT MEASURED — same clip only if the 21-job bone map matches; otherwise AUTHORED idle',
      status: 'not-on-disk',
      jiggleChainsMeasured: null
    }
  };
  var STORE_KEY = 'physique-lab.laezel-mode/1';
  var PHYSICS = { jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
                  xpbd: { stiffness: 12, damping: 0.12, pressure: 0.8 } };
  function readStored() {
    try {
      var v = (typeof localStorage !== 'undefined') ? localStorage.getItem(STORE_KEY) : null;
      return (v === 'female' || v === 'futa') ? v : 'female';
    } catch (e) { return 'female'; }
  }
  function store(mode) {
    try { if (typeof localStorage !== 'undefined') localStorage.setItem(STORE_KEY, mode); } catch (e) {}
  }
  // setMode: pure decision. futaAvailable must be true (real FUTA GLB loaded
  // from the device) before futa can be applied. Returns the applied mode.
  function setMode(requested, opts) {
    opts = opts || {};
    var mode = (requested === 'futa' && opts.futaAvailable) ? 'futa' : 'female';
    var reason = (requested === 'futa' && !opts.futaAvailable)
      ? 'futa-not-on-disk' : (mode === 'futa' ? 'futa-loaded' : 'female-default');
    store(mode);
    return { requested: requested, applied: mode, reason: reason,
             physics: PHYSICS, modeInfo: MODES[mode] };
  }
  function current() {
    return { mode: readStored(), physics: PHYSICS, modes: MODES };
  }
  // Clip carry-over rule: only reuse the female REAL clip in futa mode if a
  // measured futa 21-job bone map matches the female map. Otherwise AUTHORED idle.
  function clipFor(mode, futaBoneMapMatches) {
    if (mode === 'female') return { clip: MODES.female.clip, source: 'REAL' };
    if (futaBoneMapMatches === true) return { clip: MODES.female.clip, source: 'REAL (bone map matched)' };
    return { clip: 'AUTHORED idle (breath, blink, gaze, sway)', source: 'AUTHORED' };
  }
  var api = { MODES: MODES, PHYSICS: PHYSICS, STORE_KEY: STORE_KEY,
              getMode: readStored, setMode: setMode, current: current, clipFor: clipFor };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof window !== 'undefined') window.LaezelModes = api;
  // Served-lab registration: same shape as the other labs in lab/lab.js.
  // buildControls renders the panel; buttons call setMode. Futa applies only
  // when window.LaezelModesFutaLoaded is true (set by the device GLB loader
  // after the real FUTA GLB is loaded). Until then it stays on Female.
  if (typeof window !== 'undefined' && window.PhysicsLab) {
    window.PhysicsLab.labs = window.PhysicsLab.labs || {};
    window.PhysicsLab.labs.laezelmodes = {
      title: 'Lae\u2019zel Modes',
      hint: 'Female (default) / Futa switch for Lae\u2019zel',
      buildControls: function (el) {
        var c = current();
        var futa = MODES.futa;
        var status = document.createElement('p');
        function refresh() {
          var cur = current();
          status.textContent = (cur.mode === 'futa')
            ? 'Futa mode is on. Tap Female to switch back.'
            : 'Female mode is on (default). Futa mode switches on only after the real FUTA file is loaded from this device. Futa file status: ' + futa.status + '.';
        }
        var bF = document.createElement('button'); bF.textContent = 'Female';
        var bU = document.createElement('button'); bU.textContent = 'Futa';
        bF.onclick = function () { setMode('female'); refresh(); };
        bU.onclick = function () {
          var r = setMode('futa', { futaAvailable: window.LaezelModesFutaLoaded === true });
          refresh();
          if (r.reason === 'futa-not-on-disk') { try { window.alert('Futa mode is not on this device yet. Female stays on.'); } catch (e) {} }
        };
        el.appendChild(bF); el.appendChild(bU); el.appendChild(status); refresh();
      },
      onPointerDown: function () { return false; }
    };
  }
})();
