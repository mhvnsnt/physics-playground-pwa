// Preferences — rough/fast axis + secret-leaning discovery. Staged only. Own code.
// Implements SKYROCKET-DESIGN.md §3 (five dials, discovery never assumption)
// and §9 (secret-leaning discovery). System-level, plain words.
// Every number is [PROPOSED]. Per-character values are data, set by the
// character's profile — the ranges below are the scale, not a character's values.
// No majority default anywhere in this module: rough appeal is a large
// minority, not a majority (LUST-RESEARCH.md §6), so gentle is the default
// at every stage and some characters are not into rough at all — with an
// equally complete path.

// Five independent dials — never one "rough" switch (§3.1).
export const DIALS = ['pace', 'firmness', 'impact', 'language', 'control'];
export const SWEET_SPOT_HALF_WIDTH = 15; // [PROPOSED] sweet-spot band is value +/- 15 on 0-100.
export const IMPACT_TIERS = ['none', 'light', 'hard']; // unlocked in order
export const LANGUAGE_TIERS = ['warm', 'dirty']; // degradation has its own gate in ds-system.js
export const CONTROL_TIERS = ['free', 'held', 'directed', 'restrained'];
export const MILD_MISS_TRUST = -3; // [PROPOSED] wrong guess, mild
export const HARD_MISS_TRUST = -5; // [PROPOSED] wrong guess, hard (e.g. impact when she wants none)
export const MATCHED_ACT_BONUS = 1; // [PROPOSED] +1 on a matched act

// A leaning profile. Hidden until discovered through play; nothing here is
// visible at Unaware/Curious. roughOk=false means she is not into rough at
// all — her route is equally complete, driven by talk, gifts, shared acts,
// studio, romance, and novelty (§3.2).
export function createProfile(opts = {}) {
  return {
    // Sweet spots on 0-100 (pace: 0 slow, 100 fast; firmness: 0 gentle, 100 firm).
    // null = no preference on that dial (she does not care either way).
    pace: opts.pace ?? null,
    firmness: opts.firmness ?? null,
    impact: opts.impact ?? 'none', // highest impact tier she enjoys
    language: opts.language ?? 'warm',
    control: opts.control ?? 'free',
    roughOk: opts.roughOk ?? false,
    // Dominance leanings (§5): two numbers, not one slider [PROPOSED].
    leanDom: opts.leanDom ?? 0,
    leanSub: opts.leanSub ?? 0,
    switchFlex: opts.switchFlex ?? 0,
    cnc: opts.cnc ?? false, // hidden leaning; false = never offered, at any trust level
    // What the player has actually discovered so far (reactions + memory tokens).
    discovered: {
      pace: false, firmness: false, impact: false, language: false, control: false,
      dominance: false, cnc: false,
    },
    falseLeads: opts.falseLeads ?? [], // e.g. 'jokes-about-rough' — a joke is not a want
  };
}

// Gentle is the default at every stage (§3.2). A character who likes it rough
// still starts gentle — trust first, intensity later.
export function defaultDialValue(dial) {
  if (dial === 'pace') return 20; // slow
  if (dial === 'firmness') return 15; // gentle
  if (dial === 'impact') return 'none';
  if (dial === 'language') return 'warm';
  if (dial === 'control') return 'free';
  return null;
}

// Stage gates for rough acts [PROPOSED, §3.3]: light rough Awakened+ with
// Relationship 25+; harder impact / firm control Frenzy+ with a history of
// light rough scenes. Never available at Unaware/Curious.
export function roughAvailable(state, kind) {
  const stage = state.stage || 'Unaware';
  const order = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
  if (kind === 'light') {
    return order.indexOf(stage) >= order.indexOf('Awakened') && state.relationship >= 25;
  }
  if (kind === 'hard') {
    return order.indexOf(stage) >= order.indexOf('Frenzy') && state.lightRoughHistory > 0;
  }
  return false;
}

// Try a slightly firmer / faster / harder variant and watch her reaction.
// value: 0-100 for pace/firmness, tier string for impact/language/control.
// Returns { matched, trustDelta, lustBonus, discovered, message }.
// A right guess moves lust faster (+1 on a matched act); a wrong guess costs
// trust (-3 mild, -5 hard). [PROPOSED]
export function tryDial(state, profile, dial, value) {
  if (!DIALS.includes(dial)) return { matched: false, trustDelta: 0, lustBonus: 0, discovered: false, message: 'unknown dial' };
  if (!profile.roughOk && (dial === 'impact' || dial === 'firmness')) {
    // She is not into rough at all: a hard guess is a hard miss, and the
    // refusal teaches the player — it is a complete answer, not a puzzle.
    state.relationship = Math.max(0, state.relationship + HARD_MISS_TRUST);
    return { matched: false, trustDelta: HARD_MISS_TRUST, lustBonus: 0, discovered: true, message: 'she is not into that — her route does not need it' };
  }
  let matched = false;
  let hardMiss = false;
  if (dial === 'pace' || dial === 'firmness') {
    const sweet = profile[dial];
    if (sweet == null) { matched = true; }
    else matched = Math.abs(value - sweet) <= SWEET_SPOT_HALF_WIDTH;
  } else if (dial === 'impact') {
    const want = IMPACT_TIERS.indexOf(profile.impact);
    const got = IMPACT_TIERS.indexOf(value);
    matched = got <= want && got > 0 ? true : got === 0 && want === 0;
    hardMiss = got > want && want === 0; // impact when she wants none
    if (got > want) matched = false;
  } else if (dial === 'language') {
    matched = value === profile.language || (value === 'warm' && profile.language === 'dirty');
    // Warm is always safe; dirty when she wants warm is a mild miss.
  } else if (dial === 'control') {
    matched = value === profile.control || value === 'free';
  }
  if (matched) {
    profile.discovered[dial] = true;
    return { matched: true, trustDelta: 0, lustBonus: MATCHED_ACT_BONUS, discovered: true, message: 'that landed — she liked it' };
  }
  const delta = hardMiss ? HARD_MISS_TRUST : MILD_MISS_TRUST;
  state.relationship = Math.max(0, state.relationship + delta);
  profile.discovered[dial] = true; // even a miss teaches something: she does not want that
  return { matched: false, trustDelta: delta, lustBonus: 0, discovered: true, message: hardMiss ? 'too much — she pulled back' : 'not quite — she eased off' };
}

// Secret-leaning discovery (§9): a leaning is revealed only through trust +
// reactions + memory tokens, in small steps. Nothing is read off her looks,
// outfit, or species — only her own reactions count. Returns what (if anything)
// the player may now see: hints from Awakened on, never at Unaware/Curious.
export function leaningHints(state, profile) {
  const stage = state.stage || 'Unaware';
  const order = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
  if (order.indexOf(stage) < order.indexOf('Awakened')) return [];
  const hints = [];
  if (profile.discovered.pace) hints.push('she likes the pace you found');
  if (profile.discovered.firmness) hints.push('she likes the firmness you found');
  if (profile.discovered.impact && profile.impact !== 'none') hints.push('she enjoys a little impact');
  if (profile.discovered.dominance) {
    if (profile.leanDom >= 60 && profile.leanSub >= 60) hints.push('she enjoys leading and following');
    else if (profile.leanDom >= 60) hints.push('she enjoys leading');
    else if (profile.leanSub >= 60) hints.push('she enjoys following');
  }
  if (profile.discovered.cnc && profile.cnc) hints.push('she has hinted at a negotiated scene type');
  return hints;
}

// Record a dominance leaning shown in a negotiated scene: both numbers can
// rise; a high value on both means switch-leaning, not "halfway between".
export function recordDominance(profile, role, enjoyed) {
  if (!enjoyed) return profile;
  if (role === 'lead') profile.leanDom = Math.min(100, profile.leanDom + 10);
  if (role === 'follow') profile.leanSub = Math.min(100, profile.leanSub + 10);
  if (profile.leanDom >= 50 && profile.leanSub >= 50) {
    profile.switchFlex = Math.min(100, profile.switchFlex + 10);
  }
  profile.discovered.dominance = true;
  return profile;
}
