/* Physique Lab — Mobile GLB Check (served lab).
 * Plain words: check a model file you pick yourself, before a phone
 * tries to load it. Is it really a GLB? Does it need Draco or Meshopt?
 * How many clips does it list? Is it over the phone budget?
 * This is a CHECK only — it does not load the file into the scene.
 * Why it matters: the friend's files used an old Three.js loader
 * (0.128 / 0.134) with Draco only and no Meshopt, so a modern Meshopt
 * file would fail on a phone with a blank screen. If this check says
 * Meshopt is needed, the app must set up MeshoptDecoder first.
 * This lab does not claim the pointer, so the camera keeps working.
 * Files stay on your device; nothing is uploaded by this lab.
 */
(function () {
  'use strict';
  function inspectGLB(arrayBuffer) {
    if (!arrayBuffer || arrayBuffer.byteLength < 20) return { ok: false, reason: 'File is too small to be a GLB.' };
    var view = new DataView(arrayBuffer);
    var magic = String.fromCharCode(view.getUint8(0), view.getUint8(1), view.getUint8(2), view.getUint8(3));
    if (magic !== 'glTF') return { ok: false, reason: 'Not a GLB file (magic is not glTF).' };
    var chunkLength = view.getUint32(12, true);
    var chunkType = view.getUint32(16, true);
    if (chunkType !== 0x4E4F534A) return { ok: false, reason: 'First GLB chunk is not JSON.' };
    var json;
    try { json = JSON.parse(new TextDecoder('utf-8').decode(new Uint8Array(arrayBuffer, 20, chunkLength))); }
    catch (e) { return { ok: false, reason: 'GLB JSON chunk is not valid JSON.' }; }
    var used = json.extensionsUsed || [];
    var warnings = [];
    if (used.indexOf('KHR_draco_mesh_compression') !== -1) warnings.push('Needs a Draco decoder set up before loading.');
    if (used.indexOf('EXT_meshopt_compression') !== -1) warnings.push('Needs a Meshopt decoder set up before loading (MeshoptDecoder). A loader without it will fail silently.');
    if (arrayBuffer.byteLength > 50 * 1024 * 1024) warnings.push('File is over 50 MB — heavy for a phone, use a smaller phone version.');
    return { ok: true, version: view.getUint32(4, true), extensionsUsed: used, animationCount: (json.animations || []).length, warnings: warnings };
  }
  if (typeof window !== 'undefined' && window.PhysicsLab) {
    var Lab = window.PhysicsLab;
    Lab.labs = Lab.labs || {};
    Lab.labs.glbimport = {
      title: 'Mobile GLB Check',
      hint: 'Pick a GLB you own, on your device, and check it before a phone loads it. Check only — it does not load into the scene.',
      enter: function () {},
      exit: function () {},
      update: function () {},
      onPointerDown: function () { return false; }, // camera keeps the pointer
      buildControls: function (el) {
        if (Lab.ui && Lab.ui.note) Lab.ui.note(el, 'Pick a GLB file on your device. This lab only reads its header and lists what it needs — Draco, Meshopt, clips, size. It does not upload the file and does not load it into the scene. Phone budget: hero model under 50,000 triangles, textures 1K (checked after a real load, not by this header check).');
        if (typeof document !== 'undefined') {
          var input = document.createElement('input'); input.type = 'file'; input.accept = '.glb'; el.appendChild(input);
          var out = document.createElement('p'); out.className = 'lab-note'; el.appendChild(out);
          input.addEventListener('change', function () {
            var f = input.files && input.files[0]; if (!f) return;
            out.textContent = 'Reading ' + f.name + ' (' + f.size + ' bytes)…';
            var reader = new FileReader();
            reader.onload = function () {
              var r = inspectGLB(reader.result);
              if (!r.ok) { out.textContent = 'Check failed: ' + r.reason; return; }
              out.textContent = 'OK — GLB v' + r.version + ', clips: ' + r.animationCount + ', extensions: ' + (r.extensionsUsed.join(', ') || 'none') + '. ' + (r.warnings.join(' ') || 'No decoder warnings.');
            };
            reader.onerror = function () { out.textContent = 'Could not read that file.'; };
            reader.readAsArrayBuffer(f);
          });
        }
      },
      _inspectGLB: inspectGLB
    };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { inspectGLB: inspectGLB };
})();
