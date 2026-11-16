// Gap-fill node tests — no browser, no DOM. Run: node stage/tests/gap-fill.test.cjs
// Proves, in code: (1) tap-select + switch control changes the player
// state, (2) a named building pushes the player out, (3) the switch
// controls exist in the window data a headed check can read.
// Live-browser proof is still owed separately (see phone-proof/).
const V6 = require('../lab/lab-menus-v6-world.js');
let pass = 0, fail = 0;
function check(name, ok, extra = '') {
  if (ok) { pass++; console.log('PASS:', name); }
  else { fail++; console.log('FAIL:', name, extra); }
}

// --- 1. In-world neighbour switch ---------------------------------------
check('switch target exists before any tap', !!V6.switchTargetName(), String(V6.switchTargetName()));
// Simulate a 3D tap on a neighbour: the tap records the neighbour.
V6.world.tappedNeighbour = 'Qhala';
check('tap-select sets switch target to tapped neighbour', V6.switchTargetName() === 'Qhala', String(V6.switchTargetName()));
// Mock the Lab switch (the real lab.js switchCharacter loads a served GLB;
// here the mock stands in for a served file, exactly as the v6 file expects).
const before = { x: V6.world.player.x, z: V6.world.player.z };
globalThis.PhysicsLab = globalThis.PhysicsLab || {};
globalThis.PhysicsLab.switchCharacter = (name, cb) => cb({ ok: true, name });
let switchRes = null;
V6.switchToCharacter('Qhala', (r) => { switchRes = r; });
check('switch callback ok', switchRes && switchRes.ok === true, JSON.stringify(switchRes));
check('player/selected state changes to Qhala', V6.world.selectedCharacter === 'Qhala', String(V6.world.selectedCharacter));
check('player position preserved by switch', V6.world.player.x === before.x && V6.world.player.z === before.z,
  JSON.stringify(V6.world.player));
check('camera blend plan set (no reload)', !!V6.world.flyPlan && V6.world.flyPlan.camera.durationMs === 900,
  JSON.stringify(V6.world.flyPlan && V6.world.flyPlan.camera));
check('lastSwitch records from/to/position', V6.world.lastSwitch && V6.world.lastSwitch.to === 'Qhala' &&
  V6.world.lastSwitch.player.x === before.x, JSON.stringify(V6.world.lastSwitch));
check('relationships untouched by switch (no reset)',
  V6.world.relationships.Qhala.affection === 50 && V6.world.relationships.Qhala.trust === 50,
  JSON.stringify(V6.world.relationships.Qhala));
// No-served-file path: body must NOT change.
globalThis.PhysicsLab.switchCharacter = (name, cb) => cb({ ok: false, reason: 'no-served-file', name });
V6.switchToCharacter('Adri', () => {});
check('no-served-file leaves player unchanged', V6.world.selectedCharacter === 'Qhala', String(V6.world.selectedCharacter));
check('no-served-file recorded', V6.world.lastSwitch && V6.world.lastSwitch.reason === 'no-served-file',
  JSON.stringify(V6.world.lastSwitch));
// Switch controls are present in window data (what a headed check reads).
const chars = V6.windowContent('character').controls;
check('character cards carry a labelled switch action', chars.every((c) => (c.actions || []).includes('Pick')) &&
  V6.GLASS_CSS.includes('v6-switchbar'), 'character actions: ' + JSON.stringify(chars[0].actions));
const rels = V6.windowContent('relationships').controls.filter((c) => c.type === 'relationship-card');
check('relationship cards carry Switch', rels.every((c) => c.actions.includes('Switch')),
  JSON.stringify(rels[0].actions));
check('switch-bar CSS present in v6 file', V6.GLASS_CSS.includes('.v6-switchbar'));

// --- 2. Building push-out -------------------------------------------------
check('BUILDINGS named (House 1, Cafe, Concert Stage, Boxing Ring)',
  V6.BUILDINGS.map((b) => b.name).join('|') === 'House 1|Cafe|Concert Stage|Boxing Ring',
  JSON.stringify(V6.BUILDINGS));
function outsideAll(x, z) {
  return V6.BUILDINGS.every((b) => {
    const cx = Math.max(b.minX, Math.min(x, b.maxX)), cz = Math.max(b.minZ, Math.min(z, b.maxZ));
    const d = Math.hypot(x - cx, z - cz);
    return d >= V6.PLAYER_RADIUS - 1e-9;
  });
}
// Centre of House 1 — the exact case the old circle code did nothing for.
let r = V6.resolveBuildingCollision(-8, -5);
console.log('  House 1 centre: before (-8,-5) -> after (' + r.x.toFixed(2) + ',' + r.z.toFixed(2) + '), building=' + r.building);
check('centre-inside House 1 pushed out, named', r.pushed === true && r.building === 'House 1' && outsideAll(r.x, r.z), JSON.stringify(r));
r = V6.resolveBuildingCollision(8, -5);
console.log('  Cafe centre: before (8,-5) -> after (' + r.x.toFixed(2) + ',' + r.z.toFixed(2) + '), building=' + r.building);
check('centre-inside Cafe pushed out, named', r.pushed === true && r.building === 'Cafe' && outsideAll(r.x, r.z), JSON.stringify(r));
r = V6.resolveBuildingCollision(0, 10);
console.log('  Stage centre: before (0,10) -> after (' + r.x.toFixed(2) + ',' + r.z.toFixed(2) + '), building=' + r.building);
check('centre-inside Concert Stage pushed out, named', r.pushed === true && r.building === 'Concert Stage' && outsideAll(r.x, r.z), JSON.stringify(r));
r = V6.resolveBuildingCollision(0, -10);
console.log('  Ring centre: before (0,-10) -> after (' + r.x.toFixed(2) + ',' + r.z.toFixed(2) + '), building=' + r.building);
check('centre-inside Boxing Ring pushed out, named', r.pushed === true && r.building === 'Boxing Ring' && outsideAll(r.x, r.z), JSON.stringify(r));
// movePlayer path: walk from outside into House 1, in small steps.
V6.world.player.x = -12; V6.world.player.z = -5;
let mv = null;
for (let i = 0; i < 6; i++) mv = V6.movePlayer(1, 0);
console.log('  Walk into House 1: final (' + V6.world.player.x.toFixed(2) + ',' + V6.world.player.z.toFixed(2) + '), building=' + (mv && mv.building));
check('movePlayer into House 1 ends outside it, named', outsideAll(V6.world.player.x, V6.world.player.z) &&
  mv && (mv.building === 'House 1' || mv.building === null) && V6.world.player.x < -8, JSON.stringify(mv));
// A free-space move is untouched.
V6.world.player.x = 0; V6.world.player.z = 3;
mv = V6.movePlayer(1, 0);
check('free-space move not pushed', mv.pushed === false && mv.x === 1 && mv.z === 3, JSON.stringify(mv));

console.log('\n' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
