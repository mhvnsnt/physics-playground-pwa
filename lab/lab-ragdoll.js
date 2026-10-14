/* Physics Playground — LAB: Ragdoll.
 * Port of the active-ragdoll + character-rig systems of
 * physics-sandbox-playground (PhysicsRigGenerator capsule ragdolls,
 * RigAnalyzer semantic bone discovery, PhysicsAnimationBridge bone
 * arbitration), reimplemented natively: semantic bones are discovered by
 * name, mapped to verlet point masses joined by bone-length distance
 * constraints, and the model's real bones are re-posed from the sim
 * every frame — so Scarlett/Madelyn themselves collapse, get thrown
 * and dangle. Falls back to a procedural humanoid when <8 bones map. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

/* semantic bone slots */
var SLOTS = [
  { id: 'hips',   re: /^(DEF-)?hips$|pelvis/i },
  { id: 'spine',  re: /^(DEF-)?spine$/i },
  { id: 'chest',  re: /spine\.001|chest|upper.?spine/i },
  { id: 'neck',   re: /^(DEF-)?neck$/i },
  { id: 'head',   re: /^(DEF-)?head$/i },
  { id: 'uarmL',  re: /upper.?arm/i, side: 'L' },
  { id: 'farmL',  re: /forearm|lower.?arm/i, side: 'L' },
  { id: 'handL',  re: /^hand/i, side: 'L' },
  { id: 'uarmR',  re: /upper.?arm/i, side: 'R' },
  { id: 'farmR',  re: /forearm|lower.?arm/i, side: 'R' },
  { id: 'handR',  re: /^hand/i, side: 'R' },
  { id: 'thighL', re: /thigh|upper.?leg/i, side: 'L' },
  { id: 'shinL',  re: /^(DEF-)?shin$|lower.?leg/i, side: 'L' },
  { id: 'footL',  re: /^(DEF-)?foot$/i, side: 'L' },
  { id: 'thighR', re: /thigh|upper.?leg/i, side: 'R' },
  { id: 'shinR',  re: /^(DEF-)?shin$|lower.?leg/i, side: 'R' },
  { id: 'footR',  re: /^(DEF-)?foot$/i, side: 'R' }
];
/* skeleton links: [slotA, slotB] */
var LINKS = [
  ['hips', 'spine'], ['spine', 'chest'], ['chest', 'neck'], ['neck', 'head'],
  ['chest', 'uarmL'], ['uarmL', 'farmL'], ['farmL', 'handL'],
  ['chest', 'uarmR'], ['uarmR', 'farmR'], ['farmR', 'handR'],
  ['hips', 'thighL'], ['thighL', 'shinL'], ['shinL', 'footL'],
  ['hips', 'thighR'], ['thighR', 'shinR'], ['shinR', 'footR']
];
function sideRe(s) {
  return s === 'L' ? /(\.L$|_L$|\.l$|Left|_left)/ : /(\.R$|_R$|\.r$|Right|_right)/;
}

var params = { pinHips: false, walk: false };
var P = [];            // particles: {p:Vector3, pp:Vector3, bone:Bone|null, slot, r}
var links = [];        // {a, b, rest}
var slotOf = {};       // slot id -> particle index
var vizLines = null, vizLinePos = null;
var jointMeshes = [];
var jointGeo = null;
var model = null, _THREE = null, _ctx = null;
var hasBones = false;
var elapsed = 0;
var dragIdx = -1, dragPlane = null;
var restDirs = {};     // slot -> rest world dir to child (for posing)
var restQuats = {};    // slot -> rest world quat

var _v0, _v1, _q0, _q1, _m0;
function temps(THREE) {
  if (!_v0) {
    _v0 = new THREE.Vector3(); _v1 = new THREE.Vector3();
    _q0 = new THREE.Quaternion(); _q1 = new THREE.Quaternion();
    _m0 = new THREE.Matrix4();
  }
}

function collectBones(root) {
  var out = [];
  root.traverse(function (o) { if (o.isBone) out.push(o); });
  return out;
}
function findBone(bones, def) {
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

function buildFromModel(THREE, ctx) {
  var bones = collectBones(model);
  var mapped = {};
  SLOTS.forEach(function (s) { mapped[s.id] = findBone(bones, s); });
  var count = Object.keys(mapped).filter(function (k) { return mapped[k]; }).length;
  if (count < 8) return false;
  model.updateMatrixWorld(true);
  P = []; links = []; slotOf = {};
  SLOTS.forEach(function (s) {
    var b = mapped[s.id];
    if (!b) return;
    var p = new THREE.Vector3();
    b.getWorldPosition(p);
    slotOf[s.id] = P.length;
    P.push({ p: p.clone(), pp: p.clone(), bone: b, slot: s.id, r: 0.05 });
  });
  LINKS.forEach(function (lk) {
    var a = slotOf[lk[0]], b = slotOf[lk[1]];
    if (a === undefined || b === undefined) return;
    links.push({ a: a, b: b, rest: P[a].p.distanceTo(P[b].p) || 0.1 });
  });
  /* rest dirs/quats for posing */
  Object.keys(slotOf).forEach(function (slot) {
    var i = slotOf[slot], pt = P[i];
    var q = new THREE.Quaternion();
    pt.bone.getWorldQuaternion(q);
    restQuats[slot] = q;
    /* direction to first linked child */
    var child = null;
    for (var k = 0; k < links.length; k++) {
      if (links[k].a === i) { child = links[k].b; break; }
    }
    if (child !== null) {
      restDirs[slot] = new THREE.Vector3().subVectors(P[child].p, pt.p).normalize();
    } else {
      restDirs[slot] = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
    }
  });
  return true;
}

/* procedural fallback humanoid (boxes between particles) */
var fallbackGroup = null;
function buildFallback(THREE, ctx) {
  fallbackGroup = new THREE.Group();
  var H = 1.7;
  var defs = [
    ['hips', 0, 0.95, 0], ['spine', 0, 1.15, 0], ['chest', 0, 1.35, 0],
    ['neck', 0, 1.5, 0], ['head', 0, 1.62, 0],
    ['uarmL', -0.28, 1.32, 0], ['farmL', -0.44, 1.12, 0], ['handL', -0.56, 0.94, 0],
    ['uarmR', 0.28, 1.32, 0], ['farmR', 0.44, 1.12, 0], ['handR', 0.56, 0.94, 0],
    ['thighL', -0.12, 0.62, 0], ['shinL', -0.12, 0.32, 0], ['footL', -0.12, 0.06, 0],
    ['thighR', 0.12, 0.62, 0], ['shinR', 0.12, 0.32, 0], ['footR', 0.12, 0.06, 0]
  ];
  P = []; links = []; slotOf = {};
  defs.forEach(function (d) {
    slotOf[d[0]] = P.length;
    var p = new THREE.Vector3(d[1], d[2], d[3]);
    P.push({ p: p.clone(), pp: p.clone(), bone: null, slot: d[0], r: 0.045 });
  });
  LINKS.forEach(function (lk) {
    var a = slotOf[lk[0]], b = slotOf[lk[1]];
    if (a === undefined || b === undefined) return;
    links.push({ a: a, b: b, rest: P[a].p.distanceTo(P[b].p) || 0.1 });
  });
  /* limb meshes: unit boxes scaled between joints each frame */
  fallbackGroup.userData.limbs = [];
  links.forEach(function () {
    var m = new THREE.Mesh(
      new THREE.BoxGeometry(0.09, 1, 0.09),
      new THREE.MeshStandardMaterial({ color: 0x58a6ff, roughness: 0.6 })
    );
    fallbackGroup.add(m);
    fallbackGroup.userData.limbs.push(m);
  });
  ctx.scene.add(fallbackGroup);
  ctx.toast('Procedural dummy (few bones mapped)');
}

function buildViz(THREE, ctx) {
  var g = new THREE.BufferGeometry();
  vizLinePos = new Float32Array(links.length * 6);
  var attr = new THREE.BufferAttribute(vizLinePos, 3);
  attr.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute('position', attr);
  vizLines = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xf778ba }));
  vizLines.frustumCulled = false;
  ctx.scene.add(vizLines);
  var sg = jointGeo || (jointGeo = new THREE.SphereGeometry(0.035, 10, 8));
  var sm = new THREE.MeshBasicMaterial({ color: 0x58a6ff });
  for (var i = 0; i < P.length; i++) {
    var s = new THREE.Mesh(sg, sm);
    s.userData.pi = i;
    ctx.scene.add(s);
    jointMeshes.push(s);
  }
}
function clearViz(ctx) {
  if (vizLines) { ctx.scene.remove(vizLines); vizLines.geometry.dispose(); vizLines = null; }
  jointMeshes.forEach(function (m) { ctx.scene.remove(m); });
  jointMeshes = [];
  if (fallbackGroup) { ctx.scene.remove(fallbackGroup); fallbackGroup = null; }
}

function drop() {
  /* reset to bind pose first (bones may be mid-pose from the sim) */
  if (model) {
    model.traverse(function (o) {
      if (o.isBone && o.userData.restPos) {
        o.position.copy(o.userData.restPos);
        o.quaternion.copy(o.userData.restQuat);
      }
    });
    model.updateMatrixWorld(true);
  }
  for (var i = 0; i < P.length; i++) {
    var pt = P[i];
    if (pt.bone) pt.bone.getWorldPosition(pt.p);
    pt.p.y += 2.2;
    pt.pp.copy(pt.p);
  }
}

function step(dt) {
  var dampF = 0.992;
  var g = -9.8 * dt * dt;
  var i, i3;
  for (i = 0; i < P.length; i++) {
    var pt = P[i];
    var pinned = params.pinHips && pt.slot === 'hips';
    if (pinned || i === dragIdx) continue;
    var vx = (pt.p.x - pt.pp.x) * dampF;
    var vy = (pt.p.y - pt.pp.y) * dampF;
    var vz = (pt.p.z - pt.pp.z) * dampF;
    pt.pp.copy(pt.p);
    pt.p.x += vx; pt.p.y += vy + g; pt.p.z += vz;
  }
  /* walk: spring leg particles toward animated targets */
  if (params.walk) {
    var t = elapsed;
    [['thighL', 0], ['thighR', Math.PI]].forEach(function (cfgw) {
      var sw = Math.sin(t * 4 + cfgw[1]);
      ['thigh', 'shin', 'foot'].forEach(function (base, k) {
        var id = slotOf[base + cfgw[0].slice(-1)];
        if (id === undefined) return;
        var p2 = P[id];
        /* nudge toward a swinging target near its rest spot */
        var tx = p2.pp.x, ty = p2.pp.y + sw * 0.12 * (k + 1) * 0.4, tz = p2.pp.z + Math.cos(t * 4 + cfgw[1]) * 0.08 * (k + 1);
        p2.p.x += (tx - p2.p.x) * 0.25;
        p2.p.y += (ty - p2.p.y) * 0.25;
        p2.p.z += (tz - p2.p.z) * 0.25;
      });
    });
  }
  for (var it = 0; it < 4; it++) {
    for (i = 0; i < links.length; i++) {
      var lk = links[i], a = P[lk.a], b = P[lk.b];
      var dx = b.p.x - a.p.x, dy = b.p.y - a.p.y, dz = b.p.z - a.p.z;
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
      var diff = (d - lk.rest) / d;
      var pa = (params.pinHips && a.slot === 'hips') || lk.a === dragIdx;
      var pb = (params.pinHips && b.slot === 'hips') || lk.b === dragIdx;
      var wa = pa ? 0 : 0.5, wb = pb ? 0 : 0.5, ws = wa + wb;
      if (!ws) continue;
      wa /= ws; wb /= ws;
      a.p.x += dx * diff * wa; a.p.y += dy * diff * wa; a.p.z += dz * diff * wa;
      b.p.x -= dx * diff * wb; b.p.y -= dy * diff * wb; b.p.z -= dz * diff * wb;
    }
  }
  /* floor */
  for (i = 0; i < P.length; i++) {
    var q = P[i];
    if (q.p.y < q.r) {
      q.p.y = q.r;
      q.pp.x += (q.p.x - q.pp.x) * 0.3;
      q.pp.z += (q.p.z - q.pp.z) * 0.3;
    }
  }
}

function poseModel() {
  /* drive the real bones from the particles.
   * Parent matrixWorld is refreshed per bone so chains solve top-down. */
  for (var i = 0; i < P.length; i++) {
    var pt = P[i];
    if (!pt.bone) continue;
    pt.bone.parent.updateWorldMatrix(true, false);
    var slot = pt.slot;
    /* direction to first linked child particle */
    var child = -1;
    for (var k = 0; k < links.length; k++) if (links[k].a === i) { child = links[k].b; break; }
    if (child >= 0) {
      _v0.subVectors(P[child].p, pt.p);
      if (_v0.lengthSq() > 1e-8) {
        _v0.normalize();
        _q0.setFromUnitVectors(restDirs[slot], _v0);
        _q1.copy(_q0).multiply(restQuats[slot]);
        pt.bone.parent.getWorldQuaternion(_q0);
        _q0.invert();
        pt.bone.quaternion.copy(_q0).multiply(_q1);
      }
    }
    if (slot === 'hips') {
      /* translate hips bone to the particle */
      _m0.copy(pt.bone.parent.matrixWorld).invert();
      _v0.copy(pt.p).applyMatrix4(_m0);
      pt.bone.position.copy(_v0);
    }
  }
  model.updateMatrixWorld(true);
}

function drawViz() {
  for (var i = 0; i < links.length; i++) {
    var a = P[links[i].a].p, b = P[links[i].b].p;
    vizLinePos[i * 6] = a.x; vizLinePos[i * 6 + 1] = a.y; vizLinePos[i * 6 + 2] = a.z;
    vizLinePos[i * 6 + 3] = b.x; vizLinePos[i * 6 + 4] = b.y; vizLinePos[i * 6 + 5] = b.z;
  }
  vizLines.geometry.attributes.position.needsUpdate = true;
  for (i = 0; i < jointMeshes.length; i++) jointMeshes[i].position.copy(P[i].p);
  if (fallbackGroup) {
    var limbs = fallbackGroup.userData.limbs;
    for (i = 0; i < links.length; i++) {
      var m = limbs[i], pa = P[links[i].a].p, pb = P[links[i].b].p;
      _v0.addVectors(pa, pb).multiplyScalar(0.5);
      m.position.copy(_v0);
      _v1.subVectors(pb, pa);
      var len = _v1.length() || 1e-6;
      m.scale.set(1, len, 1);
      m.quaternion.setFromUnitVectors(_v0.set(0, 1, 0), _v1.multiplyScalar(1 / len));
    }
  }
}

var lab = {
  title: 'Ragdoll',
  hint: '<b>Drag a blue joint</b> to throw the body · <b>Drop</b> resets · empty space orbits.',

  enter: function (ctx) {
    _THREE = ctx.THREE; _ctx = ctx;
    temps(_THREE);
    model = ctx.model;
    P = []; links = []; slotOf = {}; elapsed = 0; dragIdx = -1;
    var ok = model ? buildFromModel(_THREE, ctx) : false;
    hasBones = ok;
    if (!ok) buildFallback(_THREE, ctx);
    else if (model) ctx.toast('Ragdoll: ' + P.length + ' bones mapped');
    buildViz(_THREE, ctx);
    drop();
    if (model) { ctx.frameObject(model); }
  },

  exit: function () {
    if (_ctx) clearViz(_ctx);
    P = []; links = []; jointMeshes = [];
    dragIdx = -1; params.walk = false;
    _ctx = null; model = null;
  },

  buildControls: function (el) {
    var ui = UI;
    var r = ui.row(el);
    ui.button(r, 'Drop', function () { drop(); });
    ui.button(r, 'Pin hips: off', function (on, b) {
      params.pinHips = on;
      b.textContent = on ? 'Pin hips: on' : 'Pin hips: off';
    }, true);
    ui.button(r, 'Walk: off', function (on, b) {
      params.walk = on;
      b.textContent = on ? 'Walk: on' : 'Walk: off';
    }, true);
    ui.note(el, 'Verlet ragdoll driven from the model\u2019s own skeleton. Blue joints are grabbable.');
  },

  update: function (dt) {
    if (!_ctx || !P.length) return;
    elapsed += dt;
    var sub = dt > 0.025 ? 2 : 1, sdt = dt / sub;
    for (var s = 0; s < sub; s++) step(sdt);
    if (dragIdx >= 0 && dragPlane) {
      P[dragIdx].p.lerp(dragPlane, 0.6);
      P[dragIdx].pp.copy(P[dragIdx].p);
    }
    if (hasBones && model) poseModel();
    drawViz();
  },

  /* claim when pressing a joint sphere */
  onPointerDown: function (e, ndc, raycaster) {
    if (!_ctx || !jointMeshes.length) return false;
    raycaster.setFromCamera(ndc, _ctx.camera);
    /* fatten the ray for fat fingers */
    var hits = raycaster.intersectObjects(jointMeshes);
    if (!hits.length) {
      /* try again with a threshold via closest approach */
      var best = -1, bd = 0.09;
      for (var i = 0; i < jointMeshes.length; i++) {
        var d = raycaster.ray.distanceToPoint(jointMeshes[i].position);
        if (d < bd) { bd = d; best = i; }
      }
      if (best < 0) return false;
      dragIdx = jointMeshes[best].userData.pi;
    } else {
      dragIdx = hits[0].object.userData.pi;
    }
    var n = new _THREE.Vector3();
    _ctx.camera.getWorldDirection(n);
    dragPlane = P[dragIdx].p.clone();
    this._dragPlaneObj = new _THREE.Plane().setFromNormalAndCoplanarPoint(n, dragPlane);
    return true;
  },
  onPointerMove: function (e, ndc, raycaster) {
    if (dragIdx < 0 || !this._dragPlaneObj) return;
    raycaster.setFromCamera(ndc, _ctx.camera);
    if (raycaster.ray.intersectPlane(this._dragPlaneObj, _v0)) dragPlane.copy(_v0);
  },
  onPointerUp: function () { dragIdx = -1; this._dragPlaneObj = null; }
};

Lab.labs.ragdoll = lab;
})();
