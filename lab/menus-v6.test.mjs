// Menus v6 node tests — no browser. Run: node lab/menus-v6.test.mjs
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

function load(path) {
  const code = readFileSync(new URL(path, import.meta.url), 'utf8');
  const sandbox = { console };
  sandbox.window = sandbox; sandbox.globalThis = sandbox;
  class Obj {
    constructor() { this.children = []; this.position = { x: 0, y: 0, z: 0, set(x, y, z) { this.x = x; this.y = y; this.z = z; } }; this.rotation = { x: 0, y: 0, z: 0 }; this.scale = { x: 1, y: 1, z: 1, set(x, y, z) { this.x = x; this.y = y; this.z = z; } }; this.userData = {}; }
    add(c) { this.children.push(c); return this; }
    remove(c) { this.children = this.children.filter((x) => x !== c); }
  }
  class Geo { constructor() {} }
  class Mat { constructor(o) { this.color = o && o.color; } }
  sandbox.THREE = {
    Group: Obj, Mesh: class extends Obj { constructor(g, m) { super(); this.geometry = g; this.material = m; } },
    BoxGeometry: Geo, PlaneGeometry: Geo, CylinderGeometry: Geo, SphereGeometry: Geo, ConeGeometry: Geo,
    MeshStandardMaterial: Mat, Color: class { constructor(c) { this.color = c; } },
    HemisphereLight: class extends Obj {}, DirectionalLight: class extends Obj {},
  };
  const byId = {};
  function el(tag) {
    const e = { tag, children: [], className: '', textContent: '', innerHTML: '', style: {},
      appendChild(c) { this.children.push(c); if (c.id) byId[c.id] = c; c.children.forEach((k) => { if (k.id) byId[k.id] = k; }); return c; },
      addEventListener() {}, setAttribute() {}, querySelector() { return null; } };
    let _id = '';
    Object.defineProperty(e, 'id', { get: () => _id, set: (v) => { _id = v; if (v) byId[v] = e; } });
    return e;
  }
  sandbox.document = { createElement: el, getElementById: (id) => byId[id] || null };
  sandbox.localStorage = { _s: {}, getItem(k) { return this._s[k] || null; }, setItem(k, v) { this._s[k] = v; } };
  vm.createContext(sandbox);
  vm.runInContext(code + '\nthis.__api = PhysicsLabMenusV6; this.__labs = PhysicsLab.labs;', sandbox);
  return { sandbox, code };
}
const { sandbox: S, code } = load('./lab-menus-v6-world.js');
const V6 = S.__api;
let pass = 0, fail = 0;
function check(name, ok, extra = '') { if (ok) pass++; else { fail++; console.log('FAIL:', name, extra); } }

// 1. No emoji anywhere in the file (emoji placeholders are banned).
check('no emoji in v6 file', !/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u.test(code));
// 2. Icons present for every window, plus text labels (icon + text, not icon alone).
check('27 windows', V6.WINDOWS.length === 27, String(V6.WINDOWS.length));
check('every window has icon + kind + pattern + measured', V6.WINDOWS.every((w) => w.icon && w.kind && w.pattern && w.measured && w.layer));
check('icons dictionary has 20+ icons', Object.keys(V6.ICONS).length >= 20, String(Object.keys(V6.ICONS).length));
check('icon() returns an svg', V6.icon('play').includes('<svg') && V6.icon('settings').includes('<svg'));
// 3. Every window has at least one real control (never only a handoff card).
for (const w of V6.WINDOWS) {
  const c = V6.windowContent(w.id);
  check('window ' + w.id + ' has real controls', c.ok && c.controls.length >= 1, JSON.stringify(c.controls).slice(0, 80));
}
check('character cards default to No model yet', V6.windowContent('character').controls.every((c) => c.statusText === 'No model yet'));
V6.setModelLoaded('Adri', true);
const adriCard = V6.windowContent('character').controls.find((c) => c.name === 'Adri');
check('loaded model card says Live 3D ready', !!adriCard && adriCard.statusText === 'Live 3D ready');
V6.setModelLoaded('Adri', false);
// 4. Toggles and sliders actually change state.
const t0 = V6.SETTINGS.hudClock;
check('toggle flips', V6.toggleSetting('hudClock').value === !t0);
V6.toggleSetting('hudClock');
check('toggle unknown rejected', V6.toggleSetting('nope').ok === false);
check('physics slider sets number', V6.setSlider('physics', 'stiffness', 70).value === 70);
check('maker slider sets number', V6.setSlider('maker', 'height', 60).value === 60);
// 5. World ticks, NPC schedules (walk then dwell), player moves and is blocked by buildings.
const f0 = V6.world.frameCount;
V6.world.tick(1); V6.world.tick(1);
check('frames increase', V6.world.frameCount === f0 + 2);
let sawDwell = false;
for (let i = 0; i < 200; i++) { V6.world.tick(5); if (V6.world.npcs.some((n) => n.state === 'dwell')) { sawDwell = true; break; } }
check('npcs dwell at lots (schedule)', sawDwell);
const p0 = { x: V6.world.player.x, z: V6.world.player.z };
const mv = V6.movePlayer(1, 0);
check('player moves', mv.x !== p0.x || mv.z !== p0.z);
V6.world.player.x = -8; V6.world.player.z = -3;
V6.movePlayer(0, 0.5);
check('player pushed out of House 1 obstacle', Math.hypot(V6.world.player.x + 8, V6.world.player.z + 5) >= 2.2 - 0.01, V6.world.player.x + ',' + V6.world.player.z);
V6.world.player.x = 0; V6.world.player.z = 3;
V6.movePlayer(100, 0);
check('player clamped to ground bounds', V6.world.player.x <= 21);
// 6. Poke, needs actions, quests.
check('poke player counts', V6.pokeFigure('player').pokeCount >= 1);
const qBefore = V6.world.quests[0].complete;
V6.goToLot('park'); V6.goToLot('beach'); V6.goToLot('town-square');
check('visit quest completes on visiting lots', V6.world.quests[0].complete === true, String(qBefore));
check('eat raises hunger', V6.doAction('eat').needs.hunger > 0);
check('unknown action rejected', V6.doAction('nope').ok === false);
// 7. Camera modes: god vs first-person distinct, VR never faked, GTA bounce same world.
check('god mode ok', V6.setCameraMode('invisibleGod').ok === true);
check('first-person ok', V6.setCameraMode('firstPerson').ok === true);
const vr = V6.setCameraMode('vrFuture');
check('vr returns not-working, never faked', vr.ok === false && vr.reason === 'vr-not-working-yet');
const plan = V6.pickCharacter('Adri');
check('pick keeps world/model, no black/reload', plan.ok && plan.keepsWorld && plan.keepsModel && !plan.blackScreen && !plan.reload);
check('fly 900ms easeInOutCubic', plan.camera.durationMs === 900 && plan.camera.easing === 'easeInOutCubic');
check('fly ends at character', V6.flyStep(plan, 1).done === true);
check('goToLot keeps world, no black', V6.goToLot('cafe').blackScreen === false);
// 8. Render state: loading by default, ready after enter, webgl failure is a readable state, not a black blank.
check('render starts loading', ['loading', 'ready'].includes(V6.world.renderState.state));
V6.setRenderState('webgl-unavailable', 'test renderer failure');
check('webgl failure state is readable', V6.world.renderState.state === 'webgl-unavailable' && V6.world.renderState.error === 'test renderer failure');
V6.setRenderState('ready');
check('render ready', V6.world.renderState.state === 'ready');
// 9. Lab registration + mount single window.
check('lab menusv6 registered', !!S.__labs.menusv6 && S.__labs.menusv6.title === 'Live World v6');
const host = S.document.createElement('div');
const mounted = V6.mount(host);
check('mount ok, single window', mounted.ok === true && mounted.singleActiveWindow === true);
const opened = V6.openWindow('settings');
check('open settings has toggles', opened.ok && opened.controlCount >= 5, String(opened.controlCount));
const opened2 = V6.openWindow('town');
check('second window replaces first (still 1)', opened2.openWindowCount === 1);
check('close keeps world playing', V6.closeWindow().worldStillPlaying === true);
// 10. Glass rules kept from v5.
check('glass blur 16 saturate 160', V6.GLASS.blurPx === 16 && V6.GLASS.saturatePct === 160);
check('touch 48, gap 8, left rail ~26%', V6.WINDOW_RULE.minTouchPx === 48 && V6.WINDOW_RULE.minGapPx === 8 && V6.WINDOW_RULE.leftRail === true && V6.WINDOW_RULE.maxWidthPct === 26 && V6.WINDOW_RULE.maxHeightPct === 92);
check('css is left rail over live world', V6.GLASS_CSS.includes('display:grid') && V6.GLASS_CSS.includes('min(28vw,320px)') && V6.GLASS_CSS.includes('position:absolute'));
check('consent bar always on top + Stop', V6.consent.barAlwaysOnTop === true && V6.consent.stopEndsSceneAtOnce === true);
check('7 lots + interiors on house/cafe', V6.WORLD_LOTS.length === 7 && !!V6.lotById('house-1').interior && !!V6.lotById('cafe').interior);


// 11. Living lobby: Invisible God default, life roster, left-rail boot actions.
V6.setCameraMode('invisibleGod');
check('default camera is Invisible God', V6.world.cameraMode === 'invisibleGod');
check('LIFE_ROSTER has Qhala first with real file+clip', V6.LIFE_ROSTER[0].name === 'Qhala' && /Qhala_complete/.test(V6.LIFE_ROSTER[0].file) && !!V6.LIFE_ROSTER[0].clip);
check('LIFE_ROSTER has 10+ real entries', V6.LIFE_ROSTER.length >= 10, String(V6.LIFE_ROSTER.length));
check('life delay bounds 3..15s', V6.LIFE_MIN_MS === 3000 && V6.LIFE_MAX_MS === 15000);
const boot = V6.windowContent('boot');
check('boot has Continue as Invisible God', boot.controls.some((c) => c.label === 'Continue as Invisible God'));
check('boot has Choose a character', boot.controls.some((c) => c.label === 'Choose a character'));
check('boot has Start as this character', boot.controls.some((c) => c.label === 'Start as this character'));
check('boot has Create your own', boot.controls.some((c) => c.label === 'Create your own'));
check('boot has Studio', boot.controls.some((c) => c.label === 'Studio'));
check('lifeCycle state exists', !!V6.world.lifeCycle && typeof V6.advanceLifeCycle === 'function' && typeof V6.startLifeCycle === 'function');
check('glass rail width measured 260-320', V6.GLASS.railMinPx === 260 && V6.GLASS.railMaxPx === 320);



// 12. Living systems 2026-11-05: schedules, people window (not hold-wheel),
// pick-up/drop, digest, shrink-to-eye-level, thin memory.
check('schedules embedded with 20+ people', V6.DEFAULT_LIVING_SCHEDULES && Object.keys(V6.DEFAULT_LIVING_SCHEDULES.people).length >= 20);
check('Qhala has schedule slots', (V6.scheduleFor('Qhala').slots || []).length >= 4);
check('clock scale is accelerated', V6.DEFAULT_LIVING_SCHEDULES.clockScale >= 12);
const slotMorning = V6.slotAtMinutes(V6.scheduleFor('Qhala').slots, 10 * 60);
check('slotAtMinutes returns place+activity', !!slotMorning && !!slotMorning.place && !!slotMorning.activity);
V6.world.clockMinutes = 10 * 60;
V6.loadSchedules(V6.DEFAULT_LIVING_SCHEDULES);
const people0 = V6.listLivingPeople();
check('listLivingPeople returns roster', people0.length >= 10, String(people0.length));
check('living person has activity label', people0.every((p) => typeof p.activity === 'string' && p.activity.length > 0));
const act0 = people0.find((p) => p.name === 'Qhala');
// Advance accelerated clock across a slot boundary and prove activity can change.
V6.world.clockMinutes = 8 * 60; // 08:00
V6.loadSchedules(V6.DEFAULT_LIVING_SCHEDULES);
const lifeQ1 = V6.world.lives['Qhala'];
const actBefore = lifeQ1 && lifeQ1.activity;
V6.world.tick(5); // +5s * clockScale minutes
V6.world.clockMinutes = 12 * 60 + 30; // force afternoon slot
// Re-run schedule advance via tick
V6.world.tick(0.5);
const lifeQ2 = V6.world.lives['Qhala'];
check('schedule life exists for Qhala', !!lifeQ2 && !!lifeQ2.place);
check('afternoon slot differs or memory grew', (lifeQ2.activity !== actBefore) || (lifeQ2.memory && lifeQ2.memory.length >= 1), actBefore + ' -> ' + lifeQ2.activity + ' mem=' + (lifeQ2.memory||[]).length);
const nextA = V6.nextScheduleAction('Qhala');
check('nextScheduleAction wraps table', !!nextA && !!nextA.place && !!nextA.activity);
// People window: open/close by tap API — never hold.
check('people window starts closed', V6.world.peopleWindowOpen === false);
const openedP = V6.openPeopleWindow();
check('openPeopleWindow lists people', openedP.ok && openedP.open && openedP.people.length >= 10);
check('people window flag open', V6.world.peopleWindowOpen === true);
const closedP = V6.closePeopleWindow();
check('closePeopleWindow works', closedP.ok && closedP.open === false && V6.world.peopleWindowOpen === false);
check('togglePeopleWindow opens', V6.togglePeopleWindow().open === true);
V6.closePeopleWindow();
// Focus is browse-only (camera), not auto-swap.
const focus = V6.focusPersonCamera('Adri');
check('focusPersonCamera browseOnly fly', focus.ok && focus.browseOnly === true && focus.keepsWorld && !focus.reload && focus.camera.durationMs === 900);
check('focus sets selectedCharacter', V6.world.selectedCharacter === 'Adri');
// Pick-up / drop (Tomodachi) in Invisible God.
V6.setCameraMode('invisibleGod');
const npcName = V6.world.npcs[0].name;
const up = V6.pickUpPerson(npcName);
check('pickUpPerson lifts in god mode', up.ok && up.y > 0 && V6.world.lives[npcName].held === true);
const dropped = V6.dropPerson();
check('dropPerson resumes', dropped.ok && dropped.resumed && V6.world.lives[npcName].held === false);
const badMode = (V6.setCameraMode('firstPerson'), V6.pickUpPerson(npcName));
check('pickUp rejected outside god modes', badMode.ok === false && badMode.reason === 'god-mode-only');
V6.setCameraMode('invisibleGod');
// Digest from memory.
V6.world.lives['Qhala'].memory.push({ t: 600, place: 'cafe', activity: 'at the cafe' });
const dig = V6.getAwayDigest(5);
check('digest has plain sentences', dig.ok && dig.lines.length >= 1 && /Qhala/.test(dig.lines[0]));
// Shrink to eye level — same world, no reload.
const eye = V6.shrinkToEyeLevel(npcName);
check('shrinkToEyeLevel same world', eye.ok && eye.eyeLevel && eye.keepsWorld && !eye.reload && !eye.blackScreen);
check('shrink switches to firstPerson', V6.world.cameraMode === 'firstPerson');
V6.setCameraMode('invisibleGod');
// Tickle reuses poke; freeze pose.
const tick = V6.ticklePerson(npcName);
check('ticklePerson reuses poke', tick.ok && tick.action === 'tickle');
const fr = V6.freezePose(npcName);
check('freezePose sets frozen', fr.ok && V6.world.lives[npcName].frozen === true);
check('unfreezePose clears', V6.unfreezePose(npcName).ok && V6.world.lives[npcName].frozen === false);
// Boot menu exposes People / Digest / Shrink (relaxed window, not hold-wheel).
const boot2 = V6.windowContent('boot');
check('boot has People in this world', boot2.controls.some((c) => c.label === 'People in this world'));
check('boot has While you were away', boot2.controls.some((c) => c.label === 'While you were away'));
check('boot has Shrink to eye level', boot2.controls.some((c) => c.label === 'Shrink to eye level'));
// CSS includes people window; no hold-wheel class.
check('glass css has people window', V6.GLASS_CSS.includes('.v6-people') && V6.GLASS_CSS.includes('.v6-digest'));
check('no hold-wheel class in css', !V6.GLASS_CSS.includes('hold-wheel') && !V6.GLASS_CSS.includes('radial-wheel'));
check('api exposes living helpers', typeof V6.listLivingPeople === 'function' && typeof V6.openPeopleWindow === 'function' && typeof V6.shrinkToEyeLevel === 'function');

console.log(pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
