/* Physics Playground — moveset core. Normalizes move data (seconds- or
 * frame-based) into a frame timeline for the moveset viewer and fight tests.
 * Reads the Western-heart move-file field names (dmg/startup/active/recovery,
 * seconds) and a frame-based form (startupF/activeF/recoveryF). Ship only
 * original data; ripped/teardown data is not loaded here. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.Moveset = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';
var FPS = 60;
function toF(sec) { return Math.max(1, Math.round(sec * FPS)); }
function normalizeMove(id, m) {
  var f = m.startupF != null
    ? { startup: m.startupF, active: m.activeF, recovery: m.recoveryF }
    : { startup: toF(m.startup || 0), active: toF(m.active || 0), recovery: toF(m.recovery || 0) };
  return {
    id: id, name: m.name || id, damage: m.dmg != null ? m.dmg : (m.damage || 0),
    startup: f.startup, active: f.active, recovery: f.recovery,
    total: f.startup + f.active + f.recovery,
    hitstun: m.hitstunF || 0, blockstun: m.blockstunF || 0,
    anim: m.anim || null, props: m.props || []
  };
}
function load(json) {
  var src = json.moves || json, out = [];
  Object.keys(src).forEach(function (k) {
    var m = src[k];
    if (m && typeof m === 'object' && ('startup' in m || 'startupF' in m)) out.push(normalizeMove(m.id || k, m));
  });
  return { name: json.name || 'moveset', moves: out };
}
/* phase at frame f: 'startup' | 'active' | 'recovery' | 'done' */
function phaseAt(mv, f) {
  if (f < mv.startup) return 'startup';
  if (f < mv.startup + mv.active) return 'active';
  if (f < mv.total) return 'recovery';
  return 'done';
}
/* frame advantage on hit/block, assuming contact on first active frame */
function advantage(mv, onBlock) {
  var stun = onBlock ? mv.blockstun : mv.hitstun;
  return stun - (mv.active - 1) - mv.recovery;
}
return { FPS: FPS, load: load, normalizeMove: normalizeMove, phaseAt: phaseAt, advantage: advantage };
}));
