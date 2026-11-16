// stage_engine.mjs — hidden frustration meter + stage progression (island game, Group 2 / adult).
// Staged only. System-level: numbers, gates, flags. No graphic detail.
// PROPOSED math: the direction doc (island-wiring/stage/docs/island-game-direction.md §3)
// locks the five stages and slow earned escalation, but says thresholds, gains,
// decay and reversibility are UNCONFIRMED / for the design doc. Every number below
// is therefore labelled PROPOSED and lives in one place (PROPOSED object) so the
// design doc can change it without touching the engine logic.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));
export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];

// PROPOSED thresholds (design doc to confirm): meter 0-100, stage = first
// threshold the meter has reached. Stage floors are sticky: the meter may
// decay inside a stage but never below its stage floor, so stages never
// regress by default (also PROPOSED — the direction doc leaves reversibility open).
// DECIDED 2026-11-05 (parent-settled; DESIGN.md's set wins): thresholds are the
// canonical 0/20/40/60/85 (Unaware 0-19, Curious 20-39, Awakened 40-59,
// Frenzy 60-84, Insatiable 85-100) with caps 3/5/6/6/6. The old Insatiable 80
// is superseded and must not be reintroduced.
export const PROPOSED = {
  thresholds: { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 },
  dailyCap: 15,          // max meter gain per character per in-game day (slow, earned)
  decayPerDay: 0,        // PROPOSED default: no decay. Sims-style decay toward the
                         // stage floor is supported (set > 0) but undecided — design doc call.
  repeatPenalty: [1, 0.5, 0.25], // 1st / 2nd / 3rd+ same act in one day
  fastTrackFirstGain: 20,        // overridden per fast-track act in acts.json
  fastTrackRepeatMultiplier: 1.5, // responsiveness to that act family after its memory flag
};

export function loadActs(path = join(HERE, 'acts.json')) {
  return JSON.parse(readFileSync(path, 'utf8'));
}

export function stageFor(meter) {
  let stage = 'Unaware';
  for (const s of STAGES) if (meter >= PROPOSED.thresholds[s]) stage = s;
  return stage;
}

export function stageIndex(stage) { return STAGES.indexOf(stage); }

// What the player can see of the meter at each stage (direction: hidden at
// first, revealed progressively — exact reveal steps are PROPOSED).
export function revealFor(stage) {
  return {
    Unaware:    { shows: 'nothing',   hint: null },
    Curious:    { shows: 'hint',      hint: 'She seems a little restless lately.' },
    Awakened:   { shows: 'feeling',   hint: 'She watches you when she thinks you are not looking.' },
    Frenzy:     { shows: 'clear',     hint: 'She seeks you out. Holding back is hard for her now.' },
    Insatiable: { shows: 'full',      hint: 'She cannot get enough of you.' },
  }[stage];
}

// Fresh per-character state. `day` is the in-game day counter.
export function newState(character) {
  return { character, meter: 0, stage: 'Unaware', day: 1, dayGain: 0,
           actCountsToday: {}, memoryFlags: [], consent: {}, aftercarePending: false,
           dsMode: false, log: [] };
}

function applyGain(state, gain, why, bypassCap = false) {
  const room = bypassCap ? gain : Math.max(0, PROPOSED.dailyCap - state.dayGain);
  const granted = Math.min(gain, room);
  const floor = PROPOSED.thresholds[state.stage];
  state.meter = Math.min(100, state.meter + granted);
  state.dayGain += granted;
  const next = stageFor(state.meter);
  const changed = next !== state.stage;
  if (changed) state.stage = next;
  state.log.push({ day: state.day, why, gain: granted, meter: state.meter, stage: state.stage });
  return { granted, capped: gain - granted, meter: state.meter, stage: state.stage, stageChanged: changed };
}

// Perform one catalog act. Returns { ok, ... } — never throws for game reasons.
export function performAct(state, acts, actId, opts = {}) {
  const act = acts.acts.find((a) => a.id === actId);
  if (!act) return { ok: false, reason: `unknown act ${actId}` };
  if (act.status === 'OWED')
    return { ok: false, reason: `act ${actId} is OWED (no tracked clip/control yet) — locked`, act };
  if (stageIndex(state.stage) < act.minStage)
    return { ok: false, reason: `act ${actId} needs stage ${STAGES[act.minStage]} (now ${state.stage})`, act };
  if (state.aftercarePending)
    return { ok: false, reason: 'aftercare pending — complete the calm aftercare interaction first', act };
  const count = (state.actCountsToday[actId] ?? 0) + 1;
  state.actCountsToday[actId] = count;
  const mult = PROPOSED.repeatPenalty[Math.min(count - 1, 2)];
  let gain = act.baseGain * mult;
  // Unforgettable-moment memory: after a fast-track first, that family responds more.
  if (state.memoryFlags.length && act.group === 'two-person') gain *= 1; // no blanket bonus; family bonus is per-flag, see performFastTrack
  return { ok: true, act, ...applyGain(state, Math.round(gain * 100) / 100, `act ${actId} x${count}`) };
}

// Consent step: player asks, character agrees. Recorded and revocable.
// D/s mode is a separate consent-gated mode, never a stage.
export function giveConsent(state, kind = 'act') {
  if (stageIndex(state.stage) < stageIndex('Awakened'))
    return { ok: false, reason: 'consent step opens at Awakened or later' };
  state.consent[kind] = true;
  return { ok: true, kind };
}
export function revokeConsent(state, kind = 'act') { state.consent[kind] = false; return { ok: true, kind }; }
export function enableDsMode(state) {
  if (stageIndex(state.stage) < stageIndex('Awakened'))
    return { ok: false, reason: 'D/s mode unlocks at Awakened or later' };
  if (!state.consent.ds) return { ok: false, reason: 'D/s needs its own consent step first (giveConsent ds)' };
  state.dsMode = true;
  return { ok: true };
}

// Fast-track ("skyrocket") act — lust-skyrocket order 2026-11-04 ~23:47.
// First time: big one-time gain + unforgettable-moment memory flag + aftercare
// becomes mandatory. Repeat: normal gain (with the family responsiveness bonus).
export function performFastTrack(state, acts, ftId, opts = {}) {
  const ft = acts.fastTrack.fastTrackActs.find((f) => f.id === ftId);
  if (!ft) return { ok: false, reason: `unknown fast-track act ${ftId}` };
  if (stageIndex(state.stage) < ft.requiresStage)
    return { ok: false, reason: `${ftId} needs stage ${STAGES[ft.requiresStage]} (now ${state.stage})` };
  if (ft.requiresConsent && !state.consent.act)
    return { ok: false, reason: `${ftId} needs the consent step first (giveConsent act)` };
  if (state.aftercarePending)
    return { ok: false, reason: 'aftercare pending — complete aftercare before the next fast-track act' };
  const first = !state.memoryFlags.includes(ft.memoryFlag);
  const gain = first ? ft.firstGain : Math.round(ft.repeatGain * PROPOSED.fastTrackRepeatMultiplier);
  // A fast-track skyrocket bypasses the daily cap — that is the point of it:
  // the slow path is capped, the fast track is not, but it is gated by stage,
  // consent, first-time-only size, and mandatory aftercare instead.
  const res = applyGain(state, gain, `fast-track ${ftId}${first ? ' (first time)' : ''}`, true);
  if (first) {
    state.memoryFlags.push(ft.memoryFlag);
    state.aftercarePending = true; // mandatory aftercare after a first-time skyrocket
  }
  return { ok: true, fastTrack: ft, firstTime: first, memoryFlag: first ? ft.memoryFlag : null, ...res };
}

// Aftercare: short calm interaction (talk / hold / rest). Must complete after a
// first-time fast-track act before another fast-track is offered.
export function completeAftercare(state) {
  if (!state.aftercarePending) return { ok: false, reason: 'no aftercare pending' };
  state.aftercarePending = false;
  const res = applyGain(state, 1, 'aftercare');
  return { ok: true, ...res };
}

// End of in-game day: reset daily counters/cap. Decay (if the design doc ever
// turns it on) pulls the meter toward the current stage floor, never below it.
export function endDay(state) {
  state.day += 1;
  state.dayGain = 0;
  state.actCountsToday = {};
  if (PROPOSED.decayPerDay > 0) {
    const floor = PROPOSED.thresholds[state.stage];
    state.meter = Math.max(floor, state.meter - PROPOSED.decayPerDay);
  }
  return { day: state.day, meter: state.meter, stage: state.stage };
}

export function serialize(state) { return JSON.stringify(state, null, 2); }
export function deserialize(json) { const s = JSON.parse(json); s.log ??= []; return s; }
