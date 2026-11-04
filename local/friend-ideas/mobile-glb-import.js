/* Physique Lab — Mobile GLB import check (safe module, original code).
 * Plain words: before a phone tries to load a model file, check the
 * file itself: is it really a GLB, how big is it, does it need Draco
 * or Meshopt to open, and is it over the phone budget? If it needs a
 * decoder the app has not set up, say so plainly instead of showing
 * a blank screen. The friend's files used an old Three.js loader
 * (0.128 / 0.134) with Draco only and no Meshopt — that is the main
 * reason a modern Meshopt file would fail on a phone. This module
 * does not load Three.js; it only reads the GLB header and its
 * JSON chunk, so it can run in tests.
 * Phone budget used here (same as the project): hero model under
 * 50,000 triangles, textures 1K. Those are checked by the caller
 * once Three.js has loaded the scene; this module checks size and
 * extensions, which are known before loading.
 * GLB layout: 12-byte header ('glTF', version, length), then chunks.
 * Chunk 0 must be JSON (type 0x4E4F534A). Extensions live in
 * json.extensionsUsed / json.extensionsRequired.
 */
(function (root) {
  'use strict';
  function inspectGLB(arrayBuffer) {
    if (!arrayBuffer || arrayBuffer.byteLength < 20) {
      return { ok: false, reason: 'File is too small to be a GLB.' };
    }
    var view = new DataView(arrayBuffer);
    var magic = String.fromCharCode(view.getUint8(0), view.getUint8(1), view.getUint8(2), view.getUint8(3));
    if (magic !== 'glTF') return { ok: false, reason: 'Not a GLB file (magic is not glTF).' };
    var version = view.getUint32(4, true);
    var totalLength = view.getUint32(8, true);
    var chunkLength = view.getUint32(12, true);
    var chunkType = view.getUint32(16, true);
    if (chunkType !== 0x4E4F534A) return { ok: false, reason: 'First GLB chunk is not JSON.' };
    var jsonText = '';
    try {
      var bytes = new Uint8Array(arrayBuffer, 20, chunkLength);
      jsonText = new TextDecoder('utf-8').decode(bytes);
    } catch (e) { return { ok: false, reason: 'Could not read the GLB JSON chunk.' }; }
    var json;
    try { json = JSON.parse(jsonText); } catch (e) { return { ok: false, reason: 'GLB JSON chunk is not valid JSON.' }; }
    var used = json.extensionsUsed || [];
    var required = json.extensionsRequired || [];
    var needsDraco = used.indexOf('KHR_draco_mesh_compression') !== -1;
    var needsMeshopt = used.indexOf('EXT_meshopt_compression') !== -1;
    var warnings = [];
    if (needsDraco) warnings.push('Needs a Draco decoder set up before loading.');
    if (needsMeshopt) warnings.push('Needs a Meshopt decoder set up before loading (MeshoptDecoder). A loader without it will fail silently.');
    if (arrayBuffer.byteLength > 50 * 1024 * 1024) warnings.push('File is over 50 MB — heavy for a phone, use a smaller phone version.');
    return {
      ok: true, version: version, totalLength: totalLength,
      extensionsUsed: used, extensionsRequired: required,
      needsDraco: needsDraco, needsMeshopt: needsMeshopt,
      animationCount: (json.animations || []).length,
      warnings: warnings
    };
  }
  var api = { inspectGLB: inspectGLB };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PhysiqueFriendIdeas = root.PhysiqueFriendIdeas || {};
  root.PhysiqueFriendIdeas.glb = api;
})(typeof window !== 'undefined' ? window : globalThis);
