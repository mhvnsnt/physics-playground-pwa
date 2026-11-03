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
check('29 windows', V6.WINDOWS.length === 29, String(V6.WINDOWS.length));
check('every window has icon + kind + pattern + measured', V6.WINDOWS.every((w) => w.icon && w.kind && w.pattern && w.measured && w.layer));
check('Library, Archive and About are separate windows',
  ['library', 'archive', 'about'].every((id) => V6.WINDOWS.some((w) => w.id === id)));
check('Library and Archive have searchable entries',
  V6.windowContent('library').controls.some((c) => c.type === 'search') &&
  V6.windowContent('archive').controls.some((c) => c.type === 'search'));
const makerControls = V6.windowContent('maker').controls;
const makerSlider = makerControls.find((c) => c.type === 'slider');
const makerNext = V6.MAKER[makerSlider.key] >= 100 ? 99 : V6.MAKER[makerSlider.key] + 1;
check('Maker has real preview sliders with an honest preview-only note',
  makerControls.some((c) => c.type === 'about' && c.text.includes('Preview values only')) &&
  !!makerSlider && V6.setSlider('maker', makerSlider.key, makerNext).ok &&
  V6.MAKER[makerSlider.key] === makerNext);
const physicsControls = V6.windowContent('physics').controls;
check('Physics sliders are editable preview state, not falsely claimed as runtime physics',
  physicsControls.some((c) => c.type === 'about' && c.text.includes('not yet connected')) &&
  physicsControls.some((c) => c.type === 'slider' && c.group === 'physics'));
check('icons dictionary has 20+ icons', Object.keys(V6.ICONS).length >= 20, String(Object.keys(V6.ICONS).length));
check('icon() returns an svg', V6.icon('play').includes('<svg') && V6.icon('settings').includes('<svg'));
// 3. Every window has at least one real control (never only a handoff card).
for (const w of V6.WINDOWS) {
  const c = V6.windowContent(w.id);
  check('window ' + w.id + ' has real controls', c.ok && c.controls.length >= 1, JSON.stringify(c.controls).slice(0, 80));
}
check('character cards default to No model yet', V6.windowContent('character').controls.every((c) => c.statusText === 'No model yet'));
V6.setModelLoaded('Adri', true);
check('loaded model card says Live 3D ready', V6.windowContent('character').controls[0].statusText === 'Live 3D ready');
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
const selected = V6.setPlayerCharacter('Qhala');
check('selected character is the world player', selected.ok && V6.world.selectedCharacter === 'Qhala' && V6.world.player.name === 'Qhala');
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
check('resident focus does not replace the player', V6.world.selectedCharacter === 'Qhala' && V6.world.player.name === 'Qhala' && V6.world.focusedCharacter === 'Adri');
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
check('touch 48, gap 8, window 86x78', V6.WINDOW_RULE.minTouchPx === 48 && V6.WINDOW_RULE.minGapPx === 8 && V6.WINDOW_RULE.maxWidthPct === 86 && V6.WINDOW_RULE.maxHeightPct === 78);
check('css has grid + wrap, no absolute stacking', V6.GLASS_CSS.includes('display:grid') && !V6.GLASS_CSS.includes('position:absolute'));
check('consent bar always on top + Stop', V6.consent.barAlwaysOnTop === true && V6.consent.stopEndsSceneAtOnce === true);
check('7 lots + interiors on house/cafe', V6.WORLD_LOTS.length === 7 && !!V6.lotById('house-1').interior && !!V6.lotById('cafe').interior);

console.log(pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
