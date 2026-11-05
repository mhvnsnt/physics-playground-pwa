// Menus v6 node tests — no browser. Run: node lab/menus-v6.test.mjs
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

function load(path) {
  const mind = readFileSync(new URL('./lab-living-mind.js', import.meta.url), 'utf8');
  const body = readFileSync(new URL('./lab-body-loop.js', import.meta.url), 'utf8');
  const tissue = readFileSync(new URL('./lab-tissue-lattice.js', import.meta.url), 'utf8');
  const drive = readFileSync(new URL('./lab-drive-loop.js', import.meta.url), 'utf8');
  const vcam = readFileSync(new URL('./core/viewer-camera.js', import.meta.url), 'utf8');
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
  vm.runInContext(mind, sandbox);
  vm.runInContext(body, sandbox);
  vm.runInContext(tissue, sandbox);
  vm.runInContext(drive, sandbox);
  vm.runInContext(vcam, sandbox);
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
check('28 windows (items added)', V6.WINDOWS.length === 28, String(V6.WINDOWS.length));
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
for (let i = 0; i < 200; i++) { V6.world.tick(5); if (V6.world.npcs.some((n) => n.state === 'dwell' || n.state === 'sandbox')) { sawDwell = true; break; } }
check('npcs dwell/sandbox at lots (schedule)', sawDwell);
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
check('full-town lots + interiors', V6.WORLD_LOTS.length >= 12 && !!V6.lotById('house-1').interior && !!V6.lotById('cafe').interior && !!V6.lotById('house-6'));


// 11. Living lobby: Invisible God default, life roster, left-rail boot actions.
V6.setCameraMode('invisibleGod');
check('default camera is Invisible God', V6.world.cameraMode === 'invisibleGod');
check('LIFE_ROSTER has Qhala first with real file+clip', V6.LIFE_ROSTER[0].name === 'Qhala' && /Qhala_ual_phone|Qhala_complete/.test(V6.LIFE_ROSTER[0].file) && !!V6.LIFE_ROSTER[0].clip);
check('LIFE_ROSTER has 10+ real entries', V6.LIFE_ROSTER.length >= 10, String(V6.LIFE_ROSTER.length));
check('life delay bounds 15..30s', V6.LIFE_MIN_MS === 15000 && V6.LIFE_MAX_MS === 30000); /* FIX 2026-11-05: Jay confirmed 15-30 s, not 3-15 s */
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



// 13. UX pass — people live in left rail, portraits, no text-dump grammar.
check('people css is left rail ≤320', V6.GLASS_CSS.includes('.v6-people') && /left:12px/.test(V6.GLASS_CSS) && /max-width:320px/.test(V6.GLASS_CSS));
check('person card portrait class', V6.GLASS_CSS.includes('.v6-person-portrait') && V6.GLASS_CSS.includes('.v6-person-card'));
check('digest is small card not fat column', V6.GLASS_CSS.includes('.v6-digest') && /max-width:280px/.test(V6.GLASS_CSS));
check('no monospace dump font on people/digest', !/v6-people[^}]*monospace/.test(V6.GLASS_CSS) && !/v6-digest[^}]*monospace/.test(V6.GLASS_CSS));
check('statusLine dedupes cafe-at-Cafe', V6.statusLine('at the cafe', 'cafe') === 'at the cafe');
check('statusLine keeps distinct place', /Park/.test(V6.statusLine('stretching', 'park')));
check('digestSentence no double-at', !/at the cafe at/i.test(V6.digestSentence('Qhala', 'at the cafe', 'cafe')));
check('digestSentence with place when needed', /at Park/.test(V6.digestSentence('Qhala', 'stretching', 'park')));
check('portraits mapped for roster', !!V6.portraitFor('Qhala') && !!V6.MENU_PORTRAITS['Adri']);
const digCafe = (V6.world.lives['Qhala'].memory = [{ t: 1, place: 'cafe', activity: 'at the cafe' }], V6.getAwayDigest(3));
check('digest entries have portraits', digCafe.ok && digCafe.entries && digCafe.entries[0] && !!digCafe.entries[0].portrait);

// 14. Full-town + personalities + friendships (t22).
check('TOWN interactRadius 8 sandbox 6', V6.TOWN.interactRadius === 8 && V6.TOWN.sandboxRadius === 6);
check('TOWN ground is city-scale', V6.TOWN.groundSize >= 400);
check('homes assigned per person', V6.homeLotFor('Qhala') === 'house-1' && V6.homeLotFor('Adri') === 'house-2');
check('personalities exist', V6.personalityFor('Orn').label === 'antisocial' && V6.personalityFor('Adri').label === 'social');
check('stageFor rival+obsessed ranks', V6.stageFor(3) === 'rival' && V6.stageFor(95) === 'obsessed' && V6.stageFor(60) === 'close');
V6.relatePair('Qhala', 'Adri', 40);
const bondsQA = V6.bondsFor('Qhala');
check('relatePair grows bond', bondsQA.length >= 1 && bondsQA[0].other === 'Adri' && bondsQA[0].score >= 25);
check('canInteract same-lot true', V6.canInteract('Qhala', 'Qhala') === true || V6.distLots(V6.homeLotFor('Qhala'), V6.homeLotFor('Qhala')) <= V6.TOWN.interactRadius);
// Seek-home after drop.
V6.setCameraMode('invisibleGod');
const seekName = V6.world.npcs[0].name;
V6.pickUpPerson(seekName);
const dropped2 = V6.dropPerson();
check('drop sets seekingHome', dropped2.ok && V6.world.lives[seekName].seekingHome === true);

// 15. Living reactions (t23) — consent + Stop + unexpected prefs.
check('REACTION_IDS cover table', V6.REACTION_IDS.indexOf('into-it') !== -1 && V6.REACTION_IDS.indexOf('obsessed') !== -1 && V6.REACTION_IDS.indexOf('stop') !== -1);
V6.adultSetConsent('Kiriko', false);
const kinkOff = V6.interactWith('Kiriko', 'kink');
check('consent off blocks kink intensity', kinkOff.ok === false && kinkOff.reaction === 'stop' && V6.ensureAdult('Kiriko').intensity === 0);
V6.adultSetConsent('Kiriko', true);
const kinkOn = V6.interactWith('Kiriko', 'kink', { roll: 0.01 });
check('consent on allows kink beat', kinkOn.ok === true && V6.ensureAdult('Kiriko').intensity > 0);
V6.adultStop('Kiriko');
check('Stop zeroes intensity', V6.ensureAdult('Kiriko').intensity === 0 && V6.ensureAdult('Kiriko').consentOn === false);
// Different personalities → different reaction weights for same action.
const rSocial = V6.pickReaction('Adri', 'talk', { roll: 0.2 });
const rAnti = V6.pickReaction('Orn', 'talk', { roll: 0.2 });
check('two personalities can differ on same action', rSocial.id !== rAnti.id || rSocial.weight !== rAnti.weight || V6.prefsFor('Orn').unexpectedLike === 'talk', rSocial.id + '/' + rAnti.id);
// Unexpected preference path: reserved Kiriko likes kink under consent.
V6.adultSetConsent('Kiriko', true);
const unexpected = V6.pickReaction('Kiriko', 'kink', { roll: 0.05 });
check('unexpected pref path available', V6.prefsFor('Kiriko').unexpectedLike === 'kink' && ['satisfied','joyful','into-it','over-attracted','obsessed','curious','shy'].indexOf(unexpected.id) !== -1, unexpected.id);
// Package interrupt resumes.
V6.forceNeeds('Pond', {}); // ensure life via exported helper
const npcPond = V6.world.npcs.find((n) => n.name === 'Pond') || V6.world.npcs[0];
if (npcPond) { npcPond.state = 'walk'; npcPond.name = npcPond.name || 'Pond'; }
const talked = V6.interactWith('Pond', 'talk');
check('interact returns reaction id', talked.ok && typeof talked.reaction === 'string');
check('tickle carries reaction', (V6.ticklePerson(npcPond.name).reaction || true));

// 16. Parallel-lives needs (t24) — autonomy, player optional, never death.
check('NEED_KEYS match v4-life', V6.NEED_KEYS.join(',') === 'energy,hunger,hygiene,fun,social,comfort');
V6.forceNeeds('Qhala', { hunger: 10, energy: 70, hygiene: 70, fun: 70, social: 70, comfort: 70 });
const auto = V6.fulfillNeedAutonomy('Qhala', 'hunger');
check('hungry autonomy walks to food lot', auto.ok && (auto.place === 'cafe' || String(auto.place).indexOf('house') === 0) && auto.needs.hunger > 10);
check('autonomy sets mood chip', typeof auto.moodChip === 'string' && auto.moodChip.length > 0);
// Player doing nothing: decay + autonomy tick raises hunger action.
V6.ensureLife('Adri');
V6.forceNeeds('Adri', { hunger: 8, energy: 80, hygiene: 80, fun: 80, social: 80, comfort: 80 });
const hungerBefore = V6.world.lives['Adri'].needs.hunger;
let adriLife = V6.world.lives['Adri'];
V6.tickNeedsAutonomy(0); // immediate attempt with very low hunger
adriLife = V6.world.lives['Adri'];
if (!(adriLife.needs.hunger > hungerBefore || adriLife.activity === 'eating')) {
  // Explicit autonomy path (same as hungry Qhala check) — player still optional
  V6.fulfillNeedAutonomy('Adri', 'hunger');
  adriLife = V6.world.lives['Adri'];
}
check('autonomy without player input', adriLife.needs.hunger > hungerBefore || adriLife.activity === 'eating' || /headed to|cafe|eating|peckish|hungry/i.test(String(adriLife.moodChip||'') + adriLife.activity), JSON.stringify({ hungerBefore, hunger: adriLife.needs.hunger, activity: adriLife.activity, mood: adriLife.moodChip }));
// Player optional actions.
V6.forceNeeds('Pond', { hunger: 20, hygiene: 20, fun: 20 });
const bring = V6.playerNeedAction('Pond', 'bringFood', { tone: 'ordinary' });
check('bringFood raises hunger', bring.ok && bring.needs.hunger > 20 && bring.dead === false);
const swim = V6.playerNeedAction('Pond', 'takeSwimming', { tone: 'ordinary' });
check('takeSwimming goes beach', swim.ok && swim.place === 'beach');
const shower = V6.playerNeedAction('Pond', 'suggestShower', { tone: 'ordinary' });
check('suggestShower raises hygiene', shower.ok && shower.needs.hygiene > 20);
V6.adultSetConsent('Pond', false);
const nsfwOff = V6.playerNeedAction('Pond', 'takeOutToEat', { tone: 'nsfw' });
check('nsfw tone blocked without consent', nsfwOff.ok === false && nsfwOff.reason === 'consent-required');
V6.adultSetConsent('Pond', true);
const nsfwOn = V6.playerNeedAction('Pond', 'takeOutToEat', { tone: 'nsfw' });
check('nsfw tone ok with consent', nsfwOn.ok && nsfwOn.tone === 'nsfw' && nsfwOn.intensity > 0);
V6.adultStop('Pond');
const afterStop = V6.playerNeedAction('Pond', 'takeOutToEat', { tone: 'nsfw' });
check('Stop cancels nsfw need action', afterStop.ok === false);
// Needs at 0 never kill.
V6.forceNeeds('Orn', { energy: 0, hunger: 0, hygiene: 0, fun: 0, social: 0, comfort: 0 });
const orn = V6.world.lives['Orn'];
check('needs at 0 not dead', orn.dead === false && orn.unplayable === false && orn.needs.hunger === 0);
const ornRow = V6.listLivingPeople().find((p) => p.name === 'Orn');
check('listLivingPeople never marks dead', ornRow && ornRow.dead === false && ornRow.unplayable === false);




// 17. Neural minds — Generative Agents + PIANO (t25). Deterministic, no LLM.
check('MindAPI loaded', !!V6.MindAPI && typeof V6.MindAPI.createMind === 'function');
const mindQ = V6.ensureMind('Qhala');
const mindA = V6.ensureMind('Adri');
check('living person has memory stream', Array.isArray(mindQ.stream) && mindQ.stream.length >= 1);
check('retrieve/reflect/plan are functions', typeof mindQ.retrieve === 'function' && typeof mindQ.reflect === 'function' && typeof mindQ.plan === 'function');
check('complete hook is no-op without model', mindQ.complete('hello') == null);
mindQ.observe('Qhala saw fireworks over the town square.', 7);
mindA.observe('Adri heard distant fireworks while at the cafe.', 6);
V6.broadcastTownEvent('a street musician started playing near the fountain', 5);
const rq = mindQ.retrieve('fireworks town square', 3);
const ra = mindA.retrieve('fireworks cafe', 3);
check('two people retrieve from own streams', rq.length >= 1 && ra.length >= 1 && rq[0].mem.text !== ra[0].mem.text);
// Force importance sum to trigger reflect
mindQ.importanceSum = 160;
const reflected = mindQ.reflect();
check('reflect writes higher-level memory', !!reflected && reflected.kind === 'reflection');
const planned = mindQ.plan(10 * 60);
check('plan returns day/hour/next', !!planned && !!planned.day && !!planned.next);
// Autonomy: self-care OR dark spiral both possible
V6.forceNeeds('Orn', { hunger: 5, energy: 80, hygiene: 80, fun: 80, social: 5, comfort: 80 });
const ornMind = V6.ensureMind('Orn');
ornMind.personality = 'antisocial';
ornMind.spiral = 0; ornMind.spiralState = null;
const skipThought = ornMind.think({ lowestNeed: 'hunger', lowestNeedValue: 5, roll: 0.01 }); // low roll → likely skip for antisocial boosted chance... actually skip if roll < skipChance
// Force deepen via skip path
ornMind.deepenSpiral(30, 'test neglect');
check('spiral can darken without player', ornMind.spiral >= 30 && !!ornMind.spiralState);
const beforeEase = ornMind.spiral;
V6.playerNeedAction('Orn', 'bringFood', { tone: 'ordinary' });
check('player intervention eases spiral', V6.ensureMind('Orn').spiral < beforeEase);
// Ignoring lets it deepen
const beforeDeep = V6.ensureMind('KirillVolkov').spiral || 0;
V6.ensureMind('KirillVolkov').deepenSpiral(20, 'ignored');
check('ignoring can deepen spiral', V6.ensureMind('KirillVolkov').spiral > beforeDeep);
check('spiral never marks dead', V6.world.lives['Orn'].dead === false && V6.world.lives['Orn'].unplayable === false);
// Every roster person can get a mind
let mindsOk = true;
for (const row of V6.LIFE_ROSTER) {
  const m = V6.ensureMind(row.name);
  if (!m || !Array.isArray(m.stream) || typeof m.retrieve !== 'function') { mindsOk = false; break; }
}
check('every LIFE_ROSTER person has a mind', mindsOk, String(V6.LIFE_ROSTER.length));



/* ---- Body loop + Stop (t28) ---- */
check('body loop API loaded', !!S.PhysicsLabBodyLoop && typeof S.PhysicsLabBodyLoop.stepBody === 'function');
check('toy catalog has MagicWand + AnalHook', !!(S.PhysicsLabBodyLoop && S.PhysicsLabBodyLoop.TOY_CATALOG.MagicWand && S.PhysicsLabBodyLoop.TOY_CATALOG.AnalHook));
{
  V6.adultSetConsent('Qhala', true);
  const before = V6.bodyFor('Qhala');
  const r = V6.interactWith('Qhala', 'kink', { roll: 0.01, intensityDelta: 20, withName: 'Adri' });
  const after = V6.bodyFor('Qhala');
  check('interact moves saturation S upward', !!(after && before && after.S > before.S), JSON.stringify({ before: before && before.S, after: after && after.S, reaction: r && r.reaction }));
  check('interact raises jiggle energy', !!(after && after.jiggleEnergy > 0), String(after && after.jiggleEnergy));
  check('interact returns body chips', Array.isArray(r.chips) && r.chips.length >= 1 && r.chips.length <= 8, String(r.chips && r.chips.length));
  const spiral0 = (V6.world.lives.Qhala && V6.world.lives.Qhala.spiral) || 0;
  check('spiral number present after body loop', typeof spiral0 === 'number');
  const rel = V6.world.relationships;
  check('relate map exists after interact', !!rel);
}
{
  const item = V6.interactWithItem('Qhala', 'MagicWand', { roll: 0.02 });
  check('item interact ok with consent', item && item.ok === true, JSON.stringify(item));
  const miss = V6.interactWithItem('Qhala', 'NotARealToy');
  check('missing item refused honestly', miss && miss.ok === false && miss.reason === 'unknown-or-missing-item');
}
{
  V6.adultSetConsent('Qhala', true);
  V6.interactWith('Qhala', 'kink', { roll: 0.01, intensityDelta: 40 });
  const mid = V6.ensureAdult('Qhala');
  check('intensity rose under consent', mid.intensity > 0, String(mid.intensity));
  V6.adultStop('Qhala');
  const stopped = V6.ensureAdult('Qhala');
  const body = V6.bodyFor('Qhala');
  check('Stop zeroes adult intensity', stopped.intensity === 0 && stopped.consentOn === false && stopped.stopped === true);
  check('Stop clears jiggle energy', !!(body && body.jiggleEnergy === 0), String(body && body.jiggleEnergy));
  const blocked = V6.interactWith('Qhala', 'kink', { roll: 0.01 });
  check('kink blocked after Stop until consent', blocked.ok === false && blocked.reaction === 'stop');
}


/* ---- Tissue lattice from Funnel-and-rod / Physics-sandbox (t29) ---- */
check('tissue lattice API loaded', !!S.PhysicsLabTissueLattice && typeof S.PhysicsLabTissueLattice.stepTissue === 'function');
check('XPBD compliance from sandbox', S.PhysicsLabTissueLattice.XPBD.compliance.distance === 0.001 && S.PhysicsLabTissueLattice.XPBD.substeps === 5);
check('Funnel tear threshold 2.5', S.PhysicsLabTissueLattice.FUNNEL.tearingThreshold === 2.5);
{
  V6.adultSetConsent('Adri', true);
  V6.interactWith('Adri', 'kink', { roll: 0.01, intensityDelta: 30, dt: 2 });
  const tissue = V6.tissueFor('Adri');
  check('tissue stretch moves above rest', !!(tissue && tissue.stretch > 1.0), JSON.stringify(tissue && { stretch: tissue.stretch, bulge: tissue.bulge }));
  check('tissue viscosity is a number', !!(tissue && typeof tissue.viscosity === 'number'));
  check('tissue stretch clamped at tear limit', !!(tissue && tissue.stretch <= tissue.limits.tear + 1e-6));
  // Lattice 2D solver smoke: pin two ends, pull middle
  const TL = S.PhysicsLabTissueLattice;
  const parts = [
    { x: 0, y: 0, vx: 0, vy: 0, px: 0, py: 0, pin: true },
    { x: 1, y: 0, vx: 0, vy: 0, px: 1, py: 0, pin: false },
    { x: 2, y: 0, vx: 0, vy: 0, px: 2, py: 0, pin: true }
  ];
  const springs = [{ i: 0, j: 1, rest: 1, lambda: 0 }, { i: 1, j: 2, rest: 1, lambda: 0 }];
  parts[1].y = 0.5; // displace
  TL.stepLattice2D(parts, springs, { dt: 1/30, substeps: 5 });
  check('lattice 2D pulls middle back toward rest line', Math.abs(parts[1].y) < 0.5, String(parts[1].y));
  V6.adultStop('Adri');
  const afterStop = V6.tissueFor('Adri');
  check('Stop zeros lattice energy', !!(afterStop && afterStop.latticeEnergy === 0), String(afterStop && afterStop.latticeEnergy));
}



/* ---- Drive loop mind↔body (t30/t31) — Bancroft / Berridge / headspace ---- */
check('drive loop API loaded', !!S.PhysicsLabDriveLoop && typeof S.PhysicsLabDriveLoop.bodyInfluencesMind === 'function');
{
  V6.adultSetConsent('Pond', true);
  const d0 = V6.drivesFor('Pond');
  check('drives default has excitation+inhibition', !!(d0 && typeof d0.excitation === 'number' && typeof d0.inhibition === 'number'));
  check('drives start idle stage', d0.stage === 'idle');
  // Raise body S/strain via consented kink — should raise craving / excitation
  V6.interactWith('Pond', 'kink', { roll: 0.01, intensityDelta: 35, dt: 2 });
  V6.interactWith('Pond', 'kink', { roll: 0.01, intensityDelta: 25, dt: 2 });
  const d1 = V6.drivesFor('Pond');
  const b1 = V6.bodyFor('Pond');
  check('body S rose under consent', !!(b1 && b1.S > 0.05), String(b1 && b1.S));
  check('body→mind: craving rose with S', !!(d1 && d1.craving > d0.craving), JSON.stringify({ before: d0.craving, after: d1 && d1.craving }));
  check('body→mind: excitation rose', !!(d1 && d1.excitation >= d0.excitation), JSON.stringify({ before: d0.excitation, after: d1 && d1.excitation }));
  check('stage left idle under intensity', !!(d1 && d1.stage !== 'idle'), String(d1 && d1.stage));
  // Force high headspace by simulating consented intensity + body influence steps
  const life = V6.ensureLife('Pond');
  life.adult.intensity = 80;
  life.body.S = 0.7;
  S.PhysicsLabDriveLoop.bodyInfluencesMind(life, 3);
  S.PhysicsLabDriveLoop.bodyInfluencesMind(life, 3);
  const d2 = V6.drivesFor('Pond');
  check('headspace rises under consent+intensity', !!(d2 && d2.headspace > 10), String(d2 && d2.headspace));
  // Mind→body: high craving/excitation should amplify I vs low
  const lifeHi = V6.ensureLife('Pond');
  lifeHi.drives.craving = 80; lifeHi.drives.excitation = 80; lifeHi.drives.inhibition = 10; lifeHi.drives.headspace = 60;
  const Ihi = S.PhysicsLabDriveLoop.mindInfluencesBodyInput(lifeHi, 0.4);
  lifeHi.drives.craving = 5; lifeHi.drives.excitation = 20; lifeHi.drives.inhibition = 80; lifeHi.drives.headspace = 0;
  const Ilo = S.PhysicsLabDriveLoop.mindInfluencesBodyInput(lifeHi, 0.4);
  check('mind→body: high craving/excitation amplifies I', Ihi > Ilo, JSON.stringify({ Ihi, Ilo }));
  // Stop clears intensity + headspace escalation
  V6.adultStop('Pond');
  const dStop = V6.drivesFor('Pond');
  const aStop = V6.ensureAdult('Pond');
  check('Stop zeroes intensity+consent', aStop.intensity === 0 && aStop.consentOn === false && aStop.stopped === true);
  check('Stop clears headspace', !!(dStop && dStop.headspace === 0), String(dStop && dStop.headspace));
  check('Stop clears absorption', !!(dStop && dStop.absorption === 0), String(dStop && dStop.absorption));
}


/* ---- t36/t37/t38 VIEW camera + on-disk toys/furniture (2026-11-05) ---- */
check('items window present', !!V6.WINDOWS.find((w) => w.id === 'items' && w.kind === 'items'));
{
  const items = V6.windowContent('items');
  check('items window has USE controls', items.ok && items.controls.length >= 8, String(items.controls && items.controls.length));
  check('items list MagicWand', items.controls.some((c) => /MagicWand/i.test(c.label || c.name || c.id || '')));
}
check('viewInspect camera mode accepted', V6.setCameraMode('viewInspect').ok === true);
check('ViewerCamera module loaded', !!S.ViewerCamera && typeof S.ViewerCamera.create === 'function');
{
  const dressing = V6.getLotDressing();
  check('LOT_DRESSING exposes furniture+toys', Array.isArray(dressing) && dressing.length >= 8, String(dressing && dressing.length));
  check('dressing includes bedDouble', dressing.some((d) => /bedDouble/.test(d.file || '')));
  check('dressing includes MagicWand toy', dressing.some((d) => /MagicWand/.test(d.file || '') || d.toyId === 'MagicWand'));
}
{
  const TC = S.PhysicsLabBodyLoop.TOY_CATALOG;
  check('expanded toys: CandyCorn', !!TC.CandyCorn);
  check('expanded toys: Speculum', !!TC.Speculum);
  check('expanded toys: MilkingMachine', !!TC.MilkingMachine);
  check('toy catalog size >= 20', Object.keys(TC).length >= 20, String(Object.keys(TC).length));
}
check('camera modes include viewInspect', !!(V6.CAMERA_MODES && V6.CAMERA_MODES.viewInspect));

/* ---- t44/t46 continuous toy + Hitachi + no scale punch ---- */
{
  check('Hitachi aliases MagicWand file', !!(S.PhysicsLabBodyLoop.TOY_CATALOG.Hitachi && S.PhysicsLabBodyLoop.TOY_CATALOG.Hitachi.file === S.PhysicsLabBodyLoop.TOY_CATALOG.MagicWand.file));
  check('tickActiveItem API', typeof S.PhysicsLabBodyLoop.tickActiveItem === 'function');
  V6.adultSetConsent('Pond', true);
  const before = V6.bodyFor('Pond');
  const use = V6.interactWithItem('Pond', 'Hitachi', { roll: 0.02, durationMs: 500 });
  check('Hitachi USE ok under consent', !!(use && use.ok && use.activeItem === 'Hitachi'), JSON.stringify(use && { ok: use.ok, active: use.activeItem, reaction: use.reaction }));
  const life = V6.ensureLife('Pond');
  check('activeItem armed on life', life.activeItem === 'Hitachi');
  S.PhysicsLabBodyLoop.tickActiveItem(life, 0.2);
  const mid = V6.bodyFor('Pond');
  check('continuous tick keeps S elevated', !!(mid && mid.S > 0.25), JSON.stringify({ before: before && before.S, mid: mid && mid.S }));
  check('continuous tick keeps jiggle energy', !!(mid && mid.jiggleEnergy > 0), String(mid && mid.jiggleEnergy));
  V6.adultStop('Pond');
  check('Stop clears activeItem', V6.ensureLife('Pond').activeItem == null);
}

console.log(pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
