'use strict';
/**
 * shrink-glbs.js — shrink a phone GLB with the local gltfpack binary.
 * Usage: node shrink-glbs.js <in.glb> <out.glb> [extra gltfpack flags...]
 * Default flags: -cc -kn  (Meshopt compression, keep node names).
 * The gltfpack binary lives next to this file (gltfpack, version 1.3,
 * already in this folder). Nothing is downloaded by this script.
 * After shrinking, ALWAYS re-validate the output (gltf-transform validate)
 * and re-open it on a phone before shipping it — a smaller file that does
 * not load is not a win.
 */
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

function shrink(input, output, extraFlags = ['-cc', '-kn']) {
  const bin = path.join(__dirname, 'gltfpack');
  if (!fs.existsSync(bin)) throw new Error(`gltfpack binary not found at ${bin}`);
  if (!fs.existsSync(input)) throw new Error(`Input not found: ${input}`);
  const before = fs.statSync(input).size;
  const r = spawnSync(bin, ['-i', input, '-o', output, ...extraFlags], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error(`gltfpack failed: ${(r.stderr || r.stdout || '').slice(0, 500)}`);
  const after = fs.statSync(output).size;
  return { input, output, flags: extraFlags, before, after, saved: before - after, pct: ((1 - after / before) * 100).toFixed(1) };
}

if (require.main === module) {
  const [input, output, ...flags] = process.argv.slice(2);
  if (!input || !output) { console.error('Usage: node shrink-glbs.js <in.glb> <out.glb> [flags]'); process.exit(2); }
  console.log(JSON.stringify(shrink(input, output, flags.length ? flags : undefined), null, 1));
}
module.exports = { shrink };
