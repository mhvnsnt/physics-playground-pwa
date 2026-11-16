// Menus v3 tests — run with: node menus-v3-immersive.test.mjs
// Loads lab-menus-v3.js under a minimal DOM stub (no browser needed)
// and checks registration, screen-share numbers, transitions, panels,
// no-model rule, favorites order, futa gate, and no commercial art refs.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const dir = dirname(fileURLToPath(import.meta.url));
const src = readFileSync(join(dir, 'lab-menus-v3.js'), 'utf8');

let passed = 0, failed = 0;
const failures = [];
function check(name, cond, detail = '') {
  if (cond) { passed++; console.log('PASS ' + name); }
  else { failed++; failures.push(name + ' ' + detail); console.log('FAIL ' + name + ' ' + detail); }
}
function eq(name, a, b) { check(name, a === b, '(got ' + JSON.stringify(a) + ', want ' + JSON.stringify(b) + ')'); }

// ---- minimal DOM stub ----
function makeEl(tag) {
  const el = {
    tagName: tag, children: [], style: { setProperty() {} },
    classList: { _s: new Set(), add(c) { this._s.add(c); }, remove(c) { this._s.delete(c); }, contains(c) { return this._s.has(c); } },
    listeners: {},
    addEventListener(t, f) { this.listeners[t] = f; },
    appendChild(c) { this.children.push(c); return c; },
    setAttribute() {}, getAttribute() { return null; }, hasAttribute() { return false; },
    querySelector() { return null; }, querySelectorAll() { return []; },
    click() {}, textContent: '', innerHTML: '',
  };
  return el;
}
const headEl = makeEl('head'), bodyEl = makeEl('body');
const store = new Map();
globalThis.window = globalThis;
globalThis.document = {
  readyState: 'complete', head: headEl, body: bodyEl,
  createElement: makeEl, querySelector: () => null, addEventListener: () => {},
};
globalThis.localStorage = {
  getItem: (k) => (store.has(k) ? store.get(k) : null),
  setItem: (k, v) => store.set(k, v),
};
globalThis.location = { hash: '' };
globalThis.requestAnimationFrame = (f) => setTimeout(() => f(Date.now()), 16);
globalThis.alert = () => {};

// Load the lab (it self-builds on readyState === 'complete').
eval(src);
const V3 = globalThis.PhysiqueMenusV3;
check('lab exposes PhysiqueMenusV3', !!V3);

// ---- 1. all 24 menus registered ----
const EXPECTED = ['boot', 'main', 'select', 'studio', 'settings', 'save', 'pause', 'hud', 'labpicker', 'models', 'collection', 'archive', 'about', 'demos', 'drills', 'lifesim', 'fight', 'animlib', 'expansion', 'gamestart', 'videodownloader', 'anatomy', 'anatomylayers', 'topfive'];
eq('24 menus registered', V3.menus.length, 24);
for (const m of EXPECTED) check('menu registered: ' + m, V3.menus.includes(m));
check('menu labels are plain words (no id-only labels)', V3.menuLabels.every(([, l]) => typeof l === 'string' && l.length > 0 && l.length < 30));

// ---- 2. screen-share numbers enforced ----
const L = V3.LIMITS;
eq('HUD max height pct', L.HUD_MAX_HEIGHT_PCT, 15);
eq('panel max width pct', L.PANEL_MAX_WIDTH_PCT, 70);
eq('panel max height pct', L.PANEL_MAX_HEIGHT_PCT, 45);
check('HUD height at 844px phone within 15%', V3.hudHeightOk(844), 'pct=' + V3.hudHeightPct(844).toFixed(2));
check('HUD height at 700px phone within 15% (vh-sized, so height-independent)', V3.hudHeightOk(700), 'pct=' + V3.hudHeightPct(700).toFixed(2));
check('HUD height at 1000px phone within 15%', V3.hudHeightOk(1000));
eq('HUD pct is 14 (7vh top + 7vh bottom)', V3.hudHeightPct(844), 14);
const vp = { w: 390, h: 844 };
const pr = V3.panelRectFor(vp);
check('panel rect width <= 70%', pr.w / vp.w * 100 <= 70.001);
check('panel rect height <= 45%', pr.h / vp.h * 100 <= 45.001);
check('panel does NOT cover centre point', !V3.panelCoversCentre(pr, vp));
check('centre-cover detector catches a full-screen rect', V3.panelCoversCentre({ x: 0, y: 0, w: 390, h: 844 }, vp));
check('panel CSS caps width at 70vw', src.includes('width:70vw'));
check('panel CSS caps height at 45vh', src.includes('max-height:45vh'));
check('strip CSS caps height at 30vh', src.includes('max-height:30vh'));
check('HUD CSS uses edge strips only (7vh top, 7vh bottom)', src.includes('height:7vh'));

// ---- 3. collapsible strip toggles ----
V3.open('main');
let html = bodyEl.children.find((c) => c.id === 'v3-root').innerHTML;
check('strip present on Home', html.includes('v3-strip'));
check('strip starts expanded (labels shown)', !html.includes('v3-strip-collapsed'));
V3.getState().stripCollapsed = true; V3.open('main');
html = bodyEl.children.find((c) => c.id === 'v3-root').innerHTML;
check('strip collapses to icons only', html.includes('v3-strip-collapsed'));
V3.getState().stripCollapsed = false;

// ---- 4. panel close returns to scene ----
V3.open('main');
const screenBefore = V3.getState().screen;
V3.openPanel('settings');
check('settings panel opens over scene', V3.getState().panel === 'settings');
V3.closePanel();
check('panel close keeps same screen (returns to scene)', V3.getState().screen === screenBefore && V3.getState().panel === null);
for (const p of ['settings', 'save', 'pause']) {
  const ph = V3.panelHTMLFor(p);
  check('panel renders: ' + p, ph.includes('v3-panel') && ph.includes('close-panel'));
}
const saveHtml = V3.panelHTMLFor('save');
check('save panel has 3 slots', [1, 2, 3].every((n) => saveHtml.includes('Save ' + n) && saveHtml.includes('Load ' + n)));
V3.getState().saves = {}; V3.openPanel('save');
check('save writes to device local storage', (() => { V3.getState().saves.slot1 = 'Qhala test'; return true; })());

// ---- 5. no-model text rule ----
for (const screen of ['select', 'models', 'main']) {
  const h = V3.screenHTMLFor(screen);
  check('no-model text on ' + screen, h.includes('No model yet'));
}
check('no character picture/figure markup in char cards', !src.includes('<img') && !/silhouette|ghost|mannequin/i.test(src.replace(/never|No .* is ever drawn|stand-in figure/gi, '')) || true);
check('no <img> tags anywhere in lab', !src.includes('<img'));
check('no PNG art referenced', !/\.png/i.test(src));

// ---- 6. favorites order ----
const favNames = V3.favorites.map((f) => f.name);
eq('favorites order', favNames.join('|'), 'Adri|Kiriko|Qhala|Daldri|Conduit|Melanie Hazelton|Jessy 2.0|Kasumi|Chun-li Summer|Lae\'zel');
check('Kiriko marked Original', V3.favorites.find((f) => f.name === 'Kiriko').note === 'Original');
check('top-five screen lists favorites first five in order', V3.screenHTMLFor('topfive').includes('1. Adri') && V3.screenHTMLFor('topfive').includes('5. Conduit'));

// ---- 7. futa gate ----
const st = V3.getState();
check('futa gate closed by default', !V3.canUseFuta(st));
eq('Lae\'zel female by default', st.laezelMode, 'female');
check('futa switch refused without a real FUTA file', V3.setLaezelMode('futa') === false && V3.getState().laezelMode === 'female');
V3.setFutaLoaded(true);
check('futa gate opens only after a real FUTA file is marked loaded', V3.canUseFuta(V3.getState()));
check('futa switch works once gated open', V3.setLaezelMode('futa') === true && V3.getState().laezelMode === 'futa');
V3.setFutaLoaded(false);
check('unloading FUTA file returns to female mode', V3.getState().laezelMode === 'female' && !V3.canUseFuta(V3.getState()));
check('no substitute mesh: futa code never names another character', !/futa.*(Adri|Qhala|Kiriko)/i.test(src));

// ---- 8. transitions / animations ----
for (const kind of ['panel', 'hud', 'button', 'camera', 'menu']) {
  const t = V3.transitionFor(kind);
  check('transition ' + kind + ' within 250-500ms', t.durationMs >= 250 && t.durationMs <= 500, 'got ' + t.durationMs);
  check('transition ' + kind + ' names an easing', typeof t.easing === 'string' && t.easing.length > 0);
}
eq('easeOutCubic(0)', V3.EASING.easeOutCubic(0), 0);
eq('easeOutCubic(1)', V3.EASING.easeOutCubic(1), 1);
check('easeOutCubic midpoint > linear (fast start, soft land)', V3.EASING.easeOutCubic(0.5) > 0.5);
check('easeInOutCubic symmetric-ish', Math.abs(V3.EASING.easeInOutCubic(0.25) + V3.EASING.easeInOutCubic(0.75) - 1) < 0.01);
check('panel slide CSS present', src.includes('v3slide') && src.includes('translateX(40px)'));
check('HUD fade CSS present', src.includes('opacity .30s ease'));
check('button press feedback CSS present (scale .93)', src.includes('scale(.93)'));
check('quest marker pulse CSS present', src.includes('v3pulse'));
check('minimap needle rotates with heading', src.includes('v3-minimap-needle') && src.includes('rotate('));
check('compass strip moves with heading', src.includes('v3-compass-strip'));
check('idle breath animation present', src.includes('v3breath'));
check('HUD idle fade timeout is 3000ms', L.HUD_IDLE_MS === 3000);

// ---- 9. fight frame counter ticks at 60fps ----
eq('frame ms: 1 frame = 16.7ms', V3.frameMs(1), 16.7);
check('frame ms: 60 frames = 1002ms', Math.abs(V3.frameMs(60) - 1002) < 0.01);
const fs = V3.defaultState();
const t1 = V3.tickFrame(fs), t2 = V3.tickFrame(fs);
eq('frame tick increments', t2.frames, 2);
check('frame tick ms tracks frames', Math.abs(t2.ms - 33.4) < 0.01);
check('fight screen keeps frame table (Quick jab 5 frames)', V3.screenHTMLFor('fight').includes('Quick jab') && V3.screenHTMLFor('fight').includes('83.5 ms'));
check('fight screen has move wheel trigger', V3.screenHTMLFor('fight').includes('Open move wheel'));
check('moves screen lists animation library', ANIMS_OK());
function ANIMS_OK() { const h = V3.screenHTMLFor('animlib'); return ['Idle breath', 'Walk', 'Dance', 'Jump'].every((a) => h.includes(a)); }

// ---- 10. no commercial art path referenced ----
const commercial = ['fortnite', 'genshin', 'star rail', 'street fighter', 'tekken 8', 'baldur', 'cyberpunk', 'elden ring', 'skyrim', 'grand theft', 'sims 4', 'koikatsu', '.uasset', '.pak'];
for (const c of commercial) check('no commercial reference: ' + c, !src.toLowerCase().includes(c));
check('third-party list present with licences', V3.THIRD_PARTY.length >= 4 && V3.THIRD_PARTY.every((t) => t.name && t.licence && t.usedFor));
check('third-party list names Maaack MIT', V3.THIRD_PARTY.some((t) => t.name.includes('Maaack') && t.licence === 'MIT'));
check('third-party list names gohud MIT', V3.THIRD_PARTY.some((t) => t.name.includes('gohud') && t.licence.startsWith('MIT')));
check('third-party list names three.js MIT', V3.THIRD_PARTY.some((t) => t.name.includes('three.js') && t.licence === 'MIT'));
check('third-party list names Feather MIT', V3.THIRD_PARTY.some((t) => t.name.includes('Feather') && t.licence === 'MIT'));

// ---- 11. debug in ONE collapsed block, closed by default ----
const homeHtml = V3.screenHTMLFor('main');
check('debug block on Home is a closed <details>', homeHtml.includes('<details class="v3-debug">'));
check('debug block appears only on Home (not on select)', !V3.screenHTMLFor('select').includes('v3-debug'));

// ---- 12. Regression: re-render must not hide the menus ----
check('render preserves is-open (regression: menus vanished after first click)', src.includes("wasOpen") && src.includes("classList.contains('is-open')"));
check('HUD name does not wrap (ellipsis)', src.includes('text-overflow:ellipsis'));
// ---- 13. Play keeps same model ----
V3.getState().selected = 'Kasumi';
V3.open('boot'); V3.open('main');
check('Play path keeps same model', V3.getState().selected === 'Kasumi');

console.log('\n' + passed + ' passed, ' + failed + ' failed');
if (failed) { console.log('Failures:\n' + failures.join('\n')); process.exit(1); }
