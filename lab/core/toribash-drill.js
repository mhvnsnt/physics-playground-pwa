/* Physique Lab — Toribash drill core (2026-12-05).
 * Toribash's 20-joint state model (published replay spec, Toribash
 * Community forum — joint IDs, state IDs 1 extend / 2 contract /
 * 3 hold / 4 relax, separate L/R grips) mapped onto the Playground's
 * canonical bones in content/drills/toribash-joint-map.json (pulled
 * by the total-pull job; spec data, no game files copied).
 *
 * This module is the pure drill logic the Live Physics lab drives:
 *   pose = { tbJointId: stateId, ... }
 *   drives = ToribashDrill.poseDrives(map, pose)
 *     -> [{ tbId, ppBone, chain, state, stateName, mode }]
 *   mode: 'extend' | 'contract' | 'hold' | 'relax' — the lab turns a
 *   drive into a bone target offset (extend/contract), a freeze
 *   (hold), or no drive at all (relax = ragdoll-loose, the
 *   Overgrowth active-ragdoll rule: animation proposes, physics
 *   disposes — see docs/game-pulls/overgrowth-active-ragdoll-rules.md).
 * Grips follow the Gang Beasts feel targets (docs/game-pulls/
 * gang-beasts-grip-targets.json): grip is a STATE with a break force,
 * two hands independent, grabbed bodies stay fully physics.
 * UMD: window.ToribashDrill / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ToribashDrill = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var MODES = { '1': 'extend', '2': 'contract', '3': 'hold', '4': 'relax' };
/* Target offset (radians, around the joint's local X) the lab eases
 * toward for extend/contract. Deliberately modest: the drill poses,
 * the physics stack does the rest. */
var DRIVE_ANGLE = { extend: 0.45, contract: -0.45, hold: 0, relax: 0 };

function jointById(map, id) {
  if (!map || !Array.isArray(map.joints)) return null;
  for (var i = 0; i < map.joints.length; i++) {
    if (map.joints[i].tb_id === id) return map.joints[i];
  }
  return null;
}

function stateInfo(map, stateId) {
  var sm = map && map.state_model && map.state_model[String(stateId)];
  if (!sm) return null;
  return { id: stateId, name: sm.name, action: sm.pp_action, mode: MODES[String(stateId)] || null };
}

function poseDrives(map, pose) {
  var out = [];
  if (!map || !pose) return out;
  Object.keys(pose).forEach(function (k) {
    var id = Number(k);
    var j = jointById(map, id);
    var st = stateInfo(map, pose[k]);
    if (!j || !st) return;
    out.push({
      tbId: id, ppBone: j.pp_bone, chain: j.chain,
      state: st.id, stateName: st.name, mode: st.mode,
      angle: DRIVE_ANGLE[st.mode] || 0, action: st.action
    });
  });
  out.sort(function (a, b) { return a.tbId - b.tbId; });
  return out;
}

/* Grip state per the Gang Beasts targets: independent hands, break
 * force (not a timer). Default break force comes from her measured
 * arm-chain cap when the caller has one; 1.0 is the labelled design
 * default from the targets file. */
function createGrips(breakForce) {
  var bf = typeof breakForce === 'number' && breakForce > 0 ? breakForce : 1.0;
  return {
    L: { on: false, breakForce: bf },
    R: { on: false, breakForce: bf }
  };
}
function setGrip(grips, hand, on) {
  if (grips && grips[hand]) grips[hand].on = !!on;
  return grips;
}
/* A grip tears when the pull exceeds its break force. */
function gripTorn(grip, pullForce) {
  return !!(grip && grip.on && typeof pullForce === 'number' && pullForce > grip.breakForce);
}

return {
  MODES: MODES, DRIVE_ANGLE: DRIVE_ANGLE,
  jointById: jointById, stateInfo: stateInfo,
  poseDrives: poseDrives,
  createGrips: createGrips, setGrip: setGrip, gripTorn: gripTorn
};
}));
