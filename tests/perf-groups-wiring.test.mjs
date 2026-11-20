// Perf-group wiring checks — the lazy-load groups' live-build wiring
// (lab/lab-perf-boot.js). Run from the repo root:
//   node tests/perf-groups-wiring.test.mjs
// Proves: (1) the Lab tab click loads every lab group (anatomy,
// scaling, extras, menus-legacy included); (2) the physics group
// loads both THREE loaders (FBX + RGBE); (3) the boot menu script
// is NOT in the extras group (it loads at boot and has no
// double-load guard); (4) loadScript dedups by src so a file in
// two groups executes once; (5) the Models viewer waits for
// FBXLoader through PerfLoad instead of assuming the Lab tab
// already loaded it; (6) menusv4 joins the picker order;
// (7) every file the groups name exists on disk (in a full
// checkout; sparse checkouts skip files whose top dir is absent).
// (8) no grouped file uses top-level module syntax — PerfLoad loads
// every group file as a plain <script>, where `export`/`import`
// is a syntax error that pops the load-error panel over the Lab
// tab (2026-11-19: lab-life-systems.js + tween-18.0.0.js).
// (9) enterLab only calls a lab's enter hook when it exists —
// panel-only labs (the 8 scaling labs + 5 more) define no enter
// function, and an unguarded call threw a TypeError that popped a
// "Lab failed to start" toast over a lab that had opened fine.
import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');

let fails = 0;
function check(name, ok, detail) {
  console.log((ok ? 'PASS' : 'FAIL') + ' ' + name + (detail ? ' — ' + detail : ''));
  if (!ok) fails++;
}

const boot = readFileSync(join(root, 'lab', 'lab-perf-boot.js'), 'utf8');
const labJs = readFileSync(join(root, 'lab', 'lab.js'), 'utf8');
const viewer = readFileSync(join(root, 'model-viewer.js'), 'utf8');

/* --- 1. Lab tab loads every lab group --- */
['lab-menus', 'physics', 'biology', 'capture', 'face', 'anatomy', 'scaling', 'extras', 'menus-legacy'].forEach(function (g) {
  check("perf-boot: Lab tab loads '" + g + "' group", boot.includes("loadGroup('" + g + "')"));
});

/* --- 2. physics group carries both THREE loaders --- */
check('perf-boot: physics group loads FBXLoader', boot.includes("'vendor/three/FBXLoader.js'"));
check('perf-boot: physics group loads RGBELoader', boot.includes("'vendor/three/RGBELoader.js'"));

/* --- 3. boot menu stays out of extras --- */
// Strip the block comment (it names the boot script to explain why
// it is excluded) before checking the actual list entries.
const extras = ((boot.match(/'extras': \[([\s\S]*?)\]/) || [])[1] || '').replace(/\/\*[\s\S]*?\*\//g, '');
check('perf-boot: extras group excludes the boot menu script', !extras.includes('lab-mainmenu-v2.js'));
check('perf-boot: extras group still loads the lab files',
  extras.includes('lab/lab-collection.js') && extras.includes('lab/lab-save.js') && extras.includes('lab/lab-livemenu.js'));

/* --- 4. loadScript dedups by src --- */
check('perf-boot: loadScript dedups by src', boot.includes('loadedScripts[src]'));

/* --- 5. Models viewer ensures FBXLoader through PerfLoad --- */
check('perf-boot: ensureFBXLoader exposed', boot.includes('ensureFBXLoader: ensureFBXLoader'));
check('model-viewer: FBX path waits for PerfLoad.ensureFBXLoader', viewer.includes('PerfLoad.ensureFBXLoader'));

/* --- 6. menusv4 joins the picker order --- */
check("lab.js: menusv4 in picker order", labJs.includes("'menusv5', 'menusv4'"));

/* --- 7. every grouped file exists on disk --- */
// Read the GROUPS literal only, with block comments stripped (the
// HELD studio-card line names a file that intentionally does not
// exist on disk, and the extras comment names the boot script).
const groupsSrc = ((boot.match(/var GROUPS = \{([\s\S]*?)\n  \};/) || [])[1] || '').replace(/\/\*[\s\S]*?\*\//g, '');
const groupFiles = [...new Set([...groupsSrc.matchAll(/'((?:lab|vendor)\/[^']+\.js)'/g)].map((m) => m[1]))];
check('perf-boot: GROUPS literal parsed (' + groupFiles.length + ' files)', groupFiles.length > 40, groupFiles.length + ' files');
const missing = [];
const skipped = [];
groupFiles.forEach(function (f) {
  const top = f.split('/')[0];
  if (!existsSync(join(root, top))) { skipped.push(f); return; }
  if (!existsSync(join(root, f))) missing.push(f);
});
check('perf-boot: every grouped file exists on disk', missing.length === 0,
  missing.length ? ('missing: ' + missing.join(', ')) : (skipped.length ? ('skipped ' + skipped.length + ' (sparse checkout)') : 'all present'));

/* --- 8. no grouped file uses top-level module syntax --- */
// PerfLoad loads group files as classic <script> tags. A top-level
// `export` or `import ... from` in any of them is a SyntaxError at
// parse time: the file never runs AND the error panel pops over the
// Lab tab, blocking every tap under it. (2026-11-19: two extras
// files did exactly that.) A line starting with `export`/`import`
// plus a module keyword is the tripwire; the words inside comments
// or strings do not match because they never start the line.
const moduleSyntax = [];
groupFiles.forEach(function (f) {
  if (!existsSync(join(root, f))) return;
  const lines = readFileSync(join(root, f), 'utf8').split('\n');
  lines.forEach(function (ln, i) {
    if (/^\s*export\s+(\{|\*|default|class|function|const|let|var|async)/.test(ln) ||
        /^\s*import\s+[^'"]+from\s+['"]/.test(ln)) {
      moduleSyntax.push(f + ':' + (i + 1));
    }
  });
});
check('perf-boot: no grouped file uses top-level module syntax', moduleSyntax.length === 0,
  moduleSyntax.length ? ('module syntax in: ' + moduleSyntax.join(', ')) : 'all classic scripts');

/* --- 9. enterLab guards the optional enter hook --- */
// enterLab calls lab.enter(ctx) for the lab being opened. Panel-only
// labs have no enter function, so the call must be guarded —
// otherwise every panel-only lab throws a TypeError and shows a
// "Lab failed to start" toast over a lab that opened fine.
check('lab.js: enterLab guards the optional enter hook',
  labJs.includes('if (lab.enter)') && labJs.includes("labToast('Lab failed to start')"));

console.log(fails ? '\n' + fails + ' FAILURES' : '\nALL PERF-GROUP WIRING CHECKS PASSED');
process.exit(fails ? 1 : 0);
