/* Physique Lab — LAB: Lae'zel Biomechanics (served lab).
 * Plain words, non-graphic, system level only: pulse, breath, fluid
 * wetness and soft-tissue deformation reacting over time, for a
 * consensual adult NSFW sandbox, adults only, private use only.
 * This is the deployable-build version of the standalone cleaned demo:
 * it runs inside the Lab tab, on the model already loaded there.
 * It does NOT load a model file itself, and it does NOT host a GLB.
 * Lae'zel stays device-only: pick Lae'zel in the Lab tab first
 * (Models / Load from this device, laezel_real.glb, private to the
 * device, never uploaded), then pick this lab.
 * Organs are own-build low-poly ellipsoid proxies, NOT real anatomy,
 * NOT a scan, NOT game files. Cutaway is OFF by default, so the normal
 * view is unchanged. Skin is clay by default; "Procedural" is an
 * own-built colour + roughness shader, NOT her real textures — real
 * textures are still blocked (her zip contains only the blend,
 * 101/119 images missing). Profile is DRAFT only, not confirmed by
 * Jay, and this lab does not auto-apply a final per-character profile.
 * Formulas, reused unchanged from local/friend-ideas:
 *   saturation S: dS/dt = -0.10*S + 0.50*I*(1-S), clamped 0..1
 *   heat = 37 + 3.5*S^2, 37..40.5 C
 *   heart: 72 bpm at S=0 to 100 bpm at S=1 (general adult rest 60-100)
 *   breath: 14/min at S=0 to 18/min at S=1 (general adult rest 12-20)
 *   pelvic pulse: amplitude 0.02 + 0.06*S, plus 0.8 Hz pelvic-floor
 *     contraction rhythm scaled by S, pulse delay chest 0 s, pelvic 0.18 s
 *   fluids: volume proxy = S, viscosity 0.6, flow = volume*(0.5+0.5*pulse)
 *   wetness: roughness 0.6 -> 0.02, amount = S*clamp((heat-37)/3, 0, 1)
 *   poke: impulse 1.0, exponential decay at damping 1.4
 *     (measured 3.30 s to <0.01 in the Node test for this system).
 * This lab does not claim the pointer, so the camera keeps working.
 * Poke is a button, not a pointer claim. Live-browser poke on a real
 * model is still NOT verified — the button code is here, the live
 * test is pending. Phone test and Jay profile confirmation are also
 * still pending, and are NOT claimed here.
 */
(function () {
  'use strict';
  if (typeof window === 'undefined' || !window.PhysicsLab) return;
  var Lab = window.PhysicsLab;

  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function pulseWave(phase) {
    var d = phase - 0.15, w = 0.09;
    return Math.exp(-(d * d) / (w * w));
  }

  /* System state, same math as local/laezel-biomechanics. */
  var S = 0, t = 0, poke = 0, input = 0.5;
  var playing = true, skinMode = 'clay', organsOn = false;
  var heartOn = true, pelvicOn = true;
  var T = null, ctxRef = null, modelRef = null, mixer = null, action = null;
  var organGroup = null, organMeshes = {}, boneMap = {};
  var skinnedMats = []; /* { mesh, original, procedural } */

  var ORGANS = [
    { id: 'heart', anchor: 'chestUpper', radii: [0.09, 0.11, 0.08], off: [0, 0, 0] },
    { id: 'lung_L', anchor: 'chestLower', radii: [0.10, 0.16, 0.08], off: [-0.08, 0, 0] },
    { id: 'lung_R', anchor: 'chestLower', radii: [0.10, 0.16, 0.08], off: [0.08, 0, 0] },
    { id: 'liver', anchor: 'abdomenUpper', radii: [0.13, 0.07, 0.09], off: [0.05, 0, 0] },
    { id: 'stomach', anchor: 'abdomenUpper', radii: [0.09, 0.07, 0.07], off: [-0.05, 0, 0] },
    { id: 'intestines', anchor: 'abdomenLower', radii: [0.14, 0.10, 0.09], off: [0, 0, 0] },
    { id: 'bladder', anchor: 'pelvis', radii: [0.07, 0.06, 0.06], off: [0, -0.02, 0.03] },
    { id: 'uterus_ovaries', anchor: 'pelvis', radii: [0.06, 0.05, 0.05], off: [0, 0.02, 0] },
    { id: 'pelvic_floor', anchor: 'pelvis', radii: [0.12, 0.03, 0.10], off: [0, -0.05, 0] }
  ];

  function heartBpm() { return 72 + 28 * S; }
  function breathPerMin() { return 14 + 4 * S; }
  function heat() { return 37 + 3.5 * S * S; }
  function heartPulse(delaySec) {
    var bpm = heartBpm();
    var phase = (((t - (delaySec || 0)) * bpm / 60) % 1 + 1) % 1;
    return pulseWave(phase);
  }
  function breath() {
    return Math.sin(2 * Math.PI * breathPerMin() / 60 * t) * (0.01 + 0.01 * S);
  }
  function pelvicPulse() {
    var amp = 0.02 + 0.06 * S;
    var contraction = (S > 0.3 ? 1 : S / 0.3) * Math.sin(2 * Math.PI * 0.8 * t);
    return amp * heartPulse(0.18) + 0.01 * S * contraction;
  }
  function step(dt) {
    dt = (dt !== undefined && dt > 0) ? dt : 0.016;
    S = clamp(S + (-0.10 * S + 0.50 * clamp(input, 0, 1) * (1 - S)) * dt, 0, 1);
    t += dt;
    if (poke > 0.001) { poke *= Math.exp(-1.4 * dt); } else { poke = 0; }
    return S;
  }

  function findBones(model) {
    boneMap = {};
    if (!model || !model.traverse) return;
    model.traverse(function (o) {
      if (o.isBone && !boneMap[o.name]) boneMap[o.name] = o;
    });
  }
  function bone(name) { return boneMap[name] || null; }

  function buildOrgans() {
    if (!T || !ctxRef || !ctxRef.model || !ctxRef.scene) return;
    if (modelRef === ctxRef.model && organGroup) return;
    removeOrgans();
    modelRef = ctxRef.model;
    findBones(modelRef);
    organGroup = new T.Group();
    organGroup.visible = organsOn;
    organMeshes = {};
    ORGANS.forEach(function (o) {
      var anchor = bone(o.anchor);
      var geo = new T.SphereGeometry(1, 18, 12);
      var mat = new T.MeshStandardMaterial({ color: 0xc94f5d, roughness: 0.35, transparent: true, opacity: 0.75 });
      var mesh = new T.Mesh(geo, mat);
      mesh.scale.set(o.radii[0], o.radii[1], o.radii[2]);
      mesh.position.set(o.off[0], o.off[1], o.off[2]);
      if (anchor) { anchor.add(mesh); } else { organGroup.add(mesh); }
      organMeshes[o.id] = mesh;
    });
    if (ctxRef.scene) ctxRef.scene.add(organGroup);
  }
  function removeOrgans() {
    if (organGroup && ctxRef && ctxRef.scene) {
      try { ctxRef.scene.remove(organGroup); } catch (e) {}
    }
    Object.keys(organMeshes).forEach(function (id) {
      var m = organMeshes[id];
      if (m && m.parent) m.parent.remove(m);
    });
    organGroup = null; organMeshes = {}; modelRef = null;
  }

  function applySkin() {
    if (!ctxRef || !ctxRef.model) return;
    var wet = clamp(S * clamp((heat() - 37) / 3, 0, 1), 0, 1);
    var rough = 0.6 + (0.02 - 0.6) * wet;
    ctxRef.model.traverse(function (o) {
      if (!o.isMesh || !o.material) return;
      var mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach(function (m, idx) {
        var rec = skinnedMats.filter(function (r) { return r.mesh === o && r.index === idx; })[0];
        if (!rec) {
          rec = { mesh: o, index: idx, original: m };
          skinnedMats.push(rec);
        }
        if (skinMode === 'procedural') {
          if (!rec.procedural) {
            rec.procedural = m.clone();
            rec.procedural.color = new T.Color(0xc98a6b);
          }
          rec.procedural.roughness = rough;
          if (Array.isArray(o.material)) { o.material[idx] = rec.procedural; } else { o.material = rec.procedural; }
        } else {
          if (Array.isArray(o.material)) { o.material[idx] = rec.original; } else { o.material = rec.original; }
        }
      });
    });
  }
  function restoreSkin() {
    skinnedMats.forEach(function (r) {
      try {
        if (Array.isArray(r.mesh.material)) { r.mesh.material[r.index] = r.original; }
        else { r.mesh.material = r.original; }
      } catch (e) {}
    });
    skinnedMats = [];
  }

  function startMixer() {
    if (!T || !ctxRef || !ctxRef.model) return;
    var clips = ctxRef.model.animations || [];
    if (!clips.length || !T.AnimationMixer) return;
    try {
      if (mixer) { try { mixer.stopAllAction(); } catch (e) {} }
      mixer = new T.AnimationMixer(ctxRef.model);
      var clip = clips[0];
      clips.forEach(function (c) { if (/Scene/i.test(c.name)) clip = c; });
      action = mixer.clipAction(clip);
      action.setLoop(T.LoopRepeat, Infinity);
      if (playing) action.play(); else action.stop();
    } catch (e) { mixer = null; action = null; }
  }

  function applyDeformation() {
    if (!ctxRef || !ctxRef.model) return;
    var hp = heartOn ? heartPulse(0) : 0;
    var pp = pelvicOn ? pelvicPulse() : 0;
    var br = breath();
    var chest = bone('chestUpper'), belly = bone('abdomenLower'), pelv = bone('pelvis');
    if (chest && chest.scale) chest.scale.setScalar(1 + br * 2 + hp * 0.015);
    if (belly && belly.scale) belly.scale.setScalar(1 + br * 1.5 + S * 0.01);
    if (pelv && pelv.scale) pelv.scale.setScalar(1 + pp);
    var scales = {
      heart: 1 + hp * 0.08,
      lung_L: 1 + br * 6, lung_R: 1 + br * 6,
      liver: 1 + hp * 0.01 + br * 2,
      stomach: 1 + br * 2,
      intestines: 1 + hp * 0.01 + S * 0.01,
      bladder: 1 + S * 0.02,
      uterus_ovaries: 1 + pp,
      pelvic_floor: 1 + pp * 1.2
    };
    ORGANS.forEach(function (o) {
      var m = organMeshes[o.id];
      if (!m) return;
      var s = scales[o.id] || 1;
      var pokeScale = 1 + poke * 0.05;
      m.scale.set(o.radii[0] * s * pokeScale, o.radii[1] * s * pokeScale, o.radii[2] * s * pokeScale);
    });
    if (organGroup) organGroup.visible = organsOn;
  }

  Lab.labs = Lab.labs || {};
  Lab.labs.biomech = {
    title: 'Lae\'zel Biomechanics',
    hint: 'Adults only, consensual NSFW sandbox, private use. Pulse, breath, fluids and soft-tissue deformation on the loaded model. Organs are own-build proxies, off by default. Skin is clay by default; Procedural is NOT real textures.',
    enter: function (ctx) {
      ctxRef = ctx || null;
      T = (ctx && ctx.THREE) || (typeof window !== 'undefined' ? window.THREE : null);
      S = 0; t = 0; poke = 0;
      if (ctxRef) { buildOrgans(); startMixer(); applySkin(); }
      if (ctxRef && ctxRef.setHint) ctxRef.setHint(ctxRef.model ? 'Biomechanics on ' + (ctxRef.modelEntry ? ctxRef.modelEntry.name : 'loaded model') + '. Organs are proxies, off by default.' : 'Pick a model first, then return to this lab. Lae\'zel is device-only.');
    },
    exit: function () {
      removeOrgans();
      restoreSkin();
      if (mixer) { try { mixer.stopAllAction(); } catch (e) {} }
      mixer = null; action = null; ctxRef = null; modelRef = null;
    },
    update: function (dt) {
      step(dt || 0.016);
      if (ctxRef && ctxRef.model && modelRef !== ctxRef.model) { buildOrgans(); startMixer(); }
      if (mixer && playing) { try { mixer.update(dt || 0.016); } catch (e) {} }
      applyDeformation();
      if (skinMode === 'procedural') applySkin();
    },
    onPointerDown: function () { return false; },
    buildControls: function (el) {
      var UI = Lab.ui || {};
      if (UI.note) UI.note(el, 'Adults only, consensual NSFW sandbox, private use only. All characters are adults. Pick Lae\'zel in the Lab tab first (device-only load, stays on your device). Organs are own-build proxies, cutaway OFF by default. Skin is clay by default; Procedural is an own-built colour, NOT real textures. Profile is DRAFT only, not confirmed, and is not auto-applied as final.');
      function btn(label, onclick, toggle) {
        if (UI.button) return UI.button(el, label, onclick, toggle);
        var b = document.createElement('button'); b.type = 'button'; b.className = 'btn lab-btn'; b.textContent = label;
        b.addEventListener('click', function () { onclick(b); }); el.appendChild(b); return b;
      }
      btn(playing ? 'Pause' : 'Play', function (b) {
        playing = !playing;
        if (action) { if (playing) { try { action.play(); } catch (e) {} } else { try { action.stop(); } catch (e) {} } }
        b.textContent = playing ? 'Pause' : 'Play';
      });
      btn('Skin: Clay', function (b) {
        skinMode = skinMode === 'clay' ? 'procedural' : 'clay';
        b.textContent = skinMode === 'clay' ? 'Skin: Clay' : 'Skin: Procedural';
        applySkin();
      });
      btn('Organs: Off', function (b, on) {
        organsOn = !organsOn;
        if (organGroup) organGroup.visible = organsOn;
        b.textContent = organsOn ? 'Organs: On' : 'Organs: Off';
      });
      btn('Heartbeat: On', function (b) {
        heartOn = !heartOn;
        b.textContent = heartOn ? 'Heartbeat: On' : 'Heartbeat: Off';
      });
      btn('Pelvic pulse: On', function (b) {
        pelvicOn = !pelvicOn;
        b.textContent = pelvicOn ? 'Pelvic pulse: On' : 'Pelvic pulse: Off';
      });
      btn('Poke', function () { poke = 1; });
      if (UI.slider) UI.slider(el, 'Exertion input', 0, 1, 0.05, input, function (v) { input = v; });
    },
    _state: function () {
      return { saturation: S, heat: heat(), heartBpm: heartBpm(), organsOn: organsOn, playing: playing, skin: skinMode, model: ctxRef && ctxRef.modelEntry ? ctxRef.modelEntry.name : null };
    }
  };
})();
