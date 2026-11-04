/* Physics Playground — LAB: Morph Studio.
 * Daz / Poser-style morph dial system: every morph target on the loaded
 * model becomes a grouped, searchable dial with overdrive (-0.5..1.5),
 * per-group reset + randomize-within-limits, and star favorites pinned to
 * the top (persisted). Explicit/anatomical morphs are never exposed (same
 * FaceCore filter as the Face lab).
 * Shipped GLBs currently carry NO morph targets (stripped for size; meshopt
 * re-exports keep them) — then the Studio falls back honestly to bone-scale
 * equivalents for the body groups (chest / hips / waist) driven through the
 * canonical humanoid map, and says so in the hint. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var HC = window.HumanoidCore || null;
var FC = window.FaceCore || null;

var FAV_KEY = 'pplab.morphFavs.v1';
var GROUPS = [
  { id: 'face', label: 'Face', re: /eye|brow|mouth|jaw|nose|cheek|tongue|lip|chin|forehead|face|head/i },
  { id: 'chest', label: 'Chest', re: /breast|chest|pect|bust/i },
  { id: 'hips', label: 'Hips / Glutes', re: /hip|glute|butt|pelvis/i },
  { id: 'waist', label: 'Waist / Belly', re: /waist|belly|abdomen|stomach|torso/i },
  { id: 'arms', label: 'Arms', re: /arm|shoulder|bicep|tricep|hand|finger/i },
  { id: 'legs', label: 'Legs', re: /leg|thigh|calf|shin|foot|toe/i },
  { id: 'body', label: 'Body', re: /body|height|weight|muscle|bulk|slim|fat|size|scale/i },
  { id: 'other', label: 'Other', re: /.*/ }
];
function groupOf(name) {
  for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i].re.test(name)) return GROUPS[i].id;
  return 'other';
}

var model = null, ctxRef = null, controlsEl = null;
var dials = [];        // {mesh, index, name, group, value, rowEl}
var snapshot = [];     // {mesh, index, value} at enter, restored on exit
var favs = [];
var search = '';
var humanoid = {};
var boneFx = [];       // fallback: {bone, rest:Vector3, axis:'xz', value}
try { favs = JSON.parse(localStorage.getItem(FAV_KEY) || '[]'); } catch (e) { favs = []; }
function saveFavs() { try { localStorage.setItem(FAV_KEY, JSON.stringify(favs)); } catch (e) {} }
function isFav(name) { return favs.indexOf(name) >= 0; }

function collectDials() {
  dials = []; snapshot = [];
  if (!model) return;
  model.traverse(function (o) {
    if (!o.isMesh || !o.morphTargetInfluences || !o.morphTargetInfluences.length) return;
    var names = [];
    if (o.morphTargetDictionary) Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
    for (var i = 0; i < o.morphTargetInfluences.length; i++) {
      var nm = names[i] || ('morph_' + i);
      if (FC && FC.isExplicit && FC.isExplicit(nm)) continue;
      if (/puss|anus|anal|vagin|genital|penis|nipple|areola|clit|labia|erect|arous/i.test(nm)) continue;
      dials.push({ mesh: o, index: i, name: nm, group: groupOf(nm), value: o.morphTargetInfluences[i] });
      snapshot.push({ mesh: o, index: i, value: o.morphTargetInfluences[i] });
    }
  });
}
function setupBoneFallback() {
  boneFx = [];
  humanoid = HC ? HC.resolve(model) : {};
  function add(label, canonList, invert) {
    for (var i = 0; i < canonList.length; i++) {
      var b = humanoid[canonList[i]];
      if (b) { boneFx.push({ label: label, bone: b, rest: b.scale.clone(), value: 1, invert: !!invert }); return; }
    }
  }
  add('Chest (bone scale)', ['upperChest', 'chest']);
  add('Hips (bone scale)', ['hips']);
  add('Waist (bone scale)', ['spine'], true);
}
function applyBoneFx(fx) {
  var s = fx.invert ? (1 / fx.value) : fx.value;
  fx.bone.scale.set(fx.rest.x * s, fx.rest.y, fx.rest.z * s);
}

function setDial(d, v) {
  d.value = v;
  d.mesh.morphTargetInfluences[d.index] = v;
}
function rebuild() { if (controlsEl) { controlsEl.innerHTML = ''; buildUI(controlsEl); } }

function dialRow(el, d) {
  var ui = Lab.ui;
  var holder = document.createElement('div');
  var rowTop = ui.row(holder);
  var star = ui.button(rowTop, isFav(d.name) ? '★' : '☆', function () {
    var i = favs.indexOf(d.name);
    if (i >= 0) favs.splice(i, 1); else favs.push(d.name);
    saveFavs(); rebuild();
  });
  star.style.minWidth = '48px';
  var s = ui.slider(holder, d.name, -0.5, 1.5, 0.01, d.value, function (v) { setDial(d, v); });
  d._slider = s;
  el.appendChild(holder);
  return holder;
}
function groupSection(el, gid, label, list) {
  var ui = Lab.ui;
  if (!list.length) return;
  var head = ui.row(el);
  var title = document.createElement('span');
  title.className = 'lab-val';
  title.textContent = label + ' (' + list.length + ')';
  title.style.flex = '1';
  head.appendChild(title);
  ui.button(head, 'Random', function () {
    list.forEach(function (d) { var v = Math.random(); setDial(d, v); if (d._slider) d._slider.set(v); });
  });
  ui.button(head, 'Reset', function () {
    list.forEach(function (d) { setDial(d, 0); if (d._slider) d._slider.set(0); });
  });
  var q = search.trim().toLowerCase();
  list.forEach(function (d) {
    if (q && d.name.toLowerCase().indexOf(q) < 0) return;
    dialRow(el, d);
  });
}
function buildUI(el) {
  var ui = Lab.ui;
  if (!model) { ui.note(el, 'Loading model…'); return; }
  if (!dials.length) {
    ui.note(el, 'No morph targets on this model — driving bone-scale equivalents instead. Full morphs need a morph-bearing re-export (meshopt keeps morph targets; the shipped GLBs had them stripped for size).');
    if (!boneFx.length) { ui.note(el, 'No chest / hips / spine bones resolved on this rig either.'); return; }
    boneFx.forEach(function (fx) {
      ui.slider(el, fx.label, 0.7, 1.35, 0.01, fx.value, function (v) { fx.value = v; applyBoneFx(fx); });
    });
    ui.button(el, 'Reset bone scales', function () {
      boneFx.forEach(function (fx) { fx.value = 1; fx.bone.scale.copy(fx.rest); });
      rebuild();
    });
    return;
  }
  ui.note(el, dials.length + ' morph dials · range −0.5…1.5 (overdrive past 1 extrapolates)');
  var sRow = document.createElement('div');
  sRow.className = 'lab-row';
  var inp = document.createElement('input');
  inp.type = 'search'; inp.placeholder = 'Search morphs…'; inp.value = search;
  inp.className = 'lab-range';
  inp.setAttribute('aria-label', 'Search morphs');
  inp.addEventListener('input', function () { search = inp.value; rebuild(); var n = controlsEl.querySelector('input[type=search]'); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } });
  sRow.appendChild(inp);
  el.appendChild(sRow);
  var favList = dials.filter(function (d) { return isFav(d.name); });
  groupSection(el, 'fav', '★ Favorites', favList);
  GROUPS.forEach(function (g) {
    groupSection(el, g.id, g.label, dials.filter(function (d) { return d.group === g.id && !isFav(d.name); }));
  });
  var rr = ui.row(el);
  ui.button(rr, 'Randomize all', function () {
    dials.forEach(function (d) { var v = Math.random(); setDial(d, v); if (d._slider) d._slider.set(v); });
  });
  ui.button(rr, 'Reset all', function () {
    dials.forEach(function (d) { setDial(d, 0); if (d._slider) d._slider.set(0); });
  });
}

var lab = {
  title: 'Morph Studio',
  hint: '<b>Morph dials</b> grouped + searchable · <b>☆</b> pins a favorite · no morphs on this export? Bone-scale fallback for chest / hips / waist.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model;
    collectDials();
    boneFx = [];
    if (!dials.length) setupBoneFallback();
    if (controlsEl) { controlsEl.innerHTML = ''; buildUI(controlsEl); }
    ctx.toast(dials.length ? dials.length + ' morph dials' : 'No morphs — bone-scale fallback');
  },
  exit: function () {
    snapshot.forEach(function (s) { s.mesh.morphTargetInfluences[s.index] = s.value; });
    boneFx.forEach(function (fx) { fx.bone.scale.copy(fx.rest); });
    dials = []; snapshot = []; boneFx = [];
    model = null; ctxRef = null; controlsEl = null;
  },
  buildControls: function (el) { controlsEl = el; buildUI(el); }
};
lab._state = function () {
  return { morphs: dials.length, fallback: !dials.length && boneFx.length > 0, boneFx: boneFx.length,
    groups: GROUPS.map(function (g) { return g.id; }).filter(function (id) { return dials.some(function (d) { return d.group === id; }); }),
    favs: favs.length };
};
Lab.labs.morph = lab;
})();
