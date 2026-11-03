/* Physics Playground — LAB: Funnel Sandbox.
 * Full port of Funnel-and-rod-fully-interactive-physics-biomechanics-simulator-
 * as a SANDBOX (the React original was one locked scene):
 *  - SoftFunnel.tsx: per-vertex mass-spring to rest pose, spring force =
 *    (rest-current) * stiffness * (1-hyperElasticity*0.9) * structuralShield,
 *    velocity *= damping, elastic-plastic yield (rest point lerps toward
 *    current past the plasticity threshold), tearing past tearingThreshold,
 *    volume-preservation outward push scaled by colliding-vertex count,
 *    cylinder collision with zero-clipping push-out + surface-grip friction
 *    coupling + impact audio hook.
 *  - HardCylinder.tsx: draggable rod, gravity fall + floor bounce (-0.4)
 *    with friction (0.8) when released; radius / softness from the store.
 *  - DeformableEnvironment.tsx: SDF floor indentation (CPU port of the
 *    shader smooth-field: indent = (1-d/r)^2 * r * 0.4, max-blended) plus
 *    the aperture ring that dilates with contact.
 *  - physicsStore.ts parameter set, verbatim names/defaults (scale-adapted
 *    thresholds: the React funnel is 6 units tall, this one is 3, so the
 *    plasticity/tearing lengths are halved — see docs/FUNNEL-PORT-MAP.md).
 *  - Fluid matrix: fluidMode + fluidPressure + fluidViscosity drive a
 *    particle pool inside the funnel (store's fluid parameter set).
 * FIXES vs the original: FREE viewport (polar 0..PI, distance 0.5..60,
 * no cameraLocked) and SANDBOX SPAWNING (extra rods, soft spheres,
 * rigid balls, remove-last, clear, gravity slider). Rigid balls are
 * integrated in-lab; wiring them through core/rapier-loader.js was
 * rejected — Rapier bodies need a world owned by the lab lifecycle and
 * the loader is a shared singleton (see docs/BLENDER5-STACK.md #4). */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

/* Top-50 wiring: lil-gui (vendored, MIT) parameter panel for the
 * physicsStore parameter set. Returns false when lil-gui is absent so
 * buildControls falls back to the original Lab.ui sliders. One GUI at a
 * time — rebuilt with the panel, destroyed on exit. */
var funnelGui = null;
function buildLilGuiPanel(el) {
  if (!window.lil || !window.lil.GUI) return false;
  if (funnelGui) { try { funnelGui.destroy(); } catch (e) {} funnelGui = null; }
  var host = document.createElement('div');
  host.className = 'lilgui-host';
  el.appendChild(host);
  var gui = funnelGui = new window.lil.GUI({ container: host, title: 'Funnel physics' });
  var f = gui.addFolder('physicsStore');
  f.add(P, 'stiffness', 0.02, 0.6, 0.01).name('Stiffness');
  f.add(P, 'damping', 0.5, 0.99, 0.01).name('Damping');
  f.add(P, 'plasticityLimit', 0, 1, 0.05).name('Plasticity limit');
  f.add(P, 'volumePreservation', 0, 1, 0.05).name('Volume preservation');
  f.add(P, 'surfaceGrip', 0, 1, 0.05).name('Surface grip');
  f.add(P, 'hyperElasticity', 0, 1, 0.05).name('Hyper-elasticity');
  f.add(P, 'tearingThreshold', 0.4, 2.5, 0.05).name('Tearing threshold');
  var r = gui.addFolder('Rod (HardCylinder)');
  r.add(P, 'cylinderRadius', 0.12, 0.9, 0.02).name('Rod radius').onChange(function (v) {
    rods.forEach(function (rd) { rd.radius = v; var s = v / rd.baseRadius; rd.group.scale.x = s; rd.group.scale.z = s; });
  });
  r.add(P, 'cylinderSoftness', 0, 1, 0.05).name('Rod softness');
  r.add(P, 'gravity', -20, 0, 0.2).name('Gravity');
  var fl = gui.addFolder('Fluid matrix');
  fl.add(P, 'fluidPressure', 0, 1, 0.05).name('Fluid pressure');
  fl.add(P, 'fluidViscosity', 0, 1, 0.05).name('Fluid viscosity');
  return true;
}

/* physicsStore.ts defaults (ported) */
var P = {
  stiffness: 0.15, damping: 0.85, plasticityLimit: 0.5,
  volumePreservation: 0.7, surfaceGrip: 0.8, hyperElasticity: 0.5,
  structuralShield: 0.5, tearingThreshold: 1.25,
  cylinderRadius: 0.35, cylinderSoftness: 0.0, funnelBaseRadius: 0.5,
  fluidMode: 'off', fluidPressure: 0.5, fluidViscosity: 0.3,
  gravity: -9.8, wireframe: false
};
var FUNNEL_H = 3, FUNNEL_Y = 1.55, MARGIN = 0.05;

var _T = null, _ctx = null;
var group = null;               // funnel + aperture + floor disc
var fGeo = null, fMesh = null, fMat = null;
var verts = null;               // {cur,orig,vel:Float32Array(3N), pinned:Uint8, torn:Uint8}
var N = 0;
var rods = [];                  // {group, mesh, vel:Vector3, radius, dragged}
var balls = [];                 // {mesh, vel, r, kind:'rigid'|'soft', squash}
var spawnStack = [];            // {kind, ref} for remove-last
var dragRod = null, dragPlane = null;
var ring = null, disc = null, discBase = null;
var fluid = null;               // {points, pos, vel, head}
var FLUID_N = 300;
var tele = { strain: 0, volChange: 0, contacts: 0, fps: 0, frames: 0, t: 0 };
var teleEl = null;
var savedCam = null;            // viewport limits before the free-viewport fix
var modelCollider = null;       // {center:Vector3, radius} when model stands in
var bruise = 0;                 // hematoma tint 0..1 (set by Autonomic lab hook)

var _v1, _v2;
function temps(T) { if (!_v1) { _v1 = new T.Vector3(); _v2 = new T.Vector3(); } }

/* ---------- soft funnel (SoftFunnel.tsx) ---------- */
function buildFunnel(T, scene) {
  group = new T.Group();
  var geo = new T.CylinderGeometry(P.funnelBaseRadius * 2, P.funnelBaseRadius, FUNNEL_H, 28, 14, true);
  geo.setAttribute('color', new T.BufferAttribute(new Float32Array(geo.attributes.position.count * 3), 3));
  fGeo = geo;
  N = geo.attributes.position.count;
  var pos = geo.attributes.position.array;
  verts = { cur: new Float32Array(pos), orig: new Float32Array(pos), vel: new Float32Array(N * 3), pinned: new Uint8Array(N), torn: new Uint8Array(N) };
  for (var i = 0; i < N; i++) {
    var y = pos[i * 3 + 1];
    if (y >= FUNNEL_H / 2 - 0.01 || y <= -FUNNEL_H / 2 + 0.01) verts.pinned[i] = 1;
  }
  fMat = new T.MeshPhysicalMaterial({ vertexColors: true, side: T.DoubleSide, roughness: 0.2, metalness: 0.1, clearcoat: 0.3, clearcoatRoughness: 0.2 });
  fMesh = new T.Mesh(geo, fMat);
  fMesh.position.y = FUNNEL_Y;
  fMesh.frustumCulled = false;
  group.add(fMesh);
  /* aperture ring (DeformableEnvironment dilation) at the narrow end */
  ring = new T.Mesh(new T.TorusGeometry(P.funnelBaseRadius, 0.045, 10, 40),
    new T.MeshStandardMaterial({ color: 0x00ffcc, roughness: 0.4, metalness: 0.2, emissive: 0x00332a }));
  ring.rotation.x = Math.PI / 2;
  ring.position.y = FUNNEL_Y - FUNNEL_H / 2;
  group.add(ring);
  /* deformable floor disc (CPU port of the SDF shader field) */
  var dg = new T.PlaneGeometry(9, 9, 28, 28);
  discBase = new Float32Array(dg.attributes.position.array);
  disc = new T.Mesh(dg, new T.MeshStandardMaterial({ color: 0x141a24, roughness: 0.9, metalness: 0 }));
  disc.rotation.x = -Math.PI / 2; disc.position.y = 0.01;
  group.add(disc);
  scene.add(group);
  paintFunnel(0);
}

function funnelRadiusAt(localY) { // local y -H/2..H/2 -> radius bottom..top
  var t = (localY + FUNNEL_H / 2) / FUNNEL_H;
  return P.funnelBaseRadius + (P.funnelBaseRadius * 2 - P.funnelBaseRadius) * t;
}

function paintFunnel(strainAvg) {
  var cols = fGeo.attributes.color.array;
  /* base #ff2255 -> stress #00ffcc by tension, torn -> #111111, bruise darkens red channel */
  for (var i = 0; i < N; i++) {
    var s = verts ? Math.min(1, strainOf(i) / (P.tearingThreshold * 0.8)) : 0;
    var r = 1 + (0 - 1) * s, g = 0.13 + (1 - 0.13) * s, b = 0.33 + (0.8 - 0.33) * s;
    if (verts && verts.torn[i]) { r = 0.07; g = 0.07; b = 0.07; }
    if (bruise > 0) { r *= (1 - bruise * 0.45); g *= (1 - bruise * 0.7); b *= (1 - bruise * 0.3); }
    cols[i * 3] = r; cols[i * 3 + 1] = g; cols[i * 3 + 2] = b;
  }
  fGeo.attributes.color.needsUpdate = true;
}
function strainOf(i) {
  var i3 = i * 3;
  var dx = verts.cur[i3] - verts.orig[i3], dy = verts.cur[i3 + 1] - verts.orig[i3 + 1], dz = verts.cur[i3 + 2] - verts.orig[i3 + 2];
  return Math.sqrt(dx * dx + dy * dy + dz * dz);
}

/* sphere/capsule colliders that push funnel vertices out (world space) */
function colliders() {
  var list = [];
  rods.forEach(function (r) { list.push({ c: r.group.position, r: r.radius + MARGIN, capsule: true, half: 1.1, rod: r }); });
  balls.forEach(function (b) { list.push({ c: b.mesh.position, r: b.r + MARGIN, capsule: false }); });
  if (modelCollider) list.push({ c: modelCollider.center, r: modelCollider.radius + MARGIN, capsule: false });
  return list;
}

function stepFunnel(dt) {
  var cols = colliders();
  var dampF = Math.pow(P.damping, dt * 60);
  var activeStiffness = P.stiffness * (1 - P.hyperElasticity * 0.9) * (0.25 + P.structuralShield);
  var plasticThresh = 0.5 + P.plasticityLimit * 1.0;
  /* pass 1: count colliding vertices -> volume expansion force (SoftFunnel) */
  var colliding = 0, i, i3;
  for (i = 0; i < N; i++) {
    if (verts.pinned[i]) continue;
    i3 = i * 3;
    _v1.set(verts.cur[i3], verts.cur[i3 + 1] + FUNNEL_Y, verts.cur[i3 + 2]);
    for (var c = 0; c < cols.length; c++) {
      if (insideCollider(_v1, cols[c])) { colliding++; break; }
    }
  }
  var volForce = colliding > 0 ? colliding * P.volumePreservation * 0.001 * 60 * dt : 0;
  tele.contacts = colliding;
  /* pass 2: forces + collision resolve */
  var strainSum = 0;
  for (i = 0; i < N; i++) {
    if (verts.pinned[i]) continue;
    i3 = i * 3;
    if (volForce > 0) {
      var dc = Math.sqrt(verts.cur[i3] * verts.cur[i3] + verts.cur[i3 + 2] * verts.cur[i3 + 2]) || 1;
      verts.vel[i3] += (verts.cur[i3] / dc) * volForce;
      verts.vel[i3 + 2] += (verts.cur[i3 + 2] / dc) * volForce;
    }
    var sx = verts.orig[i3] - verts.cur[i3], sy = verts.orig[i3 + 1] - verts.cur[i3 + 1], sz = verts.orig[i3 + 2] - verts.cur[i3 + 2];
    var stretch = Math.sqrt(sx * sx + sy * sy + sz * sz);
    strainSum += stretch;
    if (stretch > P.tearingThreshold) {
      if (!verts.torn[i]) { verts.torn[i] = 1; if (window.__funnelAudio) window.__funnelAudio(0.6); }
      verts.vel[i3 + 1] += P.gravity * dt; // gravity overtakes torn bits
    } else if (stretch > plasticThresh) {
      var yAmt = (stretch - plasticThresh) * 0.05;
      verts.orig[i3] += sx * yAmt; verts.orig[i3 + 1] += sy * yAmt; verts.orig[i3 + 2] += sz * yAmt;
      sx = verts.orig[i3] - verts.cur[i3]; sy = verts.orig[i3 + 1] - verts.cur[i3 + 1]; sz = verts.orig[i3 + 2] - verts.cur[i3 + 2];
    }
    verts.vel[i3] = (verts.vel[i3] + sx * activeStiffness) * dampF;
    verts.vel[i3 + 1] = (verts.vel[i3 + 1] + sy * activeStiffness) * dampF;
    verts.vel[i3 + 2] = (verts.vel[i3 + 2] + sz * activeStiffness) * dampF;
    /* velocity is a per-60Hz-frame displacement in the original; scale by dt*60 */
    verts.cur[i3] += verts.vel[i3] * dt * 60;
    verts.cur[i3 + 1] += verts.vel[i3 + 1] * dt * 60;
    verts.cur[i3 + 2] += verts.vel[i3 + 2] * dt * 60;
    /* collision resolve in world space */
    _v1.set(verts.cur[i3], verts.cur[i3 + 1] + FUNNEL_Y, verts.cur[i3 + 2]);
    for (c = 0; c < cols.length; c++) {
      var col = cols[c];
      if (!insideCollider(_v1, col)) continue;
      pushOut(_v1, col);
      /* surface grip: velocity damped by (1-grip), micro-velocity along normal */
      var gd = Math.max(0.01, 1 - P.surfaceGrip);
      verts.vel[i3] *= gd; verts.vel[i3 + 1] *= gd; verts.vel[i3 + 2] *= gd;
      _v2.copy(_v1).sub(col.c); _v2.y = col.capsule ? 0 : _v2.y; _v2.normalize();
      var ov = 0.02;
      verts.vel[i3] += _v2.x * ov * P.surfaceGrip; verts.vel[i3 + 1] += _v2.y * ov * P.surfaceGrip; verts.vel[i3 + 2] += _v2.z * ov * P.surfaceGrip;
      if (col.rod && P.cylinderSoftness > 0) { // soft rod recoils instead of fully pushing
        col.rod.vel.x -= _v2.x * P.cylinderSoftness * 0.6;
        col.rod.vel.z -= _v2.z * P.cylinderSoftness * 0.6;
      }
      if (window.__funnelAudio && Math.random() < 0.05) window.__funnelAudio(0.2 + P.surfaceGrip * 0.3);
    }
    verts.cur[i3] = _v1.x; verts.cur[i3 + 1] = _v1.y - FUNNEL_Y; verts.cur[i3 + 2] = _v1.z;
  }
  tele.strain = N ? strainSum / N : 0;
  /* aperture ring dilates with contact (DeformableEnvironment) */
  var dil = 1 + Math.min(0.9, colliding / Math.max(1, N) * 6);
  ring.scale.set(dil, dil, 1);
  /* volume change estimate: mean radial displacement vs rest */
  var rad = 0;
  for (i = 0; i < N; i += 7) {
    i3 = i * 3;
    rad += Math.sqrt(verts.cur[i3] * verts.cur[i3] + verts.cur[i3 + 2] * verts.cur[i3 + 2]) - Math.sqrt(verts.orig[i3] * verts.orig[i3] + verts.orig[i3 + 2] * verts.orig[i3 + 2]);
  }
  tele.volChange = rad / Math.ceil(N / 7);
  /* write back + floor-disc SDF indent under low rods */
  var pa = fGeo.attributes.position.array;
  pa.set(verts.cur);
  fGeo.attributes.position.needsUpdate = true;
  fGeo.computeVertexNormals();
  paintFunnel();
  updateDisc();
}
function insideCollider(p, col) {
  var dx = p.x - col.c.x, dz = p.z - col.c.z;
  if (col.capsule) {
    if (Math.abs(p.y - col.c.y) > col.half + col.r) return false;
    var d2 = dx * dx + dz * dz;
    return d2 < col.r * col.r;
  }
  var dy = p.y - col.c.y;
  return dx * dx + dy * dy + dz * dz < col.r * col.r;
}
function pushOut(p, col) {
  var dx = p.x - col.c.x, dz = p.z - col.c.z;
  if (col.capsule) {
    var d = Math.sqrt(dx * dx + dz * dz) || 1e-5;
    p.x = col.c.x + dx / d * col.r; p.z = col.c.z + dz / d * col.r;
    return;
  }
  _v2.set(dx, p.y - col.c.y, dz);
  var l = _v2.length() || 1e-5;
  p.copy(col.c).addScaledVector(_v2, col.r / l);
}
function updateDisc() {
  if (!disc) return;
  var pa = disc.geometry.attributes.position.array;
  for (var i = 0; i < pa.length; i += 3) {
    var lx = discBase[i], ly = discBase[i + 1]; // plane local x,y -> world x,-z after rotation
    var wx = lx, wz = -ly, indent = 0;
    for (var c = 0; c < rods.length; c++) {
      var rp = rods[c].group.position;
      if (rp.y > 2.2) continue;
      var r = rods[c].radius * 3;
      var d = Math.sqrt((wx - rp.x) * (wx - rp.x) + (wz - rp.z) * (wz - rp.z));
      if (d < r) indent = Math.max(indent, Math.pow(1 - d / r, 2) * r * 0.4);
    }
    pa[i + 2] = -indent; // plane local +z is world up before rotation sign
  }
  disc.geometry.attributes.position.needsUpdate = true;
}

/* ---------- rods (HardCylinder.tsx) ---------- */
function spawnRod(x, z) {
  var T = _T;
  var g = new T.Group();
  var mesh = new T.Mesh(new T.CylinderGeometry(P.cylinderRadius, P.cylinderRadius, 2.2, 24),
    new T.MeshStandardMaterial({ color: 0x333a44, metalness: 0.8, roughness: 0.2 }));
  g.add(mesh);
  [-1.1, 1.1].forEach(function (yy) {
    var cap = new T.Mesh(new T.SphereGeometry(P.cylinderRadius, 20, 12),
      new T.MeshStandardMaterial({ color: 0x22262c, metalness: 0.9, roughness: 0.1 }));
    cap.position.y = yy; g.add(cap);
  });
  g.position.set(x || 0, 3.2, z || 0);
  g.userData.isCylinder = true;
  _ctx.scene.add(g);
  var rod = { group: g, mesh: mesh, vel: new T.Vector3(), radius: P.cylinderRadius, baseRadius: P.cylinderRadius, dragged: false };
  rods.push(rod); spawnStack.push({ kind: 'rod', ref: rod });
  return rod;
}
function stepRods(dt) {
  rods.forEach(function (r) {
    if (r.dragged) return;
    r.vel.y += P.gravity * dt;
    r.group.position.addScaledVector(r.vel, dt);
    var floor = 1.12;
    if (r.group.position.y < floor) {
      r.group.position.y = floor;
      r.vel.y *= -0.4; r.vel.x *= 0.8; r.vel.z *= 0.8;
    }
    if (Math.abs(r.group.position.x) > 5.5) { r.group.position.x = Math.sign(r.group.position.x) * 5.5; r.vel.x *= -0.4; }
    if (Math.abs(r.group.position.z) > 5.5) { r.group.position.z = Math.sign(r.group.position.z) * 5.5; r.vel.z *= -0.4; }
  });
}

/* ---------- spawned balls / soft spheres ---------- */
function spawnBall(kind, x, z) {
  var T = _T;
  var r = kind === 'soft' ? 0.34 : 0.26;
  var mesh = new T.Mesh(new T.SphereGeometry(r, 20, 14),
    new T.MeshStandardMaterial({ color: kind === 'soft' ? 0x3ec6ff : 0xffb020, roughness: kind === 'soft' ? 0.35 : 0.5, metalness: 0.05 }));
  mesh.position.set(x || (Math.random() - 0.5) * 2, 3.4, z || (Math.random() - 0.5) * 2);
  _ctx.scene.add(mesh);
  var b = { mesh: mesh, vel: new T.Vector3(), r: r, kind: kind };
  balls.push(b); spawnStack.push({ kind: 'ball', ref: b });
  return b;
}
function stepBalls(dt) {
  balls.forEach(function (b) {
    b.vel.y += P.gravity * dt;
    b.mesh.position.addScaledVector(b.vel, dt);
    var p = b.mesh.position;
    if (p.y < b.r) { p.y = b.r; b.vel.y *= b.kind === 'soft' ? -0.25 : -0.45; b.vel.x *= 0.85; b.vel.z *= 0.85; }
    /* funnel wall: keep inside/outside consistent — push toward axis if above rim and inside radius */
    var ly = p.y - FUNNEL_Y;
    if (ly > -FUNNEL_H / 2 && ly < FUNNEL_H / 2) {
      var fr = funnelRadiusAt(ly);
      var d = Math.sqrt(p.x * p.x + p.z * p.z);
      if (d + b.r > fr && d < fr + 0.6) { // resting against inner wall
        var push = (fr - (d + b.r)) ;
        if (d > 1e-4) { p.x += p.x / d * push; p.z += p.z / d * push; }
        b.vel.x *= 0.9; b.vel.z *= 0.9;
      }
    }
    if (Math.abs(p.x) > 5.8) { p.x = Math.sign(p.x) * 5.8; b.vel.x *= -0.5; }
    if (Math.abs(p.z) > 5.8) { p.z = Math.sign(p.z) * 5.8; b.vel.z *= -0.5; }
    if (b.kind === 'soft') { // squash on speed (volumetric-bulge style scale)
      var s = 1 + Math.min(0.35, Math.abs(b.vel.y) * 0.04);
      b.mesh.scale.set(2 - s > 0 ? 1 / Math.sqrt(s) : 1, 1 / s, 1 / Math.sqrt(s));
    }
  });
}
function removeRef(item) {
  var arr = item.kind === 'rod' ? rods : balls;
  var idx = arr.indexOf(item.ref);
  if (idx >= 0) arr.splice(idx, 1);
  var obj = item.kind === 'rod' ? item.ref.group : item.ref.mesh;
  if (obj.parent) obj.parent.remove(obj);
}
function clearSpawned() { while (spawnStack.length) removeRef(spawnStack.pop()); }

/* ---------- fluid matrix particles ---------- */
function buildFluid(T, scene) {
  var pos = new Float32Array(FLUID_N * 3), vel = new Float32Array(FLUID_N * 3);
  for (var i = 0; i < FLUID_N; i++) pos[i * 3 + 1] = -50;
  var geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.BufferAttribute(pos, 3));
  var pts = new T.Points(geo, new T.PointsMaterial({ color: 0x6fd8ff, size: 0.07, transparent: true, opacity: 0.85 }));
  pts.frustumCulled = false;
  scene.add(pts);
  fluid = { points: pts, pos: pos, vel: vel, head: 0 };
}
function stepFluid(dt) {
  if (!fluid) return;
  var on = P.fluidMode !== 'off';
  fluid.points.visible = on;
  if (!on) return;
  var visc = P.fluidMode === 'viscous' ? Math.max(P.fluidViscosity, 0.6) : P.fluidViscosity;
  var drag = 1 - visc * 0.9 * dt * 8;
  var emit = Math.round(P.fluidPressure * 6);
  for (var e = 0; e < emit; e++) {
    var i3 = fluid.head * 3; fluid.head = (fluid.head + 1) % FLUID_N;
    fluid.pos[i3] = (Math.random() - 0.5) * 0.3; fluid.pos[i3 + 1] = FUNNEL_Y + FUNNEL_H / 2 + 0.4; fluid.pos[i3 + 2] = (Math.random() - 0.5) * 0.3;
    fluid.vel[i3] = 0; fluid.vel[i3 + 1] = -0.5 - P.fluidPressure; fluid.vel[i3 + 2] = 0;
  }
  for (var i = 0; i < FLUID_N; i++) {
    var j = i * 3;
    if (fluid.pos[j + 1] < -10) continue;
    fluid.vel[j] *= drag; fluid.vel[j + 2] *= drag;
    fluid.vel[j + 1] += P.gravity * dt * (1 - visc * 0.5);
    fluid.pos[j] += fluid.vel[j] * dt; fluid.pos[j + 1] += fluid.vel[j + 1] * dt; fluid.pos[j + 2] += fluid.vel[j + 2] * dt;
    var ly = fluid.pos[j + 1] - FUNNEL_Y;
    if (ly > -FUNNEL_H / 2 && ly < FUNNEL_H / 2) { // stay inside funnel wall
      var fr = funnelRadiusAt(ly) - 0.06;
      var d = Math.sqrt(fluid.pos[j] * fluid.pos[j] + fluid.pos[j + 2] * fluid.pos[j + 2]);
      if (d > fr && d > 1e-4) { fluid.pos[j] *= fr / d; fluid.pos[j + 2] *= fr / d; }
    }
    if (fluid.pos[j + 1] < 0.06) { fluid.pos[j + 1] = 0.06; fluid.vel[j + 1] = 0; fluid.vel[j] *= 0.9; fluid.vel[j + 2] *= 0.9; }
  }
  fluid.points.geometry.attributes.position.needsUpdate = true;
  fluid.points.material.color.set(P.fluidMode === 'viscous' ? 0x7dff5a : 0x6fd8ff);
}

function resetFunnel() {
  verts.cur.set(verts.orig); // note: orig may have plastically yielded; rebuild rest below
  buildRest();
  verts.vel.fill(0); verts.torn.fill(0);
}
function buildRest() {
  var pos = fGeo.attributes.position.array; // current attr == cur; rest is the pristine cylinder
  var fresh = new _T.CylinderGeometry(P.funnelBaseRadius * 2, P.funnelBaseRadius, FUNNEL_H, 28, 14, true);
  verts.orig.set(fresh.attributes.position.array);
  verts.cur.set(verts.orig);
  pos.set(verts.orig);
  fresh.dispose();
  fGeo.attributes.position.needsUpdate = true;
}

var lab = {
  title: 'Funnel Sandbox',
  hint: '<b>Drag a rod</b> through the funnel · <b>drag</b> empty space to orbit — <b>free camera</b>: top-down, underneath, close-up all allowed · spawn rods, spheres and balls from the panel.',

  enter: function (ctx) {
    _T = ctx.THREE; _ctx = ctx; temps(_T);
    /* FREE VIEWPORT FIX: lift every clamp the React original imposed */
    savedCam = { min: ctx.controls.minPolarAngle, max: ctx.controls.maxPolarAngle, minD: ctx.controls.minDistance, maxD: ctx.controls.maxDistance, fov: ctx.camera.fov };
    ctx.controls.minPolarAngle = 0;
    ctx.controls.maxPolarAngle = Math.PI;
    ctx.controls.minDistance = 0.5;
    ctx.controls.maxDistance = 60;
    ctx.camera.position.set(2.6, 2.4, 3.6);
    ctx.controls.target.set(0, 1.4, 0);
    ctx.controls.update();
    if (!group) { buildFunnel(_T, ctx.scene); buildFluid(_T, ctx.scene); }
    else { if (!group.parent) ctx.scene.add(group); if (fluid && !fluid.points.parent) ctx.scene.add(fluid.points); resetFunnel(); }
    group.visible = true;
    if (fluid) fluid.points.visible = P.fluidMode !== 'off';
    if (!rods.length) spawnRod(0, 0);
    if (ctx.model) ctx.model.visible = false; // stand-in is opt-in via the panel button
  },

  exit: function (ctx) {
    if (savedCam && ctx) {
      ctx.controls.minPolarAngle = savedCam.min; ctx.controls.maxPolarAngle = savedCam.max;
      ctx.controls.minDistance = savedCam.minD; ctx.controls.maxDistance = savedCam.maxD;
    }
    if (group) group.visible = false;
    if (fluid) fluid.points.visible = false;
    clearSpawned();
    if (funnelGui) { try { funnelGui.destroy(); } catch (e) {} funnelGui = null; }
    dragRod = null; modelCollider = null;
    if (ctx && ctx.model) ctx.model.visible = false;
    _ctx = null;
  },

  buildControls: function (el, ctx) {
    if (!buildLilGuiPanel(el)) {
    UI.note(el, 'Funnel physics — physicsStore.ts parameters, live:');
    UI.slider(el, 'Stiffness', 0.02, 0.6, 0.01, P.stiffness, function (v) { P.stiffness = v; });
    UI.slider(el, 'Damping', 0.5, 0.99, 0.01, P.damping, function (v) { P.damping = v; });
    UI.slider(el, 'Plasticity limit', 0, 1, 0.05, P.plasticityLimit, function (v) { P.plasticityLimit = v; });
    UI.slider(el, 'Volume preservation', 0, 1, 0.05, P.volumePreservation, function (v) { P.volumePreservation = v; });
    UI.slider(el, 'Surface grip', 0, 1, 0.05, P.surfaceGrip, function (v) { P.surfaceGrip = v; });
    UI.slider(el, 'Hyper-elasticity', 0, 1, 0.05, P.hyperElasticity, function (v) { P.hyperElasticity = v; });
    UI.slider(el, 'Tearing threshold', 0.4, 2.5, 0.05, P.tearingThreshold, function (v) { P.tearingThreshold = v; });
    UI.note(el, 'Rod (HardCylinder):');
    UI.slider(el, 'Rod radius', 0.12, 0.9, 0.02, P.cylinderRadius, function (v) {
      P.cylinderRadius = v;
      rods.forEach(function (r) { r.radius = v; var s = v / r.baseRadius; r.group.scale.x = s; r.group.scale.z = s; });
    });
    UI.slider(el, 'Rod softness', 0, 1, 0.05, P.cylinderSoftness, function (v) { P.cylinderSoftness = v; });
    UI.slider(el, 'Gravity', -20, 0, 0.2, P.gravity, function (v) { P.gravity = v; });
    } /* end lil-gui fallback (physics + rod sliders) */
    UI.note(el, 'Fluid matrix:');
    var fr = UI.row(el, 'chip-row');
    [['off', 'Off'], ['flow', 'Flow'], ['viscous', 'Viscous']].forEach(function (m) {
      UI.chip(fr, m[1], P.fluidMode === m[0], function (on, b) {
        if (on) { P.fluidMode = m[0]; Array.prototype.forEach.call(fr.children, function (c) { c.classList.toggle('is-active', c === b); }); }
      });
    });
    if (!funnelGui) {
    UI.slider(el, 'Fluid pressure', 0, 1, 0.05, P.fluidPressure, function (v) { P.fluidPressure = v; });
    UI.slider(el, 'Fluid viscosity', 0, 1, 0.05, P.fluidViscosity, function (v) { P.fluidViscosity = v; });
    } /* end lil-gui fallback (fluid sliders) */
    UI.note(el, 'Sandbox spawning:');
    var r1 = UI.row(el);
    UI.button(r1, '+ Rod', function () { spawnRod((Math.random() - 0.5) * 2.5, (Math.random() - 0.5) * 2.5); ctx.toast(rods.length + ' rods'); });
    UI.button(r1, '+ Soft sphere', function () { spawnBall('soft'); });
    UI.button(r1, '+ Rigid ball', function () { spawnBall('rigid'); });
    var r2 = UI.row(el);
    UI.button(r2, 'Remove last', function () { var it = spawnStack.pop(); if (it) removeRef(it); });
    UI.button(r2, 'Clear spawned', function () { clearSpawned(); if (!rods.length) spawnRod(0, 0); });
    UI.button(r2, 'Reset funnel', function () { resetFunnel(); });
    UI.button(el, 'Wireframe', function (on) { P.wireframe = on; if (fMat) fMat.wireframe = on; }, true);
    if (ctx.model) {
      UI.button(el, 'Model as funnel collider', function (on) {
        if (!on) { modelCollider = null; ctx.model.visible = false; return; }
        ctx.model.visible = true;
        var box = Lab.boxOf(ctx.model);
        var size = box.getSize(new _T.Vector3());
        var center = box.getCenter(new _T.Vector3());
        ctx.model.position.x -= center.x; ctx.model.position.z -= center.z;
        modelCollider = { center: new _T.Vector3(0, center.y, 0), radius: Math.max(size.x, size.z) * 0.32 };
        ctx.toast('Model standing in as collider (r=' + modelCollider.radius.toFixed(2) + ')');
      }, true);
    } else {
      UI.note(el, 'No model loaded — pick a model in the Lab tab and the funnel can use it as a collider stand-in.');
    }
    teleEl = document.createElement('p');
    teleEl.className = 'lab-note'; teleEl.style.fontFamily = 'monospace';
    el.appendChild(teleEl);
  },

  update: function (dt) {
    if (!group || !group.visible || !_ctx) return;
    var sub = dt > 0.025 ? 2 : 1, sdt = Math.min(dt, 0.05) / sub;
    for (var s = 0; s < sub; s++) { stepRods(sdt); stepBalls(sdt); stepFunnel(sdt); stepFluid(sdt); }
    tele.frames++; tele.t += dt;
    if (tele.t > 0.5) { tele.fps = Math.round(tele.frames / tele.t); tele.frames = 0; tele.t = 0; }
    if (teleEl) teleEl.textContent = 'strain ' + tele.strain.toFixed(3) + ' · vol Δ ' + tele.volChange.toFixed(3) + ' · contacts ' + tele.contacts + ' · rods ' + rods.length + ' · balls ' + balls.length + ' · ' + tele.fps + ' fps';
  },

  onPointerDown: function (e, ndc, raycaster) {
    raycaster.setFromCamera(ndc, _ctx.camera);
    var meshes = [];
    rods.forEach(function (r) { r.group.traverse(function (o) { if (o.isMesh) { o.userData.rodRef = r; meshes.push(o); } }); });
    var hits = raycaster.intersectObjects(meshes, false);
    if (!hits.length) return false;
    dragRod = hits[0].object.userData.rodRef;
    dragRod.dragged = true; dragRod.vel.set(0, 0, 0);
    _v1.set(0, 0, -1).applyQuaternion(_ctx.camera.quaternion);
    dragPlane = new _T.Plane().setFromNormalAndCoplanarPoint(_v1, dragRod.group.position);
    return true;
  },
  onPointerMove: function (e, ndc, raycaster) {
    if (!dragRod || !dragPlane) return;
    raycaster.setFromCamera(ndc, _ctx.camera);
    if (raycaster.ray.intersectPlane(dragPlane, _v1)) {
      dragRod.group.position.x = Math.max(-5.5, Math.min(5.5, _v1.x));
      dragRod.group.position.y = Math.max(1.12, Math.min(5.2, _v1.y));
      dragRod.group.position.z = Math.max(-5.5, Math.min(5.5, _v1.z));
    }
  },
  onPointerUp: function () { if (dragRod) { dragRod.dragged = false; dragRod = null; } }
};

lab._state = function () {
  return { n: N, rods: rods.length, balls: balls.length, strain: tele.strain, contacts: tele.contacts,
    params: JSON.parse(JSON.stringify(P)), finite: verts ? Array.prototype.every.call(verts.cur, isFinite) : false };
};
/* shared hooks for the Autonomic lab (bruise tint + impact audio) */
Lab.funnel = {
  setBruise: function (v) { bruise = Math.max(0, Math.min(1, v)); },
  getParams: function () { return P; },
  telemetry: function () { return tele; }
};
Lab.labs.funnel = lab;
})();

