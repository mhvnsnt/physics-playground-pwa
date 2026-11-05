// CHARACTER MAKER — HS2-like maker data model, wired to OUR models' own verified morphs.
// Own code. Sources (verified, never invented):
//   ~/workspace/face-tongue-wiring/mappings/{adri,kiriko-original,qhala}.json
//   ~/workspace/model-measurements-work/results/{adri,kiriko-original,qhala}.json
// HS2 pattern (observed): hundreds of sliders; separate Character card vs Coordinate
// (outfit) card; Personality pick (14 in HS2) + Traits + Mentality that shifts in play.
// No HS2 code, art, sliders, or dialogue is copied; only the structure is rebuilt.
// Adri "Body Shape" system: MEMORY records Adri has a shape-key / Body Shape morph
// system, but NO enumerated body-morph name list exists on disk — body morph NAMES
// are OWED (see OWED below), never guessed. Only face morph names verified in the
// mapping files are catalogued by name.
export const OWED = [
  { model: 'adri', item: 'Body Shape body-morph name list', file: 'real-model-demo-v2/_adri/Adrii_v5.2.blend (Adri Mesh, 557 shape keys — only 135 face-named keys enumerated in mappings/adri.json)',
    next: 'Headless-Blender dump enumerating all 557 key names, then catalogue the non-face (body) names here.' },
  { model: 'kiriko', item: 'Body-morph name list (406 of 415 keys unnamed in mapping)', file: 'all-models-fix/kiriko/kiriko_work.blend (Kiriko Mesh, 415 keys; 9 face-named in mappings/kiriko-original.json)',
    next: 'Headless-Blender dump enumerating all 415 key names; catalogue body names here.' },
  { model: 'qhala', item: 'Morph target name list (36 max per primitive, names NOT enumerated)', file: 'qhala-complete-100/qhala_phone_complete.glb (body 34, head 36 per primitive)',
    next: 'GLB JSON-chunk parse enumerating targetNames per primitive; catalogue here.' },
];
// Face morph names VERIFIED in mappings/*.json (ARKit-mapped original-blend keys).
export const FACE_MORPHS = {
  // Adri: 135 face-named keys in original blend; the 52 ARKit rows map to facs_* keys.
  // Sample of verified names (full 52-row map lives in mappings/adri.json):
  adri: { countInOriginalBlend: 557, faceNamed: 135, countInPhoneGlb: 0,
    verifiedSample: ['facs_cbs_JawOpen_div2', 'facs_bs_MouthClose_div2', 'facs_bs_MouthSmileLeft_div2',
      'facs_bs_BrowInnerUpLeft_div2', 'facs_cbs_EyeBlinkLeft_div2', 'facs_bs_TongueOut',
      'facs_bs_CheekPuffLeft_div2', 'facs_bs_NoseSneerLeft_div2'],
    control: 'bone (Genesis/Daz-style, 137 face bones, 18 tongue bones) + original-only morphs',
    phoneGlbNote: 'Phone GLB carries 0 morph targets — morphs CANNOT drive the phone model as shipped; re-export needed.' },
  kiriko: { countInOriginalMainMesh: 415, faceNamed: 9, countInPhoneGlb: 'Genesis-only GLB (see mapping note)',
    verifiedNames: ['PHMBrowCompression_HD_div2', 'ePHMCheekCreaseL', 'ePHMCheekCreaseR',
      'PHMCheeksDimpleCreaseL_HD_div2', 'PHMCheeksDimpleCreaseR_HD_div2', 'PHMNoseCompression_HD_div2',
      'eJCMFrown_HD_div2', 'eJCMSmileFullFace_HD_div2', 'eJCMSmileOpenFullFace_HD_div2'],
    control: 'bone (Genesis 123 face bones + Rigify ~134; 19 unique tongue bones across rigs)',
    note: 'Face is bone-driven; the 415 keys are mostly body morphs — do NOT quote 415 as face morphs.' },
  qhala: { countInGlbMaxPerPrimitive: 36, faceNamed: 'not enumerated (bone-led face)',
    verifiedSample: [],
    control: 'bone (Rigify, 695 face bones main rig, 94 unique tongue bones, lip segments 01-05 per side)',
    note: 'Morphs secondary (body 34, head 36 per primitive); names OWED — see OWED list.' },
};
// Measured body facts (model-measurements-work/results/*.json) — used as maker defaults.
export const MEASURED_BODY = {
  adri:   { heightM: 1.813, bustM: 0.778, waistM: 0.773, hipM: 1.385 },
  kiriko: { heightM: 1.813, bustM: 1.821, waistM: 0.968, hipM: 1.678 },
  qhala:  { heightM: 1.797, bustM: 0.720, waistM: 1.020, hipM: 3.761 },
};
// Outfit slots — HS2 Coordinate pattern: outfit is a separate card from the body.
export const OUTFIT_SLOTS = ['top', 'bottom', 'underwearTop', 'underwearBottom', 'shoes', 'hair', 'accessory', 'swimwear', 'sleepwear'];
export const HAIR_STYLES = ['long-loose', 'ponytail', 'twin-tails', 'bun', 'short-bob', 'braided'];
// Expression sets: the 52 ARKit shapes, mapped per model in mappings/*.json.
export const EXPRESSION_SET = ['neutral', 'smile', 'smileOpen', 'frown', 'surprised', 'blink', 'winkLeft', 'winkRight',
  'cheekPuff', 'tongueOut', 'browRaise', 'browDown', 'squint', 'wideEyes', 'noseSneer', 'mouthPucker', 'mouthFunnel'];
export const ARKIT_MAPPED = { adri: { mapped: 47, candidate: 4, unmapped: 1 }, kiriko: { mapped: 47, candidate: 4, unmapped: 1 }, qhala: { mapped: 48, candidate: 4, unmapped: 0 } };
// Personalities — OUR OWN profiles in HS2's structural pattern (personality +
// one trait + a mentality that shifts in play). Names/descriptions are original.
export const PERSONALITIES = {
  warm:      { label: 'Warm',      blurb: 'Open and easy to talk to; warms up fast.', traits: ['kind', 'chatty'], baseAffectionGain: 1.2 },
  shy:       { label: 'Shy',       blurb: 'Quiet at first; opens up slowly, then all at once.', traits: ['bashful', 'watchful'], baseAffectionGain: 0.8 },
  bold:      { label: 'Bold',      blurb: 'Says what she wants and walks straight up to it.', traits: ['direct', 'teasing'], baseAffectionGain: 1.1 },
  playful:   { label: 'Playful',   blurb: 'Turns everything into a game; laughs easily.', traits: ['mischievous', 'energetic'], baseAffectionGain: 1.2 },
  calm:      { label: 'Calm',      blurb: 'Steady, unbothered, hard to rattle.', traits: ['patient', 'dry-wit'], baseAffectionGain: 1.0 },
  curious:   { label: 'Curious',   blurb: 'Asks questions about everything, including you.', traits: ['nosy', 'bright'], baseAffectionGain: 1.1 },
  proud:     { label: 'Proud',     blurb: 'Keeps her distance until you earn it.', traits: ['aloof', 'exacting'], baseAffectionGain: 0.9 },
  dreamy:    { label: 'Dreamy',    blurb: 'Half somewhere else; notices things others miss.', traits: ['soft', 'wandering'], baseAffectionGain: 1.0 },
};
export const CHARACTER_PRESETS = {
  adri:   { personality: 'warm',    expressionDefault: 'smile', hair: 'long-loose' },
  kiriko: { personality: 'proud',   expressionDefault: 'neutral', hair: 'ponytail' },
  qhala:  { personality: 'playful', expressionDefault: 'smileOpen', hair: 'long-loose' },
};
// ---- Maker state: a character card (body) + a coordinate card (outfit), separately saved ----
export function newCharacterCard(modelSlug, overrides = {}) {
  if (!FACE_MORPHS[modelSlug]) throw new Error(`Unknown model: ${modelSlug}`);
  const preset = CHARACTER_PRESETS[modelSlug] ?? {};
  return {
    model: modelSlug, version: 1,
    body: { ...MEASURED_BODY[modelSlug], ...(overrides.body ?? {}) },
    morphs: {}, // morphName -> 0..1; ONLY names verified in FACE_MORPHS may be set
    personality: overrides.personality ?? preset.personality ?? 'calm',
    expression: overrides.expression ?? preset.expressionDefault ?? 'neutral',
  };
}
export function newCoordinateCard(modelSlug, overrides = {}) {
  const outfit = {};
  for (const slot of OUTFIT_SLOTS) outfit[slot] = overrides[slot] ?? null;
  outfit.hair = overrides.hair ?? CHARACTER_PRESETS[modelSlug]?.hair ?? 'long-loose';
  return { model: modelSlug, version: 1, outfit };
}
// Set a morph by exact verified name; unknown names are rejected, never stored.
export function setMorph(card, morphName, value) {
  const known = [...(FACE_MORPHS[card.model].verifiedSample ?? []), ...(FACE_MORPHS[card.model].verifiedNames ?? [])];
  if (!known.includes(morphName)) throw new Error(`Morph "${morphName}" is not a verified morph name for ${card.model} — see OWED list; refusing to guess.`);
  if (typeof value !== 'number' || value < 0 || value > 1) throw new Error('Morph value must be 0..1');
  return { ...card, morphs: { ...card.morphs, [morphName]: value } };
}
// A phone-GLB morph drive is invalid for Adri (0 morphs in phone GLB) — refuse loudly.
export function canDriveMorphsOnPhoneGlb(modelSlug) {
  if (modelSlug === 'adri') return { ok: false, reason: 'Adri phone GLB carries 0 morph targets (mappings/adri.json). Bone-driven face only until re-export.' };
  if (modelSlug === 'kiriko') return { ok: false, reason: 'Kiriko shipped GLB is Genesis-only; Rigify face rig is not in the phone file. Bone-driven Genesis face only.' };
  if (modelSlug === 'qhala') return { ok: true, reason: 'Qhala phone GLB carries morph targets (36 max per primitive), but names are OWED — drive by index only after enumeration.' };
  return { ok: false, reason: `Unknown model: ${modelSlug}` };
}
export function validateCard(card) {
  const errors = [];
  if (!FACE_MORPHS[card.model]) errors.push(`unknown model ${card.model}`);
  if (!PERSONALITIES[card.personality]) errors.push(`unknown personality ${card.personality}`);
  if (!EXPRESSION_SET.includes(card.expression)) errors.push(`unknown expression ${card.expression}`);
  if (card.body.heightM <= 0) errors.push('height must be positive');
  return errors;
}
