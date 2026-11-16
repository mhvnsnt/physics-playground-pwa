/* Physics Playground — LAB: Fluids.
 * Port of the fluid / viscous-material systems of physics-sandbox-playground
 * (WaterDropletSystem, viscous projectiles, surface wetness + splats),
 * reimplemented natively: a 400-particle pool with gravity, floor
 * collision, splash rings and a Water/Slime viscosity toggle.
 * Touch model: ONE finger paints emitters (OrbitControls rotate is off in
 * this lab); TWO fingers still pinch-zoom + pan. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var COUNT = 400;
var pos = null, col = null;          // position + color attributes
var vel = null, life = null;         // sim state
var head = 0;                        // ring allocator
var points = null, geo = null, mat = null;
var mode = 'water';                  // 'water' | 'slime'
var emitting = false;
var emitNdc = { x: 0, y: 0 };
var lastEmit = { x: 0, y: 0, t: 0 };
var rings = [];                      // splash ring pool
var _THREE = null, _ctx = null;
var _v = null, _plane = null;

var WATER = { drag: 0.12, grav: 9.8, size: 0.055, bounce: 0.45, color: [0.25, 0.62, 1.0] };
var SLIME = { drag: 1.6,  grav: 7.5, size: 0.085, bounce: 0.08, color: [0.45, 1.0, 0.35] };
function cfg() { return mode === 'water' ? WATER : SLIME; }

function spawn(x, y, z, vx, vy, vz) {
  var i = head; head = (head + 1) % COUNT;
  var i3 = i * 3;
  pos[i3] = x; pos[i3 + 1] = y; pos[i3 + 2] = z;
  vel[i3] = vx; vel[i3 + 1] = vy; vel[i3 + 2] = vz;
  life[i] = 1;
  var c = cfg().color, shade = 0.55 + Math.random() * 0.45;
  col[i3] = c[0] * shade; col[i3 + 1] = c[1] * shade; col[i3 + 2] = c[2] * shade;
}

function splash(x, z, big) {
  for (var i = 0; i < rings.length; i++) {
    var r = rings[i];
    if (r.life <= 0) {
      r.life = 1;
      r.mesh.position.set(x, 0.015, z);
      r.mesh.scale.setScalar(big ? 1.6 : 1);
      r.mesh.visible = true;
      return;
    }
  }
}

function build(THREE, scene) {
  _v = new THREE.Vector3();
  pos = new Float32Array(COUNT * 3);
  col = new Float32Array(COUNT * 3);
  vel = new Float32Array(COUNT * 3);
  life = new Float32Array(COUNT);
  for (var i = 0; i < COUNT; i++) { pos[i * 3 + 1] = -999; life[i] = 0; }
  geo = new THREE.BufferGeometry();
  var pa = new THREE.BufferAttribute(pos, 3); pa.setUsage(THREE.DynamicDrawUsage);
  var ca = new THREE.BufferAttribute(col, 3); ca.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', pa);
  geo.setAttribute('color', ca);
  mat = new THREE.PointsMaterial({
    size: WATER.size, vertexColors: true, transparent: true, opacity: 0.85,
    blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true
  });
  points = new THREE.Points(geo, mat);
  points.frustumCulled = false;
  scene.add(points);
  /* splash ring pool */
  var rg = new THREE.RingGeometry(0.06, 0.10, 28);
  for (i = 0; i < 14; i++) {
    var m = new THREE.Mesh(rg, new THREE.MeshBasicMaterial({
      color: 0x58a6ff, transparent: true, opacity: 0, depthWrite: false,
      side: THREE.DoubleSide
    }));
    m.rotation.x = -Math.PI / 2;
    m.visible = false;
    scene.add(m);
    rings.push({ mesh: m, life: 0 });
  }
  /* emit plane: z=0 world plane facing camera-ish (we project NDC at fixed depth) */
  _plane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);
}

function emitAt(nx, ny, dt) {
  /* unproject NDC onto z=0 plane */
  var c = cfg();
  _v.set(nx, ny, 0.5).unproject(_ctx.camera);
  var dir = _v.sub(_ctx.camera.position).normalize();
  var t = -_ctx.camera.position.z / dir.z;
  if (!isFinite(t) || t < 0) return;
  var px = _ctx.camera.position.x + dir.x * t;
  var py = _ctx.camera.position.y + dir.y * t;
  /* pointer velocity -> fling */
  var now = performance.now();
  var pvx = 0, pvy = 0;
  if (lastEmit.t) {
    var dms = Math.max(8, now - lastEmit.t) / 1000;
    pvx = (nx - lastEmit.x) / dms * 0.35;
    pvy = (ny - lastEmit.y) / dms * 0.35;
  }
  lastEmit = { x: nx, y: ny, t: now };
  var n = mode === 'water' ? 5 : 3;
  for (var k = 0; k < n; k++) {
    spawn(
      px + (Math.random() - 0.5) * 0.08,
      py + (Math.random() - 0.5) * 0.08,
      (Math.random() - 0.5) * 0.08,
      pvx + (Math.random() - 0.5) * 0.6,
      pvy + (Math.random() - 0.5) * 0.6 - 0.4,
      (Math.random() - 0.5) * 0.6
    );
  }
}

function step(dt) {
  var c = cfg();
  var dragF = Math.max(0, 1 - c.drag * dt);
  for (var i = 0; i < COUNT; i++) {
    if (life[i] <= 0) continue;
    var i3 = i * 3;
    vel[i3 + 1] -= c.grav * dt;
    vel[i3] *= dragF; vel[i3 + 1] *= dragF; vel[i3 + 2] *= dragF;
    pos[i3] += vel[i3] * dt; pos[i3 + 1] += vel[i3 + 1] * dt; pos[i3 + 2] += vel[i3 + 2] * dt;
    life[i] -= dt * 0.12;
    if (pos[i3 + 1] < 0.02) {
      pos[i3 + 1] = 0.02;
      var impact = Math.abs(vel[i3 + 1]);
      if (impact > 1.2 && Math.random() < 0.25) splash(pos[i3], pos[i3 + 2], impact > 3);
      vel[i3 + 1] = -vel[i3 + 1] * c.bounce;
      vel[i3] *= 0.7; vel[i3 + 2] *= 0.7;
      if (Math.abs(vel[i3 + 1]) < 0.15) vel[i3 + 1] = 0;
    }
    /* fade color with life (additive => dark = transparent) */
    var f = Math.min(1, life[i] * 2);
    var cc = c.color;
    col[i3] = cc[0] * f; col[i3 + 1] = cc[1] * f; col[i3 + 2] = cc[2] * f;
    if (life[i] <= 0) pos[i3 + 1] = -999;
  }
  /* splash rings */
  for (i = 0; i < rings.length; i++) {
    var r = rings[i];
    if (r.life <= 0) continue;
    r.life -= dt * 2.2;
    if (r.life <= 0) { r.mesh.visible = false; continue; }
    var s = r.mesh.scale.x + dt * 2.4;
    r.mesh.scale.setScalar(s);
    r.mesh.material.opacity = Math.max(0, r.life) * 0.55;
  }
  geo.attributes.position.needsUpdate = true;
  geo.attributes.color.needsUpdate = true;
}

var lab = {
  title: 'Fluids',
  hint: '<b>Drag with 1 finger</b> to spray · <b>pinch / 2-finger drag</b> still moves the camera · Water flows, Slime gloops.',

  enter: function (ctx) {
    _THREE = ctx.THREE; _ctx = ctx;
    if (!points) build(_THREE, ctx.scene);
    else if (!points.parent) ctx.scene.add(points);
    points.visible = true;
    rings.forEach(function (r) { if (r.mesh.parent !== ctx.scene) ctx.scene.add(r.mesh); });
    mat.size = cfg().size;
    ctx.controls.enableRotate = false;   // one finger paints; two fingers orbit
    ctx.camera.position.set(0, 1.7, 4.6);
    ctx.controls.target.set(0, 1.0, 0);
    ctx.controls.update();
    emitting = false;
  },

  exit: function () {
    if (points) points.visible = false;
    rings.forEach(function (r) { r.life = 0; r.mesh.visible = false; });
    if (_ctx) _ctx.controls.enableRotate = true;
    emitting = false;
    _ctx = null;
  },

  buildControls: function (el) {
    var ui = UI;
    var r = ui.row(el);
    var b = ui.button(r, 'Mode: Water', function (btn) {
      mode = mode === 'water' ? 'slime' : 'water';
      btn.textContent = mode === 'water' ? 'Mode: Water' : 'Mode: Slime';
      if (mat) mat.size = cfg().size;
    });
    ui.button(r, 'Clear', function () {
      for (var i = 0; i < COUNT; i++) { life[i] = 0; pos[i * 3 + 1] = -999; }
    });
    ui.note(el, 'Water: low viscosity, bouncy droplets. Slime: thick, sticky blobs.');
  },

  update: function (dt) {
    if (!points || !points.visible) return;
    if (emitting) emitAt(emitNdc.x, emitNdc.y, dt);
    step(Math.min(dt, 0.033));
  },

  /* Never claim (so two-finger pinch/zoom keeps working with rotate off).
   * lab.js only routes move/up to claiming labs, so we wire our own
   * listeners here — the standard pattern for non-claiming labs. */
  onPointerDown: function (e, ndc) {
    if (!_ctx || e.target !== _ctx.canvas || !e.isPrimary) return false;
    emitting = true;
    emitNdc.x = ndc.x; emitNdc.y = ndc.y;
    lastEmit.t = 0;
    return false;
  }
};

function setEmitFromEvent(e) {
  var r = _ctx.canvas.getBoundingClientRect();
  emitNdc.x = ((e.clientX - r.left) / r.width) * 2 - 1;
  emitNdc.y = -((e.clientY - r.top) / r.height) * 2 + 1;
}
var _baseEnter = lab.enter;
lab.enter = function (ctx) {
  _baseEnter.call(this, ctx);
  var self = this;
  this._mv = function (e) { if (emitting && e.isPrimary) setEmitFromEvent(e); };
  this._up = function () { emitting = false; };
  ctx.canvas.addEventListener('pointermove', this._mv);
  window.addEventListener('pointerup', this._up);
  window.addEventListener('pointercancel', this._up);
};
var _baseExit = lab.exit;
lab.exit = function () {
  if (this._mv && _ctx) _ctx.canvas.removeEventListener('pointermove', this._mv);
  window.removeEventListener('pointerup', this._up);
  window.removeEventListener('pointercancel', this._up);
  this._mv = this._up = null;
  _baseExit.call(this);
};

Lab.labs.fluid = lab;
})();
