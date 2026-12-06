/* Physique Lab — VRM SpringBone mapping (2026-12-05, rev 2).
 * VRM is the industry-standard avatar format (glTF extension, spec by
 * the VRM Consortium; reference implementation @pixiv/three-vrm, MIT —
 * pulled in full by the total-pull job, game-pulls/vrm/three-vrm,
 * HEAD 6282b176; field shapes below were verified against its
 * types-vrmc-springbone-1.0 + types-vrmc-springbone-limit-1.0 .d.ts).
 *
 * The conversion rules are the pulled adapter spec
 * (docs/game-pulls/measured-to-vrm-springbone.json), NOT a local
 * invention:
 *   stiffness    DIRECT carry — bake stiff is already in the range
 *                VRM authors use (Daldri breast 45 class values).
 *   dragForce    = clamp(damp / (2 * sqrt(stiff)), 0, 1) — the
 *                standard damping-ratio conversion.
 *   swing cap    max_rad -> the VRMC_springBone_limit extension on
 *                each joint: { specVersion:'1.0', limit:{ cone:{
 *                angle: max_rad } } } (base VRM 1.0 has no cap;
 *                readers without the extension still get
 *                stiffness/drag right).
 *   gravity      gravityPower 1 + gravityDir [0,-1,0] per joint.
 *   hitRadius    = chainLength / boneCount / 2, min 0.01 (metres).
 *   colliders    XPBD capsules -> VRMC colliders[] { node, shape:
 *                { capsule: { offset, radius, tail } } } when the
 *                caller passes them (opts.capsules).
 * Reverse mapping inverts the same formulas. PP profile stays the
 * master (it holds settle times VRM cannot express); a foreign VRM
 * import is a DRAFT until a Daldri-method bake verifies it.
 *
 * NO-BUILD NOTE: @pixiv/three-vrm is not vendored into the PWA (it
 * stays the reference implementation on disk); this module is the
 * data mapping written to its spec. Nodes are bone NAMES unless the
 * caller passes {boneName: gltfIndex} (spec-strict numeric nodes).
 * UMD: window.VRMSpringBone / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.VRMSpringBone = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

function dragFromDamp(damp, stiff) {
  if (!(stiff > 0)) return clamp(damp / 3, 0, 1);
  return clamp(damp / (2 * Math.sqrt(stiff)), 0, 1);
}
function dampFromDrag(drag, stiff) {
  if (!(stiff > 0)) return drag * 3;
  return drag * 2 * Math.sqrt(stiff);
}

function chainToSpring(chain, nodeIndex) {
  var bones = chain.bones && chain.bones.length ? chain.bones : [chain.root];
  var seg = chain.chainLengthM && bones.length ? chain.chainLengthM / bones.length : 0.1;
  var joints = bones.map(function (name) {
    var node = nodeIndex && typeof nodeIndex[name] === 'number' ? nodeIndex[name] : name;
    var j = {
      node: node,
      hitRadius: Math.max(0.01, seg / 2),
      stiffness: chain.stiff || 0,
      gravityPower: 1,
      gravityDir: [0, -1, 0],
      dragForce: dragFromDamp(chain.damp || 0, chain.stiff || 0)
    };
    if (typeof chain.maxRad === 'number' && chain.maxRad > 0) {
      j.extensions = {
        VRMC_springBone_limit: {
          specVersion: '1.0',
          limit: { cone: { angle: chain.maxRad } }
        }
      };
    }
    return j;
  });
  return { name: chain.root, joints: joints, _chain: chain.root, _cat: chain.cat || null };
}

/* profile -> VRM 1.0 extensions shape (VRMC_springBone).
 * opts: { nodeIndex: {boneName: gltfIndex},
 *         capsules: [{node, offset:[x,y,z], radius, tail:[x,y,z]}] } */
function profileToVRM(profile, opts) {
  opts = opts || {};
  var springs = [];
  if (profile && profile.jiggle_measured && profile.jiggle_measured.chains) {
    var chains = profile.jiggle_measured.chains;
    Object.keys(chains).forEach(function (rootName) {
      var c = chains[rootName] || {};
      springs.push(chainToSpring({
        root: rootName, cat: c.cat,
        stiff: c.stiff, damp: c.damp, maxRad: c.max_rad,
        bones: c.bones, chainLengthM: c.chain_length_m
      }, opts.nodeIndex));
    });
  }
  var sb = { specVersion: '1.0', springs: springs };
  if (Array.isArray(opts.capsules) && opts.capsules.length) {
    sb.colliders = opts.capsules.map(function (cap) {
      var node = opts.nodeIndex && typeof opts.nodeIndex[cap.node] === 'number'
        ? opts.nodeIndex[cap.node] : cap.node;
      return {
        node: node,
        shape: { capsule: { offset: cap.offset || [0, 0, 0], radius: cap.radius, tail: cap.tail || [0, 0, 0] } }
      };
    });
  }
  return { specVersion: '1.0', extensions: { VRMC_springBone: sb } };
}

/* VRM springs -> measured-chain overrides
 * {rootName: {stiff, damp, maxRad}}. Root name resolution order:
 * spring.name, spring._chain, then the first joint's node (resolved
 * through nodeNames {index: name} when numeric). */
function vrmToOverrides(vrm, nodeNames) {
  var out = {};
  var springs = vrm && vrm.extensions && vrm.extensions.VRMC_springBone &&
    vrm.extensions.VRMC_springBone.springs;
  if (!Array.isArray(springs)) return out;
  springs.forEach(function (spring) {
    if (!spring.joints || !spring.joints.length) return;
    var first = spring.joints[0];
    var rootName = spring.name || spring._chain || (typeof first.node === 'number'
      ? (nodeNames && nodeNames[first.node]) : first.node);
    if (!rootName) return;
    var stiff = first.stiffness || 0;
    var o = { stiff: stiff, damp: dampFromDrag(first.dragForce || 0, stiff) };
    var lim = first.extensions && first.extensions.VRMC_springBone_limit &&
      first.extensions.VRMC_springBone_limit.limit;
    if (lim && lim.cone && typeof lim.cone.angle === 'number') o.maxRad = lim.cone.angle;
    out[rootName] = o;
  });
  return out;
}

return {
  dragFromDamp: dragFromDamp, dampFromDrag: dampFromDrag,
  chainToSpring: chainToSpring,
  profileToVRM: profileToVRM,
  vrmToOverrides: vrmToOverrides
};
}));
