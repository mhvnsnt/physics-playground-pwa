/* Physique Lab — VRM SpringBone mapping (2026-12-05).
 * VRM is the industry-standard avatar format (glTF extension, spec by
 * the VRM Consortium; reference implementation @pixiv/three-vrm, MIT).
 * Its SpringBone section is the standard way jiggle chains are stored:
 * springs[] -> joints[] { node, hitRadius, stiffness, gravityPower,
 * dragForce }. This module converts a measured profile
 * (jiggle_measured, lab/core/measured-profile.js) to and from that
 * shape, so chains measured here can travel to any VRM tool and back.
 *
 * NO-BUILD NOTE: the repo is a no-build PWA and does not vendor
 * @pixiv/three-vrm, so this is a DATA mapping + adapter written to the
 * published VRM 1.0 spec — not the library. Nodes are keyed by bone
 * NAME (this project's profiles key chains by name); pass an optional
 * {boneName: gltfNodeIndex} map to emit spec-strict numeric nodes.
 *
 * Field mapping (measured range -> VRM range), from the measurement
 * pass's own clamps (stiff 20..120, damp 0.6..3.0, gravity -9.8):
 *   stiffness    = stiff / 120              (0..1 spring force)
 *   dragForce    = damp / 3                 (0..1 velocity resistance)
 *   gravityPower = 1                        (full -9.8 at gravity 1.0)
 *   hitRadius    = chainLength / boneCount / 2, min 0.01 (metres)
 * Reverse mapping multiplies back; round-trip is exact within float
 * tolerance for values inside the measured clamps.
 * UMD: window.VRMSpringBone / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.VRMSpringBone = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var STIFF_MAX = 120, DAMP_MAX = 3;
function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

function chainToSpring(chain, nodeIndex) {
  var bones = chain.bones && chain.bones.length ? chain.bones : [chain.root];
  var seg = chain.chainLengthM && bones.length ? chain.chainLengthM / bones.length : 0.1;
  var joints = bones.map(function (name) {
    var node = nodeIndex && typeof nodeIndex[name] === 'number' ? nodeIndex[name] : name;
    return {
      node: node,
      hitRadius: Math.max(0.01, seg / 2),
      stiffness: clamp((chain.stiff || 0) / STIFF_MAX, 0, 1),
      gravityPower: 1,
      dragForce: clamp((chain.damp || 0) / DAMP_MAX, 0, 1)
    };
  });
  return { joints: joints, _chain: chain.root, _cat: chain.cat || null };
}

/* profile -> VRM 1.0 extensions shape (VRMC_springBone). */
function profileToVRM(profile, nodeIndex) {
  var springs = [];
  if (profile && profile.jiggle_measured && profile.jiggle_measured.chains) {
    var chains = profile.jiggle_measured.chains;
    Object.keys(chains).forEach(function (rootName) {
      var c = chains[rootName] || {};
      springs.push(chainToSpring({
        root: rootName, cat: c.cat,
        stiff: c.stiff, damp: c.damp,
        bones: c.bones, chainLengthM: c.chain_length_m
      }, nodeIndex));
    });
  }
  return {
    specVersion: '1.0',
    extensions: { VRMC_springBone: { specVersion: '1.0', springs: springs } }
  };
}

/* VRM springs -> measured-chain overrides {rootName: {stiff, damp}}.
 * nodeNames: optional {gltfNodeIndex: boneName} to resolve numeric
 * nodes back to names; string nodes pass through unchanged. */
function vrmToOverrides(vrm, nodeNames) {
  var out = {};
  var springs = vrm && vrm.extensions && vrm.extensions.VRMC_springBone &&
    vrm.extensions.VRMC_springBone.springs;
  if (!Array.isArray(springs)) return out;
  springs.forEach(function (spring) {
    if (!spring.joints || !spring.joints.length) return;
    var first = spring.joints[0];
    /* Springs written by profileToVRM carry _chain (the measured
     * chain's root name — a chain's first BONE is not always its root
     * key). Foreign VRM springs fall back to the first joint's node. */
    var rootName = spring._chain || (typeof first.node === 'number'
      ? (nodeNames && nodeNames[first.node]) : first.node);
    if (!rootName) return;
    out[rootName] = {
      stiff: clamp((first.stiffness || 0) * STIFF_MAX, 0, STIFF_MAX),
      damp: clamp((first.dragForce || 0) * DAMP_MAX, 0, DAMP_MAX)
    };
  });
  return out;
}

return {
  STIFF_MAX: STIFF_MAX, DAMP_MAX: DAMP_MAX,
  chainToSpring: chainToSpring,
  profileToVRM: profileToVRM,
  vrmToOverrides: vrmToOverrides
};
}));
