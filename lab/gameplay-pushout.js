/* Building push-out — staged, from the gap-fill staged v6 patch.
 * Hand-placed AABBs from buildTown geometry (NOT visual-mesh bounding
 * boxes). resolveBuildingCollision returns the minimum-penetration
 * vector (MTV) push-out; movePlayer applies it every frame as a
 * separate depenetration pass AFTER movement, so a player walking
 * into a named building ends outside it, on the nearest face.
 * This file is intentionally identical in geometry to the gap-fill
 * stage file so the two stages cannot drift apart; the gap-fill
 * file remains the landing copy for lab-menus-v6-world.js. */
(function (root, factory) {
  const api = factory();
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.GameplayPushout = api;
})(typeof self !== 'undefined' ? self : this, function () {
  const PLAYER_RADIUS = 0.35;
  const BUILDINGS = [
    { id: 'house1', name: 'House 1', minX: -12, maxX: -8, minY: -7, maxY: -3 },
    { id: 'cafe', name: 'Cafe', minX: 6, maxX: 10, minY: -7, maxY: -3 },
    { id: 'stage', name: 'Concert Stage', minX: -2, maxX: 2, minY: 8, maxY: 12 },
    { id: 'ring', name: 'Boxing Ring', minX: -2.5, maxX: 2.5, minY: -12, maxY: -8 },
  ];
  function resolveBuildingCollision(pos) {
    for (const b of BUILDINGS) {
      const cx = Math.max(b.minX, Math.min(pos.x, b.maxX));
      const cy = Math.max(b.minY, Math.min(pos.y, b.maxY));
      const dx = pos.x - cx, dy = pos.y - cy;
      const d2 = dx * dx + dy * dy;
      if (d2 < PLAYER_RADIUS * PLAYER_RADIUS) {
        if (d2 === 0) {
          // Centre inside: push out along the smallest face distance.
          const left = pos.x - b.minX, right = b.maxX - pos.x;
          const bottom = pos.y - b.minY, top = b.maxY - pos.y;
          const m = Math.min(left, right, bottom, top);
          if (m === left) return { building: b, x: b.minX - PLAYER_RADIUS, y: pos.y };
          if (m === right) return { building: b, x: b.maxX + PLAYER_RADIUS, y: pos.y };
          if (m === bottom) return { building: b, x: pos.x, y: b.minY - PLAYER_RADIUS };
          return { building: b, x: pos.x, y: b.maxY + PLAYER_RADIUS };
        }
        const d = Math.sqrt(d2);
        const s = PLAYER_RADIUS / d;
        return { building: b, x: cx + dx * s, y: cy + dy * s };
      }
    }
    return null;
  }
  function movePlayer(pos, dx, dy) {
    const next = { x: pos.x + dx, y: pos.y + dy };
    const hit = resolveBuildingCollision(next);
    if (hit) return { pos: { x: hit.x, y: hit.y }, pushed: true, building: hit.building.name, buildingId: hit.building.id };
    return { pos: next, pushed: false, building: null, buildingId: null };
  }
  return { PLAYER_RADIUS, BUILDINGS, resolveBuildingCollision, movePlayer };
});
