// Roster pattern tests — run: node roster-patterns.test.mjs (exit 0 = all pass)
import assert from 'node:assert';
import {
  createGameMode, createCreator, createPoseLibrary, createGazeProximity,
  createRoom, createEmoteWheel, createMeter, createGuideWind, createTraitCombo,
  createNeeds, createAwareness, createCrops, createSchedule, createPersonality,
  createFlags, createModRegistry, demo,
} from '../../integrated-rebuild/modules/roster-patterns.js';

let n = 0; const ok = (c, name) => { assert.ok(c, name); n += 1; console.log(`PASS ${n}: ${name}`); };

const gm = createGameMode(); ok(gm.start() === 'playing', 'Lyra: game mode starts');
ok(gm.useAbility('dash') === true, 'Lyra: ability use');
ok(gm.useAbility('dash') === false, 'Lyra: ability cooldown blocks reuse');
const cr = createCreator(); ok(cr.preset('curvy') && cr.values().bust === 0.85, 'HS2: curvy preset');
const r1 = createCreator().randomize(7), r2 = createCreator().randomize(7);
ok(JSON.stringify(r1) === JSON.stringify(r2), 'HS2: seeded randomize is repeatable');
const pl = createPoseLibrary(); ok(pl.pose('waving').armR === 1.0, 'Koikatsu: waving pose');
ok(pl.expression('smile').smile === 0.8, 'Koikatsu: smile expression');
const gz = createGazeProximity(); const att = gz.attention(0.9, 1.0);
ok(att.zone === 'near' && gz.touchResponse(att.value, att.zone) === 'warm', 'VR Kanojo: near+look = warm');
const rm = createRoom(); ok(rm.interact('lamp').state === 'on', 'VR Paradise: lamp toggles');
const em = createEmoteWheel(); ok(em.trigger('wave', 50) && em.active() === 'wave', 'Fortnite: emote triggers');
const mt = createMeter(); ok(mt.spend(20) && mt.value() === 80, 'SF6/Tekken/WWE: meter spends');
mt.activateHeat(60000); ok(mt.heatActive() === true, 'Tekken: heat window active');
const gw = createGuideWind(); gw.setObjective(90); ok(gw.guide() === 'right', 'Ghost: guide wind right');
const tc = createTraitCombo();
ok(tc.combine('spark', 'flow') === 'steam' && tc.combine('flow', 'spark') === 'steam', 'Genshin: combo both orders');
const nd = createNeeds(); nd.tick(); ok(nd.mood() === 'happy', 'Sims: mood from needs');
const aw = createAwareness(); ok(aw.sense(4, true, 0.2).state === 'alert', 'TLOU2: close+seen = alert');
const cp = createCrops(); const fi = cp.plant('tomato', 2, 'summer');
cp.advanceDay(); ok(cp.harvest(fi) === null, 'Stardew: not ready early');
cp.advanceDay(); ok(cp.harvest(fi) === 'tomato', 'Stardew: harvest when grown');
const sc = createSchedule(); sc.planDay(1, 'morning', 'talk');
ok(sc.planned(1, 'morning') === 'talk' && sc.rankUp('friend') === 1, 'Persona: calendar + rank');
const ps = createPersonality({ humor: 0.9 }); ok(ps.idlePick() === 'joke', 'Tomodachi: top trait drives idle');
const fl = createFlags(); fl.choose('quest1', 'help'); ok(fl.get('quest1') === 'help', 'Witcher/House Party: choice flag');
const mr = createModRegistry(); mr.add('mod-a', ['physics']); mr.add('mod-b', ['physics']);
ok(mr.conflicts().length === 1, 'Skyrim: mod conflict detected');
const d = demo(); ok(d.gameMode === 'playing' && d.harvest === 'tomato' && d.modConflicts.length === 1, 'demo() runs every system');
console.log(`ALL ${n} ROSTER PATTERN TESTS PASS`);
