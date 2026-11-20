/* Physique Lab — shared jiggle / secondary-motion engine (2026-11-05).
 * Same Verlet rope contract as lab/lab-jiggle.js: named chains breast, butt,
 * thigh, belly, hair, tail, skirt; defaults stiffness 60, damping 1.4,
 * gravity −9.8, size 0.5–2.5. Extracted so Adult Studio and the Jiggle lab
 * can share one sim without stubbing. Own code. UMD: window.JiggleEngine.
 *
 * PhysBones layer (2026-11-17, L4 CEILING-completion, go-ahead #11 / C-40):
 * own-build clean-room implementation of the VRCPhysBone v1.1 parameter
 * model (VRChat public docs, creators.vrchat.com/common-components/physbones/
 * — parameter NAMES + RANGES copied verbatim; all VALUES are our own per-model
 * tuning from preset schema v1 `physbones` blocks). Adds the SquishyBones-
 * equivalent bone-length-change term: per-segment dynamic rest-length factor
 * driven by axial motion, clamped [maxSquish, maxStretch]. No VRChat code,
 * no SDK, no Dynamic Bones — PhysBones itself is a free native VRChat SDK
 * component; this is original JS implementing its public behaviour. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.JiggleEngine = factory();
}(typeof self !== 'undefined' ? self : this, function () {
'use strict';

var CATS = [
  { id: 'breast', label: 'Chest', re: /breast|bust|boob|pectoral|lBreast|rBreast/i, depth: 6 },
  { id: 'butt',   label: 'Butt',  re: /butt|glute|cheek|Balls/i, depth: 4 },
  { id: 'thigh',  label: 'Thighs',re: /thigh/i, depth: 1 },
  { id: 'belly',  label: 'Belly', re: /belly|stomach|tummy|abdom/i, depth: 3 },
  { id: 'hair',   label: 'Hair',  re: /hair|ponytail|pigtail|bun/i, depth: 6 },
  { id: 'tail',   label: 'Tail',  re: /tail/i, depth: 6 },
  { id: 'skirt',  label: 'Skirt', re: /skirt/i, depth: 4 }
];

var GRAV = -9.8;

/* ---- PhysBones (VRCPhysBone v1.1) parameter model, verbatim names/ranges ----
 * Source: VRChat Creator docs "PhysBones" (public, fetched 2026-11-17).
 * Forces: integrationType Simplified|Advanced; pull 0–1; spring 0–1
 * (Simplified); momentum 0–1 + stiffness 0–1 (Advanced); gravity 0–1;
 * gravityFalloff 0–1 (only if gravity != 0); immobileType All Motion|World;
 * immobile 0–1. Limits: limitType None|Angle|Hinge|Polar; maxAngle 0–180
 * (Angle/Hinge); maxPitch 0–180, maxYaw 0–90 (Polar); rotation pitch/yaw/roll
 * 0–360. Collision: radius (m, also the grab radius); allowCollision
 * True|False|Other; colliders list. Stretch & Squish (SquishyBones, v1.1):
 * stretchMotion 0–1; maxStretch = multiple of rest length; maxSquish 0–1 =
 * multiple of rest length. Grab & Pose: allowGrabbing, allowPosing,
 * grabMovement 0–1, snapToHand. Options: parameter prefix (exposes
 * {parameter}_IsGrabbed/_IsPosed/_Angle/_Stretch/_Squish), isAnimated,
 * resetWhenDisabled. Transforms: rootTransform, ignoreTransforms,
 * ignoreOtherPhysBones, endpointPosition, multiChildType Ignore|First|Average.
 * Per-component hard limit in VRChat: 256 transforms. DEFAULTS below are OUR
 * tuning defaults for this engine, not VRChat's — labelled as such. */
var PB_DEFAULTS = {
  integrationType: 'Simplified',
  pull: 0.5, spring: 0.5, momentum: 0.5, stiffness: 0.0,
  gravity: 1.0, gravityFalloff: 0.0,
  immobileType: 'All Motion', immobile: 0.0,
  limitType: 'None', maxAngle: 180, maxPitch: 180, maxYaw: 90,
  rotation: { pitch: 0, yaw: 0, roll: 0 },
  radius: 0.0, allowCollision: 'False', colliders: [],
  stretchMotion: 0.0, maxStretch: 1.0, maxSquish: 1.0,
  allowGrabbing: 'False', allowPosing: 'False', grabMovement: 0.0, snapToHand: false,
  parameter: '', isAnimated: false, resetWhenDisabled: false,
  endpointPosition: [0, 0, 0], multiChildType: 'Ignore', ignoreOtherPhysBones: true
};
function clampNum(v, lo, hi, dflt) {
  if (typeof v !== 'number' || !isFinite(v)) return dflt;
  return Math.min(hi, Math.max(lo, v));
}
function normalizePB(cfg) {
  cfg = cfg || {};
  var p = {};
  var k;
  for (k in PB_DEFAULTS) p[k] = PB_DEFAULTS[k];
  for (k in cfg) if (k in PB_DEFAULTS) p[k] = cfg[k];
  p.integrationType = (p.integrationType === 'Advanced') ? 'Advanced' : 'Simplified';
  p.pull = clampNum(p.pull, 0, 1, 0.5);
  p.spring = clampNum(p.spring, 0, 1, 0.5);
  p.momentum = clampNum(p.momentum, 0, 1, 0.5);
  p.stiffness = clampNum(p.stiffness, 0, 1, 0);
  p.gravity = clampNum(p.gravity, 0, 1, 1);
  p.gravityFalloff = clampNum(p.gravityFalloff, 0, 1, 0);
  p.immobileType = (p.immobileType === 'World') ? 'World' : 'All Motion';
  p.immobile = clampNum(p.immobile, 0, 1, 0);
  p.limitType = (['None', 'Angle', 'Hinge', 'Polar'].indexOf(p.limitType) >= 0) ? p.limitType : 'None';
  p.maxAngle = clampNum(p.maxAngle, 0, 180, 180);
  p.maxPitch = clampNum(p.maxPitch, 0, 180, 180);
  p.maxYaw = clampNum(p.maxYaw, 0, 90, 90);
  p.rotation = {
    pitch: clampNum(p.rotation && p.rotation.pitch, 0, 360, 0),
    yaw: clampNum(p.rotation && p.rotation.yaw, 0, 360, 0),
    roll: clampNum(p.rotation && p.rotation.roll, 0, 360, 0)
  };
  p.radius = clampNum(p.radius, 0, 9999999, 0);
  p.allowCollision = (['True', 'False', 'Other'].indexOf(p.allowCollision) >= 0) ? p.allowCollision : 'False';
  if (!Array.isArray(p.colliders)) p.colliders = [];
  p.stretchMotion = clampNum(p.stretchMotion, 0, 1, 0);
  p.maxStretch = clampNum(p.maxStretch, 1, 9999999, 1);
  p.maxSquish = clampNum(p.maxSquish, 0, 1, 1);
  p.grabMovement = clampNum(p.grabMovement, 0, 1, 0);
  p.endpointPosition = Array.isArray(p.endpointPosition) ? p.endpointPosition.slice(0, 3) : [0, 0, 0];
  p.multiChildType = (['Ignore', 'First', 'Average'].indexOf(p.multiChildType) >= 0) ? p.multiChildType : 'Ignore';
  return p;
}
/* Plain-vector helpers (arrays [x,y,z]) for the limit/collider math — no THREE
 * dependency inside the constraint loop. */
function v3sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function v3dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function v3len(a) { return Math.sqrt(v3dot(a, a)) || 1e-6; }
function v3norm(a) { var l = v3len(a); return [a[0] / l, a[1] / l, a[2] / l]; }
function v3scale(a, s) { return [a[0] * s, a[1] * s, a[2] * s]; }
function v3add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
function v3cross(a, b) {
  return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
}
var _D2R = Math.PI / 180;
/* Limit-frame basis from rotation {pitch, yaw, roll} in degrees (XYZ Euler).
 * Returns {x, y, z} unit axes. Rotation 0 => identity frame. */
function limitFrame(rotation) {
  var p = (rotation.pitch || 0) * _D2R, y = (rotation.yaw || 0) * _D2R, r = (rotation.roll || 0) * _D2R;
  var cp = Math.cos(p), sp = Math.sin(p), cy = Math.cos(y), sy = Math.sin(y),
      cr = Math.cos(r), sr = Math.sin(r);
  /* R = Rz(roll) * Ry(yaw) * Rx(pitch) applied to basis vectors. */
  return {
    x: [cy * cr, cy * sr, -sy],
    y: [sp * sy * cr - cp * sr, sp * sy * sr + cp * cr, sp * cy],
    z: [cp * sy * cr + sp * sr, cp * sy * sr - sp * cr, cp * cy]
  };
}
/* Clamp a segment direction to the chain's PhysBones limit. dir/restDir are
 * [x,y,z] arrays; returns a new unit direction. No-op for limitType None. */
function clampLimitDir(dir, restDir, pb) {
  var axis = restDir, frame = limitFrame(pb.rotation);
  /* VRChat rotates the limit by `rotation`; with rotation 0 the axis is the
   * rest direction. The frame axes rotate with it: axis = R * restDir. */
  if (pb.rotation.pitch || pb.rotation.yaw || pb.rotation.roll) {
    var f = frame;
    axis = v3norm([
      f.x[0] * restDir[0] + f.y[0] * restDir[1] + f.z[0] * restDir[2],
      f.x[1] * restDir[0] + f.y[1] * restDir[1] + f.z[1] * restDir[2],
      f.x[2] * restDir[0] + f.y[2] * restDir[1] + f.z[2] * restDir[2]
    ]);
  }
  var d = v3norm(dir), cosA = Math.max(-1, Math.min(1, v3dot(d, axis)));
  if (pb.limitType === 'Angle') {
    var maxA = pb.maxAngle * _D2R;
    if (Math.acos(cosA) <= maxA) return d;
    var perp = v3sub(d, v3scale(axis, cosA));
    var perpLen = Math.sqrt(v3dot(perp, perp));
    if (perpLen < 1e-6) perp = v3norm(v3cross(axis, Math.abs(axis[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
    else perp = v3norm(perp);
    return v3norm(v3add(v3scale(axis, Math.cos(maxA)), v3scale(perp, Math.sin(maxA))));
  }
  if (pb.limitType === 'Hinge') {
    /* Allowed plane: spanned by the limit axis and the frame Y axis. */
    var cr = v3cross(axis, frame.y);
    var crLen = Math.sqrt(v3dot(cr, cr));
    var n = crLen < 1e-6 ? v3norm(v3cross(axis, frame.x)) : v3scale(cr, 1 / crLen);
    d = v3norm(v3sub(d, v3scale(n, v3dot(d, n))));
    var cosH = Math.max(-1, Math.min(1, v3dot(d, axis)));
    var maxH = pb.maxAngle * _D2R;
    if (Math.acos(cosH) <= maxH) return d;
    var perpH = v3sub(d, v3scale(axis, cosH));
    if (Math.sqrt(v3dot(perpH, perpH)) < 1e-6) perpH = v3norm(v3cross(axis, Math.abs(axis[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0]));
    else perpH = v3norm(perpH);
    return v3norm(v3add(v3scale(axis, Math.cos(maxH)), v3scale(perpH, Math.sin(maxH))));
  }
  if (pb.limitType === 'Polar') {
    /* Pitch = angle in the axis/frame-X plane, yaw = angle in axis/frame-Y. */
    var cx = v3dot(d, frame.x), cy2 = v3dot(d, frame.y), cz = v3dot(d, axis);
    var pitch = Math.atan2(cx, cz), yaw = Math.atan2(cy2, cz);
    var maxP = pb.maxPitch * _D2R, maxY = pb.maxYaw * _D2R;
    var pitchC = Math.max(-maxP, Math.min(maxP, pitch));
    var yawC = Math.max(-maxY, Math.min(maxY, yaw));
    if (pitchC === pitch && yawC === yaw) return d;
    var d2 = v3add(v3add(v3scale(axis, Math.cos(pitchC) * Math.cos(yawC)),
      v3scale(frame.x, Math.sin(pitchC) * Math.cos(yawC))),
      v3scale(frame.y, Math.sin(yawC)));
    return v3norm(d2);
  }
  return d;
}

function sizeFactors(sizes, id) {
  var s = sizes[id] == null ? 1 : sizes[id];
  return { iterMul: 1 / s, dampMul: 1 / Math.sqrt(s), gravMul: 0.6 + 0.4 * s };
}

function collectBones(root) {
  var out = [];
  root.traverse(function (o) { if (o.isBone) out.push(o); });
  return out;
}
function childrenBones(b) {
  var out = [];
  for (var i = 0; i < b.children.length; i++) if (b.children[i].isBone) out.push(b.children[i]);
  return out;
}
function preferDef(list) {
  return list.slice().sort(function (a, b) {
    var ad = a.name.indexOf('DEF-') === 0 ? 0 : 1;
    var bd = b.name.indexOf('DEF-') === 0 ? 0 : 1;
    if (ad !== bd) return ad - bd;
    return a.name.length - b.name.length;
  });
}

function detectChains(root) {
  var bones = collectBones(root);
  var used = {};
  var found = [];
  CATS.forEach(function (cat) {
    var cands = preferDef(bones.filter(function (b) {
      return cat.re.test(b.name) && !used[b.name] && !/pole|target|ik|_ik/i.test(b.name);
    }));
    cands.forEach(function (rootBone) {
      if (used[rootBone.name]) return;
      var chainBones = [rootBone];
      used[rootBone.name] = 1;
      var cur = rootBone, depth = 0, maxDepth = cat.depth || 6;
      while (depth < maxDepth) {
        var ch = childrenBones(cur).filter(function (c) { return !used[c.name]; });
        if (ch.length !== 1) break;
        chainBones.push(ch[0]);
        used[ch[0].name] = 1;
        cur = ch[0]; depth++;
      }
      if (chainBones.length >= 1) found.push({ cat: cat, bones: chainBones });
    });
  });
  return found;
}

function buildRope(THREE, chain) {
  var n = chain.bones.length;
  var pts = [], lens = [], restDirs = [], restQuats = [];
  var i, p;
  for (i = 0; i < n; i++) {
    p = new THREE.Vector3();
    chain.bones[i].getWorldPosition(p);
    pts.push({ p: p.clone(), pp: p.clone() });
    restQuats.push(new THREE.Quaternion());
    chain.bones[i].getWorldQuaternion(restQuats[i]);
  }
  for (i = 0; i < n - 1; i++) {
    var d = new THREE.Vector3().subVectors(pts[i + 1].p, pts[i].p);
    var len = Math.max(d.length(), 1e-4);
    lens.push(len);
    restDirs.push(d.multiplyScalar(1 / len));
  }
  /* Always extend a tip past the last bone so poseBones can align every bone. */
  var lastDir;
  if (restDirs.length) lastDir = restDirs[restDirs.length - 1].clone();
  else lastDir = new THREE.Vector3(0, 1, 0).applyQuaternion(restQuats[0]);
  var tipLen = lens.length ? lens[lens.length - 1] : 0.1;
  var tip = pts[pts.length - 1].p.clone().addScaledVector(lastDir, tipLen);
  pts.push({ p: tip.clone(), pp: tip.clone() });
  lens.push(tipLen);
  restDirs.push(lastDir.clone());
  chain.pts = pts; chain.lens = lens; chain.restDirs = restDirs; chain.restQuats = restQuats;
  chain.enabled = true;
  /* PhysBones layer state (L4): per-segment dynamic rest-length factor
   * (SquishyBones-equivalent; 1.0 = rest length), the chain's normalized
   * PhysBones config (null until a preset `physbones` block is applied),
   * grab/pose state, and the previous root position for Immobile. */
  chain.lenF = lens.map(function () { return 1; });
  chain.pb = null;
  chain.pbState = { angle: 0, stretch: 0, squish: 0, isGrabbed: false, isPosed: false };
  chain.grab = null;
  chain.posed = false;
  chain.prevRoot = pts[0].p.clone();
}

/* One distance-constraint pass over the rope, using the (possibly
 * stretch-modulated) effective rest lengths. The root (index 0) is pinned,
 * and so is a grabbed point: its neighbour takes the full correction. */
function constrainRope(chain) {
  var pts = chain.pts, n = pts.length, i;
  var pinned = chain.grab ? chain.grab.index : -1;
  for (i = 0; i < n - 1; i++) {
    var a = pts[i], b = pts[i + 1];
    var rest = chain.lens[i] * (chain.pb ? chain.lenF[i] : 1);
    var dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, dz = b.p.z - a.p.z;
    var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
    var diff = (d - rest) / d;
    var aPinned = (i === 0) || (i === pinned);
    var bPinned = (i + 1) === pinned;
    if (aPinned && bPinned) continue;
    if (aPinned) {
      b.p.x -= dx * diff; b.p.y -= dy * diff; b.p.z -= dz * diff;
    } else if (bPinned) {
      a.p.x += dx * diff; a.p.y += dy * diff; a.p.z += dz * diff;
    } else {
      var hx = dx * diff * 0.5, hy = dy * diff * 0.5, hz = dz * diff * 0.5;
      a.p.x += hx; a.p.y += hy; a.p.z += hz;
      b.p.x -= hx; b.p.y -= hy; b.p.z -= hz;
    }
  }
}
/* PhysBones limits: clamp each segment's direction to the chain's limit
 * (Angle cone / Hinge plane+cone / Polar pitch+yaw), preserving the
 * segment's current length. */
function applyLimits(chain) {
  var pb = chain.pb;
  if (!pb || pb.limitType === 'None') return;
  var pts = chain.pts;
  for (var i = 0; i < chain.lens.length; i++) {
    var a = pts[i], b = pts[i + 1];
    var dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, dz = b.p.z - a.p.z;
    var l = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (l < 1e-6) continue;
    var rest = [chain.restDirs[i].x, chain.restDirs[i].y, chain.restDirs[i].z];
    var nd = clampLimitDir([dx / l, dy / l, dz / l], rest, pb);
    b.p.x = a.p.x + nd[0] * l; b.p.y = a.p.y + nd[1] * l; b.p.z = a.p.z + nd[2] * l;
  }
}
/* PhysBones colliders: sphere / capsule / plane push-out. chain._colliderWorld
 * holds the per-step resolved defs {shape, center, radius, height, normal,
 * insideBounds}. The chain's own collision radius (pb.radius) is added to the
 * collider radius — the radius is used for both collision and grabbing. */
function applyColliders(chain) {
  var pb = chain.pb;
  if (!pb || pb.allowCollision === 'False') return;
  var defs = chain._colliderWorld || [];
  if (!defs.length) return;
  var pts = chain.pts, rBone = pb.radius;
  for (var i = 1; i < pts.length; i++) {
    var p = pts[i].p;
    for (var c = 0; c < defs.length; c++) {
      var d = defs[c], R = d.radius + rBone;
      if (d.shape === 'sphere') {
        var sx = p.x - d.center[0], sy = p.y - d.center[1], sz = p.z - d.center[2];
        var sl = Math.sqrt(sx * sx + sy * sy + sz * sz);
        if (sl < R) {
          if (sl < 1e-6) { sx = 0; sy = 1; sz = 0; sl = 1; }
          p.x = d.center[0] + sx / sl * R; p.y = d.center[1] + sy / sl * R; p.z = d.center[2] + sz / sl * R;
        }
      } else if (d.shape === 'capsule') {
        var up = d.axis || [0, 1, 0], half = (d.height || 0) / 2;
        var ax = d.center[0] - up[0] * half, ay = d.center[1] - up[1] * half, az = d.center[2] - up[2] * half;
        var bx = d.center[0] + up[0] * half, by = d.center[1] + up[1] * half, bz = d.center[2] + up[2] * half;
        var abx = bx - ax, aby = by - ay, abz = bz - az;
        var t = ((p.x - ax) * abx + (p.y - ay) * aby + (p.z - az) * abz) / (abx * abx + aby * aby + abz * abz || 1e-6);
        t = Math.max(0, Math.min(1, t));
        var qx = ax + abx * t, qy = ay + aby * t, qz = az + abz * t;
        var cx2 = p.x - qx, cy2 = p.y - qy, cz2 = p.z - qz;
        var cl = Math.sqrt(cx2 * cx2 + cy2 * cy2 + cz2 * cz2);
        if (cl < R) {
          if (cl < 1e-6) { cx2 = 0; cy2 = 1; cz2 = 0; cl = 1; }
          p.x = qx + cx2 / cl * R; p.y = qy + cy2 / cl * R; p.z = qz + cz2 / cl * R;
        }
      } else if (d.shape === 'plane') {
        var nx = d.normal[0], ny = d.normal[1], nz = d.normal[2];
        var signed = (p.x - d.center[0]) * nx + (p.y - d.center[1]) * ny + (p.z - d.center[2]) * nz;
        if (d.insideBounds) {
          /* Inside Bounds: bones are contained in the half-space behind the
           * plane instead of kept out of it. */
          if (signed > -R) { p.x -= nx * (signed + R); p.y -= ny * (signed + R); p.z -= nz * (signed + R); }
        } else if (signed < R) {
          p.x += nx * (R - signed); p.y += ny * (R - signed); p.z += nz * (R - signed);
        }
      }
    }
  }
}

function stepRope(chain, dt, iters, dampF, gravScale) {
  var pts = chain.pts, n = pts.length;
  var dt2 = dt * dt;
  var i, it;
  var pb = chain.pb;
  /* Capture pre-step velocities for the stretch term (pp is overwritten
   * by the Verlet loop below, so velocities must be read first). */
  var vels = null;
  if (pb && (pb.stretchMotion > 0 || chain.grab)) {
    vels = [];
    for (i = 0; i < n; i++) {
      vels.push([(pts[i].p.x - pts[i].pp.x) / dt, (pts[i].p.y - pts[i].pp.y) / dt, (pts[i].p.z - pts[i].pp.z) / dt]);
    }
  }
  if (!chain.posed) {
    for (i = 1; i < n; i++) {
      var pt = pts[i];
      var vx = (pt.p.x - pt.pp.x) * dampF;
      var vy = (pt.p.y - pt.pp.y) * dampF;
      var vz = (pt.p.z - pt.pp.z) * dampF;
      /* Gravity Falloff: gravity is reduced while the bone is at its rest
       * orientation and reaches full gravity at 90 degrees from rest. */
      var g = gravScale;
      if (pb && pb.gravityFalloff > 0 && chain.restDirs[i - 1]) {
        var seg = [pt.p.x - pts[i - 1].p.x, pt.p.y - pts[i - 1].p.y, pt.p.z - pts[i - 1].p.z];
        var sl = Math.sqrt(seg[0] * seg[0] + seg[1] * seg[1] + seg[2] * seg[2]) || 1e-6;
        var rd = chain.restDirs[i - 1];
        var cosA = Math.max(0, (seg[0] * rd.x + seg[1] * rd.y + seg[2] * rd.z) / sl);
        g = gravScale * (1 - pb.gravityFalloff * cosA);
      }
      pt.pp.copy(pt.p);
      pt.p.x += vx; pt.p.y += vy + GRAV * g * dt2; pt.p.z += vz;
    }
  } else {
    /* Posed: the chain holds its grabbed pose — no Verlet integration. */
    for (i = 1; i < n; i++) pts[i].pp.copy(pts[i].p);
  }
  /* Grab & Pose: pull the grabbed point toward its grab target. A
   * grabMovement of 0 reaches the target through pull & spring; 1 snaps
   * the bone to the grabbed position immediately. */
  if (chain.grab && !chain.posed) {
    var gb = chain.grab, gp = pts[gb.index];
    var gm = pb ? pb.grabMovement : 0;
    if (gm >= 1) {
      gp.p.x = gb.point[0]; gp.p.y = gb.point[1]; gp.p.z = gb.point[2];
      gp.pp.copy(gp.p);
    } else {
      var blend = 0.25 + 0.75 * gm;
      gp.p.x += (gb.point[0] - gp.p.x) * blend;
      gp.p.y += (gb.point[1] - gp.p.y) * blend;
      gp.p.z += (gb.point[2] - gp.p.z) * blend;
    }
  }
  /* SquishyBones-equivalent bone-length-change term: each segment's rest
   * length is modulated by a smoothed factor lenF. Two drivers:
   * (1) MOTION — the axial relative velocity of the segment's endpoints,
   * scaled by stretchMotion (0 = no motion stretch; grabbing/collisions
   * still stretch through driver 2, as in VRChat);
   * (2) TENSION — the segment's pre-constraint length vs its rest length
   * (a grabbed or colliding segment is held long/short and its rest length
   * follows, up to the maxStretch/maxSquish caps). The tension term is
   * leaky (weight 0.5): with no motion and no held tension, lenF relaxes
   * back to 1.0, so a stretched bone springs back to its rest length. */
  if (pb && (pb.stretchMotion > 0 || chain.grab)) {
    var k = pb.stretchMotion * 0.02;
    var smooth = Math.min(1, dt * 10);
    for (i = 0; i < chain.lens.length; i++) {
      var dir = [pts[i + 1].p.x - pts[i].p.x, pts[i + 1].p.y - pts[i].p.y, pts[i + 1].p.z - pts[i].p.z];
      var dl = Math.sqrt(dir[0] * dir[0] + dir[1] * dir[1] + dir[2] * dir[2]) || 1e-6;
      dir = [dir[0] / dl, dir[1] / dl, dir[2] / dl];
      var motionPart = 0;
      if (vels) {
        var rvx = vels[i + 1][0] - vels[i][0], rvy = vels[i + 1][1] - vels[i][1], rvz = vels[i + 1][2] - vels[i][2];
        motionPart = (rvx * dir[0] + rvy * dir[1] + rvz * dir[2]) * k;
      }
      var tensionPart = (dl / chain.lens[i] - 1) * 0.5;
      var target = 1 + Math.max(-(1 - pb.maxSquish), Math.min(pb.maxStretch - 1, motionPart + tensionPart));
      chain.lenF[i] += (target - chain.lenF[i]) * smooth;
      chain.lenF[i] = Math.max(pb.maxSquish, Math.min(pb.maxStretch, chain.lenF[i]));
    }
  }
  for (it = 0; it < iters; it++) constrainRope(chain);
  applyLimits(chain);
  /* One constraint pass restores the (possibly modulated) lengths after the
   * limit rotation moved points. Colliders run LAST: contact wins over
   * length for the step, and lengths recover over following steps. */
  if (pb && pb.limitType !== 'None') constrainRope(chain);
  applyColliders(chain);
  /* Readouts mirroring the {parameter}_Angle/_Stretch/_Squish animator
   * parameters: normalized 0–1. */
  if (pb) {
    var maxAng = 0, maxStretch = 0, maxSquish = 0;
    for (i = 0; i < chain.lens.length; i++) {
      var ddx = pts[i + 1].p.x - pts[i].p.x, ddy = pts[i + 1].p.y - pts[i].p.y, ddz = pts[i + 1].p.z - pts[i].p.z;
      var ddl = Math.sqrt(ddx * ddx + ddy * ddy + ddz * ddz) || 1e-6;
      var rd2 = chain.restDirs[i];
      var cA = Math.max(-1, Math.min(1, (ddx * rd2.x + ddy * rd2.y + ddz * rd2.z) / ddl));
      maxAng = Math.max(maxAng, Math.acos(cA) / Math.PI);
      if (chain.lenF[i] > 1) maxStretch = Math.max(maxStretch, (chain.lenF[i] - 1) / Math.max(1e-6, pb.maxStretch - 1));
      if (chain.lenF[i] < 1) maxSquish = Math.max(maxSquish, (1 - chain.lenF[i]) / Math.max(1e-6, 1 - pb.maxSquish));
    }
    chain.pbState.angle = maxAng;
    chain.pbState.stretch = Math.max(0, Math.min(1, maxStretch));
    chain.pbState.squish = Math.max(0, Math.min(1, maxSquish));
    chain.pbState.isGrabbed = !!chain.grab;
    chain.pbState.isPosed = !!chain.posed;
  }
}

var _v0 = null, _q0 = null, _q1 = null;
function temps(THREE) {
  if (!_v0) {
    _v0 = new THREE.Vector3();
    _q0 = new THREE.Quaternion();
    _q1 = new THREE.Quaternion();
  }
}
function poseBones(THREE, chain) {
  temps(THREE);
  var bones = chain.bones, pts = chain.pts, n = bones.length;
  for (var i = 0; i < n; i++) {
    var bone = bones[i];
    if (!bone.parent || i >= pts.length - 1 || !chain.restDirs[i]) continue;
    _v0.subVectors(pts[i + 1].p, pts[i].p);
    var l = _v0.length();
    if (l < 1e-6) continue;
    _v0.multiplyScalar(1 / l);
    _q0.setFromUnitVectors(chain.restDirs[i], _v0);
    _q1.copy(_q0).multiply(chain.restQuats[i]);
    bone.parent.getWorldQuaternion(_q0);
    _q0.invert();
    bone.quaternion.copy(_q0).multiply(_q1);
  }
}

function create(THREE, root, opts) {
  opts = opts || {};
  var params = {
    stiffness: opts.stiffness != null ? opts.stiffness : 60,
    damping: opts.damping != null ? opts.damping : 1.4,
    gravity: opts.gravity != null ? opts.gravity : 1.0
  };
  var sizes = Object.assign({
    breast: 1, butt: 1, thigh: 1, belly: 1, hair: 1, tail: 1, skirt: 1
  }, opts.sizes || {});
  var chains = [];
  var boneMap = {};
  root.traverse(function (o) { if (o.isBone) boneMap[o.name] = o; });
  var found = detectChains(root);
  found.forEach(function (f, idx) {
    var chain = { id: f.cat.id + '_' + idx, catId: f.cat.id, label: f.cat.label, bones: f.bones };
    buildRope(THREE, chain);
    chains.push(chain);
  });
  /* Resolve a preset `physbones` block onto the detected chains. Chains are
   * matched by rootTransform bone name, falling back to the zone/category id.
   * Colliders are resolved per step (bone world position + offset) in step(). */
  var colliderDefs = {};
  function applyPhysbonesProfile(p) {
    if (!p || !p.physbones) return;
    var pb = p.physbones;
    var defaults = normalizePB(pb.defaults || {});
    if (Array.isArray(pb.colliders)) {
      pb.colliders.forEach(function (c) {
        if (c && c.name) colliderDefs[c.name] = c;
      });
    }
    (pb.chains || []).forEach(function (cc) {
      if (!cc) return;
      var target = null;
      if (cc.rootTransform) {
        for (var i = 0; i < chains.length; i++) {
          if (chains[i].bones[0] && chains[i].bones[0].name === cc.rootTransform) { target = chains[i]; break; }
        }
      }
      if (!target && cc.zone) {
        for (var j = 0; j < chains.length; j++) {
          if (chains[j].catId === cc.zone || chains[j].id.indexOf(cc.zone) === 0) { target = chains[j]; break; }
        }
      }
      if (!target) return;
      var merged = {};
      var k;
      for (k in defaults) merged[k] = defaults[k];
      for (k in cc) if (k in PB_DEFAULTS) merged[k] = cc[k];
      /* Per-chain curve-style overrides live under `forces`/`limits`/
       * `collision`/`stretchSquish`/`grabPose` sub-objects in the preset;
       * flatten them onto the verbatim field names. */
      [['forces'], ['limits'], ['collision'], ['stretchSquish'], ['grabPose'], ['options'], ['transforms']].forEach(function (grp) {
        var sub = cc[grp[0]];
        if (sub) for (var sk in sub) if (sk in PB_DEFAULTS) merged[sk] = sub[sk];
      });
      target.pb = normalizePB(merged);
      target.pb.colliderNames = Array.isArray(cc.colliders) ? cc.colliders.slice()
        : (cc.collision && Array.isArray(cc.collision.colliders) ? cc.collision.colliders.slice() : []);
      if (cc.rootTransform) target.pb.rootTransform = cc.rootTransform;
    });
    /* Chains with no explicit entry inherit the block defaults. */
    chains.forEach(function (ch) {
      if (!ch.pb && pb.defaults) ch.pb = normalizePB(defaults);
    });
  }
  function resolveColliders(ch) {
    var out = [];
    if (!ch.pb) return out;
    var names = ch.pb.colliderNames || [];
    if (ch.pb.allowCollision === 'True') {
      /* True = global colliders: every collider in the block applies. */
      Object.keys(colliderDefs).forEach(function (n) { names.push(n); });
    }
    names.forEach(function (n) {
      var c = colliderDefs[n];
      if (!c) return;
      var pos = Array.isArray(c.position) ? c.position.slice() : [0, 0, 0];
      var center = pos.slice();
      if (c.bone && boneMap[c.bone]) {
        var wp = new THREE.Vector3();
        boneMap[c.bone].getWorldPosition(wp);
        center = [wp.x + pos[0], wp.y + pos[1], wp.z + pos[2]];
      }
      var rot = c.rotation || { pitch: 0, yaw: 0, roll: 0 };
      var fr = limitFrame({ pitch: rot.pitch || 0, yaw: rot.yaw || 0, roll: rot.roll || 0 });
      out.push({
        shape: (c.shape === 'capsule' || c.shape === 'plane') ? c.shape : 'sphere',
        center: center,
        radius: typeof c.radius === 'number' ? c.radius : 0.05,
        height: typeof c.height === 'number' ? c.height : 0,
        axis: fr.y,
        normal: v3norm(Array.isArray(c.normal) ? c.normal : [0, 1, 0]),
        insideBounds: !!c.insideBounds
      });
    });
    return out;
  }
  if (opts.physbones) applyPhysbonesProfile({ physbones: opts.physbones });
  return {
    params: params,
    sizes: sizes,
    chains: chains,
    applyProfile: function (p) {
      if (!p) return;
      if (p.physbones) applyPhysbonesProfile(p);
      if (!p.jiggle) return;
      var j = p.jiggle;
      if (typeof j.stiffness === 'number') params.stiffness = j.stiffness;
      if (typeof j.damping === 'number') params.damping = j.damping;
      if (typeof j.gravity === 'number') params.gravity = j.gravity;
      if (j.sizes) for (var k in j.sizes) if (typeof j.sizes[k] === 'number' && k in sizes) sizes[k] = j.sizes[k];
    },
    applyPhysbonesProfile: applyPhysbonesProfile,
    /* Grab & Pose (PhysBones): grab the nearest point of a chain and hold
     * it toward `point` ([x,y,z] world). movement follows grabMovement.
     * pose() freezes the chain at its grabbed pose until releasePose(). */
    grab: function (chainId, point, movement) {
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (ch.id !== chainId) continue;
        var best = 1, bd = Infinity;
        for (var i = 1; i < ch.pts.length; i++) {
          var dx = ch.pts[i].p.x - point[0], dy = ch.pts[i].p.y - point[1], dz = ch.pts[i].p.z - point[2];
          var d2 = dx * dx + dy * dy + dz * dz;
          if (d2 < bd) { bd = d2; best = i; }
        }
        ch.grab = { index: best, point: [point[0], point[1], point[2]] };
        if (typeof movement === 'number' && ch.pb) ch.pb.grabMovement = clampNum(movement, 0, 1, ch.pb.grabMovement);
        if (ch.pb) ch.pbState.isGrabbed = true;
        return { chain: ch.id, pointIndex: best };
      }
      return null;
    },
    pose: function (chainId) {
      for (var c = 0; c < chains.length; c++) {
        if (chains[c].id === chainId) {
          chains[c].posed = true;
          if (chains[c].pb) chains[c].pbState.isPosed = true;
          return true;
        }
      }
      return false;
    },
    releaseGrab: function (chainId) {
      for (var c = 0; c < chains.length; c++) {
        if (chains[c].id === chainId) { chains[c].grab = null; if (chains[c].pb) chains[c].pbState.isGrabbed = false; return true; }
      }
      return false;
    },
    releasePose: function (chainId) {
      for (var c = 0; c < chains.length; c++) {
        if (chains[c].id === chainId) { chains[c].posed = false; if (chains[c].pb) chains[c].pbState.isPosed = false; return true; }
      }
      return false;
    },
    getPhysboneState: function (chainId) {
      for (var c = 0; c < chains.length; c++) {
        if (chains[c].id === chainId) {
          var st = chains[c].pbState || { angle: 0, stretch: 0, squish: 0, isGrabbed: false, isPosed: false };
          return {
            chain: chains[c].id,
            parameter: chains[c].pb ? (chains[c].pb.parameter || '') : '',
            isGrabbed: st.isGrabbed, isPosed: st.isPosed,
            angle: st.angle, stretch: st.stretch, squish: st.squish,
            lenF: chains[c].lenF ? chains[c].lenF.slice() : []
          };
        }
      }
      return null;
    },
    kickAt: function (point, dir, power, radius) {
      power = power || 0.055; radius = radius || 0.45;
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (!ch.enabled) continue;
        for (var i = 1; i < ch.pts.length; i++) {
          var pt = ch.pts[i];
          var dx = pt.p.x - point.x, dy = pt.p.y - point.y, dz = pt.p.z - point.z;
          var d2 = dx * dx + dy * dy + dz * dz;
          if (d2 < radius * radius) {
            var f = power * (1 - Math.sqrt(d2) / radius);
            pt.pp.x -= dir.x * f; pt.pp.y -= dir.y * f; pt.pp.z -= dir.z * f;
          }
        }
      }
    },
    impulse: function () {
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (!ch.enabled) continue;
        for (var i = 1; i < ch.pts.length; i++) {
          var pt = ch.pts[i];
          pt.pp.x -= (Math.random() - 0.5) * 0.06;
          pt.pp.y -= Math.random() * 0.05;
          pt.pp.z -= (Math.random() - 0.5) * 0.06;
        }
      }
    },
    step: function (dt) {
      if (!chains.length) return;
      var iters = Math.max(1, Math.round(params.stiffness / 10));
      var sub = dt > 0.025 ? 2 : 1;
      var sdt = dt / sub;
      for (var c = 0; c < chains.length; c++) {
        var ch = chains[c];
        if (!ch.enabled) {
          /* Reset When Disabled: the chain snaps back to its default
           * position and its readouts reset when the component disables. */
          if (ch.pb && ch.pb.resetWhenDisabled && ch._wasEnabled) buildRope(THREE, ch);
          ch._wasEnabled = false;
          continue;
        }
        ch._wasEnabled = true;
        var sf = sizeFactors(sizes, ch.catId);
        var cIters = Math.max(1, Math.round(iters * sf.iterMul));
        var cDamp = Math.min(0.995, Math.max(0.5, 1 - params.damping * 0.09 * sf.dampMul));
        var gravScale = params.gravity * sf.gravMul;
        var pb = ch.pb;
        if (pb) {
          /* Pull: the force returning bones to rest — more pull, more
           * constraint iterations per step (faster return, less lag). */
          cIters = Math.max(1, Math.round(cIters * (0.5 + pb.pull)));
          /* Spring (Simplified) / Momentum (Advanced): wobble while
           * returning to rest — scales velocity retention. */
          var wob = (pb.integrationType === 'Advanced') ? pb.momentum : pb.spring;
          cDamp = Math.min(0.995, Math.max(0.5, cDamp * (0.7 + 0.6 * wob)));
          /* Stiffness (Advanced): bones try to stay at their current
           * orientation — extra velocity damping. */
          if (pb.integrationType === 'Advanced' && pb.stiffness > 0) {
            cDamp = Math.min(0.995, Math.max(0.5, cDamp * (1 - pb.stiffness * 0.5)));
          }
          gravScale = pb.gravity * sf.gravMul;
          ch._colliderWorld = resolveColliders(ch);
        }
        /* Immobile: reduce the motion the chain inherits from its root.
         * All Motion damps every root delta; World damps only the part
         * that is pure root translation (approximated here by the same root
         * delta — the engine has no separate locomotion channel, recorded
         * in the preset doc as a known approximation). */
        var wp = new THREE.Vector3();
        ch.bones[0].getWorldPosition(wp);
        if (pb && pb.immobile > 0) {
          var rx = ch.prevRoot.x + (wp.x - ch.prevRoot.x) * (1 - pb.immobile);
          var ry = ch.prevRoot.y + (wp.y - ch.prevRoot.y) * (1 - pb.immobile);
          var rz = ch.prevRoot.z + (wp.z - ch.prevRoot.z) * (1 - pb.immobile);
          ch.pts[0].p.set(rx, ry, rz);
          ch.prevRoot.set(rx, ry, rz);
        } else {
          ch.pts[0].p.copy(wp);
          ch.prevRoot.copy(wp);
        }
        ch.pts[0].pp.copy(ch.pts[0].p);
        for (var s = 0; s < sub; s++) stepRope(ch, sdt, cIters, cDamp, gravScale);
        poseBones(THREE, ch);
      }
    }
  };
}

return {
  CATS: CATS,
  detectChains: detectChains,
  create: create,
  PHYSBONE_DEFAULTS: PB_DEFAULTS,
  normalizePhysbones: normalizePB,
  DEFAULTS: { stiffness: 60, damping: 1.4, gravity: 1.0, sizeMin: 0.5, sizeMax: 2.5 }
};
}));
