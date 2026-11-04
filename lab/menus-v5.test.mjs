// Menus v5 node tests — no browser. Run: node lab/menus-v5.test.mjs
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

function load(path) {
  const code = readFileSync(new URL(path, import.meta.url), 'utf8');
  const sandbox = { console, requestAnimationFrame: undefined };
  sandbox.window = sandbox; sandbox.globalThis = sandbox;
  // Minimal THREE mock: enough for buildTown + enter/update.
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
    MeshStandardMaterial: Mat,
    HemisphereLight: class extends Obj { constructor() { super(); } },
    DirectionalLight: class extends Obj { constructor() { super(); } },
  };
  // Minimal DOM mock for mount(): single-window proof.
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
  vm.createContext(sandbox);
  vm.runInContext(code + '\nthis.__api = PhysicsLabMenusV5; this.__labs = PhysicsLab.labs;', sandbox);
  return sandbox;
}
const S = load('./lab-menus-v5-world.js');
const V5 = S.__api;
let pass = 0, fail = 0;
function check(name, ok, extra = '') { if (ok) { pass++; } else { fail++; console.log('FAIL:', name, extra); } }

// 1. Glass system, measured numbers.
check('glass blur 16 saturate 160', V5.GLASS.blurPx === 16 && V5.GLASS.saturatePct === 160);
check('glass bg alpha 0.55', V5.GLASS.panelBg === 'rgba(10,16,28,0.55)');
check('glass border light 0.28', V5.GLASS.border.includes('0.28'));
check('glass radius 20', V5.GLASS.radiusPx === 20);
check('css has backdrop-filter', V5.GLASS_CSS.includes('backdrop-filter:blur(16px) saturate(160%)'));
check('css has fallback', V5.GLASS_CSS.includes('@supports not (backdrop-filter'));
check('css has reduced-transparency', V5.GLASS_CSS.includes('prefers-reduced-transparency'));
check('css has grid + wrap', V5.GLASS_CSS.includes('display:grid') && V5.GLASS_CSS.includes('overflow-wrap:break-word'));
check('css has no absolute window stacking', !V5.GLASS_CSS.includes('position:absolute'));

// 2. Window rule + single active window (Lyra stack rule).
check('27 windows', V5.WINDOWS.length === 27, String(V5.WINDOWS.length));
check('single active window rule', V5.WINDOW_RULE.singleActiveWindow === true);
check('window max 86x78', V5.WINDOW_RULE.maxWidthPct === 86 && V5.WINDOW_RULE.maxHeightPct === 78);
check('touch 48 >= Apple 44 and Material 48', V5.WINDOW_RULE.minTouchPx === 48);
check('gap 8', V5.WINDOW_RULE.minGapPx === 8);
check('every window has pattern + measured numbers', V5.WINDOWS.every((w) => w.pattern && w.measured && w.handoff && w.layer));
check('every window has a Lyra layer', V5.WINDOWS.every((w) => ['Game', 'GameMenu', 'Menu', 'Modal'].includes(w.layer)));
check('no window is fullscreen', V5.WINDOWS.every((w) => w.layer !== 'fullscreen'));

// 3. Live world ticks + frames change (real-time proof, not a picture).
check('world running at boot', V5.world.running === true && V5.world.alwaysOn === true);
const f0 = V5.world.frameCount;
V5.world.tick(1); V5.world.tick(1);
check('frames increase on tick', V5.world.frameCount === f0 + 2, String(V5.world.frameCount));
const pos0 = V5.world.npcs.map((n) => n.x + ',' + n.z).join('|');
V5.world.tick(5);
check('npcs move over time', V5.world.npcs.map((n) => n.x + ',' + n.z).join('|') !== pos0);
check('breath 4s loop', V5.world.npcs.every((n) => n.breathPhase >= 0 && n.breathPhase < 1));

// 4. GTA bounce, same world, no reload.
const plan = V5.pickCharacter('Adri');
check('pick Adri ok', plan.ok === true);
check('pick keeps world/model, no black/reload', plan.keepsWorld && plan.keepsModel && !plan.blackScreen && !plan.reload);
check('fly 900ms easeInOutCubic', plan.camera.durationMs === 900 && plan.camera.easing === 'easeInOutCubic');
check('fly ends at character', V5.flyStep(plan, 1).done === true);
check('unknown character rejected', V5.pickCharacter('Nobody Here').ok === false);

// 5. Camera modes: god distinct, VR not faked.
check('god not a character, invisible', V5.CAMERA_MODES.invisibleGod.isCharacter === false && V5.CAMERA_MODES.invisibleGod.canBeSeen === false);
check('first person is character', V5.CAMERA_MODES.firstPerson.isCharacter === true);
check('god != first person', V5.CAMERA_MODES.invisibleGod.isCharacter !== V5.CAMERA_MODES.firstPerson.isCharacter);
check('VR not faked', V5.setCameraMode('vrFuture').ok === false && V5.setCameraMode('vrFuture').working === false);

// 6. Lab registration + 3D town + update loop with mocked THREE.
const lab = S.__labs.menusv5;
check('lab menusv5 registered', !!lab);
const scene = { children: [], add(c) { this.children.push(c); }, remove(c) { this.children = this.children.filter((x) => x !== c); }, userData: {} };
const ctx = { THREE: S.THREE, scene, camera: { position: { x: 0, y: 0, z: 0, set(x, y, z) { this.x = x; this.y = y; this.z = z; } } }, controls: { enabled: true, target: { set() {} } }, model: null, setHint() {} };
lab.enter(ctx);
check('town built in scene (ground+roads+lots+figures)', scene.children.length >= 1);
const before = lab._state().frameCount;
lab.update(0.016); lab.update(0.016);
check('lab update advances frames', lab._state().frameCount === before + 2, String(lab._state().frameCount));
check('lab state has npcs + camera', lab._state().npcs.length === 10 && !!lab._state().cameraMode);
lab.exit(ctx);
check('lab exit removes town', scene.children.length === 0);

// 7. DOM mount: one window element only, opening replaces it.
const host = S.document.createElement('div');
const mounted = V5.mount(host);
check('mount ok single window', mounted.ok === true && mounted.singleActiveWindow === true);
const o1 = V5.openWindow('character');
const o2 = V5.openWindow('maker');
check('open replaces, still one window', o1.openWindowCount === 1 && o2.openWindowCount === 1);
check('close leaves zero windows, world playing', V5.closeWindow().openWindowCount === 0 && V5.closeWindow().worldStillPlaying === true);
check('unknown window rejected', V5.openWindow('nope').ok === false);

// 8. Consent / stop.
check('consent bar on top, stop ends scene', V5.consent.barAlwaysOnTop === true && V5.consent.stopEndsSceneAtOnce === true);

console.log(`menus-v5: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
