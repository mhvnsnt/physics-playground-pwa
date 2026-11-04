// Perf patch v45 checks — run: node perf.test.mjs (from the stage folder).
// These check the STAGED files only. They do not prove the live site is
// fast; the parent must push, re-measure the served site, and record a
// headed-browser video before anyone claims "fast" or "optimized".
import { readFileSync } from 'node:fs';
let fails = 0;
function check(name, ok, detail) {
  console.log((ok ? 'PASS' : 'FAIL') + ' ' + name + (detail ? ' — ' + detail : ''));
  if (!ok) fails++;
}
const index = readFileSync('index.html', 'utf8');
const sw = readFileSync('sw.js', 'utf8');
const mv = readFileSync('model-viewer.js', 'utf8');
const boot = readFileSync('lab/lab-perf-boot.js', 'utf8');
const bootScripts = [...index.matchAll(/<script defer src="([^"]+)"/g)].map((m) => m[1]);
check('boot scripts <= 20', bootScripts.length <= 20, bootScripts.length + ' boot scripts');
check('perf-boot loads first in head', index.indexOf('lab-perf-boot.js') < index.indexOf('vendor/three/three.min.js'), '');
check('boot shell present', index.includes('plBootShell'), '');
check('no auto-load of first model', !mv.includes('if (MODELS.length) selectModel(0);'), '');
check('bright canvas background', mv.includes('0xdfe8f2'), '');
check('HDRI deferred', mv.includes("setTimeout(function () {\n      ModelPrep.envHDRI"), '');
check('viewer ready flag', mv.includes('__viewerReady'), '');
check('SW cache is v45', sw.includes('physics-playground-v45'), '');
const shell = sw.match(/const SHELL = \[([\s\S]*?)\];/)[1];
const shellFiles = shell.match(/'[^']+'/g) || [];
check('SW shell <= 40 files', shellFiles.length <= 40, shellFiles.length + ' files');
check('SW never precaches .glb', !shellFiles.some((f) => f.includes('.glb')), '');
check('SW install is per-file, not addAll', !sw.includes('c.addAll') && sw.includes('c.add'), '');
check('PerfLoad groups include lab-menus/physics/face', boot.includes("'lab-menus'") && boot.includes("'physics'") && boot.includes("'face'"), '');
check('error panel + WebGL probe in perf-boot', boot.includes('__perfError') && boot.includes('__perfWebGL'), '');
check('menus v3/v4 NOT in boot scripts', !bootScripts.some((s) => s.includes('menus-v3') || s.includes('menus-v4')), '');
console.log(fails === 0 ? 'ALL PASS' : fails + ' FAILURES');
process.exit(fails ? 1 : 0);
