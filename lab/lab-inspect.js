/* Physics Playground — LAB: Model Inspector.
 * For any loaded or imported model (GLB / glTF / FBX): stats, unit fix,
 * animation-clip player (AnimationMixer), and a Tekken-style segmented view —
 * every triangle is assigned to a body part (head / torso / arms / legs /
 * other) by its dominant skin bone's role (lab/core/rig.js), the mesh is
 * split into per-part draw groups, and parts can be shown, hidden or
 * isolated for animation/rigging checks. */
(function () {
'use strict';
if (!window.PhysicsLab || !window.RigCore) return;
var Lab = window.PhysicsLab, THREE = window.THREE, RC = window.RigCore;

var PARTS = [
  ['head', 'Head', 0xf2cc60], ['torso', 'Torso', 0x58a6ff], ['armL', 'Arm L', 0x3fb950], ['armR', 'Arm R', 0x2ea043],
  ['legL', 'Leg L', 0xf778ba], ['legR', 'Leg R', 0xdb61a2], ['other', 'Other', 0x8b949e]
];
var model = null, ctxRef = null, controlsEl = null;
var mixer = null, action = null, clipIdx = -1, speed = 1;
var seg = null;   // { meshes:[{mesh, origIndex, origMat, origGroups, partMats}], counts, visible{} }
var showSeg = false;

function regionOfRole(r) {
  if (/^(head|neck)$/.test(r)) return 'head';
  if (/^(hips|spine|chest)$/.test(r)) return 'torso';
  var m = r.match(/^(left|right)(UpperArm|LowerArm|Hand|Shoulder|UpperLeg|LowerLeg|Foot)$/);
  if (!m) return null;
  return (/Leg|Foot/.test(m[2]) ? 'leg' : 'arm') + (m[1] === 'left' ? 'L' : 'R');
}
function boneRegion(bone, cache) {
  if (cache[bone.uuid] !== undefined) return cache[bone.uuid];
  var r = null, b = bone, hops = 0;
  while (b && b.isBone && !r && hops < 40) {
    r = regionOfRole(RC.classify(b.name));
    if (!r && /finger|thumb|index|middle|ring|pinky|palm/i.test(b.name)) {
      var sd = RC.normalize(b.name).side; if (sd) r = 'arm' + (sd === 'left' ? 'L' : 'R');
    }
    if (!r && /toe/i.test(b.name)) { var sd2 = RC.normalize(b.name).side; if (sd2) r = 'leg' + (sd2 === 'left' ? 'L' : 'R'); }
    b = b.parent; hops++;
  }
  return (cache[bone.uuid] = r || 'other');
}
function buildSegments() {
  var meshes = [], counts = {}, cache = {};
  PARTS.forEach(function (p) { counts[p[0]] = 0; });
  model.traverse(function (o) {
    if (!o.isSkinnedMesh || !o.geometry.index || !o.geometry.attributes.skinIndex) return;
    var g = o.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, idx = g.index.array;
    var vreg = new Uint8Array(si.count), PI = {};
    PARTS.forEach(function (p, i) { PI[p[0]] = i; });
    for (var v = 0; v < si.count; v++) {
      var best = 0, bw = -1;
      var ws = [sw.getX(v), sw.getY(v), sw.getZ(v), sw.getW(v)], is = [si.getX(v), si.getY(v), si.getZ(v), si.getW(v)];
      for (var k = 0; k < 4; k++) if (ws[k] > bw) { bw = ws[k]; best = is[k]; }
      var bone = o.skeleton.bones[best];
      vreg[v] = PI[bone ? boneRegion(bone, cache) : 'other'];
    }
    var buckets = PARTS.map(function () { return []; });
    for (var t = 0; t < idx.length; t += 3) {
      var a = vreg[idx[t]], b = vreg[idx[t + 1]], c = vreg[idx[t + 2]];
      var r = (a === b || a === c) ? a : (b === c ? b : a);
      buckets[r].push(idx[t], idx[t + 1], idx[t + 2]);
    }
    var flat = [], groups = [];
    buckets.forEach(function (bk, i) { if (bk.length) { groups.push({ start: flat.length, count: bk.length, materialIndex: i }); pushAll(flat, bk); counts[PARTS[i][0]] += bk.length / 3; } });
    var partMats = PARTS.map(function (p) {
      var m = new THREE.MeshStandardMaterial({ color: p[2], roughness: 0.55, metalness: 0.05 });
      return m;
    });
    meshes.push({ mesh: o, origIndex: g.index, origMat: o.material, origGroups: g.groups.slice(), newIndex: new THREE.BufferAttribute(si.count > 65535 ? new Uint32Array(flat) : new Uint16Array(flat), 1), groups: groups, partMats: partMats });
  });
  var visible = {}; PARTS.forEach(function (p) { visible[p[0]] = true; });
  return { meshes: meshes, counts: counts, visible: visible };
}
function pushAll(dst, src) { for (var i = 0; i < src.length; i++) dst.push(src[i]); }
function setSegView(on) {
  if (!seg) seg = buildSegments();
  showSeg = on;
  seg.meshes.forEach(function (m) {
    var g = m.mesh.geometry;
    if (on) {
      g.setIndex(m.newIndex); g.clearGroups(); m.groups.forEach(function (gr) { g.addGroup(gr.start, gr.count, gr.materialIndex); });
      m.mesh.material = m.partMats;
    } else {
      g.setIndex(m.origIndex); g.clearGroups(); m.origGroups.forEach(function (gr) { g.addGroup(gr.start, gr.count, gr.materialIndex); });
      m.mesh.material = m.origMat;
    }
  });
  applyVisibility();
}
function applyVisibility() {
  if (!seg) return;
  seg.meshes.forEach(function (m) { PARTS.forEach(function (p, i) { m.partMats[i].visible = seg.visible[p[0]]; }); });
}
function restoreAll() {
  if (seg) { setSegView(false); seg.meshes.forEach(function (m) { m.partMats.forEach(function (x) { x.dispose(); }); }); seg = null; }
  if (mixer) { mixer.stopAllAction(); mixer = null; action = null; }
  clipIdx = -1;
}
function stats() {
  var meshes = 0, tris = 0, bones = 0, morphs = 0, mats = {};
  model.traverse(function (o) {
    if (o.isMesh) {
      meshes++;
      var g = o.geometry; tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
      if (o.morphTargetInfluences) morphs += o.morphTargetInfluences.length;
      (Array.isArray(o.material) ? o.material : [o.material]).forEach(function (m) { mats[m.uuid] = 1; });
    }
    if (o.isBone) bones++;
  });
  var bb = Lab.boxOf(model).getSize(new THREE.Vector3());
  return { meshes: meshes, tris: Math.round(tris), bones: bones, morphs: morphs, materials: Object.keys(mats).length,
    clips: (model.animations || []).length, height: bb.y, scale: model.scale.x, roles: Object.keys(RC.analyze(boneNames())).length };
}
function boneNames() { var n = []; model.traverse(function (o) { if (o.isBone) n.push(o.name); }); return n; }
function playClip(i) {
  if (!model.animations || !model.animations[i]) return;
  if (!mixer) mixer = new THREE.AnimationMixer(model);
  if (action) action.fadeOut(0.2);
  action = mixer.clipAction(model.animations[i]);
  action.reset().fadeIn(0.2).play();
  clipIdx = i;
}

function buildControls(el) {
  var U = Lab.ui; el.innerHTML = '';
  if (!model) { U.note(el, 'Loading model…'); return; }
  var s = stats(), e = ctxRef.modelEntry || {};
  var dl = document.createElement('dl'); dl.className = 'mv-stats';
  [['Model', e.name], ['Source', e.imported ? 'Imported file' : (e.base || '') + (e.file || '')], ['License', e.license || '—'],
   ['Meshes', s.meshes], ['Triangles', s.tris.toLocaleString()], ['Materials', s.materials], ['Bones', s.bones],
   ['Body roles', s.roles + ' mapped'], ['Shape keys', s.morphs], ['Clips', s.clips], ['Height', s.height.toFixed(2) + ' m' + (Math.abs(s.scale - 1) > 1e-3 ? ' (auto-scaled ×' + s.scale.toFixed(3) + ')' : '')]
  ].forEach(function (r) { var dt = document.createElement('dt'); dt.textContent = r[0]; var dd = document.createElement('dd'); dd.textContent = r[1]; dl.appendChild(dt); dl.appendChild(dd); });
  el.appendChild(dl);

  /* auto-restore pipeline report (lab/core/model-restore.js) */
  var rp = model.userData.restoreReport;
  if (rp) {
    var hr = document.createElement('div'); hr.className = 'lab-sub'; hr.textContent = 'Auto-restore'; el.appendChild(hr);
    var dr = document.createElement('dl'); dr.className = 'mv-stats restore-report';
    [['Skinned meshes', rp.skinned], ['Weights renormalized', rp.renormalized.toLocaleString() + ' verts'], ['Unweighted fixed', rp.unweighted],
     ['Bad influences zeroed', rp.badInfluences], ['>4-influence meshes', rp.extraInfluenceSets], ['Bind inverses rebuilt', rp.rebound],
     ['Morph targets kept', rp.morphTargets + ' on ' + rp.morphMeshes + ' mesh(es)'], ['Bone roles mapped', rp.roles], ['Skin unit scale', rp.skinScale ? '×' + rp.skinScale.toFixed(2) + ' (bind vs rest; uniform, not deformation)' : '1 (matches)'],
     ['Rest stretch', rp.stretchBefore.toFixed(2) + '× → ' + rp.stretchAfter.toFixed(2) + '×' + (rp.rebindToRest ? ' (re-bound ' + rp.rebindToRest + ')' : '')],
     ['Status', rp.overStretchedAfter ? rp.overStretchedAfter + ' stretched edges remain' : 'Clean: no unintended deformation']
    ].forEach(function (r) { var dt = document.createElement('dt'); dt.textContent = r[0]; var dd = document.createElement('dd'); dd.textContent = r[1]; dr.appendChild(dt); dr.appendChild(dd); });
    el.appendChild(dr);
    rp.issues.forEach(function (t) { U.note(el, '⚠ ' + t); });
    var cr = U.row(el), out = document.createElement('span'); out.className = 'restore-live';
    U.button(cr, 'Check deformation now', function () {
      var d = ModelRestore.checkDeformation(model); lab._lastCheck = d;
      out.textContent = d.overStretched ? '⚠ ' + d.overStretched + ' edges stretched (worst ' + d.worstRatio.toFixed(2) + '×)' : '✓ No stretch (worst ' + d.worstRatio.toFixed(2) + '×)';
    }).dataset.act = 'deform';
    cr.appendChild(out);
  }

  var h = document.createElement('div'); h.className = 'lab-sub'; h.textContent = 'Animation'; el.appendChild(h);
  if (s.clips) {
    var row = U.row(el);
    var sel = document.createElement('select'); sel.className = 'clip-select'; sel.setAttribute('aria-label', 'Animation clip');
    var o0 = document.createElement('option'); o0.value = -1; o0.textContent = 'Bind pose'; sel.appendChild(o0);
    model.animations.forEach(function (c, i) { var o = document.createElement('option'); o.value = i; o.textContent = c.name || ('Clip ' + (i + 1)); sel.appendChild(o); });
    sel.value = clipIdx;
    sel.addEventListener('change', function () {
      var i = +sel.value;
      if (i < 0) { if (mixer) mixer.stopAllAction(); action = null; clipIdx = -1; Lab.restoreModel && Lab.restoreModel(); }
      else playClip(i);
    });
    row.appendChild(sel);
    U.slider(el, 'Playback speed', 0, 2, 0.05, speed, function (v) { speed = v; });
  } else U.note(el, 'No animation clips in this file. Rigged models can still be posed in Rig & IK, Ragdoll and Face.');

  var h2 = document.createElement('div'); h2.className = 'lab-sub'; h2.textContent = 'Segmented rig (Tekken-style parts)'; el.appendChild(h2);
  var r2 = U.row(el);
  var sb = U.button(r2, 'Segments: off', function (on, b) {
    setSegView(on); b.textContent = on ? 'Segments: on' : 'Segments: off'; buildParts();
  }, true);
  sb.dataset.seg = 'toggle';
  if (showSeg) { sb.setAttribute('aria-pressed', 'true'); sb.textContent = 'Segments: on'; }
  var partsRow = U.row(el, 'chip-row'); partsRow.id = 'segParts';
  function buildParts() {
    partsRow.innerHTML = '';
    if (!showSeg || !seg) { U.note(partsRow, 'Turn on to split the skinned mesh into body parts by bone weights.'); return; }
    if (!seg.meshes.length) { U.note(partsRow, 'No skinned meshes to segment in this model.'); return; }
    PARTS.forEach(function (p) {
      if (!seg.counts[p[0]]) return;
      var c = U.chip(partsRow, p[1] + ' · ' + Math.round(seg.counts[p[0]]).toLocaleString(), seg.visible[p[0]], function (on) { seg.visible[p[0]] = on; applyVisibility(); });
      c.dataset.part = p[0];
      var sw = document.createElement('span'); sw.className = 'seg-swatch'; sw.style.background = '#' + p[2].toString(16).padStart(6, '0');
      c.insertBefore(sw, c.firstChild);
    });
    var rr = U.row(partsRow.parentNode);
    partsRow.parentNode.insertBefore(rr, partsRow.nextSibling);
    U.button(rr, 'Show all', function () { PARTS.forEach(function (p) { seg.visible[p[0]] = true; }); applyVisibility(); buildParts(); rr.remove(); });
  }
  buildParts();
}

var lab = {
  title: 'Model Inspector',
  hint: '<b>Import</b> any GLB/FBX from the model list · play its <b>clips</b> · split it into <b>body parts</b> to check skinning.',
  enter: function (ctx) { ctxRef = ctx; model = ctx.model; seg = null; showSeg = false; mixer = null; clipIdx = -1; if (model) ctx.frameObject(model); if (controlsEl) buildControls(controlsEl); },
  exit: function () { restoreAll(); model = null; ctxRef = null; controlsEl = null; },
  buildControls: function (el) { controlsEl = el; buildControls(el); },
  update: function (dt) { if (mixer) mixer.update(dt * speed); }
};
lab._state = function () {
  return model ? { stats: stats(), clip: clipIdx, time: action ? action.time : 0, seg: showSeg, counts: seg ? seg.counts : null, hidden: seg ? Object.keys(seg.visible).filter(function (k) { return !seg.visible[k]; }) : [] } : null;
};
Lab.labs.inspect = lab;
})();
