// Physique Lab — Extra-3 B: Smart Object pattern, ONE object: a chair.
// Plain version: find a free chair -> claim it so nobody else sits
// there -> sit -> ALWAYS give it back, even if sitting goes wrong.
// That "always give it back" is the whole point. A chair that stays
// claimed after an error blocks everyone else forever, so release lives
// in a `finally` block, not after the happy path.
//
// Wired to the clock/needs core in
// ../finish-everything/life-sim/clock-needs.js (makePerson, restore,
// chooseAction). Needs stay 0..100 because restore() clamps them —
// this file never edits needs directly, so it cannot break the clamp.
// No engine, no DOM. Runnable with plain node.
//
// Smart Object vocabulary used here (kept small on purpose):
//   find    — first free chair, or null when every chair is taken
//   claim   — marks the chair taken by one person; fails if taken
//   sit     — the activity itself (eat / rest / talk), in try {}
//   release — gives the chair back; safe to call twice, and only the
//             person who claimed it can release it (no claim-stealing)

import { restore } from '../finish-everything/life-sim/clock-needs.js';

// Starting restore amounts for a sit-down activity. Skeleton values
// only — tune them when real play sessions are measured, and keep the
// same numbers in the Unreal version. They are NOT measured results.
export const SIT_RESTORE = { eat: { hunger: 20 }, rest: { energy: 15 }, talk: { social: 15 }, play: { fun: 15 } };

export function createChair(id) {
  return { id, claimedBy: null, pose: 'empty' };
}

export function findFreeChair(chairs) {
  return chairs.find((c) => c.claimedBy === null) ?? null;
}

export function claim(chair, person) {
  if (chair.claimedBy !== null) return false;
  chair.claimedBy = person.name;
  return true;
}

// Idempotent, claim-owner-only release. Calling release twice, or
// releasing a chair you never claimed, is a no-op — never an error
// that could mask the real failure in the finally block.
export function release(chair, person) {
  // Already free: releasing again is a safe no-op success (this is
  // what makes double-release in a finally block harmless).
  if (chair.claimedBy === null) { chair.pose = 'empty'; return true; }
  if (person && chair.claimedBy !== person.name) return false;
  chair.claimedBy = null;
  chair.pose = 'empty';
  return true;
}

// find -> claim -> sit -> release (always, via finally).
// `activity` must be a key of SIT_RESTORE. `onSit` is an optional hook
// for tests / a later animation step; if it throws, the chair is
// still released and the error still reaches the caller.
export function sitOnChair(person, chairs, activity = 'talk', { onSit = null } = {}) {
  const chair = findFreeChair(chairs);
  if (!chair) throw new Error('Smart Object chair: no free chair');
  if (!claim(chair, person)) throw new Error('Smart Object chair: chair was just claimed');
  try {
    chair.pose = 'sitting';
    person.pose = 'sitting';
    if (onSit) onSit(person, chair);
    const gains = SIT_RESTORE[activity];
    if (!gains) throw new Error(`Smart Object chair: unknown activity "${activity}"`);
    for (const [need, amount] of Object.entries(gains)) restore(person, need, amount);
    return { chair: chair.id, activity, gains };
  } finally {
    // ALWAYS runs: success, unknown activity, or onSit throwing.
    release(chair, person);
    if (person.pose === 'sitting') person.pose = 'standing';
  }
}
