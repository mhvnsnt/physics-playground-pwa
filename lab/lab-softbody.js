/* Physics Playground — LAB: Soft Body.
 * Port of the XPBD deformable-mesh engine of physics-sandbox-playground
 * (distance / bending / volume constraints) and the mass-spring soft-body
 * of the funnel-and-rod sim, reimplemented natively: an icosahedron blob
 * simulated with verlet points + distance constraints + a volume-
 * preservation (pressure) term. Per-vertex strain drives a blue->magenta
 * stress color ramp. Poke it, drag it, watch it jiggle. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var params = { stiffness: 12, damping: 0.12, pressure: 0.8, engine: window.XPBD ? 'xpbd' : 'verlet' };
/* XPBD engine (lab/core/xpbd.js): shares the edge list, own state arrays. */
var xb = null, xs = null, xStiff = -1;
var N = 0;                    // welded vertex count
var pos = null, prev = null, base = null;   // Float32Array(3N)
var edges = null, edgeRest = null;          // Int32Array(2E), Float32Array(E)
var incident = null;          // Array(N) of edge indices
var restVol = 1;
var mesh = null, geo = null, colorAttr = null;
var grabbed = -1;
var grabPlane = null, grabOffset = null;
var groundY = 0.0;
var _THREE = null, _ctx = null;

/* preallocated temps */
var _a, _b, _c, _n;
function temps(THREE) {
  if (!_a) { _a = new THREE.Vector3(); _b = new THREE.Vector3(); _c = new THREE.Vector3(); _n = new THREE.Vector3(); }
}

/* weld a non-indexed geometry by position hash -> indexed */
function weld(THREE, geometry) {
  var p = geometry.attributes.position.array;
  var map = {}, idx = [], verts = [];
  var nv = 0, i, key;
  var ix = new Uint32Array(p.length / 3);
  for (i = 0; i < p.length; i += 3) {
    key = p[i].toFixed(4) + ',' + p[i + 1].toFixed(4) + ',' + p[i + 2].toFixed(4);
    if (map[key] === undefined) {
      map[key] = nv++;
      verts.push(p[i], p[i + 1], p[i + 2]);
    }
    ix[i / 3] = map[key];
  }
  /* unique edges from triangles */
  var eset = {}, epairs = [];
  for (i = 0; i < ix.length; i += 3) {
    for (var k = 0; k < 3; k++) {
      var a = ix[i + k], b = ix[i + (k + 1) % 3];
      var kk = a < b ? a * 100000 + b : b * 100000 + a;
      if (!eset[kk]) { eset[kk] = 1; epairs.push(a, b); }
    }
  }
  return { positions: new Float32Array(verts), index: ix, edges: epairs, count: nv };
}

function buildBlob(THREE, scene) {
  temps(THREE);
  var src = new THREE.IcosahedronGeometry(0.55, 5);
  var w = weld(THREE, src);
  src.dispose();
  N = w.count;
  pos = new Float32Array(w.positions);
  prev = new Float32Array(w.positions);
  base = new Float32Array(w.positions);
  var E = w.edges.length / 2;
  edges = new Int32Array(w.edges);
  edgeRest = new Float32Array(E);
  incident = new Array(N);
  for (var i = 0; i < N; i++) incident[i] = [];
  for (i = 0; i < E; i++) {
    var a = edges[i * 2], b = edges[i * 2 + 1];
    var dx = pos[a * 3] - pos[b * 3], dy = pos[a * 3 + 1] - pos[b * 3 + 1], dz = pos[a * 3 + 2] - pos[b * 3 + 2];
    edgeRest[i] = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-6;
    incident[a].push(i); incident[b].push(i);
  }
  geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  var cols = new Float32Array(N * 3);
  colorAttr = new THREE.BufferAttribute(cols, 3);
  colorAttr.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('color', colorAttr);
  geo.setIndex(new THREE.BufferAttribute(new Uint32Array(w.index), 1));
  geo.computeVertexNormals();
  restVol = volume();   /* needs geo.index: was computed before geo existed (threw on first entry) */
  var mat = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: 0.35, metalness: 0.05
  });
  mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0, 0.85, 0);
  mesh.frustumCulled = false;
  scene.add(mesh);
  paintStrain();
}

function volume() {
  /* divergence theorem over triangles (object space, origin-independent enough for demo) */
  var idx = geo.index.array, v = 0;
  for (var t = 0; t < idx.length; t += 3) {
    var ax = pos[idx[t] * 3], ay = pos[idx[t] * 3 + 1], az = pos[idx[t] * 3 + 2];
    var bx = pos[idx[t + 1] * 3], by = pos[idx[t + 1] * 3 + 1], bz = pos[idx[t + 1] * 3 + 2];
    var cx = pos[idx[t + 2] * 3], cy = pos[idx[t + 2] * 3 + 1], cz = pos[idx[t + 2] * 3 + 2];
    v += ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx);
  }
  return Math.abs(v / 6);
}

/* strain -> color ramp: blue (rest) -> cyan -> green -> yellow -> magenta (max) */
var RAMP = [
  [0.10, 0.25, 1.00], [0.10, 0.85, 1.00], [0.15, 0.95, 0.45],
  [1.00, 0.85, 0.20], [1.00, 0.18, 0.84]
];
function paintStrain() {
  var cols = colorAttr.array;
  for (var i = 0; i < N; i++) {
    var list = incident[i], s = 0;
    for (var k = 0; k < list.length; k++) {
      var e = list[k];
      var a = edges[e * 2] * 3, b = edges[e * 2 + 1] * 3;
      var dx = pos[a] - pos[b], dy = pos[a + 1] - pos[b + 1], dz = pos[a + 2] - pos[b + 2];
      var l = Math.sqrt(dx * dx + dy * dy + dz * dz);
      s += Math.abs(l - edgeRest[e]) / edgeRest[e];
    }
    s = list.length ? s / list.length : 0;
    var t = Math.min(s * 6, 1) * (RAMP.length - 1);
    var i0 = Math.floor(t), f = t - i0, i1 = Math.min(i0 + 1, RAMP.length - 1);
    cols[i * 3] = RAMP[i0][0] + (RAMP[i1][0] - RAMP[i0][0]) * f;
    cols[i * 3 + 1] = RAMP[i0][1] + (RAMP[i1][1] - RAMP[i0][1]) * f;
    cols[i * 3 + 2] = RAMP[i0][2] + (RAMP[i1][2] - RAMP[i0][2]) * f;
  }
  colorAttr.needsUpdate = true;
}

function step(dt) {
  var dampF = 1 - params.damping;
  var g = -9.8 * dt * dt;
  var i, i3;
  for (i = 0; i < N; i++) {
    if (i === grabbed) continue;
    i3 = i * 3;
    var vx = (pos[i3] - prev[i3]) * dampF;
    var vy = (pos[i3 + 1] - prev[i3 + 1]) * dampF;
    var vz = (pos[i3 + 2] - prev[i3 + 2]) * dampF;
    prev[i3] = pos[i3]; prev[i3 + 1] = pos[i3 + 1]; prev[i3 + 2] = pos[i3 + 2];
    pos[i3] += vx; pos[i3 + 1] += vy + g; pos[i3 + 2] += vz;
  }
  var iters = Math.max(1, Math.round(params.stiffness));
  var E = edgeRest.length;
  for (var it = 0; it < iters; it++) {
    for (i = 0; i < E; i++) {
      var a = edges[i * 2], b = edges[i * 2 + 1];
      var a3 = a * 3, b3 = b * 3;
      var dx = pos[b3] - pos[a3], dy = pos[b3 + 1] - pos[a3 + 1], dz = pos[b3 + 2] - pos[a3 + 2];
      var d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9;
      var diff = (d - edgeRest[i]) / d;
      var wa = (a === grabbed) ? 0 : 0.5, wb = (b === grabbed) ? 0 : 0.5;
      var ws = wa + wb;
      if (ws === 0) continue;
      wa /= ws; wb /= ws;
      pos[a3] += dx * diff * wa; pos[a3 + 1] += dy * diff * wa; pos[a3 + 2] += dz * diff * wa;
      pos[b3] -= dx * diff * wb; pos[b3 + 1] -= dy * diff * wb; pos[b3 + 2] -= dz * diff * wb;
    }
  }
  /* pressure: volume preservation along vertex normals */
  if (params.pressure > 0.001) {
    var vol = volume();
    var corr = (restVol - vol) / restVol * params.pressure * 0.5;
    var nrm = geo.attributes.normal.array;
    for (i = 0; i < N; i++) {
      i3 = i * 3;
      if (i === grabbed) continue;
      pos[i3] += nrm[i3] * corr; pos[i3 + 1] += nrm[i3 + 1] * corr; pos[i3 + 2] += nrm[i3 + 2] * corr;
    }
  }
  /* grabbed vertex follows the drag plane target */
  if (grabbed >= 0 && grabPlane) {
    i3 = grabbed * 3;
    pos[i3] += (grabPlane.x - pos[i3]) * 0.5;
    pos[i3 + 1] += (grabPlane.y - pos[i3 + 1]) * 0.5;
    pos[i3 + 2] += (grabPlane.z - pos[i3 + 2]) * 0.5;
  }
  /* ground collision (world y; mesh sits at y=0.85) */
  var gy = groundY - mesh.position.y + 0.02;
  for (i = 0; i < N; i++) {
    i3 = i * 3;
    if (pos[i3 + 1] < gy) {
      pos[i3 + 1] = gy;
      /* friction: kill tangential velocity by pulling prev toward pos */
      prev[i3] += (pos[i3] - prev[i3]) * 0.4;
      prev[i3 + 2] += (pos[i3 + 2] - prev[i3 + 2]) * 0.4;
    }
  }
}

function xpbdInit() {
  xb = new XPBD.Body(pos);
  XPBD.addEdges(xb, edges, 0);
  xs = new XPBD.Solver({ substeps: 6 });
  xs.add(xb);
  xStiff = -1;
}
function xpbdStep(dt) {
  if (!xb) xpbdInit();
  if (xStiff !== params.stiffness) {
    /* slider 1..30 -> compliance: soft (1e-3) .. near-rigid (1e-7) */
    var c = Math.pow(10, -3 - 4 * (params.stiffness - 1) / 29);
    for (var k = 0; k < xb.constraints.length; k++) xb.constraints[k].c = c;
    xStiff = params.stiffness;
  }
  xs.damping = params.damping * 0.08;
  xs.ground = groundY - mesh.position.y + 0.02;
  var g3 = grabbed * 3, i, i3;
  if (grabbed >= 0) {
    xb.w[grabbed] = 0;
    xb.x[g3] += (grabPlane.x - xb.x[g3]) * 0.5;
    xb.x[g3 + 1] += (grabPlane.y - xb.x[g3 + 1]) * 0.5;
    xb.x[g3 + 2] += (grabPlane.z - xb.x[g3 + 2]) * 0.5;
  }
  xs.step(dt);
  if (grabbed >= 0) { xb.w[grabbed] = 1; xb.v[g3] = xb.v[g3 + 1] = xb.v[g3 + 2] = 0; }
  pos.set(xb.x);
  if (params.pressure > 0.001) {
    var corr = (restVol - volume()) / restVol * params.pressure * 0.5;
    var nrm = geo.attributes.normal.array;
    for (i = 0; i < N; i++) {
      if (i === grabbed) continue;
      i3 = i * 3;
      pos[i3] += nrm[i3] * corr; pos[i3 + 1] += nrm[i3 + 1] * corr; pos[i3 + 2] += nrm[i3 + 2] * corr;
    }
    xb.x.set(pos);
  }
}
function setEngine(name) {
  if (name === 'xpbd' && !window.XPBD) return;
  if (name === params.engine) return;
  if (name === 'xpbd') { if (!xb) xpbdInit(); xb.x.set(pos); xb.v.fill(0); }
  else prev.set(pos);
  params.engine = name;
}

function reset() {
  pos.set(base); prev.set(base);
  if (xb) { xb.x.set(base); xb.v.fill(0); }
  grabbed = -1;
  paintStrain();
}

var lab = {
  title: 'Soft Body',
  hint: '<b>Drag the blob</b> to poke &amp; stretch it · <b>drag</b> empty space to orbit · color shows strain (blue calm → magenta stressed).',

  enter: function (ctx) {
    if (window.Lab && Lab.currentProfile) lab.applyProfile(Lab.currentProfile);
    _THREE = ctx.THREE; _ctx = ctx;
    temps(_THREE);
    if (!mesh) buildBlob(_THREE, ctx.scene);
    else { reset(); if (!mesh.parent) ctx.scene.add(mesh); }
    mesh.visible = true;
    ctx.camera.position.set(0, 1.5, 3.4);
    ctx.controls.target.set(0, 0.8, 0);
    ctx.controls.update();
  },

  exit: function () {
    if (mesh) mesh.visible = false;
    grabbed = -1;
    _ctx = null;
  },

  buildControls: function (el) {
    var ui = UI;
    ui.slider(el, 'Stiffness', 1, 30, 1, params.stiffness, function (v) { params.stiffness = v; });
    ui.slider(el, 'Damping', 0, 0.5, 0.01, params.damping, function (v) { params.damping = v; });
    ui.slider(el, 'Pressure', 0, 2, 0.05, params.pressure, function (v) { params.pressure = v; });
    if (window.XPBD) {
      var er = ui.row(el, 'chip-row');
      er.setAttribute('role', 'radiogroup');
      var chips = {};
      [['xpbd', 'XPBD solver'], ['verlet', 'Classic verlet']].forEach(function (e) {
        chips[e[0]] = ui.chip(er, e[1], params.engine === e[0], function () {
          setEngine(e[0]);
          Object.keys(chips).forEach(function (k) { chips[k].classList.toggle('is-active', k === params.engine); });
        });
        chips[e[0]].dataset.engine = e[0];
      });
    }
    var r = ui.row(el);
    ui.button(r, 'Poke!', function () {
      for (var i = 0; i < N; i++) {
        var i3 = i * 3;
        prev[i3] -= (Math.random() - 0.5) * 0.09;
        prev[i3 + 1] -= Math.random() * 0.07;
        prev[i3 + 2] -= (Math.random() - 0.5) * 0.09;
        if (xb && params.engine === 'xpbd') {
          xb.v[i3] += (Math.random() - 0.5) * 5;
          xb.v[i3 + 1] += Math.random() * 4;
          xb.v[i3 + 2] += (Math.random() - 0.5) * 5;
        }
      }
    });
    ui.button(r, 'Reset', function () { reset(); });
  },

  update: function (dt) {
    if (!mesh || !mesh.visible) return;
    var sub = dt > 0.025 ? 2 : 1, sdt = dt / sub;
    for (var s = 0; s < sub; s++) { if (params.engine === 'xpbd') xpbdStep(sdt); else step(sdt); }
    _ctx.scene.updateMatrixWorld();
    geo.attributes.position.needsUpdate = true;
    geo.computeVertexNormals();
    paintStrain();
  },

  /* claim the gesture when the pointer goes down on the blob */
  onPointerDown: function (e, ndc, raycaster) {
    if (!mesh || !mesh.visible) return false;
    raycaster.setFromCamera(ndc, _ctx.camera);
    var hits = raycaster.intersectObject(mesh);
    if (!hits.length) return false;
    /* nearest welded vertex of the hit face (face.a/b/c are position indices) */
    var f = hits[0].face;
    var best = -1, bd = 1e9, hp = hits[0].point;
    var vs = [f.a, f.b, f.c];
    for (var k = 0; k < 3; k++) {
      var i3 = vs[k] * 3;
      _a.set(pos[i3], pos[i3 + 1], pos[i3 + 2]).applyMatrix4(mesh.matrixWorld);
      var d = _a.distanceToSquared(hp);
      if (d < bd) { bd = d; best = vs[k]; }
    }
    grabbed = best;
    /* drag plane: through grab point, facing camera */
    grabPlane = hits[0].point.clone();
    _a.set(0, 0, -1).applyQuaternion(_ctx.camera.quaternion);
    this._plane = new _THREE.Plane().setFromNormalAndCoplanarPoint(_a, grabPlane);
    grabOffset = new _THREE.Vector3().copy(grabPlane);
    return true;
  },
  onPointerMove: function (e, ndc, raycaster) {
    if (grabbed < 0 || !this._plane) return;
    raycaster.setFromCamera(ndc, _ctx.camera);
    if (raycaster.ray.intersectPlane(this._plane, _a)) {
      /* to object space */
      _b.copy(_a).applyMatrix4(_c.copy(mesh.matrixWorld).invert());
      grabPlane.copy(_b);
    }
  },
  onPointerUp: function () { grabbed = -1; this._plane = null; }
};

lab._state = function () { return { engine: params.engine, y: pos ? pos[1] : 0, n: N, finite: pos ? Array.prototype.every.call(pos, isFinite) : true }; };
lab.applyProfile = function (p) {
  if (!p || !p.softbody) return;
  var s = p.softbody;
  if (typeof s.stiffness === 'number') params.stiffness = s.stiffness;
  if (typeof s.damping === 'number') params.damping = s.damping;
  if (typeof s.pressure === 'number') params.pressure = s.pressure;
};
Lab.labs.softbody = lab;
})();
