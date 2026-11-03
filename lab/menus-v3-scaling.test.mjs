/* Menus v3 scaling tests — run with: node menus-v3-scaling.test.mjs
 * No browser needed. A tiny fake document stands in for the screen so
 * the handoff path (original lab draws, this lab adopts) can be checked.
 * A fake document is NOT a headed browser check and NOT a phone test. */
import { createRequire } from 'node:module';
import assert from 'node:assert';

// --- Tiny fake DOM (just enough for this lab's render path) ---
class FakeEl {
  constructor(tag) {
    this.tagName = tag; this.children = []; this.parent = null;
    this._attrs = {}; this._text = ''; this.className = '';
    this._listeners = {}; this.style = {}; this._clsSet = new Set();
    this.classList = {
      add: (c) => { this._clsSet.add(c); },
      remove: (c) => { this._clsSet.delete(c); },
      contains: (c) => this._clsSet.has(c),
    };
  }
  get firstChild() { return this.children[0] || null; }
  get childNodes() { return this.children; }
  set textContent(v) { this._text = String(v); }
  get textContent() { return this._text; }
  set innerHTML(v) { this._html = String(v); if (v === '') this.children = []; }
  get innerHTML() { return this._html || ''; }
  appendChild(n) { if (n.parent) n.parent.children = n.parent.children.filter((c) => c !== n); n.parent = this; this.children.push(n); return n; }
  setAttribute(k, v) { this._attrs[k] = String(v); }
  getAttribute(k) { return this._attrs[k]; }
  addEventListener(ev, fn) { (this._listeners[ev] = this._listeners[ev] || []).push(fn); }
  click() { (this._listeners.click || []).forEach((f) => f()); }
}
const fakeDoc = { createElement: (t) => new FakeEl(t) };
globalThis.PhysicsLab = { labs: {}, titles: {}, order: [] };
// NOTE: window.PhysicsLab must be the SAME object, or the lab (which
// reads root.PhysicsLab off window) sees empty labs. That was a test
// harness bug in the first run, not a lab bug.
globalThis.window = { document: fakeDoc, PhysicsLab: globalThis.PhysicsLab };
// Fake original scaling labs: each draws one marker control, proving handoff.
const FAKE_SOURCES = {
  scalinglife: 'Daily Life', scalingworld: 'Town & Quests', scalingadult: 'Relationships & Scenes',
  scalingstudio: 'Pose & Photo Studio', scalingphysics: 'Soft Body & Motion', scalingface: 'Face & Voice',
  scalingsave: 'Saves & Collection', scalingplatform: 'Add-ons & Worlds',
};
for (const [key, title] of Object.entries(FAKE_SOURCES)) {
  globalThis.PhysicsLab.labs[key] = {
    title,
    buildControls(el) { const m = new FakeEl('button'); m.textContent = 'Original ' + title + ' control'; el.appendChild(m); },
  };
}
const require = createRequire(import.meta.url);
const API = require('./lab-menus-v3-scaling.js');

let passed = 0;
function check(name, fn) { fn(); passed++; console.log('ok - ' + name); }

// 1. All 8 scaling menus registered, in lab order, with source labs.
check('all 8 scaling menus registered', () => {
  assert.deepEqual(API.menuIds(), ['life', 'town', 'relationships', 'studio', 'motion', 'face', 'saves', 'addons']);
  assert.equal(API.MENUS.length, 8);
});
check('each menu names its original scaling lab', () => {
  const expect = { life: 'scalinglife', town: 'scalingworld', relationships: 'scalingadult', studio: 'scalingstudio', motion: 'scalingphysics', face: 'scalingface', saves: 'scalingsave', addons: 'scalingplatform' };
  for (const m of API.MENUS) assert.equal(m.sourceLab, expect[m.id], m.id);
});
check('every menu group from the brief is present', () => {
  const need = {
    life: ['Needs', 'Work and money', 'Home and lot', 'Care', 'Clock and calendar'],
    town: ['Places in town', 'World map and compass', 'Quests and journal', 'Party', 'Attention meter'],
    relationships: ['Consent and Stop', 'Outfits', 'Scenes', 'Practice fight sample', 'Camp and party'],
    studio: ['Pose library', 'Timeline', 'Lights and camera', 'Private cards', 'Props and places'],
    motion: ['Cloth, hair, fluid and soft tissue', 'Blend trees', 'Retarget', 'IK, arms, legs and feet'],
    face: ['52 face sliders', 'Blink and gaze', 'Feelings', 'Lip sync', 'Dialogue nodes', 'Phone face tracking on or off'],
    saves: ['Separate saves', 'Filters and search', 'Collection and favorites', 'First goal'],
    addons: ['Plugin loader', 'VRM interchange doc', 'Private worlds'],
  };
  for (const m of API.MENUS) for (const g of need[m.id]) assert.ok(m.groups.includes(g), m.id + ' missing ' + g);
});

// 2. Screen-share numbers enforced.
check('screen-share numbers enforced', () => {
  assert.equal(API.SCREEN_SHARE.HUD_MAX_PORTRAIT_HEIGHT_PCT, 15);
  assert.equal(API.SCREEN_SHARE.PANEL_MAX_WIDTH_PCT, 70);
  assert.ok(API.hudWithinLimits(15) && !API.hudWithinLimits(16));
  assert.ok(API.panelWithinLimits(70, 85) && !API.panelWithinLimits(71, 85) && !API.panelWithinLimits(70, 86));
  assert.equal(API.SCREEN_SHARE.PANEL_DOCK, 'side-or-bottom');
  assert.ok(!API.PANEL_CSS.includes('width:100%') || API.PANEL_CSS.includes('width:70%'));
});
check('strip collapses to icons only and fades when idle', () => {
  API.expandStrip(); assert.equal(API.stripState.collapsedToIcons, false);
  API.collapseStrip(); assert.equal(API.stripState.collapsedToIcons, true);
  API.noteTap(1000); assert.equal(API.idleCheck(1000 + API.SCREEN_SHARE.IDLE_FADE_MS - 1), false);
  assert.equal(API.idleCheck(1000 + API.SCREEN_SHARE.IDLE_FADE_MS), true);
});
check('panel close returns to the same scene, model, and camera', () => {
  API.rememberScene('garden-scene', 'Adri', 'cam-1');
  const back = API.closePanel();
  assert.deepEqual([back.scene, back.model, back.camera], ['garden-scene', 'Adri', 'cam-1']);
  assert.equal(back.openMenu, null);
});

// 3. Handoff: original lab controls are adopted, not re-implemented.
check('handoff adopts original scaling lab controls', () => {
  for (const m of API.MENUS) {
    const body = new FakeEl('div');
    const r = API.openMenu(m.id, body, {});
    assert.equal(r.via, 'handoff', m.id + ' should hand off, got ' + r.via);
    assert.equal(r.sourceLab, m.sourceLab);
    assert.equal(body.getAttribute('data-mv3-handoff'), m.sourceLab);
    assert.ok(body.children.some((c) => c.textContent.includes('Original')), m.id + ' missing adopted control');
  }
});
check('fallback still works when an original lab is missing', () => {
  const saved = globalThis.PhysicsLab.labs.scalinglife;
  delete globalThis.PhysicsLab.labs.scalinglife;
  const body = new FakeEl('div');
  const r = API.openMenu('life', body, {});
  assert.equal(r.via, 'fallback');
  assert.equal(body.getAttribute('data-mv3-fallback'), 'true');
  assert.ok(body.children.length >= 6, 'fallback must cover every group, not an empty stub');
  globalThis.PhysicsLab.labs.scalinglife = saved;
});

// 4. No-model rule: plain text only, never a ghost/silhouette/picture.
check('no-model rule is plain text only', () => {
  const card = API.noModelCard();
  assert.ok(API.isNoModelCardOk(card));
  assert.equal(card.text, 'No model yet');
  assert.equal(card.picture, null);
});

// 5. Favorites order, Lae'zel gate, model rules, one boot.
check('favorites order kept', () => {
  assert.deepEqual(API.FAVORITES, ['Adri', 'Kiriko', 'Qhala', 'Daldri', 'Conduit', 'Melanie', 'Jessy 2.0', 'Kasumi', 'Chun-li Summer', "Lae'zel"]);
  assert.equal(API.FAVORITE_NOTES.Kiriko, 'original Kiriko');
});
check('Lae\'zel is female by default, futa only via switch', () => {
  assert.equal(API.LAEZEL_MODE.current, 'female');
  assert.equal(API.setLaezelMode('futa'), 'futa');
  assert.equal(API.setLaezelMode('female'), 'female');
});
check('live model rules kept', () => {
  assert.deepEqual([API.MODEL_RULES.tap, API.MODEL_RULES.drag, API.MODEL_RULES.pinch, API.MODEL_RULES.doubleTap], ['poke', 'orbit', 'zoom', 'frame']);
  assert.equal(API.MODEL_RULES.playKeepsSameModel, true);
  assert.equal(API.BOOT.count, 1);
});

// 6. Consent always visible on Relationships, Stop always works.
check('consent and Stop on Relationships, Stop ends scene', () => {
  const rel = API.menuById('relationships');
  assert.equal(rel.consentAlwaysVisible, true);
  API.setConsent('yes'); assert.equal(API.consentState.consent, 'yes');
  API.pressStop();
  assert.equal(API.consentState.stopped, true);
  assert.equal(API.consentState.consent, 'stopped');
  const body = new FakeEl('div');
  API.openMenu('relationships', body, {});
  // FakeEl textContent is per-node, so walk the tree (real DOM textContent bubbles).
  const walk = (n, out) => { out.push(n.textContent || ''); n.children.forEach((c) => walk(c, out)); };
  const all = []; walk(body, all); const flat = all.join(' ');
  assert.ok(flat.includes('Consent') && flat.includes('Stop'), 'consent bar must render in panel, got: ' + flat);
});

// 7. Vehicles absent; VRM / VR / face-tracking limits not claimed as working.
check('vehicles still absent', () => {
  assert.equal(API.hasVehicleMenu, false);
  assert.ok(!API.menuIds().includes('vehicle') && !API.MENUS.some((m) => /vehicle/i.test(m.title)));
});
check('VRM, VR, face-tracking limits stated, not claimed working', () => {
  assert.match(API.LIMITS.vrm.status, /UNTESTED/);
  assert.match(API.LIMITS.vrOnPhone.status, /future lane only/);
  assert.match(API.LIMITS.faceTracking.status, /on\/off.*sliders only|sliders only/);
  assert.match(API.LIMITS.vehicles.status, /HELD/);
  const addons = API.menuById('addons');
  assert.ok(addons.groups.includes('VRM interchange doc'));
});

// 8. Art is inline SVG text, no PNG referenced; debug is collapsed by default in shell.
check('art is inline SVG, no PNG referenced', () => {
  const icon = API.svgIcon('life');
  assert.ok(icon.startsWith('<svg') && icon.includes('<defs>'));
  assert.ok(!icon.includes('.png') && !API.PANEL_CSS.includes('.png'));
  assert.ok(API.svgPanelFrame().includes('<rect'));
});
check('shell builds strip, panel, and collapsed debug', () => {
  const host = new FakeEl('div');
  const shell = API.buildShell(host);
  assert.ok(shell && shell.strip && shell.panel && shell.body);
  assert.ok(host.children.some((c) => c.tagName === 'details'), 'debug must be a collapsed details section');
});

// 9. Menus + animations wired together: no static text-list screens.
check('easing curves are the ported tween.js / Penner curves', () => {
  const E = API.EASING;
  assert.equal(E.quadOut(0), 0); assert.equal(E.quadOut(1), 1); assert.equal(E.quadOut(0.5), 0.75);
  assert.equal(E.quadIn(0.5), 0.25); assert.equal(E.cubicIn(0.5), 0.125);
  assert.equal(E.cubicInOut(0.5), 0.5); assert.equal(E.sineInOut(0), 0); assert.equal(E.sineInOut(1), 1);
  assert.equal(E.backOut(1), 1);
  assert.ok(E.backOut(0.7) > 1, 'Back Out overshoots past 1 mid-release, like a real button spring');
});
check('every menu change has a real transition, not an instant swap', () => {
  assert.equal(API.ANIMATION.panelMs, 300);
  assert.ok(API.PANEL_CSS.includes('.mv3-panel{transition:'));
  assert.ok(API.PANEL_CSS.includes('cubic-bezier'));
  const start = API.panelSlideAt(0), end = API.panelSlideAt(1);
  assert.deepEqual([start.offsetPx, start.opacity], [28, 0]);
  assert.deepEqual([end.offsetPx, end.opacity], [0, 1]);
  assert.equal(API.stepTween(0, 100, 300, 150, 'cubicOut'), 87.5);
  // Opening a menu marks the panel as animating in.
  const panel = new FakeEl('div'); const body = new FakeEl('div'); panel.appendChild(body);
  API.openMenu('life', body, {});
  assert.ok(panel.classList.contains('mv3-in'), 'panel must get mv3-in on open');
});
check('buttons press and release with feedback', () => {
  assert.equal(API.buttonPressScale('down', 0), 0.93);
  assert.ok(API.PANEL_CSS.includes('.mv3-chip:active{transform:scale(.93)}'));
  assert.equal(Math.round(API.buttonPressScale('up', 1) * 1000) / 1000, 1);
});
check('HUD animates in and out, camera blends stay in 0.25–0.5s', () => {
  assert.equal(API.ANIMATION.hudFadeMs, 400);
  assert.equal(API.hudOpacityFor(0), 1);
  assert.equal(API.hudOpacityFor(API.SCREEN_SHARE.IDLE_FADE_MS), API.SCREEN_SHARE.IDLE_FADE_OPACITY);
  assert.equal(API.clampCameraBlendMs(100), 250);
  assert.equal(API.clampCameraBlendMs(900), 500);
  assert.equal(API.clampCameraBlendMs(350), 350);
  assert.ok(API.stepTween(0, 1, 350, 350, 'cubicOut') === 1);
});
check('quest markers pulse on the Town menu', () => {
  assert.ok(API.PANEL_CSS.includes('@keyframes mv3-quest-pulse'));
  assert.equal(API.questPulseScale(0), 1);
  assert.ok(Math.abs(API.questPulseScale(0.3) - 1.18) < 0.01);
  assert.ok(Math.abs(API.questPulseScale(0.9) - 0.82) < 0.01);
  const body = new FakeEl('div');
  API.openMenu('town', body, {});
  assert.ok(body.children.some((c) => c.className === 'mv3-quest-marker'), 'town panel must carry a pulsing quest marker');
});
check('face and dialogue sliders glide instead of jumping', () => {
  assert.equal(API.smoothValue(0, 100), 25);
  const steps = API.sliderGlideSteps(0, 100, 4);
  assert.ok(steps[0] < steps[1] && steps[1] < steps[2] && steps[2] < steps[3] && steps[3] < 100,
    'glide steps rise smoothly toward the target without jumping to it: ' + steps.join(','));
});
check('menu flow is boot → main → character select → menu → pause, Back returns', () => {
  API.flowReset(); assert.equal(API.flowCurrent(), 'boot');
  assert.equal(API.flowPush('main'), 'main');
  assert.equal(API.flowPush('character-select'), 'character-select');
  assert.equal(API.flowPush('scaling-menu'), 'scaling-menu');
  assert.equal(API.flowPush('pause'), 'pause');
  assert.equal(API.flowBack(), 'scaling-menu');
  assert.equal(API.flowPush('not-a-screen'), 'scaling-menu', 'unknown states must not enter the flow');
  assert.deepEqual(API.FLOW_STATES, ['boot', 'main', 'character-select', 'scaling-menu', 'pause']);
});
check('pulled pieces are listed with licence and status; nothing closed-commercial is claimed', () => {
  const byStatus = (s) => API.PULLED.filter((p) => p.status === s);
  assert.ok(byStatus('pulled-ported').some((p) => p.licence === 'MIT' && /tween/i.test(p.name)));
  assert.ok(byStatus('pulled-structure-only').length >= 2, 'Maaack + gohud structures');
  assert.ok(API.PULLED.every((p) => p.licence && p.does && p.status));
  assert.ok(!API.PULLED.some((p) => /Genshin|Star Rail|Tekken|BG3|Cyberpunk|Elden Ring|Skyrim|GTA|Sims|Koikatsu/i.test(p.name + ' ' + p.source)));
  assert.ok(API.PULLED.some((p) => p.status === 'not-obtained'), 'the unobtained font must be admitted, not hidden');
});

console.log('\n' + passed + ' checks passed, 0 failed.');
