import assert from 'node:assert/strict';
import { BRAIN_STATES, pickIdle, REACTIONS, react, SLOW_GAINS, applyInteraction,
  FAST_TRACK_ACTS, tryFastTrack, negotiateDs, aftercare, skipAftercare,
  DIALOGUE_TREES, dialogueChoiceAvailable, runDialogueStep, tickBrain, newNpcState, stageForLust } from '../src/brain.mjs';
import { scheduleAt } from '../../life-sim/src/needs.mjs';
import { seededRand } from '../../world/src/island.mjs';
let pass = 0; const ok = (n, f) => { f(); pass++; console.log('PASS', n); };
ok('idle picks are deterministic with seeded rand + personality boosts', () => {
  const a = pickIdle(seededRand(7), 'shy'), b = pickIdle(seededRand(7), 'shy');
  assert.equal(a, b);
  assert.ok(['look-around', 'stretch', 'hum-a-tune', 'watch-the-sea', 'practice-a-step', 'check-phone'].includes(a));
});
ok('reactions vary by stage; touch refused while Unaware', () => {
  assert.equal(react('touch', 'Unaware').allowed, false);
  assert.equal(react('touch', 'Awakened').allowed, true);
  assert.ok(react('greet', 'Frenzy').line.length > 5);
  assert.ok(react('compliment', 'Curious', 'shy').line.includes('ducks her head'));
  assert.equal(react('unknown-action', 'Curious').allowed, true);
});
ok('slow path: lust grows a little per interaction, capped per act by stage', () => {
  let s = newNpcState();
  s = applyInteraction(s, 'greet');
  assert.equal(s.affection, 2); assert.ok(s.lust <= 3); assert.equal(s.stage, 'Unaware');
  for (let i = 0; i < 30; i++) s = applyInteraction(s, 'questHelp', 1.2);
  assert.ok(s.affection > 50 && s.stage !== 'Unaware');
});
ok('fast-track refused without consent / trust / stage', () => {
  const s = newNpcState();
  assert.match(tryFastTrack(s, 'first-time-done-right', { consent: false }).reason, /Consent/);
  const t = { ...newNpcState(), affection: 50, lust: 30, stage: 'Curious' };
  assert.match(tryFastTrack(t, 'first-time-done-right', { consent: false }).reason, /Consent/);
  assert.match(tryFastTrack({ ...newNpcState(), affection: 10, lust: 30 }, 'first-time-done-right', { consent: true }).reason, /Trust too low/);
  assert.match(tryFastTrack({ ...newNpcState(), affection: 50, lust: 10 }, 'first-time-done-right', { consent: true }).reason, /Stage too low/);
  assert.match(tryFastTrack(s, 'no-such-act', { consent: true }).reason, /Unknown/);
});
ok('fast-track skyrockets lust once, stores memory flag, repeats fade', () => {
  let s = { affection: 60, lust: 30, stage: 'Curious', flags: [] };
  const r1 = tryFastTrack(s, 'first-time-done-right', { consent: true });
  assert.equal(r1.ok, true); assert.equal(r1.jump, 30); assert.equal(r1.firstTime, true);
  assert.equal(r1.state.lust, 60); assert.equal(r1.state.stage, 'Frenzy'); // canonical 0/20/40/60/85: lust 60 is Frenzy, not Awakened
  assert.ok(r1.state.flags.includes('unforgettable-first-time'));
  const r2 = tryFastTrack(r1.state, 'first-time-done-right', { consent: true });
  assert.equal(r2.jump, 12); assert.equal(r2.firstTime, false); // 30 * 0.4
});
ok('aftercare skipped blocks repeat fast-track; aftercare restores + affection', () => {
  let s = { affection: 60, lust: 30, stage: 'Curious', flags: [] };
  const d = negotiateDs(s, { consent: true, role: 'submissive', limits: ['no-marks'] });
  assert.equal(d.ok, true); assert.ok(d.state.flags.includes('ds-agreed'));
  assert.equal(negotiateDs(s, { consent: false }).ok, false);
  let s2 = skipAftercare(d.state);
  const blocked = tryFastTrack(s2, 'first-time-done-right', { consent: true, aftercareDone: false });
  assert.equal(blocked.ok, false); assert.match(blocked.reason, /Aftercare/);
  const ac = aftercare(s2);
  assert.equal(ac.ok, true); assert.equal(ac.state.affection, 65); assert.ok(!ac.state.flags.includes('skipped-aftercare'));
});
ok('dialogue tree runs with our own lines; effects apply; unknown node throws', () => {
  const tree = DIALOGUE_TREES.adri_first_meet;
  const s0 = newNpcState();
  const step = runDialogueStep(tree, 'adri-1', 1, s0); // compliment
  assert.match(step.line, /Adri/); assert.equal(step.state.affection, 4);
  assert.equal(step.nextNodeId, 'adri-smile');
  const step2 = runDialogueStep(tree, 'adri-smile', 0, step.state);
  assert.equal(step2.nextNodeId, 'adri-end');
  assert.throws(() => runDialogueStep(tree, 'nope', 0, s0), /Unknown dialogue node/);
  // gated choice helper
  assert.equal(dialogueChoiceAvailable({ requires: { minAffection: 50 } }, s0), false);
  assert.equal(dialogueChoiceAvailable({ requires: { flag: 'lake-lesson-promised' } }, { ...s0, flags: ['lake-lesson-promised'] }), true);
  const q = runDialogueStep(DIALOGUE_TREES.qhala_lake, 'qhala-1', 1, s0);
  assert.equal(q.nextNodeId, 'qhala-lesson');
  const q2 = runDialogueStep(DIALOGUE_TREES.qhala_lake, 'qhala-lesson', 0, q.state);
  assert.ok(q2.state.flags.includes('lake-lesson-promised'));
});
ok('brain tick: sleep at night, schedule by day, talk when player near + lonely', () => {
  const npc = { slug: 'adri', state: 'idle', personality: 'warm' };
  const base = { scheduleAt, rand: seededRand(1), playerNearby: false };
  assert.equal(tickBrain(npc, { ...base, hour: 2 }).brainState, 'sleep');
  assert.equal(tickBrain(npc, { ...base, hour: 10 }).action, 'swim');
  assert.equal(tickBrain(npc, { ...base, hour: 10, playerNearby: true }).brainState, 'talk');
  assert.equal(tickBrain(npc, { ...base, hour: 10, playerNearby: true, needs: { social: 10 } }).action, 'seek-player-chat');
});
console.log(`\nNPC-AI: ${pass} tests passed`);
// ---- appended: leaning / rough / CNC tests (2026-11-04 ~23:49 order) ----
import { discoverLeaning, tryRoughAct, negotiateCnc, startCncScene, useSafeword, DOMINANCE_TYPES, LEANINGS } from '../src/brain.mjs';
ok('leaning starts undiscovered; discovery needs in-play evidence, never assumed', () => {
  const s = { ...newNpcState(), leaning: 'undiscovered' };
  assert.equal(discoverLeaning(s, 'rough', '').ok, false);
  assert.equal(discoverLeaning(s, 'rough', 'short').ok, false);
  const d = discoverLeaning(s, 'rough', 'She laughed and said faster, harder, please');
  assert.equal(d.ok, true); assert.equal(d.state.leaning, 'rough');
  assert.ok(d.state.flags.includes('leaning-rough'));
  // a stated not-rough cannot be overwritten by a later rough discovery
  const n = discoverLeaning({ ...newNpcState(), leaning: 'undiscovered' }, 'not-rough', 'She said gentle is her thing, always');
  assert.equal(discoverLeaning(n.state, 'rough', 'He assumed rough anyway').ok, false);
});
ok('rough act refused when leaning unknown or not-rough; works when discovered', () => {
  const base = { affection: 70, lust: 60, stage: 'Awakened', flags: [], leaning: 'undiscovered' };
  assert.match(tryRoughAct(base, { consent: true }).reason, /do not know her leaning/);
  assert.match(tryRoughAct({ ...base, leaning: 'not-rough' }, { consent: true }).reason, /not into rough/);
  assert.match(tryRoughAct({ ...base, leaning: 'rough' }, { consent: false }).reason, /Consent/);
  assert.match(tryRoughAct({ ...base, leaning: 'rough', lust: 10 }, { consent: true }).reason, /Stage too low/);
  const r = tryRoughAct({ ...base, leaning: 'rough' }, { consent: true });
  assert.equal(r.ok, true); assert.equal(r.jump, 20); assert.equal(r.state.lust, 80);
  assert.ok(r.state.flags.includes('unforgettable-rough'));
});
ok('CNC: never default; needs discovered curiosity + consent + safeword; safeword always stops', () => {
  const s = { ...newNpcState(), affection: 70, lust: 60, stage: 'Awakened', leaning: 'undiscovered', flags: [] };
  assert.match(negotiateCnc(s, { consent: true, safeword: 'red' }).reason, /discovered through play/);
  const d = discoverLeaning(s, 'cnc-curious', 'She whispered she likes pretending to resist');
  assert.match(negotiateCnc(d.state, { consent: true, safeword: '' }).reason, /safeword/);
  assert.match(negotiateCnc(d.state, { consent: false, safeword: 'pineapple' }).reason, /consent/);
  const n = negotiateCnc(d.state, { consent: true, safeword: 'pineapple', limits: ['no-marks'] });
  assert.equal(n.ok, true);
  assert.equal(startCncScene(newNpcState()).ok, false);
  const started = startCncScene(n.state);
  assert.equal(started.ok, true); assert.equal(started.state.cnc.active, true);
  assert.equal(useSafeword(started.state, 'wrong').ok, false); // wrong word: scene continues
  assert.equal(useSafeword(started.state, 'wrong').state.cnc.active, true);
  const stopped = useSafeword(started.state, 'pineapple');
  assert.equal(stopped.ok, true); assert.equal(stopped.state.cnc.active, false);
  assert.ok(stopped.state.flags.includes('safeword-respected'));
  assert.equal(useSafeword(stopped.state, 'pineapple').ok, false); // no active scene
});
ok('dominance taxonomy exists as design labels; gentle path reaches Insatiable without rough', () => {
  assert.ok(DOMINANCE_TYPES.includes('rough-play') && DOMINANCE_TYPES.includes('gentle-guide'));
  assert.ok(LEANINGS.includes('not-rough') && LEANINGS.includes('undiscovered'));
  let s = { affection: 60, lust: 30, stage: 'Curious', flags: [], leaning: 'gentle' };
  const r = tryFastTrack(s, 'first-time-done-right', { consent: true });
  assert.equal(r.ok, true); // gentle-leaning character still skyrockets via non-rough fast track
});
console.log('NPC-AI extra: leaning/rough/CNC tests done');
