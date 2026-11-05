/* World building — staged, patterns rebuilt in our own code.
 * Research (this job's pass): Unreal Smart Objects — an NPC claims
 * a slot on an interactable (bench, counter, stage), plays the
 * associated behaviour, then releases it (Fortnite NPC ambient
 * behaviour); a base interactable with a focus radius, a visible
 * action prompt, and an OnInteract event dispatched on use;
 * small dense maps beat large empty ones — every lot has a
 * purpose and visible interiors. No engine code copied.
 * Built on the live v6 town (7 lots, NPC walk+dwell tick with
 * breathPhase/armSwing/headYaw) — this module ADDS slots,
 * interactables, placement validation, and prop physics on top
 * of that tick; it does not replace it. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayWorld = api;
})(typeof self !== 'undefined' ? self : this, function () {
  // Lots from the live v6 WORLD_LOTS (same ids/coords, so the
  // staged world cannot drift from the served one).
  const LOTS = [
    /* Keep ids/coords aligned with lab-menus-v6-world WORLD_LOTS (full-town). */
    { id: 'town-square', name: 'Town Square', x: 0, z: 0, kind: 'plaza', district: 'downtown' },
    { id: 'cafe', name: 'Cafe', x: 48, z: -36, kind: 'cafe', district: 'downtown', interior: 'Counter, 3 tables, chairs' },
    { id: 'stage', name: 'Concert Stage', x: 0, z: 72, kind: 'stage', district: 'downtown' },
    { id: 'house-1', name: 'House 1', x: -160, z: -40, kind: 'house', district: 'residential', interior: 'Bed, table, 2 chairs, lamp' },
    { id: 'house-2', name: 'House 2', x: -200, z: -8, kind: 'house', district: 'residential', interior: 'Bed, couch, desk' },
    { id: 'house-3', name: 'House 3', x: -176, z: 48, kind: 'house', district: 'residential', interior: 'Bed, kitchenette' },
    { id: 'house-4', name: 'House 4', x: -224, z: -64, kind: 'house', district: 'residential', interior: 'Bed, bookshelf' },
    { id: 'house-5', name: 'House 5', x: -140, z: 24, kind: 'house', district: 'residential', interior: 'Bed, plant' },
    { id: 'house-6', name: 'House 6', x: -192, z: 80, kind: 'house', district: 'residential', interior: 'Bed, mirror' },
    { id: 'park', name: 'Park', x: 140, z: 96, kind: 'park', district: 'recreation' },
    { id: 'beach', name: 'Sandy Beach', x: 220, z: 40, kind: 'beach', district: 'recreation' },
    { id: 'ring', name: 'Boxing Ring', x: 96, z: -140, kind: 'ring', district: 'recreation' }
  ];
  // Smart-Object slots: claimed by one NPC at a time, released after.
  // dwellActivity is what the NPC does while dwelling on that lot.
  const SMART_SLOTS = [
    { id: 'cafe-counter', lot: 'cafe', activity: 'serve', capacity: 1, holder: null },
    { id: 'cafe-table-1', lot: 'cafe', activity: 'sit-chat', capacity: 1, holder: null },
    { id: 'house-bed', lot: 'house-1', activity: 'rest', capacity: 1, holder: null },
    { id: 'park-bench', lot: 'park', activity: 'sit-watch', capacity: 2, holder: null },
    { id: 'stage-spot', lot: 'stage', activity: 'perform', capacity: 1, holder: null },
    { id: 'ring-corner', lot: 'ring', activity: 'train', capacity: 2, holder: null },
    { id: 'beach-towel', lot: 'beach', activity: 'sunbathe', capacity: 1, holder: null },
  ];
  function claimSlot(slots, slotId, npc) {
    const s = slots.find((x) => x.id === slotId); if (!s) return { ok: false, reason: 'no-slot' };
    const holders = Array.isArray(s.holder) ? s.holder : (s.holder ? [s.holder] : []);
    if (holders.includes(npc)) return { ok: true, already: true, slot: s };
    if (holders.length >= s.capacity) return { ok: false, reason: 'full' };
    holders.push(npc);
    s.holder = s.capacity === 1 ? holders[0] : holders;
    return { ok: true, slot: s };
  }
  function releaseSlot(slots, slotId, npc) {
    const s = slots.find((x) => x.id === slotId); if (!s) return { ok: false, reason: 'no-slot' };
    if (s.capacity === 1) { if (s.holder === npc) s.holder = null; }
    else if (Array.isArray(s.holder)) s.holder = s.holder.filter((h) => h !== npc);
    return { ok: true, slot: s };
  }
  // Interactables: focus radius + prompt + OnInteract event.
  // kind decides the action; the caller performs the world effect.
  function createInteractables() {
    const items = [
      { id: 'cafe-counter-use', lot: 'cafe', kind: 'use', prompt: 'Rest at the counter', radius: 1.5, x: 48, z: -36 },
      { id: 'house-bed-use', lot: 'house-1', kind: 'use', prompt: 'Lie down', radius: 1.5, x: -160, z: -40 },
      { id: 'park-bench-use', lot: 'park', kind: 'sit', prompt: 'Sit', radius: 1.5, x: 140, z: 96 },
      { id: 'stage-use', lot: 'stage', kind: 'perform', prompt: 'Perform', radius: 2.0, x: 0, z: 10 },
      { id: 'ring-use', lot: 'ring', kind: 'train', prompt: 'Train', radius: 2.0, x: 0, z: -10 },
    ];
    return {
      items,
      // Focused item = nearest within its radius, or null.
      focused: (pos) => {
        let best = null, bestD = Infinity;
        for (const it of items) {
          const d = Math.hypot(it.x - pos.x, it.z - pos.z);
          if (d <= it.radius && d < bestD) { bestD = d; best = it; }
        }
        return best;
      },
      interact: (item, actor) => item ? { event: 'OnInteract', item: item.id, kind: item.kind, actor, prompt: item.prompt } : null,
    };
  }
  // Placement validation: inside the town bounds, clear of the
  // named building AABBs (from gameplay-pushout.js), not on top
  // of another placed prop (min spacing 0.8).
  function validatePlacement(pos, buildings, placed) {
    if (Math.abs(pos.x) > 14 || Math.abs(pos.y) > 14) return { ok: false, reason: 'out-of-bounds' };
    for (const b of buildings) {
      if (pos.x >= b.minX - 0.35 && pos.x <= b.maxX + 0.35 && pos.y >= b.minY - 0.35 && pos.y <= b.maxY + 0.35)
        return { ok: false, reason: 'inside-building', building: b.name };
    }
    for (const p of placed || []) {
      if (Math.hypot(p.x - pos.x, p.y - pos.y) < 0.8) return { ok: false, reason: 'too-close-to-prop' };
    }
    return { ok: true };
  }
  // Prop physics (small props only — toys, bottles, chairs are NOT
  // full rigid bodies here): grab = kinematic follow at a hold
  // offset; release = keep last velocity, then gravity until rest;
  // poke = short impulse decaying over 0.4 s. Tested, not simulated
  // in a physics engine — the staged XPBD profile covers flesh,
  // this covers held/knocked props.
  function createProp(id, pos) {
    let state = 'rest', vel = { x: 0, y: 0, z: 0 }, p = { ...pos };
    return {
      id, getPos: () => ({ ...p }), getState: () => state,
      poke: (impulse) => { if (state === 'held') return { ok: false, reason: 'held' };
        vel = { ...impulse }; state = 'flying'; return { ok: true }; },
      grab: () => { state = 'held'; vel = { x: 0, y: 0, z: 0 }; return { ok: true }; },
      holdAt: (target) => { if (state === 'held') p = { ...target }; return { ...p }; },
      release: (throwVel) => { state = 'flying'; vel = { ...(throwVel || { x: 0, y: 0, z: 0 }) }; return { ok: true }; },
      step: (dt) => {
        if (state === 'flying') {
          // Real gravity: velocity accelerates downward at 9.8/s^2,
          // then position integrates velocity (fixed bug: the first
          // version subtracted a constant per step and never landed).
          vel.z -= 9.8 * dt;
          p.x += vel.x * dt; p.y += vel.y * dt; p.z += vel.z * dt;
          vel.x *= 0.98; vel.y *= 0.98;
          if (p.z <= 0) { p.z = 0; state = 'rest'; vel = { x: 0, y: 0, z: 0 }; }
        }
        return { ...p };
      },
    };
  }
  /* On-disk prop paths the live v6 dresser also uses (kept in sync for tests). */
  const FURNITURE_PLANS = [
    { lot: 'house-1', file: 'content/props/bedDouble.glb' },
    { lot: 'house-1', file: 'content/props/lampRoundTable.glb' },
    { lot: 'cafe', file: 'content/props/dining_table.glb' },
    { lot: 'park', file: 'content/scenes/pieces/outdoor_table_chair_set_01.glb' },
    { lot: 'stage', file: 'content/scenes/pieces/large_castle_door.glb' },
    { lot: 'ring', file: 'content/scenes/pieces/modular_chainlink_fence.glb' }
  ];
  const TOY_SPAWNS = [
    { lot: 'stage', toyId: 'MagicWand', file: 'examples/toys/MagicWand_phone.glb' },
    { lot: 'stage', toyId: 'FloorDildo', file: 'examples/toys/FloorDildo_phone.glb' },
    { lot: 'house-1', toyId: 'AnalHook', file: 'examples/props/AnalHook_phone.glb' },
    { lot: 'house-1', toyId: 'BenWa', file: 'examples/toys/BenWa_phone.glb' }
  ];
  return { LOTS, SMART_SLOTS: () => SMART_SLOTS.map((s) => ({ ...s, holder: null })),
    claimSlot, releaseSlot, createInteractables, validatePlacement, createProp,
    FURNITURE_PLANS, TOY_SPAWNS };
});
