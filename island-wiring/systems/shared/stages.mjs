// Island game — shared lust-stage system (Group 1, shared by life-sim + npc-ai).
// Stages from Jay's order 2026-11-04: Unaware -> Curious -> Awakened -> Frenzy -> Insatiable.
// Own code. Lust 0..100; thresholds are the game's design, not copied from any title.
//
// DECIDED THRESHOLDS (LUST-RESEARCH.md §8 / SKYROCKET-DESIGN.md §0, binding):
// Unaware 0-19, Curious 20-39, Awakened 40-59, Frenzy 60-84, Insatiable 85-100.
// Per-stage gain caps: Unaware 3, Curious 5, Awakened 6, Frenzy 6, Insatiable 6.
// The +6 hard cap per interaction (DESIGN.md) is the ceiling nothing may exceed
// in a single act. Updated 2026-11-04 from the old 25/50/75/95 set and the
// Awakened-8 / Frenzy-10 caps, which are superseded.
export const STAGES = ['Unaware', 'Curious', 'Awakened', 'Frenzy', 'Insatiable'];
export const STAGE_THRESHOLDS = { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 };
export const STAGE_CAPS = { Unaware: 3, Curious: 5, Awakened: 6, Frenzy: 6, Insatiable: 6 };
export const HARD_CAP = 6;
export function stageForLust(lust) {
  const v = Math.max(0, Math.min(100, lust));
  if (v >= 85) return 'Insatiable';
  if (v >= 60) return 'Frenzy';
  if (v >= 40) return 'Awakened';
  if (v >= 20) return 'Curious';
  return 'Unaware';
}
export function stageIndex(stage) { return STAGES.indexOf(stage); }
// Lust gain from one interaction; stage gates how much an act can give
// (an Unaware character cannot jump straight to Frenzy from one chat).
export function lustGain(base, fromStage, actCap = STAGE_CAPS) {
  return Math.min(base, HARD_CAP, actCap[fromStage] ?? 3);
}
