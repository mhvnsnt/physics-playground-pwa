// Lust engine v2 — staged only. Own code, plain JavaScript.
// Implements SKYROCKET-DESIGN.md: the slow path (§1) + fast-track skyrockets (§2)
// + MEMORY tokens (§6). System-level throughout, plain words first.
// Numbers carried from DESIGN.md are marked [DESIGN.md]; every other number
// is labelled [PROPOSED] — a tuning starting point, not a research finding.
// Thresholds/caps match the decided set (LUST-RESEARCH.md §8):
// stages Unaware 0-19, Curious 20-39, Awakened 40-59, Frenzy 60-84, Insatiable 85-100.

export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
export const STAGE_THRESHOLDS = { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 };
export const STAGE_CAPS = { Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 };
export const HARD_CAP = 6; // [DESIGN.md] no single interaction moves lust more than +6.
export const LOW_NEEDS = 30; // [PROPOSED] Energy or Mood below this counts as "low".
export const DECAY_PER_DAY = 1; // [DESIGN.md] -1/day with no interaction, never below stage floor.
export const RELATIONSHIP_DECAY_PER_DAY = 2; // [DESIGN.md] -2/day after 3+ days ignored.
export const IGNORE_DAYS_BEFORE_REL_DECAY = 3; // [DESIGN.md]
export const DAILY_TALK_CAP = 5; // [PROPOSED] max lust from talk alone per character per day.
export const MEMORY_TOKEN_CAP = 5; // [PROPOSED] last 5 notable moments kept per character.
// Multi-day minimum per stage, middle character (Qhala) [DESIGN.md]:
// Unaware->Curious 3 days, Curious->Awakened 3, Awakened->Frenzy 3, Frenzy->Insatiable 4.
export const MIN_DAYS_PER_STAGE = { Unaware: 3, Curious: 3, Awakened: 3, Frenzy: 4, Insatiable: 0 };
// A skyrocket can shorten the points, never the days: a stage still needs at
// least 2 in-game days of contact before a skyrocket can complete it. [PROPOSED]
export const SKYROCKET_MIN_CONTACT_DAYS = 2;
// Skyrocket memory bonuses [PROPOSED]. Paid once, on a completed act with a good
// ending, because the act set a permanent memory token — never by breaking the
// per-interaction +6 cap in one act.
export const SKYROCKET_BONUS = { first_fisting: 10, giant_toy: 8, belly_bulge: 12 };
// Size classes are game categories only — no real-world measurement attached.
// [PROPOSED] Bigger is NOT better; matching is.
export const SIZE_CLASSES = ['small', 'medium', 'large'];
export const ZONES = ['entry', 'mid-anterior', 'deep'];

export function stageForLust(lust) {
  const v = Math.max(0, Math.min(100, lust));
  if (v >= 85) return 'Insatiable';
  if (v >= 60) return 'Frenzy';
  if (v >= 40) return 'Awakened';
  if (v >= 20) return 'Curious';
  return 'Unaware';
}
export function stageIndex(stage) { return STAGES.indexOf(stage); }
export function stageFloor(stage) { return STAGE_THRESHOLDS[stage] ?? 0; }

// Per-character warm-up cost: Adri ~20% cheaper, Kiriko ~20% dearer, Qhala middle. [DESIGN.md]
export const COST_FACTOR = { adri: 0.8, qhala: 1.0, kiriko: 1.2 };

export function createLustState(opts = {}) {
  const id = opts.id || 'character';
  return {
    id,
    lust: opts.lust ?? 0,
    relationship: opts.relationship ?? 0, // 0-100, separate from lust [DESIGN.md]
    energy: opts.energy ?? 80,
    mood: opts.mood ?? 80,
    costFactor: opts.costFactor ?? COST_FACTOR[id] ?? 1,
    day: opts.day ?? 1,
    // Multi-day tracking: days with contact in the current stage.
    contactDaysInStage: opts.contactDaysInStage ?? 0,
    stageEnteredDay: opts.stageEnteredDay ?? (opts.day ?? 1),
    lastInteractionDay: opts.lastInteractionDay ?? 0,
    daysIgnored: 0,
    // Daily counters, reset by advanceDay().
    talkGainedToday: 0,
    talksToday: 0,
    refusedToday: [], // requests refused today; cannot be retried until next day [PROPOSED]
    noFurtherLustActsToday: opts.noFurtherLustActsToday ?? false, // set after any skyrocket [PROPOSED]
    aftercareRequired: opts.aftercareRequired ?? false,
    nextDayCheckin: opts.nextDayCheckin ?? false,
    // Skyrocket rarity: once per character ever (per kind), max one per stage, max one island-wide/day.
    skyrocketsUsedEver: opts.skyrocketsUsedEver ?? [], // kinds: 'first_fisting' | 'giant_toy' | 'belly_bulge'
    skyrocketStagesUsed: opts.skyrocketStagesUsed ?? {}, // kind -> stage it fired in
    skyrocketUsedToday: opts.skyrocketUsedToday ?? false,
    // Fisting chain: 'none' -> 'negotiated' (Day 1) -> 'partial' (Day 2+) -> 'ready' (Day 3+). [PROPOSED]
    fistingChain: opts.fistingChain ?? 'none',
    fistingChainDay: opts.fistingChainDay ?? 0,
    // MEMORY (§6): permanent flags never decay; tokens capped at last 5.
    flags: opts.flags ?? {}, // e.g. first_fisting, spot_found, belly_bulge, first_stage_change...
    tokens: opts.tokens ?? [], // { text, good, day }
    baselineWarmth: opts.baselineWarmth ?? 0, // +1 from belly_bulge, visible in greeting/idle [PROPOSED]
    // Discovery record (filled by preferences.js): zone, rhythm, size class.
    discoveredZone: null,
    discoveredSizeClass: null,
    spotFound: false,
  };
}

export function needsLow(state) {
  return state.energy < LOW_NEEDS || state.mood < LOW_NEEDS;
}

// Halve a gain when needs are low [DESIGN.md]. Returns the halved gain (floor of halves).
export function applyNeedsGate(state, gain) {
  return needsLow(state) ? Math.floor(gain / 2) : gain;
}

function addToken(state, text, good, day) {
  state.tokens.push({ text, good, day: day ?? state.day });
  while (state.tokens.length > MEMORY_TOKEN_CAP) state.tokens.shift();
}
export function setFlag(state, flag) {
  if (!state.flags[flag]) { state.flags[flag] = true; return true; }
  return false;
}

// --- Slow path (§1) -------------------------------------------------------

// One interaction. kind: 'talk' | 'gift' | 'act' | 'studio'.
// Returns { gain, lust, stage, refused, reason }.
// Talk: first of the day +2, later +1 [DESIGN.md]; daily talk total capped at +5 [PROPOSED].
// Gift: +1, or +3 if it is a gift she likes (liked-gift list per character is OWED;
// until written, every gift gives +1 — pass likedGift=true only with authored data).
// Act: +2 to +6 by act and stage [DESIGN.md], capped by the stage cap.
// Studio: +2 per session, only from Awakened up; +0 before Awakened [DESIGN.md].
// A refused act (not ready) gives +0 and costs nothing [DESIGN.md].
export function applyInteraction(state, kind, opts = {}) {
  const stage = stageForLust(state.lust);
  if (state.noFurtherLustActsToday) {
    return { gain: 0, lust: state.lust, stage, refused: true, reason: 'rest-after-skyrocket' };
  }
  let base = 0;
  if (kind === 'talk') {
    if (state.talkGainedToday >= DAILY_TALK_CAP) {
      return { gain: 0, lust: state.lust, stage, refused: false, reason: 'daily-talk-cap' };
    }
    base = opts.firstOfDay ? 2 : 1;
    if (opts.cafe && opts.firstOfDay) base *= 2; // Cafe talk counts double for first talk [DESIGN.md]
    base = Math.min(base, DAILY_TALK_CAP - state.talkGainedToday);
  } else if (kind === 'gift') {
    base = opts.likedGift ? 3 : 1;
  } else if (kind === 'act') {
    base = opts.base ?? 2;
    if (opts.minStage && stageIndex(stage) < stageIndex(opts.minStage)) {
      return refuse(state, opts.actId || 'act', 'not-ready-yet');
    }
  } else if (kind === 'studio') {
    if (stageIndex(stage) < stageIndex('Awakened')) {
      return refuse(state, 'studio', 'not-comfortable-posing-yet');
    }
    base = 2;
  } else {
    return { gain: 0, lust: state.lust, stage, refused: true, reason: 'unknown-kind' };
  }
  // Per-stage cap, then needs gate, then cost factor (warm-up speed).
  let gain = Math.min(base, STAGE_CAPS[stage], HARD_CAP);
  gain = applyNeedsGate(state, gain);
  gain = Math.max(0, Math.round(gain * state.costFactor));
  gain = Math.min(gain, STAGE_CAPS[stage], HARD_CAP);
  const before = stageForLust(state.lust);
  state.lust = Math.max(0, Math.min(100, state.lust + gain));
  const after = stageForLust(state.lust);
  markContact(state);
  if (kind === 'talk') { state.talkGainedToday += gain; state.talksToday += 1; }
  if (after !== before) {
    setFlag(state, 'first_stage_change');
    // A new stage starts its own multi-day clock: today is contact day 1
    // of the new stage, so the next stage minimum is never pre-satisfied.
    state.contactDaysInStage = 1;
    state.stageEnteredDay = state.day;
  }
  return { gain, lust: state.lust, stage: after, refused: false, reason: null };
}

// A refused act: +0, costs no relationship, cannot be retried until next day. [DESIGN.md + PROPOSED]
export function refuse(state, requestId, reason) {
  if (!state.refusedToday.includes(requestId)) state.refusedToday.push(requestId);
  addToken(state, 'a refused request, gently', false, state.day);
  return { gain: 0, lust: state.lust, stage: stageForLust(state.lust), refused: true, reason };
}
export function canRetry(state, requestId) { return !state.refusedToday.includes(requestId); }

function markContact(state) {
  if (state.lastInteractionDay !== state.day) {
    state.contactDaysInStage += 1;
    state.lastInteractionDay = state.day;
    state.daysIgnored = 0;
  }
}

// Can the current stage change yet? Normal path needs the DESIGN.md minimum
// contact days; a skyrocket may complete a stage once 2 contact days are banked. [PROPOSED]
export function canStageChange(state, viaSkyrocket = false) {
  const stage = stageForLust(state.lust);
  // Normal path: the full DESIGN.md minimum for the stage.
  // Skyrocket path: the §1.3 floor of 2 contact days — it shortens the
  // points, never the days, and never below 2 days of contact.
  const required = viaSkyrocket ? SKYROCKET_MIN_CONTACT_DAYS : MIN_DAYS_PER_STAGE[stage];
  return state.contactDaysInStage >= required;
}

// Advance one in-game day. Decay -1/day with no interaction, never below the
// stage floor [DESIGN.md]; relationship -2/day after 3+ days ignored [DESIGN.md].
// Memory flags and tokens never decay [PROPOSED].
export function advanceDay(state, opts = {}) {
  const island = opts.island || null;
  state.day += 1;
  const interacted = state.lastInteractionDay === state.day - 1;
  if (!interacted) {
    state.daysIgnored += 1;
    const floor = stageFloor(stageForLust(state.lust));
    state.lust = Math.max(floor, state.lust - DECAY_PER_DAY);
    if (state.daysIgnored >= IGNORE_DAYS_BEFORE_REL_DECAY) {
      state.relationship = Math.max(0, state.relationship - RELATIONSHIP_DECAY_PER_DAY);
    }
  } else {
    state.daysIgnored = 0;
  }
  state.talkGainedToday = 0;
  state.talksToday = 0;
  state.refusedToday = [];
  state.noFurtherLustActsToday = false;
  state.skyrocketUsedToday = false;
  // The island-wide once-a-day skyrocket budget follows the day clock.
  if (island && island.skyrocketDay < state.day - 1) { island.skyrocketDay = 0; island.skyrocketCharacter = null; }
  return { day: state.day, lust: state.lust, stage: stageForLust(state.lust), relationship: state.relationship };
}

export function createIsland() {
  return { day: 1, skyrocketDay: 0, skyrocketCharacter: null };
}

// --- Skyrockets (§2) ------------------------------------------------------
// Shared rarity + aftermath. Returns a result object; mutates state only as
// the design says. A failed attempt never consumes the once-ever flag.
// Global rules [PROPOSED]: once per character ever, max one per character per
// stage, max one island-wide per day, never required for Insatiable, never
// removes the multi-day minimum, no further lust act with her that day,
// failure never locks her out.
function skyrocketRarityCheck(state, kind, island) {
  const stage = stageForLust(state.lust);
  if (state.skyrocketsUsedEver.includes(kind)) return { ok: false, reason: 'already-used-ever' };
  if (Object.values(state.skyrocketStagesUsed).includes(stage) && state.skyrocketStagesUsed[kind] !== stage) {
    // One skyrocket per character per stage (any kind counts toward the stage budget).
    return { ok: false, reason: 'skyrocket-already-used-this-stage' };
  }
  if (state.skyrocketStagesUsed[kind] === stage) return { ok: false, reason: 'already-used-this-stage' };
  if (island && island.skyrocketDay === state.day) return { ok: false, reason: 'island-skyrocket-already-today' };
  if (state.noFurtherLustActsToday) return { ok: false, reason: 'rest-after-skyrocket' };
  if (!canStageChange(state, true)) return { ok: false, reason: 'multi-day-minimum-not-met' };
  return { ok: true, stage };
}

function paySkyrocket(state, kind, island, tokenText) {
  const stage = stageForLust(state.lust);
  const stageIdx = stageIndex(stage);
  // Capped interaction gain (max +6) + one-time memory bonus [PROPOSED].
  let gain = Math.min(STAGE_CAPS[stage], HARD_CAP);
  gain = applyNeedsGate(state, gain);
  const bonus = SKYROCKET_BONUS[kind];
  let total = gain + bonus;
  // May complete the current stage, never jumps over a whole stage: cap the
  // result at the top of the next stage (stage index +1, no further).
  const nextStage = STAGES[stageIdx + 1];
  const cap = nextStage ? STAGE_THRESHOLDS[nextStage] + (STAGES[stageIdx + 2] ? (STAGE_THRESHOLDS[STAGES[stageIdx + 2]] - STAGE_THRESHOLDS[nextStage] - 1) : 100) : 100;
  const newLust = Math.min(100, state.lust + total);
  const cappedLust = Math.min(newLust, cap);
  total = cappedLust - state.lust;
  const beforeStage = stageForLust(state.lust);
  state.lust = cappedLust;
  const afterStage = stageForLust(state.lust);
  state.skyrocketsUsedEver.push(kind);
  state.skyrocketStagesUsed[kind] = stage;
  state.skyrocketUsedToday = true;
  state.noFurtherLustActsToday = true;
  state.aftercareRequired = true;
  state.nextDayCheckin = true;
  setFlag(state, kind === 'first_fisting' ? 'first_fisting' : kind === 'giant_toy' ? 'spot_found' : 'belly_bulge');
  addToken(state, tokenText, true, state.day);
  markContact(state);
  // A new stage starts its own multi-day clock: today is contact day 1 of
  // the new stage, so the next stage minimum is never pre-satisfied.
  if (afterStage !== beforeStage) { state.contactDaysInStage = 1; state.stageEnteredDay = state.day; }
  if (island) { island.skyrocketDay = state.day; island.skyrocketCharacter = state.id; }
  return {
    ok: true, kind, gain, memoryBonus: bonus, total,
    lust: state.lust, stage: stageForLust(state.lust),
    token: kind === 'first_fisting' ? 'first_fisting' : kind === 'giant_toy' ? 'spot_found' : 'belly_bulge',
    aftercareRequired: true, nextDayCheckin: true, reason: null,
  };
}

function failSkyrocket(state, reason, trustDelta = 0, resetChain = false) {
  if (trustDelta) state.relationship = Math.max(0, Math.min(100, state.relationship + trustDelta));
  if (resetChain) { state.fistingChain = 'none'; state.fistingChainDay = 0; }
  return { ok: false, gain: 0, memoryBonus: 0, total: 0, lust: state.lust, stage: stageForLust(state.lust), trustDelta, reason };
}

// (a) First-interaction fisting. Gates: stage >= Curious, Relationship 75+,
// explicit negotiation, "first time" flag, built over 3+ days (chain), +6 max
// + one-time +10 memory bonus, completes no more than one stage, mandatory aftercare
// + next-day check-in, permanent first_fisting token. [PROPOSED]
export function attemptFirstFisting(state, ctx = {}, island = null) {
  const stage = stageForLust(state.lust);
  if (stageIndex(stage) < stageIndex('Curious')) return failSkyrocket(state, 'stage-below-curious');
  if (state.relationship < 75) return failSkyrocket(state, 'trust-below-75');
  if (!ctx.negotiationDone) return failSkyrocket(state, 'negotiation-skipped');
  if (!ctx.firstTime) return failSkyrocket(state, 'not-first-time');
  if (state.fistingChain !== 'ready' && (ctx.builtDays ?? 0) < 3) {
    return failSkyrocket(state, 'chain-not-built-over-3-days');
  }
  if (ctx.arousal === 'low') {
    if (ctx.pushed) return failSkyrocket(state, 'pushed-at-low-arousal', -5, true); // trust -5, chain reset [PROPOSED]
    return failSkyrocket(state, 'low-arousal-refused');
  }
  const rarity = skyrocketRarityCheck(state, 'first_fisting', island);
  if (!rarity.ok) return failSkyrocket(state, rarity.reason);
  return paySkyrocket(state, 'first_fisting', island, 'her first time for this act, ended well');
}

// Advance the fisting chain one step (negotiation Day 1 -> partial Day 2+ -> ready Day 3+).
export function advanceFistingChain(state, step) {
  const order = ['none', 'negotiated', 'partial', 'ready'];
  const next = order[Math.min(order.indexOf(state.fistingChain) + 1, 3)];
  if (step && order.includes(step)) state.fistingChain = step;
  else state.fistingChain = next;
  state.fistingChainDay = state.day;
  return state.fistingChain;
}

// (b) Giant toy hitting the right spot. Gates: stage >= Awakened, zone already
// discovered and matched, size class matched to her, catalog rhythm maintained,
// "spot found" flag already set, toy owned. +6 max + one-time +8, permanent
// spot_found token (+1 on future matched acts). [PROPOSED]
export function attemptGiantToy(state, ctx = {}, island = null) {
  const stage = stageForLust(state.lust);
  if (stageIndex(stage) < stageIndex('Awakened')) return failSkyrocket(state, 'stage-below-awakened');
  if (ctx.arousal === 'low') return failSkyrocket(state, 'low-arousal-refused');
  if (!ctx.toyOwned) return failSkyrocket(state, 'toy-not-owned');
  if (!ctx.zoneDiscovered || !ctx.zoneMatched) return failSkyrocket(state, 'wrong-zone', -3); // trust -3 [PROPOSED]
  if (ctx.sizeClass && ctx.herSizeClass && ctx.sizeClass !== ctx.herSizeClass) {
    return failSkyrocket(state, 'wrong-size', -5); // trust -5 [PROPOSED]
  }
  if (!ctx.rhythmMaintained) return failSkyrocket(state, 'rhythm-broken');
  if (!ctx.spotFound && !state.spotFound) return failSkyrocket(state, 'spot-not-found-yet');
  const rarity = skyrocketRarityCheck(state, 'giant_toy', island);
  if (!rarity.ok) return failSkyrocket(state, rarity.reason);
  const res = paySkyrocket(state, 'giant_toy', island, 'the toy found the right spot');
  state.spotFound = true;
  return res;
}

// Matched-act bonus: +1 on future acts with the matched toy/zone [PROPOSED].
export function matchedActBonus(state, ctx = {}) {
  let bonus = 0;
  if (state.flags.spot_found && ctx.zoneMatched) bonus += 1;
  if (state.flags.belly_bulge && ctx.deepZone) bonus += 1;
  return bonus;
}

// (c) Belly-bulge moment. Gates: stage >= Frenzy, deep-zone act only at full
// arousal, measured belly-displacement event from the deformation system,
// her visible reaction. +6 max + one-time +12 (largest), permanent belly_bulge
// token raising baseline warmth +1 on future deep-zone acts. [PROPOSED]
// The displacement threshold is OWED to the deformation system: this function
// accepts the measured event as an input and never invents a centimetre figure.
export function attemptBellyBulge(state, ctx = {}, island = null) {
  const stage = stageForLust(state.lust);
  if (stageIndex(stage) < stageIndex('Frenzy')) return failSkyrocket(state, 'stage-below-frenzy');
  if (ctx.arousal !== 'full') return failSkyrocket(state, 'low-arousal-refused');
  if (!ctx.deepZone) return failSkyrocket(state, 'wrong-zone');
  if (ctx.relationship != null && ctx.relationship < 25) return failSkyrocket(state, 'low-trust-deep-act', -3); // [PROPOSED]
  if (!ctx.displacementEvent) return failSkyrocket(state, 'no-measured-displacement-event');
  if (!ctx.herReaction) return failSkyrocket(state, 'no-visible-reaction');
  const rarity = skyrocketRarityCheck(state, 'belly_bulge', island);
  if (!rarity.ok) return failSkyrocket(state, rarity.reason);
  const res = paySkyrocket(state, 'belly_bulge', island, 'the unforgettable feeling');
  state.baselineWarmth += 1; // permanent baseline lift [PROPOSED]
  return res;
}

export function attemptSkyrocket(state, kind, ctx = {}, island = null) {
  if (kind === 'first_fisting') return attemptFirstFisting(state, ctx, island);
  if (kind === 'giant_toy') return attemptGiantToy(state, ctx, island);
  if (kind === 'belly_bulge') return attemptBellyBulge(state, ctx, island);
  return failSkyrocket(state, 'unknown-skyrocket-kind');
}

// Aftercare: mandatory closing beat after any skyrocket (and any D/s scene).
// Completing it banks the gain; skipping it costs trust. [PROPOSED: -5]
export function completeAftercare(state) {
  if (!state.aftercareRequired) return { ok: false, reason: 'no-aftercare-pending' };
  state.aftercareRequired = false;
  addToken(state, 'aftercare done well', true, state.day);
  return { ok: true, reason: null };
}
export function skipAftercare(state) {
  if (!state.aftercareRequired) return { ok: false, reason: 'no-aftercare-pending' };
  state.aftercareRequired = false;
  state.relationship = Math.max(0, state.relationship - 5); // [PROPOSED]
  addToken(state, 'aftercare skipped', false, state.day);
  return { ok: true, trustDelta: -5, reason: 'aftercare-skipped' };
}

// Progressive reveal: what the player may see at the current stage. [DESIGN.md]
export function whatPlayerSees(state) {
  const stage = stageForLust(state.lust);
  if (stage === 'Unaware') return { hint: null, stageName: null, meterBar: false, number: null };
  if (stage === 'Curious') return { hint: 'She seems restless lately.', stageName: null, meterBar: false, number: null };
  if (stage === 'Awakened') return { hint: null, stageName: 'Awakened', meterBar: false, number: null };
  if (stage === 'Frenzy') return { hint: null, stageName: 'Frenzy', meterBar: true, number: null };
  return { hint: null, stageName: 'Insatiable', meterBar: true, number: state.lust };
}
