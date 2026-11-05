/* Physique Lab — Adult Studio (player-first vertical slice, 2026-11-05).
 *
 * What the player gets when they tap Studio / Maker:
 * 1. A served character on screen quickly (Madelyn preferred — phone-sized,
 *    measured jiggle chains; Scarlett fallback).
 * 2. Live Verlet jiggle on named chains (breast/butt/thigh/belly/hair/tail/skirt)
 *    with profile defaults — tap to poke, Impulse button, optional sway.
 * 3. Maker sliders (card-as-data) mapped onto real morphs when the mesh has them.
 * 4. Named expression presets + a studio pose library applied through the
 *    shared humanoid bone map, with smoothstep blend (portable inertialization).
 * 5. Idle: play embedded GLB clip if present; otherwise a soft procedural breath.
 *
 * This is ORIGINAL Physique Lab code. HS2 / Koikatsu / VaM are REFERENCE ONLY —
 * patterns rebuilt here, no game files, cards, meshes, or animations copied.
 * Adults only. Haptics stay opt-in elsewhere and OFF by default — not wired here.
 *
 * Honest NOT DONE (do not present as finished):
 * - Full clothing cross-combine / unlock catalogue UI
 * - Softbody XPBD cage on the live character (engine exists; not auto-applied)
 * - Full AnimationRuntime / Inertializer port from Physics-sandbox-playground-
 * - Favorites Adri/Kiriko/Qhala/Daldri are served with Idle_Loop__retarget_ual (or Qhala_complete life); hair/morph/texture source-fix still owed when originals are on disk
 * - scalingadult Relationships & Scenes remains a separate number/UI lab
 */
(function () {
'use strict';
if (!window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var PREFERRED_MODELS = ['Adri', 'Kiriko', 'Qhala', 'Madelyn', 'Scarlett', 'Daldri', 'Conduit', 'UAL Mannequin (Quaternius)', 'Business Man (Quaternius)'];

var state = {
  engine: null,
  dials: [],
  boneMap: null,
  blender: null,
  mixer: null,
  idleAction: null,
  schema: null,
  poses: null,
  expressions: null,
  character: null,
  sway: true,
  elapsed: 0,
  baseRotZ: 0,
  downPos: null,
  downTime: 0,
  status: '',
  cardName: 'Studio Character'
};

function findPreferredEntry() {
  if (!Lab.models || !Lab.models.length) return null;
  for (var i = 0; i < PREFERRED_MODELS.length; i++) {
    for (var j = 0; j < Lab.models.length; j++) {
      if (Lab.models[j].name === PREFERRED_MODELS[i]) return Lab.models[j];
    }
  }
  return Lab.models[0];
}

function fetchJSON(url) {
  return fetch(url).then(function (r) {
    if (!r.ok) throw new Error('Could not load ' + url);
    return r.json();
  });
}

function setStatus(msg) {
  state.status = msg || '';
  var el = document.getElementById('adultStudioStatus');
  if (el) el.textContent = state.status;
}

function rebuildEngine(ctx) {
  state.engine = null;
  if (!ctx.model || !window.JiggleEngine) {
    setStatus('Jiggle engine not loaded yet.');
    return;
  }
  ctx.model.updateMatrixWorld(true);
  state.engine = window.JiggleEngine.create(ctx.THREE, ctx.model, {});
  if (Lab.currentProfile) state.engine.applyProfile(Lab.currentProfile);
  setStatus((state.engine.chains.length || 0) + ' jiggle chains · ' +
    (ctx.modelEntry ? ctx.modelEntry.name : 'model') +
    (Lab.currentProfile ? ' · profile on' : ' · contract defaults'));
}

function rebuildMorphs(ctx) {
  state.dials = window.StudioCard ? window.StudioCard.collectMorphDials(ctx.model) : [];
}

function rebuildBones(ctx) {
  state.boneMap = null;
  if (window.HumanoidCore && ctx.model) {
    state.boneMap = window.HumanoidCore.resolve(ctx.model);
  }
  state.blender = window.StudioCard ? window.StudioCard.createPoseBlender(ctx.THREE) : null;
}

function setupIdle(ctx) {
  /* Prefer a real retargeted/embedded idle. Never mark a character unplayable
   * for T-pose and never silently fall back to Adri. Breath-only IdlePose is
   * only used when NO clip with duration > 0.05 exists (ModelPrep.realClips). */
  state.mixer = null;
  state.idleAction = null;
  if (!ctx.model || !ctx.THREE.AnimationMixer) return;
  var clips = (window.ModelPrep && window.ModelPrep.realClips)
    ? window.ModelPrep.realClips(ctx.model)
    : (ctx.model.animations || []).filter(function (c) { return c.duration > 0.05; });
  if (!clips.length) return;
  var idle = null;
  var prefer = [/Idle_Loop__retarget_ual/i, /Idle_Loop/i, /idle/i, /stand/i, /AUTHORED_LIFE/i, /PondStep/i];
  for (var p = 0; p < prefer.length && !idle; p++) {
    for (var i = 0; i < clips.length; i++) {
      if (prefer[p].test(clips[i].name || '')) { idle = clips[i]; break; }
    }
  }
  if (!idle) idle = clips[0];
  try {
    state.mixer = new ctx.THREE.AnimationMixer(ctx.model);
    state.idleAction = state.mixer.clipAction(idle);
    state.idleAction.setLoop(ctx.THREE.LoopRepeat, Infinity);
    state.idleAction.play();
    setStatus((state.status ? state.status + ' · ' : '') + 'clip ' + (idle.name || 'anim'));
  } catch (e) {
    state.mixer = null;
    state.idleAction = null;
  }
}

function applyPoseByName(name, ctx) {
  if (!state.poses || !state.boneMap || !window.StudioCard) return;
  var t = null;
  for (var i = 0; i < state.poses.templates.length; i++) {
    if (state.poses.templates[i].name === name) { t = state.poses.templates[i]; break; }
  }
  if (!t) { ctx.toast('Unknown pose'); return; }
  /* Snapshot current, apply joints into a scratch, then blend. */
  var bones = [];
  var targets = [];
  Object.keys(state.boneMap).forEach(function (k) {
    var b = state.boneMap[k];
    if (b && b.isBone) {
      bones.push(b);
      targets.push(b.quaternion.clone());
    }
  });
  window.StudioCard.applyPoseJoints(state.boneMap, t.joints, ctx.THREE);
  var after = [];
  bones.forEach(function (b) { after.push(b.quaternion.clone()); });
  /* Restore from-pose, then blend to after. */
  for (var j = 0; j < bones.length; j++) bones[j].quaternion.copy(targets[j]);
  if (state.blender) state.blender.start(bones, after, 0.35);
  else window.StudioCard.applyPoseJoints(state.boneMap, t.joints, ctx.THREE);
  if (state.character) state.character.pose = name;
  ctx.toast('Pose: ' + name);
  /* Re-anchor jiggle after pose so ropes follow new bone roots. */
  if (state.engine) rebuildEngine(ctx);
}

function applyExpressionById(id, ctx) {
  if (!state.expressions || !window.StudioCard) return;
  var p = null;
  for (var i = 0; i < state.expressions.presets.length; i++) {
    if (state.expressions.presets[i].id === id) { p = state.expressions.presets[i]; break; }
  }
  if (!p) return;
  var n = window.StudioCard.applyExpression(state.dials, p.weights);
  if (state.character) state.character.expression = id;
  ctx.toast(n ? ('Expression: ' + p.label + ' (' + n + ' morphs)') : ('Expression: ' + p.label + ' — no matching morphs on this mesh'));
}

function saveCard(ctx) {
  if (!window.StudioCard || !state.character) return;
  state.character.name = state.cardName || 'Studio Character';
  var card = window.StudioCard.toCard(state.character);
  try {
    window.localStorage.setItem('physiqueLabStudioCard', JSON.stringify(card));
    ctx.toast('Card saved on this device');
  } catch (e) {
    ctx.toast('Could not save card');
  }
}

function loadCard(ctx) {
  if (!window.StudioCard) return;
  try {
    var raw = window.localStorage.getItem('physiqueLabStudioCard');
    if (!raw) { ctx.toast('No saved card on this device'); return; }
    var card = window.StudioCard.fromCard(JSON.parse(raw));
    state.character = window.StudioCard.createCharacter(state.schema || { bodySliders: [], faceSliders: [], morphs: [] }, card);
    state.character.name = card.name;
    state.cardName = card.name;
    Object.keys(state.character.sliders).forEach(function (id) {
      var unit = state.character.sliders[id] / 100;
      window.StudioCard.applySliderToMorphs(state.dials, id, unit);
    });
    if (card.expression) applyExpressionById(card.expression, ctx);
    if (card.pose) applyPoseByName(card.pose, ctx);
    ctx.toast('Loaded card: ' + card.name);
  } catch (e) {
    ctx.toast('Saved card is damaged');
  }
}

function wireTap(ctx, lab) {
  function pd(e) {
    if (e.target !== ctx.canvas) return;
    state.downPos = { x: e.clientX, y: e.clientY };
    state.downTime = performance.now();
  }
  function pu(e) {
    if (!state.downPos || !ctx.model || !state.engine) { state.downPos = null; return; }
    var moved = Math.hypot(e.clientX - state.downPos.x, e.clientY - state.downPos.y);
    var dtms = performance.now() - state.downTime;
    state.downPos = null;
    if (moved > 14 || dtms > 450) return;
    var THREE = ctx.THREE;
    var r = ctx.canvas.getBoundingClientRect();
    var rc = new THREE.Raycaster();
    rc.setFromCamera(new THREE.Vector2(
      ((e.clientX - r.left) / r.width) * 2 - 1,
      -((e.clientY - r.top) / r.height) * 2 + 1
    ), ctx.camera);
    var hits = rc.intersectObject(ctx.model, true);
    if (hits.length) state.engine.kickAt(hits[0].point, rc.ray.direction, 0.055, 0.45);
  }
  lab._pd = pd; lab._pu = pu;
  ctx.canvas.addEventListener('pointerdown', pd);
  window.addEventListener('pointerup', pu);
}
function unwireTap(ctx, lab) {
  if (lab._pd) ctx.canvas.removeEventListener('pointerdown', lab._pd);
  if (lab._pu) window.removeEventListener('pointerup', lab._pu);
  lab._pd = lab._pu = null;
  state.downPos = null;
}

function buildUI(el, ctx) {
  el.innerHTML = '';
  var status = document.createElement('p');
  status.id = 'adultStudioStatus';
  status.className = 'lab-note';
  status.textContent = state.status || 'Starting Adult Studio…';
  el.appendChild(status);

  UI.note(el, 'Tap the body to poke · drag empty space to orbit · Studio is adults-only original Physique Lab code (HS2 patterns only, no game files).');

  /* Character */
  var charRow = UI.row(el);
  function loadNamed(name) {
    if (window.__labTest && window.__labTest.selectModelByName) {
      if (!window.__labTest.selectModelByName(name)) ctx.toast(name + ' not in served models');
      /* selectModel re-enters the active lab after load */
      return;
    }
    ctx.toast('Model switch is not available yet — open Models and pick ' + name);
  }
  UI.button(charRow, 'Load Madelyn', function () { loadNamed('Madelyn'); });
  UI.button(charRow, 'Load Scarlett', function () { loadNamed('Scarlett'); });

  /* Physics */
  UI.note(el, 'Physics (live Verlet jiggle)');
  if (state.engine) {
    UI.slider(el, 'Stiffness', 1, 200, 1, state.engine.params.stiffness, function (v) { state.engine.params.stiffness = v; });
    UI.slider(el, 'Damping', 0.1, 5, 0.1, state.engine.params.damping, function (v) { state.engine.params.damping = v; });
    UI.slider(el, 'Gravity', 0, 2, 0.05, state.engine.params.gravity, function (v) { state.engine.params.gravity = v; });
    ['breast', 'butt', 'thigh', 'belly'].forEach(function (id) {
      var lbl = { breast: 'Chest', butt: 'Glutes', thigh: 'Thighs', belly: 'Belly' }[id];
      UI.slider(el, lbl + ' size', 0.5, 2.5, 0.05, state.engine.sizes[id], function (v) { state.engine.sizes[id] = v; });
    });
    var physRow = UI.row(el);
    UI.button(physRow, 'Impulse!', function () { if (state.engine) state.engine.impulse(); });
    UI.button(physRow, state.sway ? 'Sway: on' : 'Sway: off', function (on, b) {
      state.sway = on;
      b.textContent = on ? 'Sway: on' : 'Sway: off';
    }, true);
    var chipRow = UI.row(el, 'chip-row');
    (state.engine.chains || []).forEach(function (ch) {
      UI.chip(chipRow, ch.label + ' ×' + ch.bones.length, ch.enabled, function (on) { ch.enabled = on; });
    });
  } else {
    UI.note(el, 'No jiggle chains yet — load a rigged character.');
  }

  /* Maker sliders */
  UI.note(el, 'Maker (card-as-data sliders)');
  if (state.schema && state.character && window.StudioCard) {
    window.StudioCard.allSliders(state.schema).forEach(function (s) {
      var cur = state.character.sliders[s.id];
      UI.slider(el, s.label, s.min, s.max, 1, cur, function (v) {
        state.character.sliders[s.id] = v;
        window.StudioCard.applySliderToMorphs(state.dials, s.id, v / 100);
      });
    });
  } else {
    UI.note(el, 'Maker schema still loading…');
  }

  /* Mesh morphs (first 12 for phone UI) */
  if (state.dials.length) {
    UI.note(el, 'Mesh morphs (' + state.dials.length + ' on this file — showing first 12)');
    state.dials.slice(0, 12).forEach(function (d) {
      UI.slider(el, d.name, 0, 1, 0.01, d.value, function (v) {
        d.mesh.morphTargetInfluences[d.index] = v;
        d.value = v;
      });
    });
  }

  /* Expressions */
  UI.note(el, 'Expressions');
  var expRow = UI.row(el, 'chip-row');
  if (state.expressions) {
    state.expressions.presets.forEach(function (p) {
      UI.button(expRow, p.label, function () { applyExpressionById(p.id, ctx); });
    });
  }

  /* Poses */
  UI.note(el, 'Pose library');
  var poseRow = UI.row(el, 'chip-row');
  if (state.poses) {
    state.poses.templates.forEach(function (t) {
      UI.button(poseRow, t.name, function () { applyPoseByName(t.name, ctx); });
    });
  }

  /* Card */
  var cardRow = UI.row(el);
  UI.button(cardRow, 'Save card', function () { saveCard(ctx); });
  UI.button(cardRow, 'Load card', function () { loadCard(ctx); });

  UI.note(el, 'NOT DONE yet: clothing unlock catalogue, softbody cage on character, full AnimationRuntime port, device-only favorite GLBs.');
}

function bootScene(ctx) {
  if (!ctx.model) {
    setStatus('No character loaded. Pick Madelyn or Scarlett, or open Models first.');
    return;
  }
  state.elapsed = 0;
  state.baseRotZ = ctx.model.rotation.z;
  rebuildMorphs(ctx);
  rebuildBones(ctx);
  rebuildEngine(ctx);
  setupIdle(ctx);
  if (state.schema && window.StudioCard && !state.character) {
    state.character = window.StudioCard.createCharacter(state.schema, {});
  }
  /* Rebuild controls with live data */
  var controlsEl = document.getElementById('labControls');
  if (controlsEl) buildUI(controlsEl, ctx);
  ctx.frameObject(ctx.model);
}

var lab = {
  title: 'Adult Studio',
  hint: '<b>Adult Studio</b> — tap to poke · maker sliders · expressions · poses · live jiggle. Original Physique Lab code; HS2 is reference only.',

  enter: function (ctx) {
    this._ctx = ctx;
    state.elapsed = 0;
    setStatus('Loading studio data…');
    var loads = [
      fetchJSON('content/studio/maker-schema.json').then(function (j) { state.schema = j; }).catch(function () {}),
      fetchJSON('content/studio/pose-library.json').then(function (j) { state.poses = j; }).catch(function () {}),
      fetchJSON('content/studio/expression-presets.json').then(function (j) { state.expressions = j; }).catch(function () {})
    ];
    Promise.all(loads).then(function () {
      if (state.schema && window.StudioCard) {
        state.character = window.StudioCard.createCharacter(state.schema, {});
      }
      bootScene(ctx);
      wireTap(ctx, lab);
    });
  },

  exit: function () {
    if (this._ctx) unwireTap(this._ctx, lab);
    if (state.mixer) { try { state.mixer.stopAllAction(); } catch (e) {} }
    state.mixer = null;
    state.idleAction = null;
    state.engine = null;
    state.dials = [];
    state.boneMap = null;
    state.blender = null;
    this._ctx = null;
  },

  buildControls: function (el, ctx) {
    buildUI(el, ctx);
  },

  update: function (dt) {
    var ctx = this._ctx;
    if (!ctx || !ctx.model) return;
    state.elapsed += dt;
    if (state.mixer) state.mixer.update(dt);
    if (state.blender) state.blender.step(dt);
    if (state.sway && !state.idleAction) {
      /* Procedural breath / sway when no clip — drives jiggle roots. */
      ctx.model.rotation.z = state.baseRotZ + Math.sin(state.elapsed * 1.15) * 0.06;
      ctx.model.rotation.x = Math.sin(state.elapsed * 0.7) * 0.02;
      if (ctx.model.userData && ctx.model.userData.basePos) {
        ctx.model.position.y = ctx.model.userData.basePos.y + Math.abs(Math.sin(state.elapsed * 1.15)) * 0.015;
      }
      ctx.model.updateMatrixWorld(true);
    } else if (state.sway && state.idleAction) {
      ctx.model.updateMatrixWorld(true);
    }
    if (state.engine) state.engine.step(dt);
  },

  onPointerDown: function () { return false; }
};

Lab.labs.adultstudio = lab;
Lab.titles.adultstudio = 'Adult Studio';

/* Public entry used by Main Menu / Boot: load physics+studio groups, ensure a
 * served character, enter Adult Studio. Never silent. */
Lab.openAdultStudio = function (opts) {
  opts = opts || {};
  function goTabLab() {
    var btn = document.querySelector('.tab-btn[data-tab="tab-lab"]');
    if (btn) btn.click();
  }
  function pickEntry() {
    if (opts.character && Lab.findModelByName) {
      var named = Lab.findModelByName(opts.character);
      if (named) return named;
    }
    return findPreferredEntry();
  }
  function enter() {
    goTabLab();
    function tryEnter(tries) {
      if (Lab.labs.adultstudio && window.__labTest) {
        var entry = pickEntry();
        if (window.__labTest.ensureAndEnter) {
          window.__labTest.ensureAndEnter(entry, 'adultstudio');
        } else if (window.__labTest.enter) {
          window.__labTest.enter('adultstudio');
        }
        return;
      }
      if (tries < 40) setTimeout(function () { tryEnter(tries + 1); }, 150);
      else if (window.__perfError) {
        window.__perfError('Adult Studio did not load',
          'Physics / studio scripts failed to register. Tap Retry.');
      }
    }
    tryEnter(0);
  }
  var chain = Promise.resolve();
  if (window.PerfLoad && window.PerfLoad.loadGroup) {
    chain = window.PerfLoad.loadGroup('physics').then(function () {
      return window.PerfLoad.loadGroup('studio');
    }).then(function () {
      if (window.PerfLoad.refreshLabPicker) window.PerfLoad.refreshLabPicker();
    });
  }
  chain.then(enter).catch(enter);
};

})();
