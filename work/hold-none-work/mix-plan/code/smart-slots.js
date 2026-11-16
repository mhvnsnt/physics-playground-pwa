// Smart Objects pattern (Unreal Smart Objects + StateTree shape, phone-lab
// version). A slot is claimed, used, then always released. Same rules as
// tools/smart-objects.js: nearest free slot wins, a claimed slot is hidden
// from others, only the owner can release it, tag filtering works.
'use strict';
function createWorld(slots) { return { slots: (slots || []).map((s) => ({ ...s, claimedBy: null })) }; }
function findFree(world, tag) {
  return world.slots.filter((s) => !s.claimedBy && (!tag || (s.tags || []).includes(tag)));
}
function claim(world, slotId, owner) {
  const slot = world.slots.find((s) => s.id === slotId);
  if (!slot) return { ok: false, error: 'slot not found' };
  if (slot.claimedBy) return { ok: false, error: 'slot already claimed' };
  slot.claimedBy = owner; return { ok: true, slot };
}
function release(world, slotId, owner) {
  const slot = world.slots.find((s) => s.id === slotId);
  if (!slot) return { ok: false, error: 'slot not found' };
  if (slot.claimedBy !== owner) return { ok: false, error: 'only the claimer can release' };
  slot.claimedBy = null; return { ok: true, slot };
}
function useSlot(world, tag, owner, fn) {
  const free = findFree(world, tag);
  if (!free.length) return { ok: false, error: 'no free slot with tag ' + tag };
  const slot = free[0]; claim(world, slot.id, owner);
  try { const result = fn ? fn(slot) : null; return { ok: true, slot, result }; }
  finally { release(world, slot.id, owner); }
}
module.exports = { createWorld, findFree, claim, release, useSlot };
