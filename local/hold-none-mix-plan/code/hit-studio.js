// Build 4: a fight result becomes a studio pose capture. A move is data
// (startup/active/recovery, ragdoll flag -- chimera-lab.js moveset shape).
// On a ragdoll KO, the last pose is saved as a scene so it can be posed
// again in the studio, instead of being lost when the round ends.
'use strict';
function validateMove(move) {
  if (!move || !move.id) return { ok: false, error: 'move needs id' };
  for (const f of ['startup', 'active', 'recovery']) if (!Number.isFinite(move[f]) || move[f] < 0) return { ok: false, error: 'move frame ' + f + ' must be >= 0' };
  if (typeof move.damage !== 'number' || move.damage < 0) return { ok: false, error: 'damage must be >= 0' };
  return { ok: true };
}
function captureKoPose(move, pose) {
  const v = validateMove(move);
  if (!v.ok) return v;
  if (!move.ragdoll) return { ok: false, error: 'not a ragdoll move, nothing to capture' };
  if (!pose || typeof pose !== 'object') return { ok: false, error: 'pose required' };
  return { ok: true, scene: { format: 'physique-lab-scene-v1', fromMove: move.id, pose } };
}
module.exports = { validateMove, captureKoPose };
