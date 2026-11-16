// glTF tools wiring: header check + command builders. The real shrink/validate
// tools are glTF-Transform, gltfpack (meshoptimizer) and the Khronos validator.
// This file does NOT pretend to run them when they are missing: it builds the
// exact command, and the header check below is real and testable in Node.
'use strict';
function checkGlbHeader(buf) {
  const b = Buffer.isBuffer(buf) ? buf : Buffer.from(buf || []);
  if (b.length < 12) return { ok: false, error: 'too short for a GLB header' };
  const magic = b.toString('ascii', 0, 4);
  const version = b.readUInt32LE(4);
  const length = b.readUInt32LE(8);
  if (magic !== 'glTF') return { ok: false, error: 'magic is not glTF: ' + magic };
  if (version !== 2) return { ok: false, error: 'GLB version is not 2: ' + version };
  return { ok: true, version, declaredLength: length, actualLength: b.length, lengthMatches: length === b.length };
}
function shrinkCommand(input, output, opts) {
  const o = opts || {};
  let cmd = `gltfpack -i ${input} -o ${output} -cc -kn`;
  if (o.simplify) cmd += ` -si ${o.simplify}`;
  return cmd;
}
function validateCommands(input) {
  return [`gltf-transform validate ${input}`, `gltf-transform inspect ${input}`];
}
function loaderNote() {
  return 'Phone loader MUST set MeshoptDecoder for -cc files and KTX2Loader for -tc files, or a valid file will fail to load. See tools/tools-wiring.md rows 6-8.';
}
module.exports = { checkGlbHeader, shrinkCommand, validateCommands, loaderNote };
