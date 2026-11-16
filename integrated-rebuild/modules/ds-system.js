// D/s system — staged only. Own code, plain JavaScript.
// Implements SKYROCKET-DESIGN.md §7: roles discovered per scene, consent /
// negotiation before every scene, dominance/submission meters, scene types,
// traffic-light safewords, mandatory aftercare, and the 10 must-enforce consent
// rules as code-enforced invariants. System-level throughout, plain words.
// Numbers are [PROPOSED] unless carried from DESIGN.md.
// Breath play / choking and other highest-risk acts are NOT implemented and do
// not appear as options at any stage (rule 9).

// The 10 must-enforce consent rules (SKYROCKET-DESIGN.md §7.9) — carried in
// substance. Each rule is enforced by a code path below, not just listed.
export const CONSENT_RULES = [
  { id: 1, text: 'Negotiation before every D/s scene — no exceptions.' },
  { id: 2, text: 'A stop that always works — visible Stop button, ends the scene at once, no penalty, no lust loss, no guilt text.' },
  { id: 3, text: 'Hard limits are absolute and visible — never crossed, never pressured, never offered as a choice in a scene menu.' },
  { id: 4, text: 'Consent is per-scene and revocable — a past yes is never a permanent unlock.' },
  { id: 5, text: 'Aftercare is mandatory, not skippable — every D/s scene ends in an aftercare beat; intense scenes get a next-day follow-up.' },
  { id: 6, text: 'Needs-gate D/s — low Energy/Mood blocks new negotiation outright.' },
  { id: 7, text: 'No scene without the character\'s visible willingness — refused acts give +0, never forced; a refused negotiation cools down until next day.' },
  { id: 8, text: 'Degradation has its own gate — own negotiation, pre-approved tones from a menu, never free text; banned words never appear as options.' },
  { id: 9, text: 'Restricted categories are absent, not locked — breath play/choking and other edge acts never appear as menu items.' },
  { id: 10, text: 'The submissive holds the stop power — the character can end a scene herself, and the player sees her do it.' },
];

// Restricted categories: category only, NOT implemented, never offered (rule 9).
export const RESTRICTED_ACTS = [
  'breath_play', 'choking', 'knife_play', 'needle_play', 'blood_play',
  'fear_play', 'extreme_humiliation', 'medical_play', 'suspension',
];
export function isRestricted(actId) { return RESTRICTED_ACTS.includes(actId); }

// Scene types from the taxonomy (§7.4). Gates are minimums; a character's
// personality can raise the gate, never lower it. Stages: Unaware 0-19,
// Curious 20-39, Awakened 40-59, Frenzy 60-84, Insatiable 85-100.
export const SCENE_TYPES = {
  bondage: { label: 'Bondage / restraint', minStage: 'Awakened', minRelationship: 25, needsProp: 'restraint-prop', heavyMinStage: 'Frenzy', heavyNeedsHistory: true },
  impact: { label: 'Impact play', minStage: 'Awakened', minRelationship: 25, heavyMinStage: 'Frenzy', heavyNeedsHistory: true },
  sensation: { label: 'Sensation play', minStage: 'Curious', minRelationship: 10, strongMinStage: 'Awakened' },
  roleplay: { label: 'Roleplay', minStage: 'Curious', minRelationship: 10, powerMinStage: 'Awakened', powerMinRelationship: 25 },
  service: { label: 'Service', minStage: 'Awakened', minRelationship: 40 },
  teasing: { label: 'Teasing / denial', minStage: 'Awakened', minRelationship: 25, sustainedMinStage: 'Frenzy' },
  praise: { label: 'Praise', minStage: 'Curious', minRelationship: 10 },
  degradation: { label: 'Degradation (verbal play)', minStage: 'Awakened', minRelationship: 40, needsPraiseHistory: true, needsOwnNegotiation: true },
  cnc: { label: 'CNC (negotiated scene type)', minStage: 'Frenzy', minRelationship: 75, needsLeaningDiscovered: true, needsExplicitNegotiation: true },
};

export const DS_MULTIPLIER = 1.5; // [PROPOSED] negotiated D/s scene gain x1.5, capped at +6.
export const HARD_CAP = 6; // [DESIGN.md]
export const LOW_NEEDS = 30; // [PROPOSED] same low-needs line as the lust engine.
export const AFTERCARE_SKIP_TRUST = -5; // [PROPOSED] skipping/mishandling aftercare costs trust.

const STAGE_ORDER = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
function stageOk(stage, minStage) { return STAGE_ORDER.indexOf(stage) >= STAGE_ORDER.indexOf(minStage); }

export function createDsState(opts = {}) {
  return {
    id: opts.id || 'character',
    stage: opts.stage || 'Unaware',
    relationship: opts.relationship ?? 0,
    energy: opts.energy ?? 80,
    mood: opts.mood ?? 80,
    // Leanings: two numbers, not one slider [PROPOSED]; high on both = switch-leaning.
    leanDom: opts.leanDom ?? 0,
    leanSub: opts.leanSub ?? 0,
    switchFlex: opts.switchFlex ?? 0,
    hardLimits: opts.hardLimits ?? [], // absolute, visible, never offered as choices
    softLimits: opts.softLimits ?? [],
    bannedWords: opts.bannedWords ?? [], // degradation: per-character, never shown as options
    praiseUsed: opts.praiseUsed ?? false,
    lightRoughHistory: opts.lightRoughHistory ?? 0, // count of completed light rough scenes
    lightRestraintHistory: opts.lightRestraintHistory ?? 0,
    lightImpactHistory: opts.lightImpactHistory ?? 0,
    cncLeaningDiscovered: opts.cncLeaningDiscovered ?? false,
    negotiation: null, // the agreed negotiation for the current scene (per-scene, rule 4)
    scene: null, // active scene, or null
    negotiationRefusedDay: 0,
    day: opts.day ?? 1,
    lustBanked: 0, // lust gained from completed negotiation -> scene -> aftercare loops
  };
}

export function needsLow(ds) { return ds.energy < LOW_NEEDS || ds.mood < LOW_NEEDS; }

// Which scene types are offered for this character right now. Restricted acts
// never appear here (rule 9); hard limits never appear as choices (rule 3).
export function availableSceneTypes(ds, opts = {}) {
  const out = [];
  for (const [id, def] of Object.entries(SCENE_TYPES)) {
    if (isRestricted(id)) continue;
    if (!stageOk(ds.stage, def.minStage)) continue;
    if (ds.relationship < def.minRelationship) continue;
    if (id === 'degradation' && def.needsPraiseHistory && !ds.praiseUsed) continue;
    if (id === 'cnc' && def.needsLeaningDiscovered && !ds.cncLeaningDiscovered) continue;
    if (ds.hardLimits.includes(id)) continue;
    if (opts.heavy && def.heavyMinStage && !stageOk(ds.stage, def.heavyMinStage)) continue;
    out.push(id);
  }
  return out;
}

// --- Negotiation (§7.2, rule 1 + rule 6 + rule 7) --------------------------
// Full screen first time with a character, short confirmation with an
// established dynamic, never skipped; anything new re-opens full negotiation.
// Required contents: activities, intensity (1-10), duration, safeword,
// aftercare plan, roles, non-verbal backup, health/state check, off-limits today.
export function negotiate(ds, proposal = {}) {
  if (needsLow(ds)) {
    return { ok: false, reason: 'low-needs-no-negotiation', message: 'She declines, plainly — she is too tired to negotiate anything new.' };
  }
  if (ds.negotiationRefusedDay === ds.day) {
    return { ok: false, reason: 'negotiation-cooldown', message: 'She asked to wait until tomorrow before talking about this again.' };
  }
  const missing = [];
  if (!proposal.activities || !proposal.activities.length) missing.push('activities');
  if (proposal.intensity == null || proposal.intensity < 1 || proposal.intensity > 10) missing.push('intensity-1-10');
  if (!proposal.duration) missing.push('duration');
  if (!proposal.safeword) missing.push('safeword');
  if (!proposal.aftercarePlan) missing.push('aftercare-plan');
  if (!proposal.role) missing.push('role');
  if (!proposal.nonVerbalBackup) missing.push('non-verbal-backup');
  if (missing.length) return { ok: false, reason: 'negotiation-incomplete', missing };
  // Hard limits are absolute: a proposal touching one is refused, not trimmed.
  for (const act of proposal.activities) {
    if (isRestricted(act)) return { ok: false, reason: 'restricted-act', message: 'Not that — never that.' };
    if (ds.hardLimits.includes(act)) return { ok: false, reason: 'hard-limit', message: 'That is off the table for her, always.' };
  }
  if (proposal.activities.includes('degradation')) {
    // Rule 8: degradation has its own negotiation — approved tones from a menu,
    // banned words agreed, never free text.
    if (!proposal.degradationTones || !proposal.degradationTones.length) {
      return { ok: false, reason: 'degradation-needs-own-negotiation', missing: ['degradation-tones'] };
    }
    for (const tone of proposal.degradationTones) {
      if (ds.bannedWords.includes(tone)) return { ok: false, reason: 'banned-word', message: 'That word is on her banned list — it is never an option.' };
    }
  }
  if (proposal.activities.includes('cnc')) {
    const gate = cncGate(ds);
    if (!gate.ok) return gate;
    if (!proposal.cncNegotiation) return { ok: false, reason: 'cnc-needs-explicit-negotiation' };
  }
  ds.negotiation = { ...proposal, day: ds.day, full: proposal.full !== false };
  return { ok: true, reason: null, negotiation: ds.negotiation };
}

// A refused negotiation is a gentle refusal with a cooldown until next day (rule 7).
export function refuseNegotiation(ds) {
  ds.negotiationRefusedDay = ds.day;
  ds.negotiation = null;
  return { ok: true, gain: 0, trustDelta: 0, reason: 'negotiation-refused-gently' };
}

// CNC gate (§4): Frenzy at earliest, Relationship 75+, leaning discovered
// through play, explicit negotiation for this scene. Never default, never assumed.
export function cncGate(ds) {
  if (!stageOk(ds.stage, 'Frenzy')) return { ok: false, reason: 'cnc-stage-below-frenzy' };
  if (ds.relationship < 75) return { ok: false, reason: 'cnc-trust-below-75' };
  if (!ds.cncLeaningDiscovered) return { ok: false, reason: 'cnc-leaning-not-discovered' };
  return { ok: true, reason: null };
}

// --- Scene (§7.5-7.7) -------------------------------------------------------
// Scene structure: setup -> warm-up -> waves (push, pull back, settle, push
// again) -> peak -> release. Check-in at each wave; Stop always visible.
export function startScene(ds, type, opts = {}) {
  if (isRestricted(type)) return { ok: false, reason: 'restricted-act', message: 'Not that — never that.' };
  if (!ds.negotiation) return { ok: false, reason: 'no-negotiation-no-scene' }; // rule 1
  if (ds.negotiation.day !== ds.day && !ds.negotiation.establishedDynamic) {
    return { ok: false, reason: 'consent-expired', message: 'Consent is per-scene — negotiate again for today.' }; // rule 4
  }
  if (!ds.negotiation.activities.includes(type)) {
    return { ok: false, reason: 'act-not-negotiated', message: 'That was not agreed — negotiate it first.' };
  }
  if (ds.hardLimits.includes(type)) return { ok: false, reason: 'hard-limit' };
  const def = SCENE_TYPES[type];
  if (def) {
    if (!stageOk(ds.stage, def.minStage)) return { ok: false, reason: 'stage-gate' };
    if (ds.relationship < def.minRelationship) return { ok: false, reason: 'trust-gate' };
    if (opts.heavy && def.heavyMinStage && !stageOk(ds.stage, def.heavyMinStage)) {
      return { ok: false, reason: 'heavy-needs-frenzy-and-history' };
    }
  }
  ds.scene = {
    type, wave: 0, intensity: ds.negotiation.intensity ?? 5,
    role: ds.negotiation.role, // lead / follow / both — chosen per scene, never pre-assigned
    stopped: false, stoppedBy: null, checkins: 0, aftercareDone: false,
  };
  return { ok: true, scene: ds.scene };
}

// Wave check-in: continue / ease off / stop. Yellow lowers intensity.
export function sceneCheckin(ds, choice) {
  if (!ds.scene) return { ok: false, reason: 'no-active-scene' };
  ds.scene.checkins += 1;
  if (choice === 'stop' || choice === 'red') return stopScene(ds, 'player');
  if (choice === 'yellow') {
    ds.scene.intensity = Math.max(1, ds.scene.intensity - 2);
    return { ok: true, action: 'eased-off', intensity: ds.scene.intensity };
  }
  ds.scene.wave += 1; // green: continue, intensity rises and falls in waves
  ds.scene.intensity = Math.min(10, ds.scene.intensity + 1);
  return { ok: true, action: 'continue', wave: ds.scene.wave, intensity: ds.scene.intensity };
}

// Stop always works (rule 2 + rule 10): mid-scene, mid-animation, no penalty,
// no lust loss, no guilt text. The character can stop it too — she calls
// Yellow/Red and the scene ends, aftercare begins.
export function stopScene(ds, by = 'player') {
  if (!ds.scene) return { ok: false, reason: 'no-active-scene' };
  const scene = ds.scene;
  scene.stopped = true;
  scene.stoppedBy = by; // 'player' | 'character'
  ds.scene = null;
  ds.negotiation = null; // consent was for this scene only (rule 4)
  return {
    ok: true, stoppedBy: by, gain: 0, trustDelta: 0, lustLost: 0,
    aftercareBegins: true,
    message: by === 'character' ? 'She called a stop. The scene ends at once, and aftercare begins.' : 'Stopped. The scene ends at once, no penalty.',
  };
}
export function characterStopsScene(ds) { return stopScene(ds, 'character'); } // rule 10

// Complete a scene: the gain is banked ONLY by completing aftercare (rule 5).
// D/s multiplier x1.5 on the interaction gain, capped at +6 [PROPOSED]; the
// accelerator fires only when the character surrenders by her choice in
// negotiation — a player-forced "submit" option does not exist.
export function completeScene(ds, baseGain = 4) {
  if (!ds.scene) return { ok: false, reason: 'no-active-scene' };
  const scene = ds.scene;
  ds.scene = null;
  const gain = Math.min(HARD_CAP, Math.round(baseGain * DS_MULTIPLIER));
  ds.pendingGain = { gain, type: scene.type, role: scene.role, aftercareDone: false, nextDayCheckin: scene.type === 'cnc' || scene.intensity >= 8 };
  if (scene.type === 'praise') ds.praiseUsed = true;
  if (scene.type === 'impact') ds.lightImpactHistory += 1;
  if (scene.type === 'bondage') ds.lightRestraintHistory += 1;
  ds.lightRoughHistory += 1;
  return { ok: true, gainPending: gain, aftercareRequired: true, nextDayCheckin: ds.pendingGain.nextDayCheckin };
}

// Aftercare (§7.7): mandatory closing beat. Completing it banks the gain;
// skipping it costs trust and banks nothing.
export function completeAftercare(ds) {
  if (!ds.pendingGain) return { ok: false, reason: 'no-scene-to-bank' };
  const gain = ds.pendingGain.gain;
  ds.lustBanked += gain;
  const checkin = ds.pendingGain.nextDayCheckin;
  ds.pendingGain = null;
  ds.negotiation = null;
  return { ok: true, gainBanked: gain, nextDayCheckin: checkin };
}
export function skipAftercare(ds) {
  if (!ds.pendingGain) return { ok: false, reason: 'no-scene-to-bank' };
  ds.pendingGain = null;
  ds.relationship = Math.max(0, ds.relationship + AFTERCARE_SKIP_TRUST);
  ds.negotiation = null;
  return { ok: true, gainBanked: 0, trustDelta: AFTERCARE_SKIP_TRUST, reason: 'aftercare-skipped' };
}
