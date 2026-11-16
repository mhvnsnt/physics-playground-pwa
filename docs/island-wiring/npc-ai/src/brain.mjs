// NPC AI / BEHAVIOR — schedules, idle life, reactions, dialogue trees, affection/lust.
// Own code. Decision core: behaviour-tree-shaped tick (Selector over needs ->
// schedule -> idle), implemented as a plain FSM + utility scoring so it runs in
// node and in the browser with no engine dependency. Patterns rebuilt from observed
// design (see RESEARCH.md): Sims/Stardew daily schedules; behaviour trees as the
// industry default (Selector/Sequence/Decorator); dialogue trees gated by flags,
// affection and quest state (Fallout/BioWare pattern); companion approval meters.
// Dialogue lines below are OUR OWN original writing — nothing copied from any game.
// LUST DESIGN (labelled): slow path is the default (Basson responsive desire, 2000:
// desire often FOLLOWS closeness/arousal/context, not the other way round — so
// lust grows from shared time + touch + good context, not from a cold approach).
// Fast-track acts (Jay 2026-11-04 ~23:47 order: a first act done very well, a toy
// hitting just the right spot, an unforgettable physical moment) can SKYROCKET lust,
// but only when ALL conditions hold: trust threshold, explicit consent step, minimum
// stage, and the moment is then stored as a persistent unforgettable-moment memory
// flag that keeps paying off. D/s play is consent-gated with an aftercare step.
// The deep D/s + kink research, the act catalogue and the free-play scene builder
// belong to Group 2 (adult systems) — this module only wires the progression hooks
// and the consent/aftercare gates so Group 2 has something honest to attach to.
import { stageForLust, lustGain, STAGE_THRESHOLDS } from '../../shared/stages.mjs';
export { stageForLust };
export const BRAIN_STATES = ['idle', 'walk', 'talk', 'work', 'sleep', 'react', 'follow-schedule'];
// Idle picks, weighted; personality shifts the weights (shy idles alone, bold seeks people).
export const IDLE_ACTS = [
  { id: 'look-around', weight: 3 },
  { id: 'stretch', weight: 2 },
  { id: 'hum-a-tune', weight: 2 },
  { id: 'watch-the-sea', weight: 2 },
  { id: 'practice-a-step', weight: 1 },
  { id: 'check-phone', weight: 1 },
];
export function pickIdle(rand, personality = 'calm') {
  const boosts = { shy: { 'look-around': 2 }, bold: { 'practice-a-step': 2 }, playful: { 'hum-a-tune': 2 }, dreamy: { 'watch-the-sea': 2 } };
  const acts = IDLE_ACTS.map((a) => ({ ...a, weight: a.weight + (boosts[personality]?.[a.id] ?? 0) }));
  const total = acts.reduce((s, a) => s + a.weight, 0);
  let r = rand() * total;
  for (const a of acts) { r -= a.weight; if (r <= 0) return a.id; }
  return acts[acts.length - 1].id;
}
// Reaction table: player action -> reaction, shaped by personality + lust stage.
// Reactions are short original barks (our own lines), never copied dialogue.
export const REACTIONS = {
  greet:    { Unaware: 'Oh — hi. I didn\'t see you there.', Curious: 'Hi again. You keep turning up.', Awakened: 'There you are. I was hoping you\'d come by.', Frenzy: 'You! Come here — now.', Insatiable: 'Finally. I\'ve been waiting all day.' },
  compliment:{ Unaware: 'Oh. Um — thank you?', Curious: 'You really think so?', Awakened: 'Say that again. Slower.', Frenzy: 'Flattery will get you everywhere with me.', Insatiable: 'Keep talking like that and I won\'t behave.' },
  gift:     { Unaware: 'For me? That\'s sweet.', Curious: 'You remembered what I like!', Awakened: 'You spoil me. I like it.', Frenzy: 'A gift AND that look? Dangerous.', Insatiable: 'Everything you give me ends up on the floor eventually.' },
  touch:    { Unaware: 'Whoa — easy. We barely know each other.', Curious: 'Hm. That was... nice.', Awakened: 'Your hands are warm. Don\'t stop.', Frenzy: 'More. Don\'t ask, just more.', Insatiable: 'Yes. There. Don\'t you dare stop.' },
  tease:    { Unaware: 'Hey! Rude. ...Funny, though.', Curious: 'Oh, it\'s like that, is it?', Awakened: 'Tease me again and see what happens.', Frenzy: 'You\'re playing with fire.', Insatiable: 'Careful. I bite back now.' },
};
export function react(action, stage, personality = 'calm') {
  const table = REACTIONS[action];
  if (!table) return { line: '(She looks at you, waiting.)', allowed: true };
  // Touch before Curious is refused (consent boundary, not a mood penalty).
  if (action === 'touch' && stage === 'Unaware') return { line: table.Unaware, allowed: false, refused: true };
  const shyPrefix = personality === 'shy' && action === 'compliment' ? 'She ducks her head, smiling. ' : '';
  return { line: shyPrefix + table[stage], allowed: true };
}
// ---- Affection / lust progression ----
// affection 0..100 (relationship warmth), lust 0..100 (stage meter). Slow path:
// small gains per positive interaction, scaled by personality; lust grows mostly
// from closeness (Basson: responsive — context + touch first, desire follows).
export const SLOW_GAINS = { greet: { affection: 2, lust: 1 }, compliment: { affection: 3, lust: 1 },
  gift: { affection: 5, lust: 2 }, chat: { affection: 4, lust: 2 }, touch: { affection: 2, lust: 4 }, questHelp: { affection: 8, lust: 3 } };
export function applyInteraction(state, action, personalityGain = 1.0) {
  const g = SLOW_GAINS[action];
  if (!g) return state;
  const stage = stageForLust(state.lust);
  const affection = Math.min(100, state.affection + g.affection * personalityGain);
  const lust = Math.min(100, state.lust + lustGain(g.lust * personalityGain, stage));
  return { ...state, affection: Math.round(affection * 10) / 10, lust: Math.round(lust * 10) / 10, stage: stageForLust(lust) };
}
// Fast-track act: SKYROCKETS lust, but gated. Conditions (all required):
// trust (affection) >= 40, stage >= Curious, explicit consent flag true,
// and the act is on the allowed list for this stage. Success stores an
// unforgettable-moment memory flag; repeat acts without aftercare lose power.
export const FAST_TRACK_ACTS = {
  'first-time-done-right': { minStage: 'Curious', minAffection: 40, lustJump: 30, memoryFlag: 'unforgettable-first-time', requiresConsent: true },
  'perfect-spot':          { minStage: 'Awakened', minAffection: 55, lustJump: 25, memoryFlag: 'unforgettable-perfect-spot', requiresConsent: true },
  'unforgettable-bulge':   { minStage: 'Awakened', minAffection: 60, lustJump: 25, memoryFlag: 'unforgettable-bulge', requiresConsent: true },
};
export function tryFastTrack(state, actId, { consent = false, aftercareDone = true } = {}) {
  const act = FAST_TRACK_ACTS[actId];
  if (!act) return { ok: false, reason: `Unknown fast-track act: ${actId}`, state };
  const stageIdx = (s) => ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'].indexOf(s);
  if (act.requiresConsent && !consent) return { ok: false, reason: 'Consent step not completed — act refused, no lust change.', state };
  if (state.affection < act.minAffection) return { ok: false, reason: `Trust too low (${state.affection} < ${act.minAffection}). Build affection first.`, state };
  if (stageIdx(stageForLust(state.lust)) < stageIdx(act.minStage)) return { ok: false, reason: `Stage too low (${stageForLust(state.lust)} < ${act.minStage}).`, state };
  if (!aftercareDone && (state.flags ?? []).includes('skipped-aftercare')) return { ok: false, reason: 'Aftercare was skipped last time — she is not open to this again yet.', state };
  const already = (state.flags ?? []).includes(act.memoryFlag);
  const jump = already ? Math.round(act.lustJump * 0.4) : act.lustJump; // repeats fade; first time is the skyrocket
  const lust = Math.min(100, state.lust + jump);
  const flags = [...new Set([...(state.flags ?? []), act.memoryFlag])];
  return { ok: true, jump, firstTime: !already, state: { ...state, lust, stage: stageForLust(lust), flags,
    lastUnforgettable: already ? state.lastUnforgettable : act.memoryFlag } };
}
// D/s hook: a scene needs consent + a negotiated limit + aftercare. This module
// stores the agreement; the scene catalogue itself is Group 2's job.
export function negotiateDs(state, { role = 'submissive', limits = [], consent = false } = {}) {
  if (!consent) return { ok: false, reason: 'No D/s scene without explicit consent.', state };
  return { ok: true, state: { ...state, flags: [...new Set([...(state.flags ?? []), 'ds-agreed'])],
    ds: { role, limits, aftercareDone: false } } };
}
export function aftercare(state) {
  if (!state.ds) return { ok: false, reason: 'No D/s scene in progress.', state };
  const flags = (state.flags ?? []).filter((f) => f !== 'skipped-aftercare');
  return { ok: true, state: { ...state, flags, ds: { ...state.ds, aftercareDone: true },
    affection: Math.min(100, state.affection + 5) } };
}
export function skipAftercare(state) {
  if (!state.ds) return state;
  return { ...state, flags: [...new Set([...(state.flags ?? []), 'skipped-aftercare'])], ds: { ...state.ds, aftercareDone: false } };
}
// ---- Dialogue tree format ----
// Node: { id, speaker, line (OUR OWN text), choices: [{ text, next, requires?, effects? }] }
// requires: { minAffection?, minStage?, flag?, notFlag? }. effects: { affection?, lust?, flag? }.
export const DIALOGUE_TREES = {
  adri_first_meet: {
    start: 'adri-1',
    nodes: {
      'adri-1': { speaker: 'adri', line: 'Morning! You\'re the new face on the island, right? I\'m Adri — I run the market stall when I\'m not at the lake.',
        choices: [
          { text: 'I\'m new. What\'s worth seeing here?', next: 'adri-tour', effects: { affection: 3 } },
          { text: 'You have a lovely smile.', next: 'adri-smile', effects: { affection: 4, lust: 1 } },
          { text: 'Just passing through.', next: 'adri-bye', effects: {} },
        ] },
      'adri-tour': { speaker: 'adri', line: 'The lake at noon, the forest at dusk — and this stall, obviously. Come find me at the lake later and I\'ll show you the good swimming spot.',
        choices: [ { text: 'I\'ll hold you to that.', next: 'adri-end', effects: { affection: 3, lust: 1 } } ] },
      'adri-smile': { speaker: 'adri', line: 'Oh! ...Thank you. Nobody says things like that here. You\'re either brave or trouble.',
        choices: [ { text: 'Maybe a little of both.', next: 'adri-end', effects: { affection: 3, lust: 2 } } ] },
      'adri-bye': { speaker: 'adri', line: 'Fair enough. The island\'s small — we\'ll bump into each other.',
        choices: [ { text: '(Walk away)', next: null, effects: {} } ] },
      'adri-end': { speaker: 'adri', line: 'See you around, stranger. Don\'t be one for long.',
        choices: [ { text: '(End conversation)', next: null, effects: {} } ] },
    },
  },
  qhala_lake: {
    start: 'qhala-1',
    nodes: {
      'qhala-1': { speaker: 'qhala', line: 'The water\'s perfect and you\'re just standing there? Come in — or at least stop staring, it\'s distracting.',
        choices: [
          { text: 'Sorry — you just look amazing in the sun.', next: 'qhala-flirt', effects: { affection: 3, lust: 2 } },
          { text: 'Teach me to swim like that?', next: 'qhala-lesson', effects: { affection: 4 } },
          { text: 'I\'ll just watch from here.', next: 'qhala-watch', effects: { affection: 1 } },
        ] },
      'qhala-flirt': { speaker: 'qhala', line: 'Flattery AND honesty? You might survive this island after all.',
        choices: [ { text: '(Grin)', next: null, effects: { affection: 2, lust: 1 } } ] },
      'qhala-lesson': { speaker: 'qhala', line: 'Fine. But I don\'t go easy. Meet me here tomorrow at noon — and actually show up.',
        choices: [ { text: 'I\'ll be here.', next: null, effects: { affection: 3, flag: 'lake-lesson-promised' } } ] },
      'qhala-watch': { speaker: 'qhala', line: 'Suit yourself. The view\'s better from in here, though.',
        choices: [ { text: '(Stay and watch)', next: null, effects: {} } ] },
    },
  },
};
export function dialogueChoiceAvailable(choice, state) {
  const r = choice.requires ?? {};
  if (r.minAffection !== undefined && state.affection < r.minAffection) return false;
  if (r.minStage !== undefined && ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'].indexOf(stageForLust(state.lust)) < ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'].indexOf(r.minStage)) return false;
  if (r.flag && !(state.flags ?? []).includes(r.flag)) return false;
  if (r.notFlag && (state.flags ?? []).includes(r.notFlag)) return false;
  return true;
}
export function runDialogueStep(tree, nodeId, choiceIndex, state) {
  const node = tree.nodes[nodeId];
  if (!node) throw new Error(`Unknown dialogue node: ${nodeId}`);
  const available = node.choices.filter((c) => dialogueChoiceAvailable(c, state));
  const choice = available[choiceIndex];
  if (!choice) throw new Error(`Choice ${choiceIndex} not available at ${nodeId}`);
  const next = { ...state };
  if (choice.effects?.affection) next.affection = Math.min(100, next.affection + choice.effects.affection);
  if (choice.effects?.lust) { next.lust = Math.min(100, next.lust + lustGain(choice.effects.lust, stageForLust(next.lust))); }
  if (choice.effects?.flag) next.flags = [...new Set([...(next.flags ?? []), choice.effects.flag])];
  next.stage = stageForLust(next.lust);
  return { nextNodeId: choice.next, state: next, line: node.line };
}
// ---- Brain tick: schedule first, needs second, idle last (Selector order) ----
export function tickBrain(npc, ctx) {
  // npc: { slug, state, pos, area }; ctx: { hour, needs, scheduleAt, rand, playerNearby }
  const slot = ctx.scheduleAt(npc.slug, ctx.hour);
  if (slot?.activity === 'sleep') return { ...npc, brainState: 'sleep', area: slot.area, action: 'sleep' };
  if (ctx.playerNearby && ctx.needs && ctx.needs.social < 30) return { ...npc, brainState: 'talk', action: 'seek-player-chat' };
  if (ctx.playerNearby) return { ...npc, brainState: 'talk', action: 'greet-player' };
  if (slot) return { ...npc, brainState: 'follow-schedule', area: slot.area, action: slot.activity };
  return { ...npc, brainState: 'idle', action: pickIdle(ctx.rand ?? Math.random, npc.personality ?? 'calm') };
}
export function newNpcState() { return { affection: 0, lust: 0, stage: 'Unaware', flags: [] }; }

// ---- Hidden leanings: rough / fast / CNC / dominance types (Jay 2026-11-04 ~23:49) ----
// RESEARCH, labelled (see RESEARCH.md for sources):
// - Fantasy is common, behaviour is rarer (fantasy-vs-behaviour gap): Bivona &
//   Critelli 2009 (355 women): 62% had a force/overpowered fantasy; Lehmiller 2018
//   (4,000+ US adults): 61% of women fantasised about being forced; de Neef 2019:
//   69% had BDSM fantasies, 47% had engaged at least once; NCSF 2024: 30% spanking,
//   22% roleplay, 20% bondage. Representative past-year behaviour is far lower
//   (Richters 2003: 2% men / 1% women past-year BDSM). Only ~1 in 5 feel comfortable
//   telling a partner about kink (Bowling 2024) — underreporting is real.
// - Jay's "most are into it secretly" is ANECDOTE from his experience: it matches
//   the published FANTASY numbers (~60%), NOT the behaviour numbers. Never presented
//   as universal fact, and never assumed about any character.
// DESIGN RULE (hard): a character's hidden leaning is DISCOVERED through play and
// never assumed. Leaning starts 'undiscovered'; it is set only by in-play evidence
// (a dialogue choice / reaction where SHE expresses it). Some characters are not
// into rough/CNC at all ('not-rough' / 'not-cnc') and their gentle path is equally
// complete — the slow path + non-rough fast-track acts above reach Insatiable too.
export const DOMINANCE_TYPES = ['gentle-guide', 'firm-command', 'rough-play', 'service-devotion', 'brat-tamer', 'switch'];
export const LEANINGS = ['undiscovered', 'gentle', 'rough', 'cnc-curious', 'not-rough', 'not-cnc', 'switch'];
export function discoverLeaning(state, leaning, evidence) {
  if (!LEANINGS.includes(leaning) || leaning === 'undiscovered') return { ok: false, reason: `Invalid leaning: ${leaning}`, state };
  if (!evidence || typeof evidence !== 'string' || evidence.length < 8) return { ok: false, reason: 'A leaning is only discovered from in-play evidence (dialogue/reaction) — no evidence given, leaning stays undiscovered.', state };
  if ((state.flags ?? []).includes('leaning-not-rough') && leaning === 'rough') return { ok: false, reason: 'She already said she is not into rough — that stands.', state };
  if ((state.flags ?? []).includes('leaning-not-cnc') && leaning === 'cnc-curious') return { ok: false, reason: 'She already said CNC is not for her — that stands.', state };
  const flag = `leaning-${leaning}`;
  return { ok: true, state: { ...state, leaning, flags: [...new Set([...(state.flags ?? []), flag])] } };
}
// Rough/fast act: gated on DISCOVERED rough leaning + stage + trust + consent.
export function tryRoughAct(state, { consent = false } = {}) {
  if (!consent) return { ok: false, reason: 'Consent step not completed — act refused.', state };
  if (state.leaning === 'not-rough' || (state.flags ?? []).includes('leaning-not-rough'))
    return { ok: false, reason: 'She is not into rough — the gentle path is the way with her, and it is equally complete.', state };
  if (state.leaning !== 'rough' && !(state.flags ?? []).includes('leaning-rough'))
    return { ok: false, reason: 'You do not know her leaning yet — discover it through play first; never assume.', state };
  if (stageForLust(state.lust) === 'Unaware' || stageForLust(state.lust) === 'Curious')
    return { ok: false, reason: `Stage too low (${stageForLust(state.lust)}). Rough play needs Awakened or higher.`, state };
  if (state.affection < 55) return { ok: false, reason: `Trust too low (${state.affection} < 55).`, state };
  const already = (state.flags ?? []).includes('unforgettable-rough');
  const jump = already ? 8 : 20;
  const lust = Math.min(100, state.lust + jump);
  return { ok: true, jump, firstTime: !already, state: { ...state, lust, stage: stageForLust(lust),
    flags: [...new Set([...(state.flags ?? []), 'unforgettable-rough'])] } };
}
// CNC: negotiated fantasy/roleplay ONLY. Never default. Consent + limits + safeword
// agreed in advance; the safeword ALWAYS works and ends the scene at once.
export function negotiateCnc(state, { consent = false, limits = [], safeword = '' } = {}) {
  if (!consent) return { ok: false, reason: 'No CNC without explicit prior consent.', state };
  if (!safeword || safeword.length < 2) return { ok: false, reason: 'CNC needs an agreed safeword first.', state };
  if (state.leaning === 'not-cnc' || (state.flags ?? []).includes('leaning-not-cnc'))
    return { ok: false, reason: 'She is not into CNC — that stands.', state };
  if (state.leaning !== 'cnc-curious' && !(state.flags ?? []).includes('leaning-cnc-curious'))
    return { ok: false, reason: 'CNC is only negotiated after her CNC curiosity has been discovered through play.', state };
  return { ok: true, state: { ...state, cnc: { agreed: true, limits, safeword, active: false },
    flags: [...new Set([...(state.flags ?? []), 'cnc-agreed'])] } };
}
export function startCncScene(state) {
  if (!state.cnc?.agreed) return { ok: false, reason: 'No negotiated CNC agreement — scene cannot start.', state };
  return { ok: true, state: { ...state, cnc: { ...state.cnc, active: true } } };
}
export function useSafeword(state, word) {
  if (!state.cnc?.active) return { ok: false, reason: 'No CNC scene is active.', state };
  if (word !== state.cnc.safeword) return { ok: false, reason: 'That is not the agreed safeword.', state };
  // The stop ALWAYS works, instantly, no matter what is happening.
  return { ok: true, state: { ...state, cnc: { ...state.cnc, active: false },
    affection: Math.min(100, state.affection + 2),
    flags: [...new Set([...(state.flags ?? []), 'safeword-used', 'safeword-respected'])] } };
}
