/* Physique Lab — Contact Rig: shared Rapier world, two-body capsule contact.
 *
 * WIRING LANE 12 (realism stack, 2026-11-16). One Rapier world for the
 * viewer; every loaded GLB gets a compound capsule collider rig PARENTED
 * TO ITS BONES (kinematic bodies re-posed from bone world transforms
 * every frame — the animation drives the physics, never the reverse).
 * Paired models share the world, so body-body contact is REAL Rapier
 * collision, not scripted. Collision events + contact normals are
 * emitted as structured contact data for the deformation layer
 * (consumer lands separately — this file does NOT fake deformation).
 *
 * INTEGRATES WITH (does not duplicate):
 * - lab/core/rapier-loader.js — RapierLoader.load() gives window.RAPIER
 *   (@dimforge/rapier3d-compat 0.21.0, Apache-2.0, vendor/rapier/rapier.mjs
 *   already vendored on main). Pass R in, or call ContactRig.init()
 *   which lazy-loads it the same way the ragdoll lab does.
 * - lab/lab-ragdoll.js — the LINKS table (16 skeleton links) and the
 *   SLOTS bone regexes are reused verbatim in spirit (same link set, so
 *   ragdoll and contact rigs agree); the ragdoll world is single-model
 *   with self-collision OFF and no events — this world is multi-model
 *   WITH events. The ragdoll world is untouched; this is a second,
 *   separate world for the viewer/contact path.
 * - lab/core/humanoid.js — HumanoidCore.resolve() is the preferred bone
 *   resolver (VRM canonical names over MPFB/Rigify/Mixamo/VRM rigs);
 *   the ragdoll SLOTS regexes are the fallback when it is absent.
 * - lab/lab-fight.js — the two-model host: F.A/F.B via Lab.loadModel.
 *   The contact lab (lab/lab-contact.js) stages its pair the same way
 *   and hands both roots to ContactRig.addModel().
 * - docs/build-a-bitch/tools/performance-retarget/face-hand/physics/
 *   (src/measure_physics.py + PHYSICS-REPORT.md) — the per-frame
 *   metrics schema this file EXTENDS from tongue/cheek to body-body:
 *   pen verts -> pen_depth_mm (capsule solver-contact dist, then BVH
 *   mesh depth in contact-bvh.js); chin_palm min distance -> min_gap_mm
 *   (closest capsule-surface gap, negative = penetration); 1mm/2mm
 *   contact-patch counts -> contact_patch_verts (BVH point cloud);
 *   plus contact start/end timestamps, region pairs, frame cost.
 *   (Note: the brief's path .../physics/collision-rebuild/ does not
 *   exist on main; the physics/ dir above is the real location.)
 *
 * TOPOLOGY-FLOOR (owner law 2026-11-16): colliders are an OVERLAY.
 * The mesh, rig and topology are untouched — no decimation, no proxy
 * meshes. Capsule radii are MEASURED from the model's own skinned
 * geometry in WORLD space (GLB meshes may live in centimetre units —
 * businessman: mesh matrixWorld scale 94.24 — so a mesh-local
 * measurement silently returns garbage, verified 2026-11-16): verts
 * within 0.35 m of the segment midpoint, first-shell estimator (the
 * distance just below the largest gap in the sorted distances — the
 * limb's own surface before the next body part's verts start),
 * clamped to [0.03, 0.22] m, with a per-slot table only as fallback
 * when a segment has too few nearby verts. If a served file cannot
 * carry a measurement, the build report says so with the numbers
 * instead of quietly proxying.
 *
 * Collision groups (Rapier 32-bit: low 16 = membership, high 16 = filter):
 * ground = bit 0. Model i (i = 0..13) = membership bit (i+1); its filter
 * = ground + every OTHER model's bit — never its own bit, so there is
 * no self-collision (same precedent as the ragdoll lab's 0x00020001).
 * The pair test is symmetric under swapping the two halves, so the
 * assignment is valid under either reading of which half is which.
 *
 * VERIFIED RAPIER 0.21.0-compat BEHAVIOUR (probes 2026-11-16, headless
 * Chromium against the vendored rapier.mjs — do not "fix" from memory):
 * - ActiveEvents is {NONE:0, COLLISION_EVENTS:1, CONTACT_FORCE_EVENTS:2};
 *   there is NO CONTACT_EVENTS in 0.21.0 (that name came later). Passing
 *   undefined silently disables events — the original bug.
 * - Contact events fire ONLY for pairs with at least one DYNAMIC body.
 *   Kinematic-kinematic and kinematic-fixed pairs emit NOTHING, moved
 *   or not, in either group layout. Dynamic-dynamic, dynamic-kinematic
 *   and locked-dynamic-into-kinematic all fire.
 * - world.contactPair / contactPairsWith NEVER invoke their callback in
 *   this build, even for a pair that just fired an event. Capsule depth
 *   therefore does NOT come from solver contacts: it is the analytic
 *   capsule-capsule overlap (exact for capsules — the same segment math
 *   the narrowphase uses), and mesh depth is the BVH truth.
 * - collider.handle for handles > 0 reads as a denormal (5e-324 for
 *   handle 1: the integer reinterpreted as f64). The values are still
 *   distinct and world.getCollider(value) resolves them, so they are
 *   used here as OPAQUE map keys only — never as integer inputs.
 * DESIGN FOLLOWING FROM THAT: model 0 is kinematicPositionBased;
 * models 1+ are DYNAMIC with translations + rotations locked, gravity
 * scale 0, teleported every frame from the bones (setTranslation /
 * setRotation) — they cannot be pushed, they cannot fall, but they DO
 * participate in contact events. Rapier contributes the shared world,
 * the broadphase/narrowphase and the event stream; the analytic gap
 * and the BVH measure the depth.
 *
 * UMD: window.ContactRig. No imports; THREE + RAPIER are globals.
 * Plain ES5-ish style to match the repo's UMD labs (no build step).
 */
(function (root) {
'use strict';
var THREE = root.THREE;

/* Same 16-link skeleton as lab/lab-ragdoll.js — the two systems agree. */
var LINKS = [
  ['hips', 'spine'], ['spine', 'chest'], ['chest', 'neck'], ['neck', 'head'],
  ['chest', 'uarmL'], ['uarmL', 'farmL'], ['farmL', 'handL'],
  ['chest', 'uarmR'], ['uarmR', 'farmR'], ['farmR', 'handR'],
  ['hips', 'thighL'], ['thighL', 'shinL'], ['shinL', 'footL'],
  ['hips', 'thighR'], ['thighR', 'shinR'], ['shinR', 'footR']
];
/* Ragdoll SLOTS fallback (lab/lab-ragdoll.js). HumanoidCore.resolve is tried first. */
var SLOTS = [
  { id: 'hips',   re: /^(DEF-)?hips$|pelvis/i },
  { id: 'spine',  re: /^(DEF-)?spine$/i },
  { id: 'chest',  re: /spine\.001|chest|upper.?spine/i },
  { id: 'neck',   re: /^(DEF-)?neck$/i },
  { id: 'head',   re: /^(DEF-)?head$/i },
  { id: 'uarmL',  re: /upper.?arm/i, side: 'L' },
  { id: 'farmL',  re: /forearm|lower.?arm/i, side: 'L' },
  { id: 'handL',  re: /^(hand|wrist)/i, side: 'L' },
  { id: 'uarmR',  re: /upper.?arm/i, side: 'R' },
  { id: 'farmR',  re: /forearm|lower.?arm/i, side: 'R' },
  { id: 'handR',  re: /^(hand|wrist)/i, side: 'R' },
  { id: 'thighL', re: /thigh|upper.?leg/i, side: 'L' },
  { id: 'shinL',  re: /^(DEF-)?shin$|lower.?leg/i, side: 'L' },
  { id: 'footL',  re: /^(DEF-)?foot$/i, side: 'L' },
  { id: 'thighR', re: /thigh|upper.?leg/i, side: 'R' },
  { id: 'shinR',  re: /^(DEF-)?shin$|lower.?leg/i, side: 'R' },
  { id: 'footR',  re: /^(DEF-)?foot$/i, side: 'R' }
];
/* HumanoidCore canonical name -> ragdoll slot. */
var CANON2SLOT = {
  hips: 'hips', spine: 'spine', chest: 'chest', neck: 'neck', head: 'head',
  leftUpperArm: 'uarmL', leftLowerArm: 'farmL', leftHand: 'handL',
  rightUpperArm: 'uarmR', rightLowerArm: 'farmR', rightHand: 'handR',
  leftUpperLeg: 'thighL', leftLowerLeg: 'shinL', leftFoot: 'footL',
  rightUpperLeg: 'thighR', rightLowerLeg: 'shinR', rightFoot: 'footR'
};
/* Fallback capsule radius (m) per slot when the mesh carries no verts
 * near a segment. Torso values are deliberately NOT ragdoll-thin
 * (ragdoll used min(0.06, len*0.25) for a stick figure); these are
 * body-segment girth approximations, always superseded by measurement. */
var FALLBACK_RADIUS = {
  hips: 0.16, spine: 0.15, chest: 0.17, neck: 0.06, head: 0.11,
  uarmL: 0.05, farmL: 0.045, handL: 0.04, uarmR: 0.05, farmR: 0.045, handR: 0.04,
  thighL: 0.08, shinL: 0.06, footL: 0.05, thighR: 0.08, shinR: 0.06, footR: 0.05
};
var RADIUS_MIN = 0.03, RADIUS_MAX = 0.22;

function sideRe(s) {
  return s === 'L' ? /(\.L$|_L$|\.l$|Left|_left)/ : /(\.R$|_R$|\.r$|Right|_right)/;
}
function findBoneRegex(bones, def) {
  var c = bones.filter(function (b) {
    return def.re.test(b.name) && !/pole|target|_ik|ik_/i.test(b.name);
  });
  if (def.side) { var sr = sideRe(def.side); c = c.filter(function (b) { return sr.test(b.name); }); }
  if (!c.length) return null;
  c.sort(function (a, b) {
    var ad = a.name.indexOf('DEF-') === 0 ? 0 : 1;
    var bd = b.name.indexOf('DEF-') === 0 ? 0 : 1;
    return ad - bd || a.name.length - b.name.length;
  });
  return c[0];
}
/* Resolve slot -> Bone for one model root. HumanoidCore first, SLOTS regex fallback. */
/* Resolve slot -> Bone for one model root. HumanoidCore first, SLOTS regex fallback.
 * EXACT-STEM OVERRIDE (verified 2026-11-16): HumanoidCore mapped the
 * businessman's 'Root' bone to hips — the rig's literal 'Hips' bone
 * must win. A regex bone whose stem EXACTLY matches the slot stem
 * (hips, spine, chest, neck, head, upperarm, ...) overrides the
 * canonical result. Stems are compared after stripping DEF-/Mixamo/
 * armature prefixes and side markers. */
var SLOT_STEMS = {
  hips: ['hips', 'pelvis'], spine: ['spine'], chest: ['chest', 'upperchest'],
  neck: ['neck'], head: ['head'],
  uarmL: ['upperarm'], farmL: ['forearm', 'lowerarm'], handL: ['hand', 'wrist'],
  uarmR: ['upperarm'], farmR: ['forearm', 'lowerarm'], handR: ['hand', 'wrist'],
  thighL: ['thigh', 'upperleg'], shinL: ['shin', 'lowerleg'], footL: ['foot'],
  thighR: ['thigh', 'upperleg'], shinR: ['shin', 'lowerleg'], footR: ['foot']
};
function stemOf(name) {
  var s = String(name || '').toLowerCase();
  s = s.replace(/^def-/, '').replace(/^mixamorig:/, '').replace(/^.*\|/, '');
  s = s.replace(/[\s_\-.]+(l|r|left|right)$/, '').replace(/^(l|r|left|right)[\s_\-.]*/, '');
  s = s.replace(/[^a-z0-9]/g, '');
  return s;
}
function sideOf(name) {
  if (/(\.L$|_L$|\.l$|Left|_left)/.test(name)) return 'L';
  if (/(\.R$|_R$|\.r$|Right|_right)/.test(name)) return 'R';
  return null;
}
function exactStemBone(bones, slotId) {
  var stems = SLOT_STEMS[slotId] || [slotId];
  var wantSide = /L$/.test(slotId) ? 'L' : (/R$/.test(slotId) ? 'R' : null);
  for (var i = 0; i < bones.length; i++) {
    var b = bones[i];
    if (stems.indexOf(stemOf(b.name)) < 0) continue;
    if (wantSide && sideOf(b.name) && sideOf(b.name) !== wantSide) continue;
    if (wantSide && !sideOf(b.name) && /^(upperarm|forearm|lowerarm|hand|wrist|thigh|upperleg|shin|lowerleg|foot)/.test(stemOf(b.name))) {
      /* side-less limb bone (knight: 'upperarml') — the stem already
       * carries the side letter; accept only if the raw name ends with it */
      var raw = String(b.name).toLowerCase();
      if (wantSide === 'L' ? !/l$/.test(raw) : !/r$/.test(raw)) continue;
    }
    return b;
  }
  return null;
}
function resolveSlots(rootObj) {
  var bones = [];
  rootObj.traverse(function (o) { if (o.isBone) bones.push(o); });
  var out = {}, method = 'regex';
  if (root.HumanoidCore && root.HumanoidCore.resolve) {
    try {
      var canon = root.HumanoidCore.resolve(rootObj);
      var n = 0;
      Object.keys(canon).forEach(function (c) {
        var s = CANON2SLOT[c];
        if (s && !out[s]) { out[s] = canon[c]; n++; }
      });
      if (n >= 8) method = 'humanoid';
    } catch (e) { /* fall through to regex */ }
  }
  if (method === 'regex') {
    SLOTS.forEach(function (def) {
      var b = findBoneRegex(bones, def);
      if (b) out[def.id] = b;
    });
  } else {
    /* fill any gaps the canonical pass missed with the regex pass */
    SLOTS.forEach(function (def) {
      if (!out[def.id]) { var b = findBoneRegex(bones, def); if (b) out[def.id] = b; }
    });
  }
  /* exact-stem override: a literally-named bone beats a guessed one */
  Object.keys(SLOT_STEMS).forEach(function (slotId) {
    var exact = exactStemBone(bones, slotId);
    if (exact) out[slotId] = exact;
  });
  return { slots: out, boneCount: bones.length, method: method };
}

/* Derive the link list for ONE model from its real skeleton.
 * Default = the 16-link LINKS table. Two hierarchy repairs, both
 * recorded in the link's note:
 * - spine: if no spine bone resolved, walk the parent chain from chest
 *   up to hips and use the intermediate bones as the spine chain
 *   (e.g. businessman: Hips -> Abdomen -> Torso -> Chest). If the
 *   chain is empty, hips -> chest direct.
 * - neck: if no neck bone resolved, chest -> head direct (e.g. knight:
 *   chest -> head, no neck bone in the rig). No bone is invented. */
function deriveLinkDefs(slots) {
  var defs = [];
  function push(a, b, note) {
    var boneA = slots[a], boneB = slots[b];
    if (boneA && boneB) defs.push({ slotA: a, slotB: b, boneA: boneA, boneB: boneB, note: note || null });
    return !!(boneA && boneB);
  }
  /* torso chain */
  var hips = slots.hips, chest = slots.chest, spine = slots.spine;
  if (hips && chest) {
    if (spine) {
      push('hips', 'spine'); push('spine', 'chest');
    } else {
      var chain = [], p = chest.parent;
      while (p && p !== hips) { if (p.isBone) chain.unshift(p); p = p.parent; }
      if (chain.length) {
        var prev = hips, prevSlot = 'hips';
        chain.forEach(function (b, i) {
          defs.push({ slotA: prevSlot, slotB: 'spine' + (i + 1), boneA: prev, boneB: b,
            note: 'spine chain bone ' + b.name + ' (no spine bone in rig)' });
          prev = b; prevSlot = 'spine' + (i + 1);
        });
        defs.push({ slotA: prevSlot, slotB: 'chest', boneA: prev, boneB: chest,
          note: chain.length > 1 ? 'spine chain end' : null });
      } else {
        defs.push({ slotA: 'hips', slotB: 'chest', boneA: hips, boneB: chest,
          note: 'no spine bone in rig — direct' });
      }
    }
  }
  /* neck / head */
  if (slots.neck) { push('chest', 'neck'); push('neck', 'head'); }
  else if (slots.head && chest) {
    defs.push({ slotA: 'chest', slotB: 'head', boneA: chest, boneB: slots.head,
      note: 'no neck bone in rig — direct' });
  }
  /* arms + legs: fixed slot pairs */
  [['chest', 'uarmL'], ['uarmL', 'farmL'], ['farmL', 'handL'],
   ['chest', 'uarmR'], ['uarmR', 'farmR'], ['farmR', 'handR'],
   ['hips', 'thighL'], ['thighL', 'shinL'], ['shinL', 'footL'],
   ['hips', 'thighR'], ['thighR', 'shinR'], ['shinR', 'footR']
  ].forEach(function (lk) { push(lk[0], lk[1]); });
  return defs;
}

/* Measure a capsule radius from the model's own skinned geometry.
 * aWorld/bWorld: segment endpoints in WORLD space (metres).
 * allowedBoneNames: optional set of bone names — when given, only
 * verts whose DOMINANT skinning bone is one of the segment's own two
 * bones are measured. The ESTIMATOR then takes the innermost shell
 * (min of first-shell-gap and 25th percentile — contaminating torso
 * verts are always farther from the axis than the limb's own surface,
 * runs 3–5). Meshes without skinning data fall back to unfiltered.
 * Everything is measured in world space: GLB meshes may live in
 * centimetre units (businessman: mesh matrixWorld scale 94.24), so a
 * mesh-local measurement silently returns garbage (verified 2026-11-16:
 * mesh-local endpoints collapsed to ~0.001 apart, 0 verts in filter).
 * Only verts within 0.35 m of the segment midpoint are considered
 * (local neighbourhood — the far leg / far side of the torso must not
 * set an arm's radius). Estimator: FIRST SHELL — sort the
 * perpendicular distances, take the distance just below the largest
 * gap in [0.02, 0.25] m (the limb's own surface, before the next
 * body part's verts start); if no gap > 15 mm, the median.
 * Returns { radius, measured, vertCount, estimator }. */
function measureRadius(rootObj, aWorld, bWorld, fallback, allowedBoneNames) {
  var axis = { x: bWorld.x - aWorld.x, y: bWorld.y - aWorld.y, z: bWorld.z - aWorld.z };
  var len2 = axis.x * axis.x + axis.y * axis.y + axis.z * axis.z;
  if (len2 < 1e-8) return { radius: fallback, measured: false, vertCount: 0, estimator: 'degenerate-segment' };
  var len = Math.sqrt(len2);
  var mid = { x: (aWorld.x + bWorld.x) / 2, y: (aWorld.y + bWorld.y) / 2, z: (aWorld.z + bWorld.z) / 2 };
  var dists = [];
  var v = new THREE.Vector3();
  rootObj.traverse(function (o) {
    if (!o.isSkinnedMesh || !o.geometry || !o.geometry.attributes.position) return;
    var pos = o.geometry.attributes.position;
    var mw = o.matrixWorld;
    var siArr = null, swArr = null, skelBones = null;
    if (allowedBoneNames && o.geometry.attributes.skinIndex && o.geometry.attributes.skinWeight && o.skeleton) {
      siArr = o.geometry.attributes.skinIndex.array;
      swArr = o.geometry.attributes.skinWeight.array;
      skelBones = o.skeleton.bones;
    }
    for (var i = 0; i < pos.count; i++) {
      if (siArr) {
        var bestW = -1, bestB = -1;
        for (var k = 0; k < 4; k++) {
          var w = swArr[i * 4 + k];
          if (w > bestW) { bestW = w; bestB = siArr[i * 4 + k]; }
        }
        var bName = (bestB >= 0 && skelBones[bestB]) ? skelBones[bestB].name : '';
        if (!allowedBoneNames[bName]) continue;
      }
      v.fromBufferAttribute(pos, i).applyMatrix4(mw);   /* world space, metres */
      var dxm = v.x - mid.x, dym = v.y - mid.y, dzm = v.z - mid.z;
      if (dxm * dxm + dym * dym + dzm * dzm > 0.35 * 0.35) continue;
      var px = v.x - aWorld.x, py = v.y - aWorld.y, pz = v.z - aWorld.z;
      var t = (px * axis.x + py * axis.y + pz * axis.z) / len2;
      if (t < 0.2 || t > 0.8) continue;
      var cx = aWorld.x + axis.x * t, cy = aWorld.y + axis.y * t, cz = aWorld.z + axis.z * t;
      var dx = v.x - cx, dy = v.y - cy, dz = v.z - cz;
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (d > 0.005 && d < 0.6) dists.push(d);
    }
  });
  if (dists.length < 12) return { radius: fallback, measured: false, vertCount: dists.length, estimator: 'too-few-verts' };
  dists.sort(function (a, b) { return a - b; });
  var inner = [];
  for (var i = 0; i < dists.length; i++) if (dists[i] >= 0.02 && dists[i] <= 0.25) inner.push(dists[i]);
  if (!inner.length) return { radius: fallback, measured: false, vertCount: dists.length, estimator: 'no-verts-in-band' };
  /* Estimator (run 5): the limb's own surface is the INNERMOST shell
   * around its axis — contaminating verts (torso, other limbs) are
   * ALWAYS farther out, so the radius is the smallest credible
   * inner-shell value: min(first-shell-gap, 25th percentile).
   * The median (runs 1–3) let torso verts dominate chest->uarm
   * (0.16 m) and shin->foot (0.22 m); distal-first (run 4) broke
   * forearms (0.0395 -> 0.22 m). Both reverted in favour of this. */
  var bestGap = 0, bestIdx = -1;
  for (var i = 0; i < inner.length - 1; i++) {
    var gap = inner[i + 1] - inner[i];
    if (gap > bestGap) { bestGap = gap; bestIdx = i; }
  }
  var firstShell = (bestIdx >= 0 && bestGap > 0.015) ? inner[bestIdx] : Infinity;
  var p25 = inner[Math.floor(inner.length * 0.25)];
  var radius, estimator;
  if (firstShell <= p25) { radius = firstShell; estimator = 'first-shell-gap-' + Math.round(bestGap * 1000) + 'mm'; }
  else { radius = p25; estimator = 'p25'; }
  radius = Math.max(RADIUS_MIN, Math.min(RADIUS_MAX, radius));
  return { radius: radius, measured: true, vertCount: dists.length, estimator: estimator };
}

/* ---------------- the world ---------------- */
var R = null, world = null, eventQueue = null;
var models = [];          /* { name, root, slots, links: [{slotA, slotB, body, collider, handle, radius, halfHeight, boneA, boneB}] } */
var listeners = [];
var frameLog = [];        /* ring buffer, last 600 frames of metrics */
var activePairs = {};     /* "modelA|modelB|slotA|slotB" -> { startT, lastT, maxDepthMm, ... } */
var frameNo = 0, simTime = 0;
var lastStepMs = 0, lastEventCount = 0;
var _va = null, _vb = null, _mid = null, _dir = null, _q = null, _up = null;

function temps() {
  if (!_va) {
    _va = new THREE.Vector3(); _vb = new THREE.Vector3(); _mid = new THREE.Vector3();
    _dir = new THREE.Vector3(); _q = new THREE.Quaternion(); _up = new THREE.Vector3(0, 1, 0);
  }
}

function groupsFor(modelIndex, modelCount) {
  var membership = 1 << (modelIndex + 1);           /* bits 1..14 */
  var filter = 1;                                    /* ground, bit 0 */
  for (var i = 0; i < modelCount; i++) if (i !== modelIndex) filter |= (1 << (i + 1));
  return ((filter << 16) | membership) >>> 0;
}

function createWorld(RAPIER, opts) {
  opts = opts || {};
  R = RAPIER;
  if (world) { world.free(); }
  world = new R.World({ x: 0, y: (opts.gravityY === undefined ? -9.81 : opts.gravityY), z: 0 });
  eventQueue = new R.EventQueue(true);
  /* static ground, membership bit 0, collides with everything */
  world.createCollider(
    R.ColliderDesc.cuboid(20, 0.05, 20).setTranslation(0, -0.05, 0).setFriction(0.9)
      .setCollisionGroups(0xFFFF0001));
  models = []; activePairs = {}; frameLog = []; frameNo = 0; simTime = 0;
  return world;
}

/* Region bone sets for the BVH layer (contact-bvh.js): torso is every
 * bone on the hips->chest chain (Abdomen/Torso included, not just the
 * resolved spine slot), head is neck+head, limbs are their slot bones. */
function computeRegionBones(slots) {
  var out = { torso: {}, head: {}, armL: {}, armR: {}, legL: {}, legR: {} };
  function add(region, bone) { if (bone) out[region][bone.name] = true; }
  /* torso chain walk */
  var p = slots.chest, guard = 0;
  while (p && guard++ < 32) {
    add('torso', p);
    if (p === slots.hips) break;
    p = p.parent && p.parent.isBone ? p.parent : null;
  }
  add('torso', slots.hips); add('torso', slots.spine);
  add('head', slots.neck); add('head', slots.head);
  ['uarmL', 'farmL', 'handL'].forEach(function (s) { add('armL', slots[s]); });
  ['uarmR', 'farmR', 'handR'].forEach(function (s) { add('armR', slots[s]); });
  ['thighL', 'shinL', 'footL'].forEach(function (s) { add('legL', slots[s]); });
  ['thighR', 'shinR', 'footR'].forEach(function (s) { add('legR', slots[s]); });
  return out;
}

/* The contact-events constant for THIS Rapier build. 0.21.0 calls it
 * COLLISION_EVENTS; later versions renamed it CONTACT_EVENTS. */
function activeEventsConst() {
  if (!R || !R.ActiveEvents) return 1;
  if (R.ActiveEvents.COLLISION_EVENTS !== undefined) return R.ActiveEvents.COLLISION_EVENTS;
  if (R.ActiveEvents.CONTACT_EVENTS !== undefined) return R.ActiveEvents.CONTACT_EVENTS;
  return 1;
}

function addModel(rootObj, name) {
  if (!world || !R) throw new Error('ContactRig: createWorld() first');
  if (models.length >= 14) throw new Error('ContactRig: max 14 models (collision-group bits)');
  temps();
  rootObj.updateMatrixWorld(true);
  var res = resolveSlots(rootObj);
  var slots = res.slots;
  var modelIndex = models.length;
  var model = { name: name || ('model' + modelIndex), root: rootObj, slots: slots,
    resolver: res.method, boneCount: res.boneCount, links: [], report: [],
    regionBones: computeRegionBones(slots),
    /* Model 0 is kinematic; models 1+ are LOCKED DYNAMIC (see header):
     * translations + rotations locked, gravity 0, teleported from the
     * bones each frame. Only then do cross-model pairs emit events. */
    bodyType: modelIndex === 0 ? 'kinematic' : 'locked-dynamic' };
  var linkDefs = deriveLinkDefs(slots);
  model.linksDerived = linkDefs.some(function (d) { return !!d.note; });
  linkDefs.forEach(function (lk) {
    var boneA = lk.boneA, boneB = lk.boneB;
    boneA.getWorldPosition(_va); boneB.getWorldPosition(_vb);
    _dir.subVectors(_vb, _va);
    var len = Math.max(_dir.length(), 0.02);
    _dir.multiplyScalar(1 / len);
    _q.setFromUnitVectors(_up, _dir);
    _mid.addVectors(_va, _vb).multiplyScalar(0.5);
    /* radius measured from the mesh in WORLD space (see measureRadius),
     * endpoints are the bone world positions already in _va/_vb;
     * distal bone's verts first (run 3), both segment bones fallback. */
    var fb = FALLBACK_RADIUS[lk.slotA] !== undefined ? FALLBACK_RADIUS[lk.slotA] : 0.07;
    /* Both segment bones' verts are measured; the ESTIMATOR (see
     * measureRadius) takes the innermost shell, so torso contamination
     * cannot inflate the radius. Distal-first was tried in run 4 and
     * REVERTED: it broke forearms (0.0395 -> 0.22 m — a distal bone's
     * verts lie mostly outside the segment's t-window) and did not fix
     * chest->uarm (too few distal verts -> fallback anyway). */
    var allowed = {};
    allowed[boneA.name] = true; allowed[boneB.name] = true;
    var m = measureRadius(rootObj, _va, _vb, fb, allowed);
    var rad = m.radius, hh = Math.max(len / 2 - rad, 0.005);
    var body;
    if (model.bodyType === 'locked-dynamic') {
      body = world.createRigidBody(R.RigidBodyDesc.dynamic()
        .setTranslation(_mid.x, _mid.y, _mid.z)
        .setRotation({ x: _q.x, y: _q.y, z: _q.z, w: _q.w })
        .setLinearDamping(0).setAngularDamping(0));
      body.lockTranslations(true, true);
      body.lockRotations(true, true);
      body.setGravityScale(0, true);
      body.setLinvel({ x: 0, y: 0, z: 0 }, true);
    } else {
      body = world.createRigidBody(R.RigidBodyDesc.kinematicPositionBased()
        .setTranslation(_mid.x, _mid.y, _mid.z)
        .setRotation({ x: _q.x, y: _q.y, z: _q.z, w: _q.w }));
    }
    var desc = R.ColliderDesc.capsule(hh, rad)
      .setFriction(0.8).setRestitution(0.0)
      .setActiveEvents(activeEventsConst());
    if (desc.setContactForceEventThreshold) desc.setContactForceEventThreshold(0);
    var collider = world.createCollider(desc, body);
    model.links.push({ slotA: lk.slotA, slotB: lk.slotB, boneA: boneA, boneB: boneB,
      body: body, collider: collider, handle: collider.handle,
      radius: rad, halfHeight: hh, length: len,
      measured: m.measured, vertCount: m.vertCount, estimator: m.estimator, note: lk.note || null });
    model.report.push({ link: lk.slotA + '->' + lk.slotB, ok: true, radiusM: +rad.toFixed(4),
      lengthM: +len.toFixed(3), measured: m.measured, verts: m.vertCount,
      estimator: m.estimator, note: lk.note || null });
  });
  /* links the fixed table wanted but this rig cannot supply (no bones) */
  var built = {};
  model.links.forEach(function (l) { built[l.slotA + '->' + l.slotB] = true; });
  LINKS.forEach(function (lk) {
    if (!built[lk[0] + '->' + lk[1]]) {
      model.report.push({ link: lk[0] + '->' + lk[1], ok: false,
        reason: 'missing bone(s)' + (model.linksDerived ? ' (see derived links)' : '') });
    }
  });
  models.push(model);
  /* (re)assign collision groups now that the model set is known */
  models.forEach(function (md, i) {
    var g = groupsFor(i, models.length);
    md.links.forEach(function (l) { l.collider.setCollisionGroups(g); });
    md.groups = g;
  });
  return model;
}

function removeModel(model) {
  if (!world) return;
  var i = models.indexOf(model);
  if (i < 0) return;
  model.links.forEach(function (l) {
    try { world.removeCollider(l.collider, true); } catch (e) {}
    try { world.removeRigidBody(l.body); } catch (e) {}
  });
  models.splice(i, 1);
  models.forEach(function (md, j) {
    var g = groupsFor(j, models.length);
    md.links.forEach(function (l) { l.collider.setCollisionGroups(g); });
  });
}

function destroy() {
  if (world) { try { world.free(); } catch (e) {} }
  world = null; R = null; eventQueue = null; models = []; activePairs = {}; frameLog = [];
}

/* Bone world position from the already-updated matrixWorld.
 * getWorldPosition() re-walks the ancestor chain on EVERY call
 * (updateWorldMatrix per call); with ~700 calls/frame that was the
 * dominant step cost (measured). Callers must have run
 * root.updateMatrixWorld(true) first — step() does, once per frame. */
function boneWorldPos(bone, target) {
  return target.setFromMatrixPosition(bone.matrixWorld);
}

/* Re-pose every body from its bones. Must run BEFORE world.step().
 * Kinematic bodies get their NEXT transform; locked-dynamic bodies are
 * TELEPORTED (setTranslation/setRotation) — they are locked, so the
 * solver cannot move them, but the teleport makes them participate
 * in contact events (verified probe3f). */
function syncBodies() {
  temps();
  models.forEach(function (model) {
    model.root.updateMatrixWorld(true);
    model.links.forEach(function (l) {
      boneWorldPos(l.boneA, _va); boneWorldPos(l.boneB, _vb);
      _dir.subVectors(_vb, _va);
      var len = Math.max(_dir.length(), 0.02);
      _dir.multiplyScalar(1 / len);
      _q.setFromUnitVectors(_up, _dir);
      _mid.addVectors(_va, _vb).multiplyScalar(0.5);
      if (model.bodyType === 'locked-dynamic') {
        l.body.setTranslation({ x: _mid.x, y: _mid.y, z: _mid.z }, true);
        l.body.setRotation({ x: _q.x, y: _q.y, z: _q.z, w: _q.w }, true);
      } else {
        l.body.setNextKinematicTranslation({ x: _mid.x, y: _mid.y, z: _mid.z });
        l.body.setNextKinematicRotation({ x: _q.x, y: _q.y, z: _q.z, w: _q.w });
      }
    });
  });
}

/* Drain contact events + read solver-contact depth for active pairs.
 * Returns the frame's structured metrics (schema extends
 * measure_physics.py: pen_depth_mm, min_gap_mm, contact_patch_verts,
 * region pairs, start/end timestamps, cost). */
function step(dt) {
  if (!world || !R) return null;
  var now0 = (typeof performance !== 'undefined') ? performance.now() : 0;
  syncBodies();
  var tSync = ((typeof performance !== 'undefined') ? performance.now() : 0) - now0;
  world.timestep = 1 / 60;
  world.step(eventQueue);
  var tPhys = ((typeof performance !== 'undefined') ? performance.now() : 0) - now0 - tSync;
  var events = [];
  var now = simTime;
  if (eventQueue && eventQueue.drainCollisionEvents) {
    eventQueue.drainCollisionEvents(function (h1, h2, started) {
      events.push({ h1: h1, h2: h2, started: started, t: now });
    });
  }
  /* map handles -> (model, link) */
  function findHandle(h) {
    for (var i = 0; i < models.length; i++) {
      var links = models[i].links;
      for (var j = 0; j < links.length; j++) if (links[j].handle === h) return { model: models[i], link: links[j] };
    }
    return null;
  }
  var contacts = [];   /* one entry per active cross-model pair this frame */
  var seen = {};
  events.forEach(function (ev) {
    var a = findHandle(ev.h1), b = findHandle(ev.h2);
    if (!a || !b) return;                       /* ground or unknown */
    if (a.model === b.model) return;            /* self — groups forbid, belt + braces */
    var key = a.model.name + '|' + b.model.name + '|' + a.link.slotA + '-' + a.link.slotB +
              '|' + b.link.slotA + '-' + b.link.slotB;
    var pair = activePairs[key];
    if (ev.started && !pair) {
      pair = activePairs[key] = { key: key, modelA: a.model.name, modelB: b.model.name,
        regionA: a.link.slotA + '-' + a.link.slotB, regionB: b.link.slotA + '-' + b.link.slotB,
        startT: now, lastT: now, maxDepthMm: 0 };
    }
    if (!ev.started && pair) {
      pair.endT = now;
      emit({ type: 'contact-end', t: now, pair: pair.key, modelA: pair.modelA, modelB: pair.modelB,
        regionA: pair.regionA, regionB: pair.regionB, durationS: +(now - pair.startT).toFixed(3),
        maxDepthMm: +pair.maxDepthMm.toFixed(2) });
      delete activePairs[key];
    }
    if (pair) pair.lastT = now;
    if (ev.started && pair) {
      emit({ type: 'contact-start', t: now, pair: pair.key, modelA: pair.modelA, modelB: pair.modelB,
        regionA: pair.regionA, regionB: pair.regionB });
    }
  });
  /* depth read for every currently-active pair: ANALYTIC capsule
   * overlap (world.contactPair never invokes its callback in this
   * build — verified probe3d — so solver-contact depth is unavailable
   * and is NOT faked). depthMm = -(capsule surface gap) when the two
   * segments' capsules overlap; the point is the midpoint of the two
   * closest surface points and the normal points A -> B. The BVH mesh
   * depth (contact-bvh.js) refines this per frame where available. */
  Object.keys(activePairs).forEach(function (key) {
    var pair = activePairs[key];
    var ma = null, mb = null;
    models.forEach(function (md) { if (md.name === pair.modelA) ma = md; if (md.name === pair.modelB) mb = md; });
    if (!ma || !mb) return;
    var depthMm = 0, points = [], normal = null;
    ma.links.forEach(function (la) {
      if ((la.slotA + '-' + la.slotB) !== pair.regionA) return;
      mb.links.forEach(function (lb) {
        if ((lb.slotA + '-' + lb.slotB) !== pair.regionB) return;
        var g = capsuleGap(la, lb);
        if (g.gapMm < 0) {
          var d = -g.gapMm;
          if (d > depthMm) {
            depthMm = d;
            points = [[+g.mid.x.toFixed(4), +g.mid.y.toFixed(4), +g.mid.z.toFixed(4)]];
            normal = g.normal;
          }
        }
      });
    });
    if (depthMm > pair.maxDepthMm) pair.maxDepthMm = depthMm;
    contacts.push({ pair: key, modelA: pair.modelA, modelB: pair.modelB,
      regionA: pair.regionA, regionB: pair.regionB, depthMm: +depthMm.toFixed(2),
      points: points.slice(0, 8), normal: normal, startedAtT: +pair.startT.toFixed(3) });
  });
  /* min gap between closest cross-model capsule surfaces (negative = overlap).
   * Cheap analytic capsule-capsule distance on the two closest links. */
  var minGapMm = null;
  var tGap0 = (typeof performance !== 'undefined') ? performance.now() : 0;
  if (models.length >= 2) {
    var best = Infinity;
    for (var i = 0; i < models.length; i++) for (var j = i + 1; j < models.length; j++) {
      models[i].links.forEach(function (la) {
        models[j].links.forEach(function (lb) {
          var g = capsuleGapMm(la, lb);
          if (g < best) best = g;
        });
      });
    }
    if (isFinite(best)) minGapMm = +best.toFixed(2);
  }
  var tGap = ((typeof performance !== 'undefined') ? performance.now() : 0) - tGap0;
  frameNo++; simTime += dt;
  var stepMs = ((typeof performance !== 'undefined') ? performance.now() : 0) - now0;
  lastStepMs = stepMs; lastEventCount = events.length;
  var maxDepth = 0, meanDepth = 0;
  contacts.forEach(function (c) { if (c.depthMm > maxDepth) maxDepth = c.depthMm; meanDepth += c.depthMm; });
  if (contacts.length) meanDepth /= contacts.length;
  var metrics = {
    frame: frameNo, t: +simTime.toFixed(3),
    pair: models.length >= 2 ? [models[0].name, models[1].name] : models.map(function (m) { return m.name; }),
    contacts: contacts.length,
    maxPenetrationMm: +maxDepth.toFixed(2),       /* extends pen_* (verts) with real mm */
    meanPenetrationMm: +meanDepth.toFixed(2),
    minGapMm: minGapMm,                           /* extends chin_palm min distance */
    contactPatchVerts: 0,                          /* filled by contact-bvh.js point cloud */
    regionPairs: contacts,
    activePairs: Object.keys(activePairs).length,
    eventsThisFrame: events.length,
    capsuleStepMs: +stepMs.toFixed(2),
    syncMs: +tSync.toFixed(2), physMs: +tPhys.toFixed(2), gapMs: +tGap.toFixed(2),
    bvhMs: null                                    /* filled by contact-bvh.js */
  };
  frameLog.push(metrics);
  if (frameLog.length > 600) frameLog.shift();
  return metrics;
}

/* Segment-segment distance minus radii, in mm (analytic, no solver).
 * Also returns the midpoint of the two closest points and the A->B
 * normal — the contact point/normal for the structured emit. */
var _p1 = null, _q1 = null, _p2 = null, _q2 = null, _c1 = null, _c2 = null;
function capsuleGap(la, lb) {
  if (!_p1) { _p1 = new THREE.Vector3(); _q1 = new THREE.Vector3(); _p2 = new THREE.Vector3(); _q2 = new THREE.Vector3(); _c1 = new THREE.Vector3(); _c2 = new THREE.Vector3(); }
  boneWorldPos(la.boneA, _p1); boneWorldPos(la.boneB, _q1);
  boneWorldPos(lb.boneA, _p2); boneWorldPos(lb.boneB, _q2);
  var d = segSegDist(_p1, _q1, _p2, _q2, _c1, _c2);
  var gapMm = (d - la.radius - lb.radius) * 1000;
  var mid = new THREE.Vector3().addVectors(_c1, _c2).multiplyScalar(0.5);
  var n = new THREE.Vector3().subVectors(_c2, _c1);
  var nl = n.length();
  var normal = nl > 1e-6 ? [+ (n.x / nl).toFixed(3), + (n.y / nl).toFixed(3), + (n.z / nl).toFixed(3)] : null;
  return { gapMm: gapMm, mid: mid, normal: normal };
}
function capsuleGapMm(la, lb) { return capsuleGap(la, lb).gapMm; }
function segSegDist(p1, q1, p2, q2, outC1, outC2) {
  /* closest points between two segments (Ericson, Real-Time Collision Detection) */
  var d1x = q1.x - p1.x, d1y = q1.y - p1.y, d1z = q1.z - p1.z;
  var d2x = q2.x - p2.x, d2y = q2.y - p2.y, d2z = q2.z - p2.z;
  var rX = p1.x - p2.x, rY = p1.y - p2.y, rZ = p1.z - p2.z;
  var a = d1x * d1x + d1y * d1y + d1z * d1z;
  var e = d2x * d2x + d2y * d2y + d2z * d2z;
  var f = d2x * rX + d2y * rY + d2z * rZ;
  var s, t;
  if (a <= 1e-8 && e <= 1e-8) { s = 0; t = 0; }
  else if (a <= 1e-8) { s = 0; t = Math.max(0, Math.min(1, f / e)); }
  else {
    var c = d1x * rX + d1y * rY + d1z * rZ;
    if (e <= 1e-8) { t = 0; s = Math.max(0, Math.min(1, -c / a)); }
    else {
      var b = d1x * d2x + d1y * d2y + d1z * d2z;
      var denom = a * e - b * b;
      s = denom > 1e-8 ? Math.max(0, Math.min(1, (b * f - c * e) / denom)) : 0;
      t = (b * s + f) / e;
      if (t < 0) { t = 0; s = Math.max(0, Math.min(1, -c / a)); }
      else if (t > 1) { t = 1; s = Math.max(0, Math.min(1, (b - c) / a)); }
    }
  }
  var c1x = p1.x + d1x * s, c1y = p1.y + d1y * s, c1z = p1.z + d1z * s;
  var c2x = p2.x + d2x * t, c2y = p2.y + d2y * t, c2z = p2.z + d2z * t;
  if (outC1) outC1.set(c1x, c1y, c1z);
  if (outC2) outC2.set(c2x, c2y, c2z);
  var dx = c1x - c2x, dy = c1y - c2y, dz = c1z - c2z;
  return Math.sqrt(dx * dx + dy * dy + dz * dz);
}

function emit(ev) {
  listeners.forEach(function (fn) { try { fn(ev); } catch (e) {} });
  try {
    if (typeof window !== 'undefined' && window.dispatchEvent) {
      window.dispatchEvent(new CustomEvent('contactrig:contact', { detail: ev }));
    }
  } catch (e) {}
}
function onContact(fn) { if (typeof fn === 'function') listeners.push(fn); return listeners.length; }
function getFrameMetrics() { return frameLog.length ? frameLog[frameLog.length - 1] : null; }
function getLog() { return frameLog; }
function getModels() { return models; }
function getWorld() { return world; }
function buildReport() {
  return models.map(function (m) {
    var missing = m.report.filter(function (r) { return !r.ok; }).length;
    return { name: m.name, resolver: m.resolver, boneCount: m.boneCount,
      bodyType: m.bodyType,
      linksBuilt: m.links.length, linksMissing: missing, linksDerived: !!m.linksDerived,
      groups: m.groups, report: m.report };
  });
}
function init() {
  if (root.RapierLoader && root.RapierLoader.load) {
    return root.RapierLoader.load().then(function (RAPIER) { createWorld(RAPIER); return RAPIER; });
  }
  if (root.RAPIER) { createWorld(root.RAPIER); return Promise.resolve(root.RAPIER); }
  return Promise.reject(new Error('ContactRig: no RapierLoader and no window.RAPIER'));
}

root.ContactRig = {
  LINKS: LINKS, SLOTS: SLOTS, CANON2SLOT: CANON2SLOT,
  createWorld: createWorld, init: init, addModel: addModel, removeModel: removeModel,
  destroy: destroy, step: step, syncBodies: syncBodies, deriveLinkDefs: deriveLinkDefs,
  onContact: onContact, getFrameMetrics: getFrameMetrics, getLog: getLog,
  getModels: getModels, getWorld: getWorld, buildReport: buildReport,
  resolveSlots: resolveSlots, measureRadius: measureRadius,
  _activePairs: function () { return activePairs; },
  _lastStepMs: function () { return lastStepMs; }
};
})(typeof self !== 'undefined' ? self : this);
