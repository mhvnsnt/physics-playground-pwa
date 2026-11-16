'use strict';
/**
 * smart-objects.js — the Unreal Smart Objects idea, rebuilt in original
 * phone-lab code. It is NOT Unreal's SmartObjects plugin (that plugin only
 * runs inside the Unreal Editor — see tools-wiring.md).
 *
 * Idea kept: the world has interaction spots (a chair, a stage mark, a
 * counter) with tags. A character asks for the nearest free spot with a
 * tag, claims it so no one else takes it, uses it, then releases it.
 * In Unreal this becomes: SmartObjectComponent + slots + StateTree tasks
 * Find -> Claim -> Use. Here it is the same rules, tested in Node, so the
 * town/life-sim logic can be tried on the phone before the Editor exists.
 */
class SmartObjectWorld {
  constructor() { this.slots = new Map(); }
  addSlot({ id, tags = [], pos = [0, 0, 0] }) {
    if (!id) throw new Error('Slot needs an id');
    this.slots.set(id, { id, tags, pos, claimedBy: null });
    return this.slots.get(id);
  }
  findNearest(pos, tag, maxDist = Infinity) {
    let best = null; let bestD = Infinity;
    for (const slot of this.slots.values()) {
      if (slot.claimedBy) continue;
      if (tag && !slot.tags.includes(tag)) continue;
      const d = Math.hypot(slot.pos[0] - pos[0], slot.pos[1] - pos[1], slot.pos[2] - pos[2]);
      if (d <= maxDist && d < bestD) { best = slot; bestD = d; }
    }
    return best;
  }
  claim(slotId, agentId) {
    const slot = this.slots.get(slotId);
    if (!slot || slot.claimedBy) return false;
    slot.claimedBy = agentId;
    return true;
  }
  release(slotId, agentId) {
    const slot = this.slots.get(slotId);
    if (!slot || slot.claimedBy !== agentId) return false;
    slot.claimedBy = null;
    return true;
  }
}

module.exports = { SmartObjectWorld };
