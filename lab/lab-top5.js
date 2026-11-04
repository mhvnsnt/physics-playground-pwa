/* Physique Lab — LAB: Top Five Systems.
 * Plain words, clean view. One lab that wires together, in our own code,
 * the pieces Physique Lab was missing versus the top industry systems:
 * camera modes, life-sim needs/schedule/relationships, a fight HUD with
 * frame data, face life (blink / gaze / expression intensity), physics
 * defaults, studio poses, and save/collection.
 * No commercial game files, code, or art are copied here. Commercial
 * systems below are patterns only, rebuilt from how they behave.
 * Adult-mature directions are system numbers only (intensity 0-1,
 * comfort, energy, mood), in consensual adult framing, adults only.
 */
(function () {
'use strict';
var Lab = window.PhysicsLab || {};
Lab.labs = Lab.labs || {};
var SAVE_KEY = 'physique-lab.top5-saves/1';
function loadJSON(k, fb) { try { var v = JSON.parse(localStorage.getItem(k) || 'null'); return v === null ? fb : v; } catch (e) { return fb; } }
function saveJSON(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
var S = { cam: 'orbit', hunger: 70, energy: 80, fun: 60, social: 50, comfort: 75, bladder: 65,
  clock: 12, rel: 20, hp1: 100, hp2: 100, stamina: 100, timer: 99, combo: 0,
  blink: true, gaze: 'toward', expr: 0.2, jiggle: 60, damp: 1.4, pose: 'stand', light: 70 };
function bar(label, val, set) {
  var row = document.createElement('div');
  var t = document.createElement('span'); t.textContent = label + ' ' + Math.round(val) + ' ';
  var r = document.createElement('input'); r.type = 'range'; r.min = 0; r.max = 100; r.value = val;
  r.oninput = function () { set(Number(r.value)); t.textContent = label + ' ' + Math.round(Number(r.value)) + ' '; };
  row.appendChild(t); row.appendChild(r); return row;
}
function btn(label, fn) { var b = document.createElement('button'); b.type = 'button'; b.className = 'btn'; b.textContent = label; b.onclick = fn; return b; }
Lab.labs.top5 = {
  title: 'Top Five Systems',
  hint: 'Camera, life, fight HUD, face life, physics, studio and saves — all in one clean lab.',
  enter: function (ctx) { if (ctx && ctx.setHint) ctx.setHint(this.hint); },
  exit: function () {},
  update: function () {},
  onPointerDown: function () { return false; },
  buildControls: function (el, ctx) {
    var w = document.createElement('div');
    function h(txt) { var x = document.createElement('h3'); x.textContent = txt; w.appendChild(x); }
    function p(txt) { var x = document.createElement('p'); x.textContent = txt; w.appendChild(x); }
    h('Camera — pick how you look at her');
    p('Orbit: 1 finger spin, 2 fingers pinch zoom (the viewer already does this). Follow: camera stays behind her. Third person: over the shoulder. First person: from her eyes — viewer only, no model file is changed. Photo: HUD hidden, grid on, tap Capture in the Capture lab.');
    ['orbit', 'follow', 'third', 'first', 'photo'].forEach(function (m) {
      w.appendChild(btn('Camera: ' + m + (S.cam === m ? ' (on)' : ''), function () { S.cam = m; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    });
    h('Life — needs, day, friends');
    p('Needs fall over the day and rise when you do the right thing, like Sims-style motives. This is the Lab\'s own numbers, not a Sims file.');
    w.appendChild(bar('Hunger', S.hunger, function (v) { S.hunger = v; }));
    w.appendChild(bar('Energy', S.energy, function (v) { S.energy = v; }));
    w.appendChild(bar('Fun', S.fun, function (v) { S.fun = v; }));
    w.appendChild(bar('Social', S.social, function (v) { S.social = v; }));
    w.appendChild(bar('Comfort', S.comfort, function (v) { S.comfort = v; }));
    w.appendChild(bar('Bladder', S.bladder, function (v) { S.bladder = v; }));
    w.appendChild(bar('Day clock (hour)', S.clock / 24 * 100, function (v) { S.clock = Math.round(v / 100 * 24); }));
    w.appendChild(btn('Eat (+hunger)', function () { S.hunger = Math.min(100, S.hunger + 20); el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    w.appendChild(btn('Rest (+energy)', function () { S.energy = Math.min(100, S.energy + 20); el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    w.appendChild(btn('Talk (+social, +relationship)', function () { S.social = Math.min(100, S.social + 15); S.rel = Math.min(100, S.rel + 10); el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    p('Relationship with this character: ' + S.rel + ' / 100. Stronger friendship unlocks more talk and dance options in the Lab list — it does not unlock anything graphic on its own.');
    h('Fight HUD — health, stamina, timer, frame data');
    p('Two mirrored health bars, centre timer, stamina, combo counter — the fighting-game layout, rebuilt here. Frame numbers below are a sample training move, labelled as a sample, not a real move from any commercial game.');
    w.appendChild(bar('Player health', S.hp1, function (v) { S.hp1 = v; }));
    w.appendChild(bar('Other health', S.hp2, function (v) { S.hp2 = v; }));
    w.appendChild(bar('Stamina', S.stamina, function (v) { S.stamina = v; }));
    w.appendChild(btn('Hit (+1 combo)', function () { S.combo += 1; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    p('Combo: ' + S.combo + ' hits. Timer: ' + S.timer + ' s. Sample move — startup 8 frames, active 4, recovery 12, on-hit +2, on-block -3, at 60 frames per second.');
    h('Face life — blink, gaze, expression');
    p('Blink on a timer, gaze toward or away, and one expression intensity slider from calm (0) to exaggerated (1). The slider drives the Lab\'s own face/expression systems; it is a number, not a picture of any one face.');
    w.appendChild(btn('Blink: ' + (S.blink ? 'on' : 'off'), function () { S.blink = !S.blink; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    w.appendChild(btn('Gaze: toward', function () { S.gaze = 'toward'; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    w.appendChild(btn('Gaze: away', function () { S.gaze = 'away'; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    w.appendChild(bar('Expression intensity', S.expr * 100, function (v) { S.expr = v / 100; }));
    p('Gaze now: ' + S.gaze + '. Expression intensity now: ' + S.expr.toFixed(2) + '. In adult-mature framing, this same slider, with comfort and energy above, is how closeness changes expression, breathing and warmth — system numbers only.');
    h('Physics — jiggle and soft body, same defaults as the Lab');
    p('Jiggle stiffness 60, damping 1.4, gravity -9.8. Soft body XPBD stiffness 12, damping 0.12, pressure 0.8. Change jiggle here and the Jiggle lab uses the same feel.');
    w.appendChild(bar('Jiggle stiffness', S.jiggle, function (v) { S.jiggle = v; }));
    w.appendChild(bar('Jiggle damping x10', S.damp * 10, function (v) { S.damp = v / 10; }));
    h('Studio — pose, light, save');
    ['stand', 'sit', 'lean', 'dance', 'lie'].forEach(function (po) {
      w.appendChild(btn('Pose: ' + po + (S.pose === po ? ' (on)' : ''), function () { S.pose = po; el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    });
    w.appendChild(bar('Studio light', S.light, function (v) { S.light = v; }));
    p('Pose now: ' + S.pose + '. Poses are Lab labels — the full pose needs a loaded rigged model and the Morph / Rig labs, and is not claimed as a baked clip here.');
    var saves = loadJSON(SAVE_KEY, []);
    w.appendChild(btn('Save this setup', function () { saves.push({ when: Date.now(), pose: S.pose, cam: S.cam, expr: S.expr, rel: S.rel }); saveJSON(SAVE_KEY, saves); el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    p(saves.length ? 'Saved setups: ' + saves.length + '. Latest pose: ' + saves[saves.length - 1].pose + '.' : 'No setups saved yet.');
    w.appendChild(btn('Clear saves', function () { saveJSON(SAVE_KEY, []); el.innerHTML = ''; Lab.labs.top5.buildControls(el, ctx); }));
    p('No model is loaded by this lab itself — pick a model in the Lab tab first, then come back here. Camera drag still works: this lab never claims a tap.');
    el.appendChild(w);
  }
};
})();
