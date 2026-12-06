/* Physique Lab — PMX -> FSMP config adapter (2026-12-05).
 * The conversion half of the pulled adapter spec
 * (docs/game-pulls/pmx-to-fsmp-adapter.md; parser reference:
 * mmd-parser by takahirox, MIT, pulled by the total-pull job).
 * PMX ships physics inside the character file (rigid bodies + 6DOF
 * spring joints, PMX 2.0/2.1 community spec); FSMP configs are
 * hand-made per character today (Adri only). This module converts a
 * parsed PMX physics section into an FSMP-shaped config object:
 *
 *   var cfg = PmxFsmpAdapter.convert(pmxPhysics)
 *   // pmxPhysics: { rigidBodies: [...], joints: [...] } in
 *   // mmd-parser field shape (camelCase as the parser emits).
 *   // cfg: { bodies: [...], joints: [...], warnings: [...] }
 *
 * Field map (from the spec, incl. THE TRAP): PMX collision uses 16
 * groups with an INVERTED non-collision mask (bit 1 = NO collision
 * with that group). Bullet/FSMP want a collides-with mask, so the
 * mask is flipped here: collidesWithMask = (~mask) & 0xFFFF.
 * PMX body types: 0 static, 1 dynamic, 2 dynamic+position ->
 * FSMP modes 'static' | 'dynamic' | 'bone-follow' (type 2 is the
 * chain-bone case: physics drives the bone).
 * Imported PMX springs are maker-tuned DRAFT values until a
 * Daldri-method bake verifies them (intake rule) — convert() marks
 * every joint draft:true for that reason.
 *
 * NOT in this module (named, not hidden): emitting the hdt-system
 * XML that fsmp-xml.mjs parses. That writer is gated on the S3
 * format study + Adri's XML as the reference file; the config
 * object below is the contract it will serialize.
 * UMD: window.PmxFsmpAdapter / module.exports. Own code. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.PmxFsmpAdapter = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var SHAPES = { 0: 'sphere', 1: 'box', 2: 'capsule' };
var MODES = { 0: 'static', 1: 'dynamic', 2: 'bone-follow' };

function flipMask(nonCollisionMask) {
  return (~(nonCollisionMask || 0)) & 0xffff;
}

function convertBody(b, warnings) {
  var shape = SHAPES[b.shapeType];
  if (!shape) { warnings.push('body ' + (b.name || b.boneName || '?') + ': unknown shapeType ' + b.shapeType); return null; }
  var mode = MODES[b.type];
  if (!mode) { warnings.push('body ' + (b.boneName || '?') + ': unknown type ' + b.type); return null; }
  return {
    bone: b.boneName,
    name: b.name || b.boneName,
    shape: shape,
    size: Array.isArray(b.size) ? b.size.slice() : [],
    offset: Array.isArray(b.position) ? b.position.slice() : [0, 0, 0],
    rotation: Array.isArray(b.rotation) ? b.rotation.slice() : [0, 0, 0],
    mass: typeof b.mass === 'number' ? b.mass : 0,
    linearDamping: typeof b.moveDamping === 'number' ? b.moveDamping : 0,
    angularDamping: typeof b.rotationDamping === 'number' ? b.rotationDamping : 0,
    restitution: typeof b.restitution === 'number' ? b.restitution : 0,
    friction: typeof b.friction === 'number' ? b.friction : 0,
    collisionGroup: typeof b.group === 'number' ? b.group : 0,
    collidesWithMask: flipMask(b.nonCollisionGroupMask),
    mode: mode
  };
}

function convertJoint(j, bodies, warnings) {
  var a = bodies[j.rigidBodyIndex1], b = bodies[j.rigidBodyIndex2];
  if (!a || !b) { warnings.push('joint ' + (j.name || '?') + ': body index out of range'); return null; }
  return {
    name: j.name || (a.bone + '->' + b.bone),
    bodyA: a.bone, bodyB: b.bone,
    offset: Array.isArray(j.position) ? j.position.slice() : [0, 0, 0],
    rotation: Array.isArray(j.rotation) ? j.rotation.slice() : [0, 0, 0],
    moveLimitMin: j.moveLimitMin, moveLimitMax: j.moveLimitMax,
    rotationLimitMin: j.rotationLimitMin, rotationLimitMax: j.rotationLimitMax,
    springMove: j.springPosition, springRotation: j.springRotation,
    draft: true /* maker-tuned springs: DRAFT until bake-verified */
  };
}

function convert(pmx) {
  var warnings = [];
  var srcBodies = (pmx && pmx.rigidBodies) || [];
  var bodies = [];
  srcBodies.forEach(function (b) {
    var c = convertBody(b || {}, warnings);
    if (c) bodies.push(c);
  });
  var joints = [];
  ((pmx && pmx.joints) || []).forEach(function (j) {
    var c = convertJoint(j || {}, srcBodies.map(function (b) { return { bone: b && b.boneName }; }), warnings);
    if (c) joints.push(c);
  });
  return { bodies: bodies, joints: joints, warnings: warnings };
}

return { SHAPES: SHAPES, MODES: MODES, flipMask: flipMask, convert: convert };
}));
