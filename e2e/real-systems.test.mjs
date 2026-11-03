// Real-systems test — D-pad / poke / About / re-entry / world save / switch / Play bridge.
// Node, no browser. Run from the repo root: node e2e/real-systems.test.mjs
// Two layers, like the chain test:
//  (1) source assertions on the repo files (a placeholder file must FAIL
//      these, so the test is not vacuous);
//  (2) real logic run of the Live World v6 module + the world-save
//      module in Node, with a stub localStorage and a stub Lab
//      switchCharacter, proving movement, poke, persistence, save
//      round-trip, and switch keep-position behaviour.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert';

const read = (p) => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
let pass = 0, fail = 0;
function ok(name, cond) { if (cond) { pass++; console.log('PASS ' + name); } else { fail++; console.log('FAIL ' + name); } }
function has(src, s) { return src.indexOf(s) >= 0; }

const saveSrc = read('../lab/lab-world-save.js');
const v6Src = read('../lab/lab-menus-v6-world.js');
const labSrc = read('../lab/lab.js');
const menuSrc = read('../lab/lab-mainmenu-v2.js');
const indexSrc = read('../index.html');
const swSrc = read('../sw.js');

// --- (1) Source: priority fixes must be present ---
ok('dpad: HUD player position span exists', has(v6Src, 'v6HudPlayer') && has(v6Src, "Player at ' + world.player.x"));
ok('dpad: renderHud refreshes player position, not only clock/money', has(v6Src, "getElementById('v6HudPlayer')"));
ok('dpad: hold-to-move repeats every 150ms', has(v6Src, 'setInterval(step, 150)') && has(v6Src, 'pointerdown'));
ok('dpad: arrow-key handler exists (was missing entirely)', has(v6Src, "'ArrowUp'") && has(v6Src, "'ArrowRight'") && has(v6Src, 'preventDefault'));
ok('dpad: no key handler in old header claim only — keys now wired', has(v6Src, '__v6KeyHandler'));
ok('poke: loaded model is a raycast target (central figure fix)', has(v6Src, 'targets.push(labCtx.model)') && has(v6Src, 'hitModel'));
ok('poke: relationships are live state, not fixed 50/50', has(v6Src, 'world.relationships') && has(v6Src, 'bumpRelationship'));
ok('poke: old fixed card is gone', !has(v6Src, "affection: 50, trust: 50, actions: ['Talk', 'Poke']"));
ok('poke: relationship cards show poke count', has(v6Src, 'Pokes ') && has(v6Src, 'pokeCount: rel.pokeCount'));
ok('about: About link goes to physics-playground-pwa', has(indexSrc, 'href="https://github.com/mhvnsnt/physics-playground-pwa">GitHub repo'));
ok('about: old About link to blend repo is gone', !has(indexSrc, 'href="https://github.com/mhvnsnt/blend-physics-playground">GitHub repo'));
ok('about: Library cards that live in this repo point here', has(indexSrc, 'physics-playground-pwa/tree/main/examples/quaternius') && has(indexSrc, 'physics-playground-pwa/tree/main/docs'));
ok('re-entry: position saved on move and on exit', has(v6Src, 'savePlayerPosition()') && has(v6Src, "localStorage.setItem(PLAYER_POS_KEY"));
ok('re-entry: position restored on enter for same world id', has(v6Src, 'restorePlayerPosition()') && has(v6Src, 'parsed.worldId !== world.worldId'));
ok('save: world-save module uses localStorage slots, never upload', has(saveSrc, 'physiqueLabWorldSaves') && has(saveSrc, 'SLOT_COUNT = 3') && !has(saveSrc, 'fetch('));
ok('save: snapshot stores name + file + player + clock + needs + timestamp', has(saveSrc, 'clockMinutes') && has(saveSrc, 'savedAt') && has(saveSrc, 'mood'));
ok('save: corrupt slot is reported, not shown as empty', has(saveSrc, 'corrupt-save') && has(saveSrc, "reason: 'corrupt-save'"));
ok('save: no-served-file load failure is explicit', has(saveSrc, 'no-served-file') && has(saveSrc, 'load from device'));
ok('save: menu saves screen is real, not the demo placeholder', has(menuSrc, 'pl2-saves-list') && has(menuSrc, 'renderSaves') && !has(menuSrc, 'No saves yet in this demo'));
ok('save: menu Save uses first-empty slot, slots-full is honest', has(menuSrc, 'saveToFirstEmpty') && has(menuSrc, 'slots-full'));
ok('save: v6 pause has a real Save game button', has(v6Src, "'Save game'") && has(v6Src, 'saveGame()'));
ok('save: v6 Saves window is real slots, not fake Save 1/2/3', has(v6Src, "kind: 'saves'") && !has(v6Src, "Save 1: Town Square"));
ok('switch: lab exposes switchCharacter with no-served-file', has(labSrc, 'Lab.switchCharacter = switchCharacter') && has(labSrc, 'no-served-file'));
ok('switch: v6 Pick uses switchToCharacter, not camera-only pick', has(v6Src, 'switchToCharacter(ctl.name') && has(v6Src, 'No served file for '));
ok('play: viewer success auto-enters the world (no second-tap card)', has(menuSrc, 'openLabWorldForPlay(f)') && !has(menuSrc, "f.name + ' loaded — open the Lab world'"));
ok('play: Play failure card has Retry + Back to menu + Load from device', has(menuSrc, 'Could not take ') && has(menuSrc, "'Back to menu'") && has(menuSrc, "'Load from this device'"));
ok('play: device load does not auto-enter a capsule world', has(menuSrc, 'watchDeviceLoad') && has(menuSrc, 'cannot take her into the town yet'));
ok('cache: sw is v50 and precaches the world-save module', has(swSrc, 'physics-playground-v50') && has(swSrc, 'lab/lab-world-save.js'));

// --- (2a) World-save logic, in-memory storage ---
function memStore() {
  const store = {};
  return {
    getItem: (k) => (k in store ? store[k] : null),
    setItem: (k, v) => { store[k] = String(v); },
    removeItem: (k) => { delete store[k]; },
    _raw: store,
  };
}
function loadModule(code, sandbox) {
  sandbox.module = { exports: {} };
  vm.createContext(sandbox);
  vm.runInContext(code, sandbox);
  return sandbox.module.exports;
}
const wsSandbox = { console, window: undefined };
wsSandbox.window = wsSandbox; wsSandbox.globalThis = wsSandbox;
const WS = loadModule(saveSrc, wsSandbox);
assert(WS && typeof WS.saveSlot === 'function', 'world-save api must load');
const store = memStore();
let r = WS.readSlots(store);
ok('save: fresh store reads as three empty slots', r.ok === true && r.slots.length === 3 && r.slots.every((x) => x === null));
const snap = WS.createSnapshot({ character: { name: 'Qhala', file: 'examples/qhala/Qhala.glb' }, player: { x: 100, z: -100 }, clockMinutes: 2000, needs: { hunger: 150, energy: -5, mood: 70 } });
ok('save: snapshot clamps player to +/-21', snap.player.x === 21 && snap.player.z === -21);
ok('save: snapshot clamps needs to 0..100 and wraps clock to one day', snap.needs.hunger === 100 && snap.needs.energy === 0 && snap.clockMinutes === 2000 % 1440 && typeof snap.savedAt === 'string');
r = WS.saveSlot(store, 0, { character: { name: 'Qhala', file: 'examples/qhala/Qhala.glb' }, player: { x: 2, z: 4 }, clockMinutes: 600, needs: { hunger: 60, energy: 80, mood: 70 } });
ok('save: saveSlot writes slot 0', r.ok === true && r.slot === 0 && r.save.character.file === 'examples/qhala/Qhala.glb');
r = WS.loadSlot(store, 0, (f) => (f === 'examples/qhala/Qhala.glb' ? { name: 'Qhala' } : null));
ok('save: loadSlot succeeds when the file resolves', r.ok === true && r.save.player.x === 2);
r = WS.loadSlot(store, 1, null);
ok('save: empty slot reports empty-slot, not a fake save', r.ok === false && r.reason === 'empty-slot');
WS.saveSlot(store, 1, { character: { name: 'Adri', file: null }, player: { x: 0, z: 3 }, clockMinutes: 540, needs: { hunger: 70, energy: 80, mood: 70 } });
r = WS.loadSlot(store, 1, null);
ok('save: null-file slot fails with no-served-file', r.ok === false && r.reason === 'no-served-file');
WS.saveSlot(store, 2, { character: { name: 'Qhala', file: 'examples/qhala/Qhala.glb' }, player: { x: 0, z: 3 }, clockMinutes: 540, needs: { hunger: 70, energy: 80, mood: 70 } });
r = WS.saveToFirstEmpty(store, { character: { name: 'Qhala', file: 'examples/qhala/Qhala.glb' }, player: { x: 0, z: 3 }, clockMinutes: 540, needs: { hunger: 70, energy: 80, mood: 70 } });
ok('save: full slots report slots-full, never silently overwrite', r.ok === false && r.reason === 'slots-full');
r = WS.deleteSlot(store, 2);
ok('save: deleteSlot clears a slot', r.ok === true && WS.readSlots(store).slots[2] === null);
store.setItem('physiqueLabWorldSaves', '{not json');
r = WS.readSlots(store);
ok('save: corrupt JSON reports corrupt-save, not "no saves"', r.ok === false && r.reason === 'corrupt-save');
store.setItem('physiqueLabWorldSaves', JSON.stringify({ version: 1, slots: [{ version: 1, character: { name: 'Qhala', file: 'x' }, player: { x: 0, z: 3 }, clockMinutes: 540, needs: { hunger: 999, energy: 80, mood: 70 }, savedAt: 't' }, null, null] }));
r = WS.readSlots(store);
ok('save: out-of-range stored need reports corrupt-save', r.ok === false && r.reason === 'corrupt-save');

// --- (2b) Live v6 logic: move, poke, persist, save, switch ---
const lsStore = memStore();
const v6Sandbox = { console, window: undefined, localStorage: lsStore };
v6Sandbox.window = v6Sandbox; v6Sandbox.globalThis = v6Sandbox;
// Stub Lab switch: Qhala served, Adri not. This is the seam the
// real lab.js switchCharacter fills in the app.
v6Sandbox.PhysicsLab = {
  models: [{ name: 'Qhala', base: 'examples/qhala/', file: 'Qhala.glb' }],
  servedFileFor: (n) => (n === 'Qhala' ? 'examples/qhala/Qhala.glb' : null),
  switchCharacter: (name, cb) => {
    if (name === 'Qhala') cb({ ok: true, name, file: 'examples/qhala/Qhala.glb' });
    else cb({ ok: false, reason: 'no-served-file', name, message: 'No served file for ' + name + ' — load from device' });
  },
};
// World-save must be visible to v6 as window.PhysiqueLabWorldSave.
v6Sandbox.PhysiqueLabWorldSave = WS;
const v6 = loadModule(v6Src, v6Sandbox);
assert(v6 && typeof v6.movePlayer === 'function', 'v6 api must load');
ok('dpad: movePlayer changes player position', (() => { const m = v6.movePlayer(0, -1); return m.x === 0 && m.z === 2 && v6.world.player.z === 2; })());
ok('dpad: repeated moves accumulate (simulated clicks)', (() => { v6.movePlayer(1, 0); v6.movePlayer(1, 0); return v6.world.player.x === 2; })());
ok('dpad: clamp to +21 still holds', v6.movePlayer(100, 0).x === 21);
v6.movePlayer(-100, 0);
ok('dpad: clamp to -21 still holds', v6.world.player.x === -21);
{
  const sb2 = { console, window: undefined, localStorage: memStore() };
  sb2.window = sb2; sb2.globalThis = sb2; sb2.PhysicsLab = v6Sandbox.PhysicsLab; sb2.PhysiqueLabWorldSave = WS;
  const a2 = loadModule(v6Src, sb2);
  const m = a2.movePlayer(-7, -7);
  const d = Math.sqrt((m.x + 8) * (m.x + 8) + (m.z + 5) * (m.z + 5));
  ok('dpad: building push-out to exactly r2.2 from House 1 (got ' + d.toFixed(3) + ')', Math.abs(d - 2.2) < 0.01);
}
ok('re-entry: move persists player position in session storage', (() => {
  v6.movePlayer(0, 0); // position is now (-21, 2) from clamp tests; move to a clean spot first
  v6.world.player.x = 2; v6.world.player.z = 4; v6.savePlayerPosition();
  v6.world.player.x = 0; v6.world.player.z = 3;
  return v6.restorePlayerPosition() === true && v6.world.player.x === 2 && v6.world.player.z === 4;
})());
const pk1 = v6.pokeFigure('Qhala');
ok('poke: poke Qhala counts and raises Affection/Trust from 50', pk1.ok === true && pk1.pokeCount === 1 && pk1.affection === 55 && pk1.trust === 52);
const pk2 = v6.pokeFigure('Qhala');
ok('poke: second poke raises them again (55->60, 52->54)', pk2.pokeCount === 2 && pk2.affection === 60 && pk2.trust === 54);
ok('poke: unknown figure rejected, not faked', v6.pokeFigure('Nobody Here').ok === false);
ok('poke: relationships window shows live numbers', (() => {
  const c = v6.windowContent('relationships');
  const q = c.controls.find((x) => x.name === 'Qhala');
  return q && q.affection === 60 && q.trust === 54 && q.pokeCount === 2;
})());
// Switch: keep player position, change selected character.
v6.world.player.x = 2; v6.world.player.z = 4;
let switched = null;
v6.switchToCharacter('Qhala', (res) => { switched = res; });
ok('switch: switch to served Qhala succeeds and keeps player at 2,4', switched && switched.ok === true && v6.world.selectedCharacter === 'Qhala' && v6.world.player.x === 2 && v6.world.player.z === 4);
let failedSwitch = null;
v6.switchToCharacter('Adri', (res) => { failedSwitch = res; });
ok('switch: switch to unserved Adri fails plainly and does not swap', failedSwitch && failedSwitch.reason === 'no-served-file' && v6.world.selectedCharacter === 'Qhala');
// Save from the world, then change everything, then apply the save back.
const saved = v6.saveGame();
ok('save: v6 saveGame writes slot 0 for Qhala with served file', saved.ok === true && saved.slot === 0 && saved.save.character.name === 'Qhala' && saved.save.character.file === 'examples/qhala/Qhala.glb');
ok('save: v6 Saves window shows the real slot, not fake items', (() => {
  const c = v6.windowContent('saves');
  const row = c.controls.find((x) => x.type === 'save-row');
  return row && row.character === 'Qhala' && row.slot === 0;
})());
v6.world.player.x = -5; v6.world.player.z = -5; v6.world.clockMinutes = 100; v6.world.needs.hunger = 10;
const applied = v6.applySave(saved.save);
ok('save: applySave restores player, clock, and needs', applied.ok === true && v6.world.player.x === 2 && v6.world.player.z === 4 && v6.world.clockMinutes === saved.save.clockMinutes && v6.world.needs.hunger === saved.save.needs.hunger);
// Load via the world path: change state, load slot 0, expect restore + switch call.
v6.world.player.x = 0; v6.world.player.z = 3;
let loadedRes = null;
v6.loadSave(0, (res) => { loadedRes = res; });
ok('save: v6 loadSave restores the saved world', loadedRes && loadedRes.ok === true && v6.world.player.x === 2 && v6.world.player.z === 4);

console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
