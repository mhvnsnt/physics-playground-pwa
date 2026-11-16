/* Props & Scenes — the intake collection in the Lab.
 * Data comes from content/props.json + content/scenes.json (generated from
 * the model-intake batch2 manifest by tools/build-collection-data.py; the
 * -data.js twins are precached copies of the same JSON). Props spawn as
 * Rapier rigid bodies with a per-class solver profile; fracture props swap
 * to shards past their breakImpulse (contact-force events). Scenes load a
 * Poly Haven HDRI (CC0) through RGBELoader -> PMREM as scene.environment
 * AND as the equirect background, and drop their static scene pieces in
 * with fixed colliders. Everything is torn down on exit and the Lab's
 * default studio environment/background is restored. */
(function () {
'use strict';
if (!window.PhysicsLab || !window.PhysicsLab.labs) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var S = null; // session state while the lab is active

function data() {
  return {
    props: window.PROPS_DATA || null,
    scenes: window.SCENES_DATA || null
  };
}
function loadData(cb) {
  var d = data();
  if (d.props && d.scenes) { cb(d); return; }
  var got = { props: d.props, scenes: d.scenes }, left = (got.props ? 0 : 1) + (got.scenes ? 0 : 1);
  function done() { if (--left <= 0) cb(got); }
  if (!got.props) fetch('content/props.json').then(function (r) { return r.json(); }).then(function (j) { got.props = j; done(); }, done);
  if (!got.scenes) fetch('content/scenes.json').then(function (r) { return r.json(); }).then(function (j) { got.scenes = j; done(); }, done);
}

function groupProfile(d, cls) {
  var g = (d.props.groups || []).filter(function (x) { return x.class === cls; })[0];
  return g ? g.profile : { density: 500, friction: 0.7, restitution: 0.1, linearDamping: 0.05, angularDamping: 0.4 };
}

/* ---------- session ---------- */
function newSession(ctx) {
  return {
    ctx: ctx, R: null, world: null, queue: null,
    spawned: [],          // { obj, body, entry, broken }
    pieces: [],           // { obj, collider }
    acc: 0, ready: false,
    prevBg: ctx.scene.background, prevEnv: ctx.scene.environment,
    pmrem: null, envTex: null, bgTex: null,
    detailEl: null, countEl: null, data: null,
    brokenAt: {}          // collider handle -> last step impact
  };
}
function teardown() {
  if (!S) return;
  var ctx = S.ctx;
  S.spawned.forEach(function (s) { ctx.scene.remove(s.obj); });
  S.pieces.forEach(function (p) { ctx.scene.remove(p.obj); });
  if (S.world) { try { S.world.free(); } catch (e) {} }
  if (S.queue) { try { S.queue.free(); } catch (e) {} }
  if (S.envTex) S.envTex.dispose();
  if (S.bgTex && S.bgTex !== S.envTex) S.bgTex.dispose();
  if (S.pmrem) S.pmrem.dispose();
  ctx.scene.background = S.prevBg;
  ctx.scene.environment = S.prevEnv;
  S = null;
}

/* ---------- props ---------- */
function spawnProp(entry) {
  if (!S || !S.ready) return;
  var THREE = S.ctx.THREE, R = S.R;
  var loader = new THREE.GLTFLoader();
  loader.load(entry.file, function (res) {
    if (!S) return;
    var obj = res.scene;
    if (window.ModelPrep) ModelPrep.fixMaterials(obj);
    obj.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(obj);
    var size = box.getSize(new THREE.Vector3());
    var center = box.getCenter(new THREE.Vector3());
    /* Poly Haven sets are real-world metres; recentre on the bbox centre so
     * the collider and the mesh agree, then drop from above the stage. */
    obj.position.sub(center);
    var wrap = new THREE.Group();
    wrap.add(obj);
    var hx = Math.max(size.x / 2, 0.02), hy = Math.max(size.y / 2, 0.02), hz = Math.max(size.z / 2, 0.02);
    var px = (Math.random() - 0.5) * 2.4, pz = (Math.random() - 0.5) * 2.4;
    var py = hy + 1.6 + S.spawned.length * 0.25;
    wrap.position.set(px, py, pz);
    wrap.rotation.y = Math.random() * Math.PI * 2;
    S.ctx.scene.add(wrap);
    var prof = groupProfile(S.data, entry.physics_class);
    var body = S.world.createRigidBody(R.RigidBodyDesc.dynamic()
      .setTranslation(px, py, pz)
      .setLinearDamping(prof.linearDamping || 0)
      .setAngularDamping(prof.angularDamping || 0)
      .setCcdEnabled(true));
    var colDesc = R.ColliderDesc.cuboid(hx, hy, hz)
      .setDensity(prof.density || 500)
      .setFriction(prof.friction !== undefined ? prof.friction : 0.7)
      .setRestitution(prof.restitution || 0);
    if (entry.physics_class === 'fracture') colDesc.setActiveEvents(R.ActiveEvents.CONTACT_FORCE_EVENTS);
    var col = S.world.createCollider(colDesc, body);
    var rec = { obj: wrap, body: body, collider: col, entry: entry, broken: false, half: { x: hx, y: hy, z: hz } };
    S.spawned.push(rec);
    updateCount();
    S.ctx.toast(entry.label + ' spawned (' + entry.physics_class + ')');
  }, undefined, function () { if (S) S.ctx.toast('Could not load ' + entry.label); });
}
function breakProp(rec, force) {
  if (rec.broken || !S) return;
  rec.broken = true;
  var THREE = S.ctx.THREE, R = S.R;
  var pos = rec.obj.position.clone();
  S.ctx.scene.remove(rec.obj);
  try { S.world.removeRigidBody(rec.body); } catch (e) {}
  var colHex = rec.entry.name.indexOf('antique') === 0 ? 0xa08b6d : 0xd8d2c4;
  var mat = new THREE.MeshStandardMaterial({ color: colHex, roughness: 0.85, metalness: 0 });
  var r = Math.max(rec.half.x, rec.half.y, rec.half.z) * 0.45 || 0.08;
  for (var i = 0; i < 5; i++) {
    var m = new THREE.Mesh(new THREE.TetrahedronGeometry(r * (0.7 + Math.random() * 0.6)), mat);
    var px = pos.x + (Math.random() - 0.5) * 0.2, py = pos.y + (Math.random() - 0.5) * 0.2, pz = pos.z + (Math.random() - 0.5) * 0.2;
    m.position.set(px, py, pz);
    S.ctx.scene.add(m);
    var b = S.world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(px, py, pz)
      .setLinvel({ x: (Math.random() - 0.5) * 1.6, y: 1 + Math.random(), z: (Math.random() - 0.5) * 1.6 }));
    S.world.createCollider(R.ColliderDesc.ball(r * 0.8).setDensity(500).setFriction(0.6), b);
    S.spawned.push({ obj: m, body: b, entry: rec.entry, broken: true, shard: true });
  }
  S.ctx.toast(rec.entry.label + ' fractured at ' + force.toFixed(1) + ' (threshold ' + rec.entry.breakImpulse + ')');
}
function clearProps() {
  if (!S) return;
  S.spawned.forEach(function (s) {
    S.ctx.scene.remove(s.obj);
    if (!s.shard) { try { S.world.removeRigidBody(s.body); } catch (e) {} }
    else { try { S.world.removeRigidBody(s.body); } catch (e) {} }
  });
  S.spawned = [];
  updateCount();
}
function updateCount() {
  if (S && S.countEl) {
    var n = S.spawned.filter(function (s) { return !s.shard; }).length;
    S.countEl.textContent = n + ' prop' + (n === 1 ? '' : 's') + ' in the sandbox';
  }
}
function showDetail(entry) {
  if (!S || !S.detailEl) return;
  S.detailEl.textContent = entry.label + ' — ' + entry.intended_test +
    ' · ' + entry.author + ' · ' + entry.license;
}

/* ---------- scenes ---------- */
var PLACE = {
  large_castle_door: { pos: [0, 0, -2.4], rotY: 0 },
  modular_chainlink_fence: { pos: [-2.4, 0, -1.2], rotY: Math.PI / 5 },
  outdoor_table_chair_set_01: { pos: [0.9, 0, 0.7], rotY: -Math.PI / 6 }
};
function clearPieces() {
  if (!S) return;
  S.pieces.forEach(function (p) {
    S.ctx.scene.remove(p.obj);
    try { S.world.removeCollider(p.collider, true); } catch (e) {}
  });
  S.pieces = [];
}
function placePiece(pieceEntry) {
  var THREE = S.ctx.THREE, R = S.R;
  new THREE.GLTFLoader().load(pieceEntry.file, function (res) {
    if (!S) return;
    var obj = res.scene;
    if (window.ModelPrep) ModelPrep.fixMaterials(obj);
    obj.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(obj);
    var size = box.getSize(new THREE.Vector3());
    var place = PLACE[pieceEntry.name] || { pos: [0, 0, -2], rotY: 0 };
    obj.position.set(place.pos[0] - (box.min.x + size.x / 2), place.pos[1] - box.min.y, place.pos[2] - (box.min.z + size.z / 2));
    obj.rotation.y = place.rotY || 0;
    S.ctx.scene.add(obj);
    obj.updateMatrixWorld(true);
    var nb = new THREE.Box3().setFromObject(obj);
    var ns = nb.getSize(new THREE.Vector3()), nc = nb.getCenter(new THREE.Vector3());
    var col = S.world.createCollider(R.ColliderDesc.cuboid(
      Math.max(ns.x / 2, 0.03), Math.max(ns.y / 2, 0.03), Math.max(ns.z / 2, 0.03)
    ).setTranslation(nc.x, nc.y, nc.z).setFriction(0.9));
    S.pieces.push({ obj: obj, collider: col });
  }, undefined, function () { if (S) S.ctx.toast('Could not load ' + pieceEntry.label); });
}
function applyScene(sceneEntry) {
  if (!S) return;
  var THREE = S.ctx.THREE, ctx = S.ctx;
  clearPieces();
  if (!sceneEntry) { // back to the Lab default studio
    ctx.scene.background = S.prevBg;
    ctx.scene.environment = S.prevEnv;
    ctx.toast('Default lab studio');
    return;
  }
  if (S.envTex) { S.envTex.dispose(); S.envTex = null; }
  if (S.bgTex) { S.bgTex.dispose(); S.bgTex = null; }
  new THREE.RGBELoader().load(sceneEntry.hdr, function (tex) {
    if (!S) { tex.dispose(); return; }
    tex.mapping = THREE.EquirectangularReflectionMapping;
    S.bgTex = tex;
    if (!S.pmrem) S.pmrem = new THREE.PMREMGenerator(ctx.renderer);
    var rt = S.pmrem.fromEquirectangular(tex);
    S.envTex = rt.texture;
    ctx.scene.environment = S.envTex;
    ctx.scene.background = tex;
    (sceneEntry.pieces || []).forEach(function (slug) {
      var p = (S.data.scenes.pieces || []).filter(function (x) { return x.name === slug; })[0];
      if (p) placePiece(p);
    });
    ctx.toast(sceneEntry.label + (sceneEntry.pieces && sceneEntry.pieces.length ? ' + ' + sceneEntry.pieces.length + ' piece(s)' : ''));
    showDetail({ label: sceneEntry.label, intended_test: sceneEntry.intended_test, author: sceneEntry.author, license: sceneEntry.license });
  }, undefined, function () { if (S) S.ctx.toast('Could not load ' + sceneEntry.label); });
}

/* ---------- lab ---------- */
Lab.labs.collection = {
  title: 'Props & Scenes',
  hint: 'Spawn intake props into the sandbox (Rapier, per-class solver profiles; ceramics fracture past their threshold) and dress the stage with HDRI scenes.',
  enter: function (ctx) {
    S = newSession(ctx);
    ctx.setHint(this.hint);
    loadData(function (d) {
      if (!S) return;
      S.data = d;
      if (!d.props || !d.scenes) { ctx.toast('Collection data failed to load'); return; }
      window.RapierLoader.load().then(function (R) {
        if (!S) return;
        S.R = R;
        S.world = new R.World({ x: 0, y: -9.81, z: 0 });
        S.world.timestep = 1 / 60;
        S.queue = new R.EventQueue(true);
        S.world.createCollider(R.ColliderDesc.cuboid(20, 0.05, 20).setTranslation(0, -0.05, 0).setFriction(0.9));
        S.ready = true;
        ctx.toast('Props & Scenes ready');
      }).catch(function () { if (S) ctx.toast('Rapier failed to load'); });
    });
  },
  exit: function () { teardown(); },
  buildControls: function (el, ctx) {
    loadData(function (d) {
      if (!d.props || !d.scenes) { UI.note(el, 'Collection data (content/props.json, content/scenes.json) did not load.'); return; }
      UI.note(el, 'Scenes — HDRI stage (CC0, Poly Haven). Picking one relights the whole lab and drops its set pieces in as static colliders.');
      var srow = UI.row(el);
      UI.button(srow, 'Default studio', function () { applyScene(null); });
      d.scenes.scenes.forEach(function (sc) {
        UI.button(srow, sc.label, function () { applyScene(sc); });
      });
      var groups = {};
      d.props.props.forEach(function (p) { (groups[p.physics_class] = groups[p.physics_class] || []).push(p); });
      d.props.groups.forEach(function (g) {
        UI.note(el, g.label + ' — ' + g.solver);
        var row = UI.row(el);
        (groups[g.class] || []).forEach(function (p) {
          UI.button(row, '+ ' + p.label, function () { spawnProp(p); showDetail(p); });
        });
      });
      var crow = UI.row(el);
      UI.button(crow, 'Clear props', function () { clearProps(); });
      if (S) {
        S.countEl = UI.note(el, '0 props in the sandbox');
        S.detailEl = UI.note(el, 'Tap a prop or scene for its test brief, author and license.');
        updateCount();
      }
      /* headless hooks for proof captures */
      window.__collectionTest = {
        spawn: function (name) { var p = d.props.props.filter(function (x) { return x.name === name; })[0]; if (p) { spawnProp(p); showDetail(p); } },
        scene: function (name) { var sc = d.scenes.scenes.filter(function (x) { return x.name === name; })[0]; applyScene(sc || null); },
        state: function () {
          return { ready: !!(S && S.ready), spawned: S ? S.spawned.length : 0,
            pieces: S ? S.pieces.length : 0,
            bg: !!(S && S.ctx.scene.background && S.ctx.scene.background.isTexture),
            env: !!(S && S.ctx.scene.environment) };
        }
      };
    });
  },
  update: function (dt) {
    if (!S || !S.ready || !S.world) return;
    S.acc += Math.min(dt, 0.05);
    var n = 0;
    while (S.acc >= 1 / 60 && n < 4) {
      try { S.world.step(S.queue); } catch (e) { S.world.step(); }
      S.acc -= 1 / 60; n++;
      if (S.queue) {
        try {
          S.queue.drainContactForceEvents(function (ev) {
            if (!S) return;
            var mag = ev.totalForceMagnitude ? ev.totalForceMagnitude() : 0;
            S.spawned.forEach(function (rec) {
              if (rec.broken || rec.shard || !rec.collider) return;
              if (rec.collider.handle === ev.collider1() || rec.collider.handle === ev.collider2()) {
                if (rec.entry.breakImpulse && mag > rec.entry.breakImpulse) breakProp(rec, mag);
              }
            });
          });
        } catch (e) {}
      }
    }
    if (n === 4) S.acc = 0;
    S.spawned.forEach(function (rec) {
      if (!rec.body) return;
      var t = rec.body.translation(), q = rec.body.rotation();
      rec.obj.position.set(t.x, t.y, t.z);
      rec.obj.quaternion.set(q.x, q.y, q.z, q.w);
    });
  }
};
})();
