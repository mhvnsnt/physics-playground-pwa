// Menus v4 node tests — no DOM, no browser. Run: node lab/menus-v4.test.mjs
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

function load(path) {
  const code = readFileSync(new URL(path, import.meta.url), 'utf8');
  const sandbox = { window: {}, console, requestAnimationFrame: undefined };
  sandbox.window = sandbox; sandbox.globalThis = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(code + '\nthis.__api = (typeof PhysicsLabMenusV4 !== "undefined" ? PhysicsLabMenusV4 : PhysicsLabMenusV4Life);', sandbox);
  return sandbox.__api;
}
const V4 = load('./lab-menus-v4-world.js');
const Life = load('./lab-menus-v4-life.js');

let pass = 0, fail = 0;
function check(name, ok, extra = '') {
  if (ok) { pass++; } else { fail++; console.log('FAIL:', name, extra); }
}

// 1. Window rule: never fullscreen, bounded sizes.
check('window rule never fullscreen', V4.WINDOW_RULE.neverFullscreen === true);
check('window max 86x78', V4.WINDOW_RULE.maxWidthPct === 86 && V4.WINDOW_RULE.maxHeightPct === 78);
const mx = V4.windowMaxPx(390, 844);
check('phone 390x844 window max 335x658', mx.width === 335 && mx.height === 658, JSON.stringify(mx));
check('touch target >=44', V4.WINDOW_RULE.minTouchPx >= 44);
check('all windows listed, >=25', V4.WINDOWS.length >= 25, String(V4.WINDOWS.length));
check('no window is a full screen', V4.WINDOWS.every(w => w.layer !== 'fullscreen'));
check('every window has wired flag stated', V4.WINDOWS.every(w => typeof w.wired === 'boolean' && w.handoff));

// 2. Live world always on, ticks from boot, before any pick.
check('world running at boot', V4.world.running === true && V4.world.alwaysOn === true);
check('world has no pick at boot', V4.world.selectedCharacter === null);
V4.world.tick(60);
check('world clock advances', V4.world.clockMinutes > 9 * 60);
check('world npcs breathe', V4.world.npcs.every(n => n.breathPhase >= 0));

// 3. GTA bounce: same world, same model, no black, no reload.
const plan = V4.pickCharacter('Adri');
check('pick Adri ok', plan.ok === true);
check('pick keeps world', plan.keepsWorld === true && plan.worldId === V4.world.worldId);
check('pick keeps model', plan.keepsModel === true);
check('pick no black/reload', plan.blackScreen === false && plan.reload === false);
check('pick fly 900ms easeInOutCubic', plan.camera.durationMs === 900 && plan.camera.easing === 'easeInOutCubic');
const q = V4.flyStep(plan, 0.25);
const linX = plan.camera.from.x + (plan.camera.to.x - plan.camera.from.x) * 0.25;
check('fly at 0.25 is eased-in (below linear)', q.x < linX, JSON.stringify(q));
check('fly ends at character', V4.flyStep(plan, 1).done === true && V4.flyStep(plan, 1).target === 'Adri');
check('unknown character not invented', V4.pickCharacter('Nobody Here').ok === false);
check('favorites order first three', V4.FAVORITES[0] === 'Adri' && V4.FAVORITES[1] === 'Kiriko' && V4.FAVORITES[2] === 'Qhala');

// 4. Camera modes — Invisible God is distinct, invisible, not a character.
const god = V4.setCameraMode('invisibleGod');
check('invisible god sets', god.ok === true);
check('god is not a character', V4.CAMERA_MODES.invisibleGod.isCharacter === false);
check('god is invisible', V4.CAMERA_MODES.invisibleGod.visibleAvatar === false && V4.CAMERA_MODES.invisibleGod.visibleCharacter === false && V4.CAMERA_MODES.invisibleGod.canBeSeen === false);
check('god free camera + direct', V4.CAMERA_MODES.invisibleGod.freeCamera === true && V4.CAMERA_MODES.invisibleGod.canDirectCharacters === true);
const fp = V4.setCameraMode('firstPerson');
check('first person is a character view', fp.ok === true && V4.CAMERA_MODES.firstPerson.isCharacter === true);
check('god != first person', V4.CAMERA_MODES.invisibleGod.isCharacter !== V4.CAMERA_MODES.firstPerson.isCharacter);
const ls = V4.setCameraMode('lifeSim');
check('lifeSim mode sets', ls.ok === true);
const vr = V4.setCameraMode('vrFuture');
check('VR not faked working', vr.ok === false && vr.working === false);
check('unknown camera mode rejected', V4.setCameraMode('nope').ok === false);

// 5. Consent / stop always on top.
check('consent bar always on top', V4.consent.barAlwaysOnTop === true);
check('stop ends scene at once', V4.consent.stopEndsSceneAtOnce === true);

// 6. Life-sim windows: needs, schedule, relationships, adult stop.
const ch = Life.newCharacter('Adri');
check('life needs 0-100', Life.NEEDS.every(k => ch.needs[k] === 70));
Life.tickHour(ch, 8);
check('schedule moves lot at hour 8', ch.lot === 'cafe', ch.lot);
Life.doActivity(ch, 'Eat');
check('eat restores hunger', ch.needs.hunger > 64);
const rel = Life.relate(ch, 'Kiriko', 60);
check('relationship stage close at 60', rel.stage === 'close', rel.stage);
Life.adultSetConsent(ch, true);
check('adult consent on', ch.adult.consentOn === true);
Life.adultStop(ch);
check('adult stop zeroes + ends', ch.adult.stopped === true && ch.adult.intensity === 0 && ch.adult.consentOn === false);
check('vehicles held', Life.vehiclesHeld === true);
check('lots have no fake file claim', Life.LOTS.every(l => typeof l.hasFile === 'boolean') && Life.LOTS.some(l => l.hasFile === false));


// 7. v4 upgrade: lots have coordinates, NPCs move, 3D town + cameras.
check('world lots have coords', V4.WORLD_LOTS.length === 7 && V4.WORLD_LOTS.every(l => typeof l.x === 'number' && typeof l.z === 'number'));
check('lot lookup town-square', V4.lotById('town-square').x === 0 && V4.lotById('town-square').z === 0);
const walker = V4.world.npcs.find(n => n.walking);
const wx0 = walker.x, wz0 = walker.z;
V4.world.tick(30);
check('walking NPC moves toward target lot', walker.x !== wx0 || walker.z !== wz0, JSON.stringify({x: walker.x, z: walker.z}));
V4.pickCharacter('Adri');
check('fly plan stored on world', V4.world.flyPlan && V4.world.flyPlan.character === 'Adri');
check('life lots match world lots', Life.LOTS.every(l => V4.lotById(l.id).x === l.x && V4.lotById(l.id).z === l.z));
const worldSrc = readFileSync(new URL('./lab-menus-v4-world.js', import.meta.url), 'utf8');
check('lab has enter/update/exit for real 3D town', worldSrc.includes('enter: function (ctx)') && worldSrc.includes('update: function (dt)') && worldSrc.includes('exit: function (ctx)'));
check('lab builds town group on canvas', worldSrc.includes('buildTown') && worldSrc.includes('SphereGeometry'));
check('first-person disables orbit controls in code', worldSrc.includes("mode === 'firstPerson'") && worldSrc.includes('controls.enabled = false'));
check('invisible god is distinct in code', worldSrc.includes("mode === 'invisibleGod'"));

console.log(`Menus v4 tests: ${pass} passed, ${fail} failed`);
if (fail) process.exit(1);
