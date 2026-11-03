/* Physics Playground — LAB: Autonomic & Bio.
 * The rest of Funnel-and-rod, so the port is complete (see
 * docs/FUNNEL-PORT-MAP.md):
 *  - hooks/useAutonomicSystem.ts: sympathetic drive from strain + trauma,
 *    saturation rises fast (lerp 0.5/s) and decays slow (0.05/s), metabolic
 *    heat = 37 + saturation*1.5 + strain, evaporative cooling via
 *    perspiration, respiration 12 + saturation*30 + trauma*15 breaths/min,
 *    heart rate -> 60 + saturation*100 + trauma*40.
 *  - store/physicsStore.ts entity fields: entityHeartRate (60),
 *    systemSaturation, metabolicHeat (37), chestVolume, entityTemperature,
 *    entityOxygen, currentStrain, tissueTrauma, plus behavior params
 *    panicThreshold / aggression / reactionSpeed / willpower and
 *    jiggleAmplitude.
 *  - workers/hiveMind.worker.ts behavior model: per-entity stress ->
 *    panic past panicThreshold scales aggression-driven jitter.
 *  - hooks/useVolumetricBulge.ts: soft body scale bulge driven by
 *    proximity/pressure — here the blob bulges with chest volume +
 *    saturation (shader-uniform original reduced to the same math on
 *    mesh scale, documented in the port map).
 *  - utils/HematomaCanvas.ts: impact-driven bruise accumulation with
 *    diffusion + slow fade — here a 2D canvas diffusion sim whose average
 *    intensity tints the blob (and the Funnel lab, via Lab.funnel.setBruise).
 *  - utils/emotionParser.ts + services/AutonomicFACSController.ts: FACS
 *    preset payloads (standard_blendshapes) applied to the loaded model's
 *    morphs through lab/core/face.js (FaceCore.resolve), with the
 *    original's asymmetry engine (non-dominant side weakened 5–10%).
 *  - utils/proceduralAudio.ts + audio.ts: Kinetic Acoustic Synthesis —
 *    impact energy E=0.5*m*v^2, 50 ms throttle, bandpass flesh/bone
 *    timbres; plus a respiratory tone tied to chest volume. Mute by
 *    default; one toggle button creates the AudioContext (user gesture).
 *  - components/TelemetryHUD/UI.tsx: live readout panel, vanilla DOM.
 * Strain/trauma inputs come from the Funnel lab telemetry when it has
 * run (Lab.funnel.telemetry()), else from this lab's own Impact button
 * and the Strain slider. */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

/* store defaults */
var S = {
  saturation: 0, heat: 37, chestVolume: 0.8, heartRate: 60,
  temperature: 37, oxygen: 1, strain: 0, trauma: 0, perspiration: 0.2,
  panicThreshold: 0.5, aggression: 0.5, reactionSpeed: 0.5, willpower: 0.5,
  jiggleAmplitude: 1.0, clock: 0
};
var _T = null, _ctx = null;
var group = null, blob = null, blobBase = null, heart = null;
var blobVel = 0;
var teleEl = null;
var audio = { ctx: null, master: null, on: false, lastImpact: 0, respOsc: null, respGain: null, engine: 'zzfx' };
var morphMeshes = [];
var emotion = 'neutral';
var bruiseCanvas = null, bruiseCtx = null, bruiseLevel = 0;
var BR = 32; // bruise diffusion grid (HematomaCanvas is 1024px GPU; CPU port at 32x32, same math)

function buildScene(T, scene) {
  group = new T.Group();
  blob = new T.Mesh(new T.IcosahedronGeometry(0.55, 3),
    new T.MeshStandardMaterial({ color: 0xff7086, roughness: 0.35, metalness: 0.05 }));
  blob.position.set(-0.9, 0.9, 0);
  blobBase = blob.scale.clone();
  group.add(blob);
  heart = new T.Mesh(new T.SphereGeometry(0.22, 20, 14),
    new T.MeshStandardMaterial({ color: 0xd21f3c, roughness: 0.3, emissive: 0x40000a }));
  heart.position.set(0.85, 1.15, 0);
  group.add(heart);
  scene.add(group);
  bruiseCanvas = document.createElement('canvas');
  bruiseCanvas.width = bruiseCanvas.height = BR;
  bruiseCtx = bruiseCanvas.getContext('2d');
  bruiseCtx.fillStyle = '#000'; bruiseCtx.fillRect(0, 0, BR, BR);
}

/* HematomaCanvas: diffuse + accumulate + age/fade */
function bruiseImpact(intensity) {
  if (!bruiseCtx) return;
  var x = BR / 2 + (Math.random() - 0.5) * BR * 0.5, y = BR / 2 + (Math.random() - 0.5) * BR * 0.5;
  var g = bruiseCtx.createRadialGradient(x, y, 0, x, y, 4);
  g.addColorStop(0, 'rgba(255,255,255,' + Math.min(1, intensity) + ')');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  bruiseCtx.fillStyle = g;
  bruiseCtx.fillRect(0, 0, BR, BR);
  playImpact(0.5 + intensity, 1, false);
}
function bruiseStep(dt) {
  if (!bruiseCtx) return;
  var img = bruiseCtx.getImageData(0, 0, BR, BR), d = img.data;
  var src = new Uint8ClampedArray(d);
  var sum = 0;
  for (var y = 0; y < BR; y++) for (var x = 0; x < BR; x++) {
    var i = (y * BR + x) * 4;
    var l = src[((y * BR + Math.max(0, x - 1))) * 4], r = src[((y * BR + Math.min(BR - 1, x + 1))) * 4];
    var u = src[((Math.max(0, y - 1) * BR + x)) * 4], dn = src[((Math.min(BR - 1, y + 1) * BR + x)) * 4];
    var diffused = src[i] + ((l + r + u + dn) / 4 - src[i]) * Math.min(1, dt * 2); // HematomaCanvas spread rate
    d[i] = d[i + 1] = d[i + 2] = Math.max(0, diffused - dt * 6); // slow fade/age
    sum += d[i];
  }
  bruiseCtx.putImageData(img, 0, 0);
  bruiseLevel = sum / (BR * BR * 255);
  if (blob) blob.material.color.setRGB(1 - bruiseLevel * 0.45, 0.44 * (1 - bruiseLevel * 0.7) + bruiseLevel * 0.12, 0.53 * (1 - bruiseLevel * 0.3));
  if (Lab.funnel) Lab.funnel.setBruise(bruiseLevel);
}

/* ZzFX keeps its AudioContext in a script-lexical binding (zzfxX), not
 * on window — reach it by bare identifier, guarded, and resume it from
 * user gestures so impact synths are not stuck in the autoplay-suspended
 * state. */
function zzfxResume() {
  try {
    if (typeof zzfxX !== 'undefined' && zzfxX.state === 'suspended') zzfxX.resume();
  } catch (e) {}
}

/* proceduralAudio.ts: E = 0.5*m*v^2, throttled, flesh vs bone timbre */
function ensureAudio() {
  if (audio.ctx) return true;
  try {
    var AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return false;
    audio.ctx = new AC();
    audio.master = audio.ctx.createGain();
    audio.master.gain.value = 0.4;
    audio.master.connect(audio.ctx.destination);
    audio.respOsc = audio.ctx.createOscillator();
    audio.respOsc.type = 'sine'; audio.respOsc.frequency.value = 55;
    audio.respGain = audio.ctx.createGain(); audio.respGain.gain.value = 0;
    audio.respOsc.connect(audio.respGain); audio.respGain.connect(audio.master);
    audio.respOsc.start();
    return true;
  } catch (e) { return false; }
}
function playImpact(velocity, mass, isBone) {
  if (!audio.on || !audio.ctx) return;
  var now = performance.now();
  if (now - audio.lastImpact < 50) return; // 20 Hz throttle (original)
  var energy = 0.5 * mass * velocity * velocity;
  if (energy < 0.1) return;
  audio.lastImpact = now;
  /* Top-50 wiring: ZzFX (vendored, MIT) is the default impact synth —
   * energy-mapped one-shot presets. The hand-rolled oscillator synth
   * below remains as the fallback engine (panel toggle). */
  if (audio.engine === 'zzfx' && window.zzfx) {
    zzfxResume();
    var vol = Math.min(0.9, 0.15 + energy * 0.2);
    if (isBone) {
      // bright woody click: triangle, fast drop, slight crunch
      window.zzfx([vol, 0.08, 750 + Math.min(energy * 60, 1800), 0.005, 0.02, 0.09, 4, 1.2, -6, 0, 0, 0, 0, 0.1, 0, 0.4, 0, 0.6, 0.05]);
    } else {
      // soft flesh thump: sine with a deep pitch drop
      window.zzfx([vol, 0.05, 130 + Math.min(energy * 25, 260), 0.008, 0.04, 0.16, 2, 1, -7, 0, 0, 0, 0, 0, 0, 0, 0, 0.7, 0.04]);
    }
    if (window.console) console.info('[zzfx] impact', isBone ? 'bone' : 'flesh', 'energy', energy.toFixed(2));
    return;
  }
  var t = audio.ctx.currentTime;
  var osc = audio.ctx.createOscillator(), gain = audio.ctx.createGain(), filter = audio.ctx.createBiquadFilter();
  osc.connect(filter); filter.connect(gain); gain.connect(audio.master);
  if (isBone) {
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(800 + Math.min(energy * 50, 2000), t);
    osc.frequency.exponentialRampToValueAtTime(100, t + 0.1);
    filter.type = 'bandpass'; filter.frequency.value = 2000; filter.Q.value = 1;
  } else {
    osc.type = 'sine';
    osc.frequency.setValueAtTime(160 + Math.min(energy * 30, 300), t);
    osc.frequency.exponentialRampToValueAtTime(50, t + 0.18);
    filter.type = 'lowpass'; filter.frequency.value = 700;
  }
  gain.gain.setValueAtTime(0, t);
  gain.gain.linearRampToValueAtTime(Math.min(0.7, energy * 0.25), t + 0.008);
  gain.gain.exponentialRampToValueAtTime(0.001, t + (isBone ? 0.12 : 0.2));
  osc.start(t); osc.stop(t + 0.25);
}
/* funnel lab impact hook */
window.__funnelAudio = function (v) { playImpact(v * 3, 1, false); };

/* emotionParser presets (FACS payloads) + asymmetry engine */
var EMOTIONS = {
  neutral: { browInnerUp: 0, jawOpen: 0, mouthSmileLeft: 0, mouthSmileRight: 0, eyeWideLeft: 0, eyeWideRight: 0, browDownLeft: 0, browDownRight: 0, cheekPuff: 0 },
  joy: { mouthSmileLeft: 0.85, mouthSmileRight: 0.85, cheekSquintLeft: 0.5, cheekSquintRight: 0.5, jawOpen: 0.25 },
  fear: { browInnerUp: 0.9, eyeWideLeft: 0.95, eyeWideRight: 0.95, jawOpen: 0.55, mouthStretchLeft: 0.5, mouthStretchRight: 0.5 },
  anger: { browDownLeft: 0.9, browDownRight: 0.9, eyeSquintLeft: 0.5, eyeSquintRight: 0.5, mouthPressLeft: 0.6, mouthPressRight: 0.6, jawOpen: 0.1 },
  surprise: { browInnerUp: 1, eyeWideLeft: 0.8, eyeWideRight: 0.8, jawOpen: 0.8 }
};
function applyEmotion(name) {
  emotion = name;
  var payload = EMOTIONS[name] || {};
  var asym = 0.05 + Math.random() * 0.05;             // emotionParser asymmetry engine
  var dominant = Math.random() > 0.5 ? 'Left' : 'Right';
  morphMeshes.forEach(function (mm) {
    Object.keys(payload).forEach(function (ch) {
      var idx = mm.map[ch];
      if (idx === undefined) return;
      var v = payload[ch];
      if ((ch.indexOf('Left') > 0 && dominant === 'Right') || (ch.indexOf('Right') > 0 && dominant === 'Left')) v *= (1 - asym);
      mm.mesh.morphTargetInfluences[idx] = v;
    });
  });
  if (_ctx) _ctx.toast('Emotion: ' + name + (morphMeshes.length ? '' : ' (no morph model — telemetry only)'));
}

/* hiveMind.worker behavior: stress -> panic jitter */
function behaviorJitter() {
  var stress = S.saturation * (1 - S.willpower * 0.4);
  if (stress <= S.panicThreshold) return 0;
  return (stress - S.panicThreshold) * S.aggression * (1 + S.reactionSpeed);
}

var lab = {
  title: 'Autonomic & Bio',
  hint: 'Autonomic sim from the Funnel sim: strain &amp; impacts drive saturation, heart rate, heat and breathing. <b>Impact</b> bruises (Hematoma) and thumps (procedural audio, off by default). Emotion presets drive a loaded model\u2019s face.',

  enter: function (ctx) {
    _T = ctx.THREE; _ctx = ctx;
    if (!group) buildScene(_T, ctx.scene);
    else if (!group.parent) ctx.scene.add(group);
    group.visible = true;
    ctx.camera.position.set(0, 1.5, 3.6);
    ctx.controls.target.set(0, 0.95, 0);
    ctx.controls.update();
    /* collect morph meshes from the loaded model (emotionParser path) */
    morphMeshes = [];
    if (ctx.model && window.FaceCore) {
      ctx.model.visible = true;
      ctx.model.traverse(function (o) {
        if (o.isMesh && o.morphTargetInfluences && o.morphTargetInfluences.length && o.morphTargetDictionary) {
          var names = [];
          Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
          morphMeshes.push({ mesh: o, map: window.FaceCore.resolve(names) });
        }
      });
    }
  },

  exit: function (ctx) {
    if (group) group.visible = false;
    if (audio.respGain) audio.respGain.gain.value = 0;
    morphMeshes.forEach(function (mm) { Object.keys(mm.map).forEach(function (k) { mm.mesh.morphTargetInfluences[mm.map[k]] = 0; }); });
    morphMeshes = [];
    _ctx = null;
  },

  buildControls: function (el, ctx) {
    UI.note(el, 'Drives (useAutonomicSystem inputs):');
    UI.slider(el, 'Strain', 0, 1, 0.02, S.strain, function (v) { S.strain = v; });
    UI.slider(el, 'Tissue trauma', 0, 1, 0.02, S.trauma, function (v) { S.trauma = v; });
    UI.slider(el, 'Perspiration (cooling)', 0, 1, 0.02, S.perspiration, function (v) { S.perspiration = v; });
    UI.note(el, 'Behavior (hiveMind / store):');
    UI.slider(el, 'Panic threshold', 0, 1, 0.05, S.panicThreshold, function (v) { S.panicThreshold = v; });
    UI.slider(el, 'Aggression', 0, 1, 0.05, S.aggression, function (v) { S.aggression = v; });
    UI.slider(el, 'Reaction speed', 0, 1, 0.05, S.reactionSpeed, function (v) { S.reactionSpeed = v; });
    UI.slider(el, 'Willpower', 0, 1, 0.05, S.willpower, function (v) { S.willpower = v; });
    UI.slider(el, 'Jiggle amplitude', 0, 3, 0.1, S.jiggleAmplitude, function (v) { S.jiggleAmplitude = v; });
    var r = UI.row(el);
    UI.button(r, 'Impact!', function () { bruiseImpact(0.5 + S.strain * 0.5); S.trauma = Math.min(1, S.trauma + 0.25); });
    UI.button(r, 'Calm', function () { S.trauma = 0; S.strain = 0; });
    UI.button(el, 'Procedural audio: OFF', function (on, b) {
      audio.on = on;
      if (on && !ensureAudio()) { audio.on = false; b.setAttribute('aria-pressed', 'false'); ctx.toast('No WebAudio here'); return; }
      if (audio.ctx && audio.ctx.state === 'suspended') audio.ctx.resume();
      if (on) zzfxResume(); // unlock the ZzFX context inside the gesture
      b.textContent = 'Procedural audio: ' + (on ? 'ON' : 'OFF');
    }, true);
    var engBtn = UI.button(el, 'Impact engine: ZzFX', function (on, b) {
      audio.engine = on ? 'zzfx' : 'procedural';
      b.textContent = 'Impact engine: ' + (on ? 'ZzFX' : 'Procedural');
      if (on) zzfxResume();
    }, true);
    engBtn.setAttribute('aria-pressed', 'true'); // ZzFX is the default engine
    UI.note(el, 'Emotion / FACS (emotionParser presets):');
    var er = UI.row(el, 'chip-row');
    Object.keys(EMOTIONS).forEach(function (n) {
      UI.chip(er, n, n === emotion, function (on, b) {
        if (on) { applyEmotion(n); Array.prototype.forEach.call(er.children, function (c) { c.classList.toggle('is-active', c === b); }); }
      });
    });
    teleEl = document.createElement('p');
    teleEl.className = 'lab-note'; teleEl.style.fontFamily = 'monospace';
    el.appendChild(teleEl);
  },

  update: function (dt) {
    if (!group || !group.visible || !_ctx) return;
    S.clock += dt;
    /* pull live strain from the Funnel lab when it has been used */
    if (Lab.funnel && Lab.funnel.telemetry().contacts > 0) S.strain = Math.max(S.strain * 0.98, Math.min(1, Lab.funnel.telemetry().strain * 2));
    /* useAutonomicSystem math */
    var targetArousal = Math.min(1, S.trauma * 0.8 + S.strain * 0.7);
    var rate = targetArousal > S.saturation ? 0.5 : 0.05;
    S.saturation += (targetArousal - S.saturation) * Math.min(1, dt * rate * 8);
    var targetHeat = 37 + S.saturation * 1.5 + S.strain * 1.0;
    S.heat += (targetHeat - S.heat) * Math.min(1, dt * 0.8);
    var evap = S.perspiration * Math.max(0, S.temperature - 34) * 0.1;
    S.heat = Math.max(34, S.heat - evap * 2.5 * dt);
    var respRate = 12 + S.saturation * 30 + S.trauma * 15;
    S.chestVolume = 0.5 + Math.sin(S.clock * (respRate / 60) * Math.PI * 2) * (0.3 + S.saturation * 0.2);
    var targetHR = 60 + S.saturation * 100 + S.trauma * 40;
    S.heartRate += (targetHR - S.heartRate) * Math.min(1, dt * 2);
    S.oxygen = Math.max(0.82, 1 - S.saturation * 0.12);
    /* volumetric bulge: blob scale from chest volume + saturation, plus panic jitter */
    var j = behaviorJitter();
    var bulge = 1 + (S.chestVolume - 0.5) * 0.35 + S.saturation * 0.15;
    blobVel += ((bulge - blob.scale.x) * 22 - blobVel * 7) * dt * S.jiggleAmplitude; // spring, jiggleAmplitude-scaled
    var ns = Math.max(0.4, blob.scale.x + blobVel * dt);
    blob.scale.set(ns * (1 + (Math.random() - 0.5) * j * 0.2), ns, ns * (1 + (Math.random() - 0.5) * j * 0.2));
    var beat = 1 + Math.max(0, Math.sin(S.clock * (S.heartRate / 60) * Math.PI * 2)) * 0.22;
    heart.scale.setScalar(beat);
    heart.material.emissiveIntensity = 0.4 + S.saturation * 1.2;
    bruiseStep(dt);
    if (audio.on && audio.respGain) {
      audio.respGain.gain.value = 0.02 + Math.max(0, S.chestVolume - 0.5) * 0.08;
      audio.respOsc.frequency.value = 45 + S.saturation * 40;
    }
    if (teleEl) teleEl.textContent = 'HR ' + S.heartRate.toFixed(0) + ' bpm · saturation ' + (S.saturation * 100).toFixed(0) + '% · heat ' + S.heat.toFixed(1) + '°C · chest ' + (S.chestVolume * 100).toFixed(0) + '% · resp ' + respRate.toFixed(0) + '/min · O2 ' + (S.oxygen * 100).toFixed(0) + '% · bruise ' + (bruiseLevel * 100).toFixed(0) + '%';
  }
};

lab._state = function () {
  return { heartRate: Math.round(S.heartRate), saturation: +S.saturation.toFixed(3), heat: +S.heat.toFixed(2),
    chestVolume: +S.chestVolume.toFixed(3), bruise: +bruiseLevel.toFixed(3), morphMeshes: morphMeshes.length, emotion: emotion };
};
Lab.labs.autonomic = lab;
})();

