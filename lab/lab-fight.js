/* Physics Playground — LAB: Fight & AI.
 * Two models on stage driven by lab/core/fight-ai.js (deterministic 60 Hz
 * fight sim + utility AI). Models with clips (e.g. CC0 Quaternius) play
 * Idle / Walk / attack / hit / death clips timed to each move's frame data;
 * rigs without clips get procedural strikes, flinches and KO via rig.js roles.
 * Includes a headless AI test harness (batch sims -> win rates / hit stats). */
(function () {
'use strict';
if (!window.PhysicsLab || !window.FightCore || !window.Moveset) return;
var Lab = window.PhysicsLab, THREE = window.THREE, FC = window.FightCore, M = window.Moveset, RC = window.RigCore;

var ctxRef = null, controlsEl = null, moves = null;
var pick = { A: 'Warrior', B: 'Rogue' }, style = { A: 'aggressive', B: 'defensive' };
var match = null, running = false, acc = 0, speed = 1, seed = 1;
var F = { A: null, B: null };       // visual fighters
var added = [];                     // objects we added to the scene
var hud = null, ui = {};

function loadMoves(cb) {
  if (moves) { cb(); return; }
  fetch('content/movesets/sample-brawler.json').then(function (r) { return r.json(); })
    .then(function (j) { moves = M.load(j).moves; cb(); }).catch(function () { ctxRef && ctxRef.toast('Moveset failed to load'); });
}
function findClip(obj, res) {
  var a = obj.animations || [];
  for (var i = 0; i < res.length; i++) for (var k = 0; k < a.length; k++) if (res[i].test(a[k].name)) return a[k];
  return null;
}
function makeVisual(obj) {
  var v = { obj: obj, mixer: null, clips: {}, cur: null, curKey: '', bones: {}, rest: {} };
  if (obj.animations && obj.animations.length) {
    var clips = {
      idle: findClip(obj, [/Idle_Attacking|Attacking_Idle/i, /Idle$/i, /idle/i]),
      walk: findClip(obj, [/\|Walk$/i, /walk/i]),
      punch: findClip(obj, [/Punch/i, /attack/i]),
      heavy: findClip(obj, [/Sword_Attack$|Dagger_Attack$/i, /Attack/i, /Punch/i]),
      low: findClip(obj, [/Sword_AttackFast|Dagger_Attack2/i, /Attack/i, /Punch/i]),
      hit: findClip(obj, [/RecieveHit$|ReceiveHit$/i, /hit/i]),
      ko: findClip(obj, [/Death/i, /die/i])
    };
    /* FIGHT-CLIPS 2026-11-19: a mixer is only useful if the model has at
     * least one real fight move (attack, hit or KO). A rig with only
     * idle/walk clips (e.g. Scarlett: ScarlettIdle + ScarlettWalk)
     * would play its idle clip for every punch, hit and KO — the old
     * rule took the mixer path for ANY animation, so it never fought
     * procedurally. With no fight clip it falls through to the
     * clipless procedural branch below, as the lab promises. */
    if (clips.punch || clips.heavy || clips.low || clips.hit || clips.ko) {
      v.mixer = new THREE.AnimationMixer(obj);
      v.clips = clips;
    }
  }
  if (!v.mixer && RC) {
    var names = {}; obj.traverse(function (o) { if (o.isBone && !names[o.name]) names[o.name] = o; });
    var map = RC.analyze(Object.keys(names));
    ['rightUpperArm', 'rightLowerArm', 'leftUpperArm', 'spine', 'chest', 'rightUpperLeg'].forEach(function (r) {
      if (map[r]) { v.bones[r] = names[map[r]]; v.rest[r] = names[map[r]].quaternion.clone(); }
    });
  }
  return v;
}
function playClip(v, key, durSec, once) {
  if (!v.mixer) return;
  var clip = v.clips[key] || v.clips.idle; if (!clip) return;
  if (v.curKey === key && !once) return;
  var act = v.mixer.clipAction(clip);
  act.reset();
  act.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat);
  act.clampWhenFinished = !!once;
  act.timeScale = durSec ? clip.duration / durSec : 1;
  if (v.cur && v.cur !== act) act.crossFadeFrom(v.cur, 0.12, false);
  act.play();
  v.cur = act; v.curKey = key;
}
var _q = new THREE.Quaternion(), _e = new THREE.Euler();
function procPose(v, f, t) {
  /* clipless rigs: rest + procedural offsets */
  Object.keys(v.bones).forEach(function (r) { v.bones[r].quaternion.copy(v.rest[r]); });
  var arm = v.bones.rightUpperArm, sp = v.bones.chest || v.bones.spine, leg = v.bones.rightUpperLeg;
  var guard = Math.sin(t * 3) * 0.04;
  if (v.bones.leftUpperArm) { _q.setFromEuler(_e.set(-0.9 + guard, 0, 0)); v.bones.leftUpperArm.quaternion.multiply(_q); }
  if (f.state === 'attack' && f.move) {
    var ph = f.phase(), k = ph === 'startup' ? f.f / f.move.startup * 0.3 : ph === 'active' ? 1 : Math.max(0, 1 - (f.f - f.move.startup - f.move.active) / f.move.recovery);
    var low = f.move.props.indexOf('low') >= 0;
    if (low && leg) { _q.setFromEuler(_e.set(-1.3 * k, 0, 0)); leg.quaternion.multiply(_q); }
    else if (arm) { _q.setFromEuler(_e.set(-1.5 * k, 0, 0)); arm.quaternion.multiply(_q); }
    if (sp) { _q.setFromEuler(_e.set(0.15 * k, 0, 0)); sp.quaternion.multiply(_q); }
  } else if (arm) { _q.setFromEuler(_e.set(-0.9 - guard, 0, 0)); arm.quaternion.multiply(_q); }
  if (f.state === 'stun' && sp) { _q.setFromEuler(_e.set(-0.35, 0, 0)); sp.quaternion.multiply(_q); }
  if (f.blocking && sp) { _q.setFromEuler(_e.set(-0.15, 0, 0)); sp.quaternion.multiply(_q); }
}
function syncVisual(id, dt, t) {
  var v = F[id], f = match[id === 'A' ? 'a' : 'b'], o = v.obj;
  o.position.x = f.x; o.position.z = 0;
  o.rotation.set(0, f.dir > 0 ? Math.PI / 2 : -Math.PI / 2, 0);
  var ko = match.over && match.winner !== id && match.winner !== 'draw';
  if (v.mixer) {
    if (ko) playClip(v, 'ko', 0, true);
    else if (f.state === 'attack' && f.move && f.f <= 1) {
      var key = f.move.props.indexOf('low') >= 0 ? 'low' : f.move.damage >= 20 ? 'heavy' : 'punch';
      playClip(v, key, f.move.total / 60, true); v.curKey = 'atk';
    } else if (f.state === 'stun' && v.curKey !== 'hit') playClip(v, 'hit', 0.45, true);
    else if (f.state === 'walk' && v.curKey !== 'atk') playClip(v, 'walk');
    else if ((f.state === 'idle' || f.state === 'block') && (v.curKey === 'walk' || (v.cur && !v.cur.isRunning()))) playClip(v, 'idle');
    v.mixer.update(dt);
  } else {
    procPose(v, f, t);
    if (ko) { o.rotation.x = -Math.PI / 2 * 0.95; o.position.y = o.userData.basePos.y + 0.15; }
    else { o.rotation.x = 0; o.position.y = o.userData.basePos.y; }
  }
}
function updateHud() {
  if (!hud || !match) return;
  hud.querySelector('.hp-a i').style.width = match.a.hp + '%';
  hud.querySelector('.hp-b i').style.width = match.b.hp + '%';
  hud.querySelector('.fh-time').textContent = match.over ? (match.winner === 'draw' ? 'DRAW' : (match.winner === 'A' ? pick.A : pick.B) + ' WINS') : Math.max(0, Math.ceil((match.maxFrames - match.frame) / 60));
}
function buildHud(wrap) {
  hud = document.createElement('div'); hud.className = 'fight-hud';
  hud.innerHTML = '<div class="fh-side"><span class="fh-name fh-a"></span><span class="hp hp-a"><i></i></span></div>' +
    '<div class="fh-time">60</div><div class="fh-side fh-right"><span class="fh-name fh-b"></span><span class="hp hp-b"><i></i></span></div>';
  wrap.appendChild(hud);
  hud.querySelector('.fh-a').textContent = pick.A; hud.querySelector('.fh-b').textContent = pick.B;
}
function stageFighters(cb) {
  var models = Lab.models, ea = models.filter(function (m) { return m.name === pick.A; })[0], eb = models.filter(function (m) { return m.name === pick.B; })[0];
  if (!ea || !eb || ea === eb) { ctxRef.toast('Pick two different fighters'); return; }
  clearStage();
  Lab.loadModel(ea, function (oa) {
    if (!oa || !ctxRef) return;
    Lab.loadModel(eb, function (ob) {
      if (!ob || !ctxRef) return;
      [oa, ob].forEach(function (o) {
        Lab.restoreObject(o); o.visible = true;
        if (o.parent !== ctxRef.scene) { ctxRef.scene.add(o); added.push(o); }
      });
      F.A = makeVisual(oa); F.B = makeVisual(ob);
      if (hud) { hud.querySelector('.fh-a').textContent = pick.A; hud.querySelector('.fh-b').textContent = pick.B; }
      newMatch(); cb && cb();
    });
  });
}
function clearStage() {
  ['A', 'B'].forEach(function (id) {
    var v = F[id]; if (!v) return;
    if (v.mixer) { v.mixer.stopAllAction(); v.mixer.uncacheRoot(v.obj); }
    Lab.restoreObject(v.obj); F[id] = null;
  });
  added.forEach(function (o) { if (o.parent) o.parent.remove(o); }); added = [];
  if (ctxRef && ctxRef.model) ctxRef.model.visible = false;
}
function newMatch() {
  match = new FC.Match({ moves: moves, styleA: style.A, styleB: style.B, seed: seed++ });
  acc = 0; ['A', 'B'].forEach(function (id) { if (F[id]) { F[id].curKey = ''; } });
  running = true; if (ui.play) ui.play.textContent = '❚❚ Pause';
  updateHud(); if (ui.log) ui.log.innerHTML = '';
}
function logEvents(from) {
  if (!ui.log) return;
  for (var i = from; i < match.events.length; i++) {
    var e = match.events[i]; if (e.ev === 'attack') continue;
    var li = document.createElement('li');
    li.textContent = (e.t / 60).toFixed(1) + 's  ' + (e.who === 'A' ? pick.A : pick.B) + ' ' + e.move + (e.ev === 'hit' ? ' hits −' + e.dmg : ' blocked');
    li.className = e.ev; ui.log.insertBefore(li, ui.log.firstChild);
    while (ui.log.children.length > 6) ui.log.removeChild(ui.log.lastChild);
  }
}
function select(el, label, opts, val, on) {
  var row = document.createElement('label'); row.className = 'fight-sel';
  var sp = document.createElement('span'); sp.textContent = label; row.appendChild(sp);
  var s = document.createElement('select'); s.className = 'clip-select';
  opts.forEach(function (o) { var op = document.createElement('option'); op.value = o; op.textContent = o; s.appendChild(op); });
  s.value = val; s.addEventListener('change', function () { on(s.value); }); row.appendChild(s); el.appendChild(row); return s;
}
function buildControls(el) {
  var U = Lab.ui; el.innerHTML = ''; ui = {};
  var names = Lab.models.map(function (m) { return m.name; }), styles = Object.keys(FC.STYLES);
  var g = document.createElement('div'); g.className = 'fight-grid'; el.appendChild(g);
  ui.selA = select(g, 'Fighter A', names, pick.A, function (v) { pick.A = v; stageFighters(); });
  ui.selB = select(g, 'Fighter B', names, pick.B, function (v) { pick.B = v; stageFighters(); });
  select(g, 'AI A', styles, style.A, function (v) { style.A = v; if (match) newMatch(); });
  select(g, 'AI B', styles, style.B, function (v) { style.B = v; if (match) newMatch(); });
  var r = U.row(el);
  ui.play = U.button(r, '❚❚ Pause', function () { running = !running; ui.play.textContent = running ? '❚❚ Pause' : '▶ Resume'; });
  U.button(r, 'New round', function () { if (match) newMatch(); }).dataset.act = 'round';
  U.slider(el, 'Sim speed', 0.25, 3, 0.25, speed, function (v) { speed = v; });
  ui.log = document.createElement('ul'); ui.log.className = 'fight-log'; el.appendChild(ui.log);
  var h = document.createElement('div'); h.className = 'lab-sub'; h.textContent = 'AI test harness'; el.appendChild(h);
  var hr = U.row(el);
  U.button(hr, 'Run 200 sims', function () {
    if (!moves) return;
    var t0 = performance.now(), res = FC.batch(moves, style.A, style.B, 200, 1000);
    lab._lastBatch = res;
    ui.batch.innerHTML = '';
    [['Matchup', style.A + ' vs ' + style.B], ['Wins A / B / draw', res.A + ' / ' + res.B + ' / ' + res.draw],
     ['Win rate A', Math.round(res.A / res.n * 100) + '%'], ['Avg round', res.avgSeconds.toFixed(1) + ' s'],
     ['Hits A / B', res.hitsA + ' / ' + res.hitsB], ['Blocked A / B', res.blockedA + ' / ' + res.blockedB],
     ['Whiffs A / B', res.whiffsA + ' / ' + res.whiffsB], ['Sim time', Math.round(performance.now() - t0) + ' ms']
    ].forEach(function (x) { var dt = document.createElement('dt'); dt.textContent = x[0]; var dd = document.createElement('dd'); dd.textContent = x[1]; ui.batch.appendChild(dt); ui.batch.appendChild(dd); });
  }).dataset.act = 'batch';
  ui.batch = document.createElement('dl'); ui.batch.className = 'mv-stats'; el.appendChild(ui.batch);
  U.note(el, 'Fighters with animation clips (CC0 Quaternius) play Idle/Walk/attack/hit/death clips timed to the moveset frame data; rigs without clips use procedural strikes. Uses content/movesets/sample-brawler.json.');
}

var lab = {
  title: 'Fight & AI',
  hint: '<b>Two AI fighters</b> spar using moveset frame data · pick fighters + AI styles · run the <b>harness</b> for win rates.',
  enter: function (ctx) {
    ctxRef = ctx; if (ctx.model) ctx.model.visible = false;
    ctx.camera.position.set(0, 1.4, 4.6); ctx.controls.target.set(0, 0.95, 0); ctx.controls.update();
    buildHud(ctx.wrap);
    loadMoves(function () { stageFighters(); });
  },
  exit: function () {
    clearStage(); running = false; match = null;
    if (hud) { hud.remove(); hud = null; }
    ctxRef = null; controlsEl = null;
  },
  buildControls: function (el) { controlsEl = el; buildControls(el); },
  update: function (dt) {
    if (!match || !F.A || !F.B) return;
    var t = performance.now() / 1000, from = match.events.length;
    if (running && !match.over) {
      acc += dt * speed;
      var n = 0;
      while (acc >= 1 / 60 && n < 12) { match.step(); acc -= 1 / 60; n++; }
      if (n === 12) acc = 0;
    }
    syncVisual('A', dt * speed, t); syncVisual('B', dt * speed, t);
    logEvents(from); updateHud();
  }
};
lab._state = function () {
  return match ? { frame: match.frame, hpA: match.a.hp, hpB: match.b.hp, xA: match.a.x, xB: match.b.x, over: match.over, winner: match.winner,
    events: match.events.length, clipsA: !!(F.A && F.A.mixer), clipsB: !!(F.B && F.B.mixer), running: running, batch: lab._lastBatch || null } : null;
};
Lab.labs.fight = lab;
})();
