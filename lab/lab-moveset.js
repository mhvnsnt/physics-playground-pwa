/* Physics Playground — LAB: Moveset Viewer.
 * Uses lab/core/moveset.js. Pick a move, see its frame timeline
 * (startup / active / recovery), frame advantage, and a mannequin that
 * plays the move in real time or frame-by-frame. Import your own JSON. */
(function () {
'use strict';
if (!window.PhysicsLab || !window.Moveset) return;
var Lab = window.PhysicsLab, THREE = window.THREE, M = window.Moveset;

var sets = [], set = null, move = null, frame = 0, acc = 0, playing = false, speed = 1, loop = true;
var group = null, arm = null, fist = null, torso = null, dummy = null, hitFlash = 0;
var ui = {};
var COLORS = { startup: '#58a6ff', active: '#ff5470', recovery: '#9aa7b8', done: '#3fb950' };

function buildMannequin(scene) {
  group = new THREE.Group();
  var mat = new THREE.MeshStandardMaterial({ color: 0x8aa4c8, roughness: 0.6 });
  torso = new THREE.Mesh(new THREE.CapsuleGeometry ? new THREE.CapsuleGeometry(0.22, 0.7, 6, 12) : new THREE.CylinderGeometry(0.22, 0.22, 1.1, 12), mat);
  torso.position.set(-0.6, 1.05, 0);
  var head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 16, 12), mat);
  head.position.set(-0.6, 1.8, 0);
  arm = new THREE.Group(); arm.position.set(-0.45, 1.35, 0);
  var limb = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 1, 10), mat);
  limb.rotation.z = Math.PI / 2; limb.position.x = 0.5; limb.name = 'limb';
  fist = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 10), new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0x000000 }));
  fist.position.x = 1;
  arm.add(limb); arm.add(fist);
  dummy = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.6, 0.35), new THREE.MeshStandardMaterial({ color: 0x3a4456, roughness: 0.8 }));
  dummy.position.set(1.1, 0.8, 0);
  group.add(torso, head, arm, dummy);
  scene.add(group);
}
function poseAt(f) {
  if (!move) return;
  var ph = M.phaseAt(move, f), reach;
  if (ph === 'startup') reach = 0.25 - 0.15 * (f / move.startup);
  else if (ph === 'active') reach = 1.15;
  else if (ph === 'recovery') reach = 1.15 - 1.05 * ((f - move.startup - move.active) / move.recovery);
  else reach = 0.25;
  var low = move.props.indexOf('low') >= 0, mid = move.props.indexOf('mid') >= 0;
  arm.position.y = low ? 0.55 : mid ? 1.15 : 1.35;
  arm.scale.x = Math.max(0.1, reach);
  fist.scale.set(1 / arm.scale.x, 1, 1);
  fist.material.emissive.setHex(ph === 'active' ? 0xff2050 : 0x000000);
  if (ph === 'active') hitFlash = 1;
  dummy.material.color.setRGB(0.23 + 0.6 * hitFlash, 0.27, 0.34);
}
function drawTimeline() {
  var c = ui.canvas; if (!c || !move) return;
  var w = c.clientWidth || 300, h = 36, dpr = Math.min(window.devicePixelRatio || 1, 2);
  if (c.width !== Math.round(w * dpr)) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); }
  var g = c.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  var fw = w / move.total;
  [['startup', 0, move.startup], ['active', move.startup, move.active], ['recovery', move.startup + move.active, move.recovery]].forEach(function (s) {
    g.fillStyle = COLORS[s[0]]; g.fillRect(s[1] * fw, 6, s[2] * fw - 1, h - 12);
  });
  g.fillStyle = '#fff'; g.fillRect(Math.min(frame, move.total) * fw - 1, 0, 2, h);
  var ph = M.phaseAt(move, frame);
  ui.frameLbl.innerHTML = 'Frame <b>' + Math.min(frame + 1, move.total) + '</b> / ' + move.total + ' · <span style="color:' + COLORS[ph] + '">' + ph + '</span>';
}
function showStats() {
  if (!move) return;
  var adv = function (n) { return (n > 0 ? '+' : '') + n; };
  var rows = [['Damage', move.damage], ['Startup', move.startup + 'f'], ['Active', move.active + 'f'], ['Recovery', move.recovery + 'f'], ['Total', move.total + 'f']];
  if (move.hitstun) rows.push(['On hit', adv(M.advantage(move, false))]);
  if (move.blockstun) rows.push(['On block', adv(M.advantage(move, true))]);
  if (move.props.length) rows.push(['Tags', move.props.join(', ')]);
  ui.stats.innerHTML = '';
  rows.forEach(function (r) {
    var dt = document.createElement('dt'); dt.textContent = r[0];
    var dd = document.createElement('dd'); dd.textContent = r[1];
    ui.stats.appendChild(dt); ui.stats.appendChild(dd);
  });
}
function selectMove(m) {
  move = m; frame = 0; acc = 0; hitFlash = 0;
  if (ui.moves) Array.prototype.forEach.call(ui.moves.children, function (b) { b.classList.toggle('is-active', b.dataset.id === m.id); });
  showStats(); poseAt(0); drawTimeline();
}
function useSet(s) {
  set = s;
  if (!ui.moves) return;
  ui.moves.innerHTML = '';
  s.moves.forEach(function (m) {
    var b = Lab.ui.chip(ui.moves, m.name, false, function () { selectMove(m); });
    b.dataset.id = m.id;
  });
  if (s.moves.length) selectMove(s.moves[0]);
}
function loadSets(cb) {
  if (sets.length) { cb(); return; }
  fetch('content/movesets/index.json').then(function (r) { return r.json(); }).then(function (idx) {
    return Promise.all(idx.movesets.map(function (e) {
      return fetch(e.file).then(function (r) { return r.json(); }).then(function (j) { var s = M.load(j); s.name = e.name; return s; });
    }));
  }).then(function (all) { sets = all; cb(); }).catch(function () { cb(); });
}

var lab = {
  title: 'Moveset Viewer',
  hint: '<b>Pick a move</b> · Play or step frames · colors: <b style="color:#58a6ff">startup</b> <b style="color:#ff5470">active</b> <b style="color:#9aa7b8">recovery</b>.',
  enter: function (ctx) {
    if (!group) buildMannequin(ctx.scene);
    group.visible = true;
    ctx.camera.position.set(0.3, 1.5, 3.6); ctx.controls.target.set(0.25, 1.0, 0); ctx.controls.update();
    loadSets(function () {
      if (!sets.length) { ctx.toast('No movesets found'); return; }
      if (ui.setSel) {
        ui.setSel.innerHTML = '';
        sets.forEach(function (s, i) { var o = document.createElement('option'); o.value = i; o.textContent = s.name; ui.setSel.appendChild(o); });
      }
      useSet(sets[0]);
    });
  },
  exit: function () { if (group) group.visible = false; playing = false; ui = {}; },
  buildControls: function (el, ctx) {
    var U = Lab.ui;
    ui = {};
    var sr = U.row(el);
    ui.setSel = document.createElement('select'); ui.setSel.className = 'clip-select'; ui.setSel.setAttribute('aria-label', 'Moveset');
    ui.setSel.addEventListener('change', function () { useSet(sets[+ui.setSel.value]); });
    sr.appendChild(ui.setSel);
    var file = document.createElement('input'); file.type = 'file'; file.accept = '.json,application/json'; file.hidden = true;
    file.addEventListener('change', function () {
      var f = file.files[0]; if (!f) return;
      f.text().then(function (t) {
        var s = M.load(JSON.parse(t));
        if (!s.moves.length) throw new Error('no moves');
        s.name = f.name.replace(/\.json$/, '');
        sets.push(s);
        var o = document.createElement('option'); o.value = sets.length - 1; o.textContent = s.name; ui.setSel.appendChild(o);
        ui.setSel.value = sets.length - 1; useSet(s); ctx.toast('Imported ' + s.moves.length + ' moves');
      }).catch(function () { ctx.toast('Not a valid moveset JSON'); });
      file.value = '';
    });
    sr.appendChild(file);
    U.button(sr, 'Import JSON', function () { file.click(); });
    ui.moves = U.row(el, 'chip-row');
    var tl = document.createElement('div'); tl.className = 'mv-timeline';
    ui.canvas = document.createElement('canvas'); ui.canvas.className = 'mv-canvas'; ui.canvas.setAttribute('aria-label', 'Frame timeline');
    ui.frameLbl = document.createElement('div'); ui.frameLbl.className = 'mv-frame';
    tl.appendChild(ui.canvas); tl.appendChild(ui.frameLbl); el.appendChild(tl);
    ui.canvas.addEventListener('pointerdown', function (e) {
      if (!move) return;
      var r = ui.canvas.getBoundingClientRect();
      frame = Math.max(0, Math.min(move.total - 1, Math.floor((e.clientX - r.left) / r.width * move.total)));
      playing = false; ui.play.textContent = '▶ Play'; poseAt(frame); drawTimeline();
    });
    var pr = U.row(el);
    U.button(pr, '⏮', function () { frame = Math.max(0, frame - 1); playing = false; ui.play.textContent = '▶ Play'; poseAt(frame); drawTimeline(); }).setAttribute('aria-label', 'Previous frame');
    ui.play = U.button(pr, '▶ Play', function () {
      if (!move) return;
      if (!playing && frame >= move.total - 1) frame = 0;
      playing = !playing; ui.play.textContent = playing ? '❚❚ Pause' : '▶ Play';
    });
    U.button(pr, '⏭', function () { if (!move) return; frame = Math.min(move.total - 1, frame + 1); playing = false; ui.play.textContent = '▶ Play'; poseAt(frame); drawTimeline(); }).setAttribute('aria-label', 'Next frame');
    var lb = U.button(pr, 'Loop: on', function (on, b) { loop = on; b.textContent = on ? 'Loop: on' : 'Loop: off'; }, true);
    lb.setAttribute('aria-pressed', 'true');
    U.slider(el, 'Speed', 0.1, 1, 0.05, speed, function (v) { speed = v; });
    ui.stats = document.createElement('dl'); ui.stats.className = 'mv-stats'; el.appendChild(ui.stats);
    if (set) useSet(set);
  },
  update: function (dt) {
    if (!move || !group) return;
    hitFlash = Math.max(0, hitFlash - dt * 3);
    if (playing) {
      acc += dt * M.FPS * speed;
      while (acc >= 1) {
        acc -= 1; frame++;
        if (frame >= move.total) {
          if (loop) frame = 0;
          else { frame = move.total - 1; playing = false; if (ui.play) ui.play.textContent = '▶ Play'; break; }
        }
      }
      poseAt(frame);
      drawTimeline();
    } else poseAt(frame);
  }
};
lab._state = function () { return { move: move && move.id, frame: frame, playing: playing, sets: sets.length }; };
Lab.labs.moveset = lab;
})();
