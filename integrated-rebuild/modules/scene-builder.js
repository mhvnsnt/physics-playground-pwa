// Free-play scene builder — staged only. Own code, plain JavaScript.
// Implements SKYROCKET-DESIGN.md §8: a sandbox that combines who + where +
// what + how it looks, from unlocked acts + owned toys + unlocked stages +
// discovered leanings. Studio is the earned free-play mode (§8.3).
// Acts come from the acts catalog only; OWED acts (all of P1-P5, S1-S3) are
// never listed as available and never required. System-level, plain words.

// Catalog acts usable in the builder: id, catalog entry, minimum stage, kind.
// Only TRACKED / AUTHORABLE entries. OWED entries are excluded by design.
export const BUILDER_ACTS = [
  { id: 'walk-together', catalog: 'B4 hip sway', minStage: 'Curious', kind: 'shared' },
  { id: 'dance', catalog: 'B4 rhythm', minStage: 'Curious', kind: 'shared' },
  { id: 'hand-placement', catalog: 'B6', minStage: 'Curious', kind: 'shared' },
  { id: 'teasing-look', catalog: 'K3', minStage: 'Curious', kind: 'face' },
  { id: 'lip-pucker', catalog: 'F3', minStage: 'Curious', kind: 'face' },
  { id: 'hip-sway-pose', catalog: 'B4', minStage: 'Awakened', kind: 'pose' },
  { id: 'pleasure-build', catalog: 'K1', minStage: 'Awakened', kind: 'face-body' },
  { id: 'eye-roll', catalog: 'G12', minStage: 'Awakened', kind: 'face' },
  { id: 'jaw-drop', catalog: 'F6', minStage: 'Awakened', kind: 'face' },
  { id: 'lip-suck', catalog: 'G8', minStage: 'Awakened', kind: 'face' },
  { id: 'arch', catalog: 'B3', minStage: 'Awakened', kind: 'pose' },
  { id: 'peak-decay', catalog: 'K2', minStage: 'Frenzy', kind: 'face-body' },
  { id: 'dazed-after', catalog: 'K4', minStage: 'Frenzy', kind: 'face-body' },
  { id: 'half-lidded-hold', catalog: 'G4', minStage: 'Frenzy', kind: 'face' },
  { id: 'tongue-out', catalog: 'G9', minStage: 'Frenzy', kind: 'face', needsTongue: true },
  { id: 'lemon-fill', catalog: 'O1', minStage: 'Frenzy', kind: 'oral' },
  { id: 'lemon-hold', catalog: 'O2', minStage: 'Frenzy', kind: 'oral' },
  { id: 'lemon-release', catalog: 'O3', minStage: 'Frenzy', kind: 'oral' },
];
// Acts that exist in the catalog but are OWED — listed here only so the
// builder can refuse them by name with an honest reason, never offer them.
export const OWED_ACTS = ['S1', 'S2', 'S3', 'P1', 'P2', 'P3', 'P4', 'P5'];

export const PLACES = ['village', 'lake', 'forest', 'beach', 'hills'];
export const STUDIO_GAIN = 2; // [DESIGN.md] +2 per session, only from Awakened up.
export const LOW_NEEDS = 30; // [PROPOSED] same low-needs line as the lust engine.

const STAGE_ORDER = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
function stageOk(stage, minStage) { return STAGE_ORDER.indexOf(stage) >= STAGE_ORDER.indexOf(minStage); }

export function createSceneBuilder(opts = {}) {
  return {
    characterId: opts.characterId || 'character',
    stage: opts.stage || 'Unaware',
    energy: opts.energy ?? 80,
    mood: opts.mood ?? 80,
    // Character-consistency record (DESIGN.md §3): reaction weights for
    // shy/forward, teasing/serious, how fast she warms up. Data per character.
    personality: opts.personality || { shy: 0.5, forward: 0.5, teasing: 0.5, serious: 0.5, warmup: 'medium' },
    toysOwned: opts.toysOwned ?? [],
    leaningsDiscovered: opts.leaningsDiscovered ?? [],
    hasTongue: opts.hasTongue ?? true, // Jessy has zero tongue bones: tongue acts never offered to her
    studioSessionsToday: 0,
  };
}

export function availableActs(builder) {
  return BUILDER_ACTS.filter((a) => {
    if (!stageOk(builder.stage, a.minStage)) return false;
    if (a.needsTongue && !builder.hasTongue) return false;
    return true;
  }).map((a) => a.id);
}

// Build a free-play scene: who + where + what + how it looks.
// Validity rules (§8.2): stage gates, mood/needs checks, character-consistency
// record, consent checks. A refusal is in character and specific — it teaches
// what would work instead of just saying no.
export function buildScene(builder, spec = {}) {
  const act = BUILDER_ACTS.find((a) => a.id === spec.actId);
  if (OWED_ACTS.includes(spec.actId)) {
    return { valid: false, reason: 'act-owed', message: 'That act has no tracked clip yet — it is not available, and it is never required.' };
  }
  if (!act) return { valid: false, reason: 'unknown-act', message: 'That is not in the acts catalog.' };
  if (!stageOk(builder.stage, act.minStage)) {
    return {
      valid: false, reason: 'stage-gate',
      message: `Not yet — she is not comfortable with that at ${builder.stage}.`,
      suggestion: `Try a ${builder.stage === 'Unaware' ? 'talk' : 'gentler shared act'} first; deeper acts open at ${act.minStage}.`,
    };
  }
  if (act.needsTongue && !builder.hasTongue) {
    return { valid: false, reason: 'no-tongue', message: 'She has no tongue controls for that — her Frenzy reads through jaw, eyes, and hips instead.', suggestion: 'Try the jaw-drop or eye-roll acts.' };
  }
  if (spec.toyId && !builder.toysOwned.includes(spec.toyId)) {
    return { valid: false, reason: 'toy-not-owned', message: 'That toy is not owned yet — owning it is a gate, not a power item.', suggestion: 'Pick an act that needs no toy, or get the toy first.' };
  }
  // Mood / needs: a tired, hungry, or unhappy character will not do what is
  // asked, or will do it badly. The gate is visible in her first — a state
  // check produces a different scene, not just a blocked button.
  if (builder.energy < LOW_NEEDS || builder.mood < LOW_NEEDS) {
    return {
      valid: false, reason: 'low-needs',
      message: 'She looks tired — she wants to rest, not perform.',
      suggestion: 'Spend time with her instead: a quiet talk, or let her rest and come back tomorrow.',
      alternativeScene: 'rest-together',
    };
  }
  // Character consistency: she never acts against her own record. A cool,
  // slow-to-warm character does not take a forward pose at a low stage — or,
  // if the picker offers it, she declines it in character.
  if (spec.poseTone === 'forward' && builder.personality.shy >= 0.7 && !stageOk(builder.stage, 'Frenzy')) {
    return {
      valid: false, reason: 'out-of-character',
      message: 'She laughs it off and steps back — that is not her, not yet.',
      suggestion: 'She warms up slowly. A teasing look or a walk together fits her better right now.',
    };
  }
  if (spec.poseTone === 'forward' && builder.personality.teasing < 0.3 && builder.stage === 'Curious') {
    return {
      valid: false, reason: 'out-of-character',
      message: 'She is not a tease — she would rather just talk.',
      suggestion: 'Talk with her, or share a walk.',
    };
  }
  if (!PLACES.includes(spec.place)) return { valid: false, reason: 'unknown-place' };
  // Consent check: the character can say no, and the no is real.
  if (spec.consent === false) {
    return { valid: false, reason: 'no-consent', message: 'She said no. That is the whole answer — it costs nothing, and the scene ends here.' };
  }
  return {
    valid: true,
    reason: null,
    scene: {
      character: builder.characterId,
      place: spec.place,
      timeOfDay: spec.timeOfDay || 'day',
      act: act.id,
      catalog: act.catalog,
      face: spec.face || null,
      lighting: spec.lighting || 'bright',
      camera: spec.camera || 'front',
      toy: spec.toyId || null,
      stopButton: true, // every scene has a visible Stop button that ends it at once
    },
    message: 'Scene ready.',
  };
}

// Studio (§8.3): the earned free-play mode. Same character, same world, tools
// at the edge, one tap to return with her exactly where she was.
// Start from presets, one layer at a time: pose, then face, then light, then camera.
export const STUDIO_PRESETS = [
  { id: 'preset-walk', actId: 'walk-together', face: 'smile', minStage: 'Curious' },
  { id: 'preset-tease', actId: 'teasing-look', face: 'teasing-look', minStage: 'Curious' },
  { id: 'preset-sway', actId: 'hip-sway-pose', face: 'lip-part', minStage: 'Awakened' },
  { id: 'preset-build', actId: 'pleasure-build', face: 'pleasure-build', minStage: 'Awakened' },
  { id: 'preset-peak', actId: 'peak-decay', face: 'peak-decay', minStage: 'Frenzy' },
];
export const STUDIO_LAYERS = ['pose', 'face', 'light', 'camera'];

export function startStudio(builder, presetId) {
  if (!stageOk(builder.stage, 'Awakened')) {
    return { ok: false, reason: 'studio-before-awakened', message: 'She is not comfortable posing yet — she declines politely.', gain: 0 };
  }
  const preset = STUDIO_PRESETS.find((p) => p.id === presetId);
  if (!preset) return { ok: false, reason: 'unknown-preset' };
  if (!stageOk(builder.stage, preset.minStage)) {
    return { ok: false, reason: 'stage-gate', message: `That preset opens at ${preset.minStage}.` };
  }
  return {
    ok: true,
    session: { preset: preset.id, actId: preset.actId, face: preset.face, layer: 0, layersChanged: [] },
    message: 'Studio open — start from the preset, then change one layer at a time.',
  };
}

// Change one layer at a time. Returns the updated session; layers must be
// changed in order (pose, then face, then light, then camera) — a free-play
// tool that starts from a blank pose invites something broken.
export function changeStudioLayer(session, layer, value) {
  const idx = STUDIO_LAYERS.indexOf(layer);
  if (idx === -1) return { ok: false, reason: 'unknown-layer' };
  if (idx !== session.layer) {
    return { ok: false, reason: 'layer-out-of-order', message: `Change ${STUDIO_LAYERS[session.layer]} first — one layer at a time.` };
  }
  session[layer] = value;
  session.layersChanged.push(layer);
  session.layer += 1;
  return { ok: true, session, done: session.layer >= STUDIO_LAYERS.length };
}

// End a Studio session: +2, only from Awakened up [DESIGN.md]; can set a
// memory token ("a photo she liked"), so free play feeds the story.
export function endStudioSession(builder, session) {
  if (!session) return { ok: false, reason: 'no-session' };
  builder.studioSessionsToday += 1;
  const gain = stageOk(builder.stage, 'Awakened') ? STUDIO_GAIN : 0;
  return { ok: true, gain, memoryToken: 'a photo she liked', message: 'Back in the world with her exactly where she was.' };
}
