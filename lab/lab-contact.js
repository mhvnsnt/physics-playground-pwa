/* Physics Playground — LAB: Contact Rig (two-body Rapier + BVH truth).
 *
 * WIRING LANE 12 (realism stack, 2026-11-16). Stages TWO models in the
 * viewer (same Lab.loadModel pattern as lab/lab-fight.js), builds one
 * shared ContactRig world for them, and drives model B into model A
 * on a scripted approach so the contact can be WATCHED: separate ->
 * approach -> first touch (contact event must fire AT the visible
 * touch) -> press-in (penetration grows) -> hold -> separate -> loop.
 *
 * - Capsule wireframes are drawn from the RAPIER BODIES (not the
 *   bones), so the viz proves the colliders track the bones.
 * - Contact points are drawn from the BVH point cloud (red dots) and
 *   the capsule solver contacts (amber dots).
 * - The HUD shows live: phase, min gap mm, capsule depth mm, BVH
 *   depth mm, capsule step ms, BVH ms, sampled verts.
 * - Every contact-start / contact-end is logged with timestamps and
 *   emitted on window as 'contactrig:contact' (see contact-rig.js);
 *   the deformation layer consumes those events separately.
 * - If three-mesh-bvh failed to load, the lab runs capsule-only and
 *   says so in the HUD (bvhMs: null, 'BVH unavailable') — it never
 *   fakes a mesh depth from the capsules.
 *
 * Load order (lab/index.html): after lab/core/rapier-loader.js,
 * lab/core/contact-rig.js, lab/core/contact-bvh.js and
 * vendor/three-mesh-bvh/index.umd.cjs. The BVH UMD must load BEFORE
 * this file; Rapier itself lazy-loads on first enter.
 */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab, THREE = window.THREE;
var CR = window.ContactRig, CB = window.ContactBVH;

var ctxRef = null, controlsEl = null;
var pick = { A: null, B: null };
var F = { A: null, B: null };       /* { obj, mixer, rigModel, regions } */
var added = [];
var vizGroup = null, pointsObj = null, pointsGeo = null;
var hud = null, ui = {};
var phase = 'idle', phaseT = 0, speedB = 0.3;
var lastMetrics = null, lastBvh = null, lastEvents = [];
var maxSamples = 256;
var bvhAvailable = !!(window.MeshBVHLib && window.MeshBVHLib.MeshBVH);
var started = false;

function slotRegion(slot) {
  if (slot === 'hips' || slot === 'chest' || /^spine/.test(slot)) return 'torso';
  if (slot === 'neck' || slot === 'head') return 'head';
  if (slot === 'uarmL' || slot === 'farmL' || slot === 'handL') return 'armL';
  if (slot === 'uarmR' || slot === 'farmR' || slot === 'handR') return 'armR';
  if (slot === 'thighL' || slot === 'shinL' || slot === 'footL') return 'legL';
  if (slot === 'thighR' || slot === 'shinR' || slot === 'footR') return 'legR';
  return null;
}
function findClip(obj, res) {
  var a = obj.animations || [];
  for (var i = 0; i < res.length; i++) for (var k = 0; k < a.length; k++) if (res[i].test(a[k].name)) return a[k];
  return null;
}
function makeVisual(obj) {
  var v = { obj: obj, mixer: null, rigModel: null, regions: null };
  if (obj.animations && obj.animations.length) {
    v.mixer = new THREE.AnimationMixer(obj);
    var idle = findClip(obj, [/^(.*\|)?(Idle|Idle_Loop|Unarmed_Idle)$/i, /idle/i]);
    if (idle) { var act = v.mixer.clipAction(idle); act.play(); }
  }
  return v;
}
function clearStage() {
  ['A', 'B'].forEach(function (id) {
    var v = F[id]; if (!v) return;
    if (v.mixer) { v.mixer.stopAllAction(); v.mixer.uncacheRoot(v.obj); }
    if (v.rigModel) { try { CR.removeModel(v.rigModel); } catch (e) {} }
    Lab.restoreObject(v.obj); F[id] = null;
  });
  added.forEach(function (o) { if (o.parent) o.parent.remove(o); }); added = [];
  if (vizGroup) { vizGroup.clear(); }
  if (ctxRef && ctxRef.model) ctxRef.model.visible = false;
  phase = 'idle'; started = false;
}
function stagePair(cb) {
  var models = Lab.models || [];
  if (!pick.A && models[0]) pick.A = models[0].name;
  if (!pick.B) pick.B = (models[1] || models[0] || {}).name;
  var ea = models.filter(function (m) { return m.name === pick.A; })[0];
  var eb = models.filter(function (m) { return m.name === pick.B; })[0];
  if (!ea || !eb || ea === eb) { if (ctxRef) ctxRef.toast('Pick two different models'); return; }
  clearStage();
  var needRapier = CR.init ? CR.init() : Promise.resolve();
  needRapier.then(function () {
    Lab.loadModel(ea, function (oa) {
      if (!oa || !ctxRef) return;
      Lab.loadModel(eb, function (ob) {
        if (!ob || !ctxRef) return;
        [oa, ob].forEach(function (o) {
          Lab.restoreObject(o); o.visible = true;
          if (o.parent !== ctxRef.scene) { ctxRef.scene.add(o); added.push(o); }
        });
        F.A = makeVisual(oa); F.B = makeVisual(ob);
        oa.position.set(-0.5, 0, 0); oa.rotation.set(0, Math.PI / 2, 0);
        ob.position.set(1.4, 0, 0); ob.rotation.set(0, -Math.PI / 2, 0);
        oa.updateMatrixWorld(true); ob.updateMatrixWorld(true);
        try {
          F.A.rigModel = CR.addModel(oa, pick.A);
          F.B.rigModel = CR.addModel(ob, pick.B);
        } catch (e) {
          if (ctxRef) ctxRef.toast('Contact rig build failed: ' + e.message);
          return;
        }
        if (CB && bvhAvailable) {
          F.A.regions = CB.buildRegions(oa, F.A.rigModel);
          F.B.regions = CB.buildRegions(ob, F.B.rigModel);
        }
        buildViz();
        phase = 'separate'; phaseT = 0; started = true;
        if (hud) updateHud();
        if (cb) cb();
      });
    });
  }).catch(function (e) {
    if (ctxRef) ctxRef.toast('Rapier failed to load: ' + (e && e.message));
  });
}
function buildViz() {
  if (!vizGroup) {
    vizGroup = new THREE.Group();
    if (ctxRef) ctxRef.scene.add(vizGroup);
  }
  vizGroup.clear();
  ['A', 'B'].forEach(function (id) {
    var v = F[id]; if (!v || !v.rigModel) return;
    v.rigModel.links.forEach(function (l) {
      var geo = new THREE.CapsuleGeometry(l.radius, l.halfHeight * 2, 4, 8);
      var mat = new THREE.MeshBasicMaterial({ color: id === 'A' ? 0x35c4ff : 0xff9f35, wireframe: true, transparent: true, opacity: 0.55 });
      var mesh = new THREE.Mesh(geo, mat);
      mesh.userData.link = l;
      vizGroup.add(mesh);
      l._viz = mesh;
    });
  });
  if (!pointsObj) {
    pointsGeo = new THREE.BufferGeometry();
    pointsGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(48 * 3), 3));
    pointsObj = new THREE.Points(pointsGeo, new THREE.PointsMaterial({ color: 0xff3355, size: 0.03 }));
    pointsObj.frustumCulled = false;
    vizGroup.add(pointsObj);
  }
}
function updateViz() {
  if (!vizGroup) return;
  var q = new THREE.Quaternion(), p = new THREE.Vector3();
  ['A', 'B'].forEach(function (id) {
    var v = F[id]; if (!v || !v.rigModel) return;
    v.rigModel.links.forEach(function (l) {
      if (!l._viz) return;
      var tr = l.body.translation(), ro = l.body.rotation();
      l._viz.position.set(tr.x, tr.y, tr.z);
      l._viz.quaternion.set(ro.x, ro.y, ro.z, ro.w);
    });
  });
  /* contact points: BVH cloud first, capsule solver points second */
  var pts = [];
  if (lastBvh) lastBvh.pairs.forEach(function (pr) { (pr.points || []).forEach(function (pt) { pts.push(pt); }); });
  if (lastMetrics) lastMetrics.regionPairs.forEach(function (rp) { (rp.points || []).forEach(function (pt) { pts.push(pt); }); });
  var arr = pointsGeo.attributes.position.array;
  for (var i = 0; i < 48; i++) {
    var pt = pts[i];
    arr[i * 3] = pt ? pt[0] : 0; arr[i * 3 + 1] = pt ? pt[1] : -10; arr[i * 3 + 2] = pt ? pt[2] : 0;
  }
  pointsGeo.attributes.position.needsUpdate = true;
}
function logEvent(ev) {
  lastEvents.unshift(ev);
  if (lastEvents.length > 6) lastEvents.pop();
  if (ui.log) {
    ui.log.innerHTML = '';
    lastEvents.forEach(function (e) {
      var li = document.createElement('li');
      li.textContent = (e.t !== undefined ? e.t.toFixed(2) + 's  ' : '') + e.type + '  ' +
        (e.modelA || '') + ' ' + (e.regionA || '') + ' <-> ' + (e.modelB || '') + ' ' + (e.regionB || '') +
        (e.maxDepthMm !== undefined ? '  max ' + e.maxDepthMm + ' mm' : '');
      ui.log.appendChild(li);
    });
  }
}
function updateHud() {
  if (!hud) return;
  var m = lastMetrics;
  hud.querySelector('.ct-phase').textContent = phase;
  hud.querySelector('.ct-gap').textContent = m && m.minGapMm !== null && m.minGapMm !== undefined ? m.minGapMm + ' mm' : '—';
  hud.querySelector('.ct-cdepth').textContent = m ? m.maxPenetrationMm + ' mm' : '—';
  hud.querySelector('.ct-bdepth').textContent = lastBvh ? lastBvh.maxDepthMm + ' mm' : (bvhAvailable ? '—' : 'BVH unavailable');
  hud.querySelector('.ct-ms').textContent = m ? (m.capsuleStepMs + ' / ' + (lastBvh ? lastBvh.totalMs : '—')) + ' ms' : '—';
  hud.querySelector('.ct-contacts').textContent = m ? String(m.contacts) : '0';
}
function buildHud(wrap) {
  hud = document.createElement('div'); hud.className = 'contact-hud';
  hud.innerHTML = '<div class="ct-row"><span>Phase</span><b class="ct-phase">idle</b></div>' +
    '<div class="ct-row"><span>Min gap</span><b class="ct-gap">—</b></div>' +
    '<div class="ct-row"><span>Capsule depth</span><b class="ct-cdepth">—</b></div>' +
    '<div class="ct-row"><span>BVH depth</span><b class="ct-bdepth">—</b></div>' +
    '<div class="ct-row"><span>Step / BVH ms</span><b class="ct-ms">—</b></div>' +
    '<div class="ct-row"><span>Active contacts</span><b class="ct-contacts">0</b></div>';
  wrap.appendChild(hud);
}
function buildControls(el) {
  var U = Lab.ui; el.innerHTML = ''; ui = {};
  var names = (Lab.models || []).map(function (m) { return m.name; });
  function select(label, key, val, on) {
    var row = document.createElement('label'); row.className = 'fight-sel';
    var sp = document.createElement('span'); sp.textContent = label; row.appendChild(sp);
    var s = document.createElement('select'); s.className = 'clip-select';
    names.forEach(function (o) { var op = document.createElement('option'); op.value = o; op.textContent = o; s.appendChild(op); });
    s.value = val; s.addEventListener('change', function () { on(s.value); }); row.appendChild(s); el.appendChild(row); return s;
  }
  if (!pick.A && names[0]) pick.A = names[0];
  if (!pick.B && names[1]) pick.B = names[1];
  ui.selA = select('Model A', 'A', pick.A, function (v) { pick.A = v; stagePair(); });
  ui.selB = select('Model B', 'B', pick.B, function (v) { pick.B = v; stagePair(); });
  var r = U.row(el);
  U.button(r, '▶ Run approach', function () { if (F.A && F.B) { phase = 'separate'; phaseT = 0; F.B.obj.position.set(1.4, 0, 0); started = true; } });
  U.button(r, 'Reset pair', function () { stagePair(); });
  ui.log = document.createElement('ul'); ui.log.className = 'fight-log'; el.appendChild(ui.log);
  U.note(el, bvhAvailable
    ? 'Shared Rapier world: kinematic capsule rigs track both models\' bones; contact events + BVH mesh depth are live. Blue = A capsules, amber = B, red dots = contact points.'
    : 'BVH unavailable (three-mesh-bvh did not load) — capsule contacts only; mesh depth is NOT faked. See README.');
}

var lab = {
  title: 'Contact Rig',
  hint: '<b>Two-body contact</b>: shared Rapier world, capsule rigs on both models\' bones, BVH mesh truth · B walks into A, press, hold, separate.',
  enter: function (ctx) {
    ctxRef = ctx; if (ctx.model) ctx.model.visible = false;
    ctx.camera.position.set(0, 1.4, 4.6); ctx.controls.target.set(0, 0.95, 0); ctx.controls.update();
    buildHud(ctx.wrap);
    if (CR && CR.onContact) CR.onContact(function (ev) { logEvent(ev); });
    stagePair();
  },
  exit: function () {
    clearStage();
    if (vizGroup && vizGroup.parent) vizGroup.parent.remove(vizGroup);
    vizGroup = null; pointsObj = null;
    try { if (CR) CR.destroy(); } catch (e) {}
    if (hud) { hud.remove(); hud = null; }
    ctxRef = null; controlsEl = null;
  },
  buildControls: function (el) { controlsEl = el; buildControls(el); },
  update: function (dt) {
    if (!started || !F.A || !F.B) return;
    if (F.A.mixer) F.A.mixer.update(dt);
    if (F.B.mixer) F.B.mixer.update(dt);
    phaseT += dt;
    var bObj = F.B.obj;
    if (phase === 'separate') {
      bObj.position.x = 1.4;
      if (phaseT > 0.5) { phase = 'approach'; phaseT = 0; }
    } else if (phase === 'approach') {
      bObj.position.x -= speedB * dt;
      if (lastMetrics && lastMetrics.contacts > 0) { phase = 'press'; phaseT = 0; }
      else if (bObj.position.x < -0.4) { phase = 'hold'; phaseT = 0; }  /* failsafe: never walk through */
    } else if (phase === 'press') {
      bObj.position.x -= speedB * 0.5 * dt;
      if (lastMetrics && lastMetrics.maxPenetrationMm >= 50) { phase = 'hold'; phaseT = 0; }
      else if (phaseT > 1.2) { phase = 'hold'; phaseT = 0; }
    } else if (phase === 'hold') {
      if (phaseT > 1.0) { phase = 'separate-back'; phaseT = 0; }
    } else if (phase === 'separate-back') {
      bObj.position.x += speedB * 2 * dt;
      if (bObj.position.x >= 1.4 || phaseT > 2.5) { phase = 'separate'; phaseT = 0; }
    }
    bObj.updateMatrixWorld(true);
    F.A.obj.updateMatrixWorld(true);
    lastMetrics = CR.step(dt);
    /* BVH mesh truth: only region pairs the capsule layer says are active */
    lastBvh = null;
    if (CB && bvhAvailable && F.A.regions && F.B.regions && lastMetrics && lastMetrics.contacts > 0) {
      var pairs = [];
      lastMetrics.regionPairs.forEach(function (rp) {
        var ra = slotRegion(rp.regionA.split('-')[0]);
        var rb = slotRegion(rp.regionB.split('-')[0]);
        if (ra && rb) pairs.push({ regionA: ra, regionB: rb });
      });
      if (pairs.length) {
        /* Run 3: a throw inside measureFrame must not break the lab's
         * update loop — record it on the lab state, keep stepping. */
        try {
          lastBvh = CB.measureFrame(F.A.regions, F.B.regions, pairs, { maxSamples: maxSamples });
        } catch (e) {
          lastBvh = null;
          lab._bvhError = String(e && e.message || e);
        }
        if (lastBvh) {
          lastMetrics.bvhMs = lastBvh.totalMs;
          lastMetrics.bvhMaxDepthMm = lastBvh.maxDepthMm;
          lastMetrics.contactPatchVerts = lastBvh.pairs.reduce(function (n, pr) { return n + pr.insideVerts; }, 0);
          if (lastBvh.nextMaxSamples) maxSamples = lastBvh.nextMaxSamples;
        }
      }
    }
    updateViz();
    updateHud();
  }
};
lab._state = function () {
  return { phase: phase, metrics: lastMetrics, bvh: lastBvh,
    buildReport: CR ? CR.buildReport() : null,
    regionsA: F.A && F.A.regions ? F.A.regions.regions.map(function (r) { return { name: r.name, ok: r.ok, tris: r.tris, verts: r.verts }; }) : null,
    regionsB: F.B && F.B.regions ? F.B.regions.regions.map(function (r) { return { name: r.name, ok: r.ok, tris: r.tris, verts: r.verts }; }) : null,
    events: lastEvents.length, bvhAvailable: bvhAvailable };
};
Lab.labs.contact = lab;
window.__contactLab = lab;
})();
