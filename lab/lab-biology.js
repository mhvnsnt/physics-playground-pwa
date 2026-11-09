/* Physics Playground — LAB: Biology — Body State.
 *
 * WHAT THIS IS FOR (read this first): this lab wires the landed
 * body-state engine (docs/build-a-bitch/biology-runtime/body-state.mjs,
 * PRs #84/#89/#95) into the live game. Pick a character in the model
 * list and HER biology profile (docs/build-a-bitch/biology-profiles/)
 * loads; the engine ticks live — stomach, bladder and bowel fill,
 * exertion, fatigue, sweat, heart rate, breathing — and every event in
 * the log names the profile field that caused it (source_field). The
 * engine modules are imported as-is and stay the single source of
 * truth; this file contains no physiology of its own.
 *
 * HOW IT DRIVES THE MODEL (only what the rig honestly carries):
 * - Abdominal bulge: the deformation module's AbdominalBulge
 *   (deformation.mjs, focal protrusion in mm from live fill volumes)
 *   drives a bulge/belly morph when the model HAS one. Adri's shipped
 *   GLB has zero morph targets — for her the bulge is numbers in the
 *   panel, and the panel SAYS so.
 * - Face: the engine's face_stack (the §7 FACS sequence) is mapped to
 *   ARKit channels and resolved onto the model's morphs by FaceCore —
 *   the same resolver the Face Parameters lab uses. Channels the model
 *   cannot carry are named in the panel, never faked.
 * - Breathing: the chest/spine bone oscillates at the engine's live
 *   respiration rate. Visual pacing note: at high time speeds the
 *   breath cycle is capped at 10x so it stays readable; at 1x it is
 *   exact. Amplitude follows engine exertion.
 * - Jaw fallback: when jawOpen has no morph but the rig has a jaw
 *   bone, the bone rotates (same 0.5 rad gain as Face Parameters).
 *
 * PER-CHARACTER LAW (owner 2026-11-08): limits are her profile's data,
 * never global constants. The comparison tools make that visible:
 * switch the driving profile, or run the same 24 h schedule on two
 * profiles, and the event traces diverge — every divergence traceable
 * to a named field. Running another woman's profile on this rig is
 * COMPARISON MODE and is labelled as exactly that on screen; it is
 * never a silent model or profile swap.
 */
(function () {
'use strict';

/* ---------- pure core (testable without DOM) ---------- */

/* The 46 landed profiles (docs/build-a-bitch/biology-profiles/). */
var PROFILE_SLUGS = [
  'adri', 'ann', 'astra', 'awa-pop', 'biofemale', 'build-a-bod-female',
  'chatur', 'chun-li-summer', 'conduit', 'cyborg-x', 'daldri', 'essi',
  'goldenthumbs', 'jessy-2-0', 'kasumi', 'kinpo', 'kiriko', 'lae-zel',
  'lestya', 'madelyn', 'megami', 'melanie-hazelton', 'menajerii',
  'michiko', 'nightwolf', 'o-rn', 'onyx', 'pond', 'poppy', 'qhala',
  'rahkasa', 'ryusan', 'saku-ra', 'scarlett', 'sha', 'spooki', 'star',
  'studio-female', 'succubus', 'theory', 'tobi', 'torch', 'waterfall',
  'wolf-womens', 'yeah-chan', 'zen'
];

function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

/* Roster model name -> profile slug. Strips a trailing "(...)" variant
 * tag first ("Yeah!-Chan (gal)" -> "yeah-chan"), then the same
 * normalisation the profile filenames use ("Lae'zel" -> "lae-zel",
 * "Jessy 2.0" -> "jessy-2-0", "O'rn" -> "o-rn"). */
function slugForModelName(name) {
  var s = String(name || '').replace(/\s*\([^)]*\)\s*$/, '');
  return s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
}
function profileUrl(slug) {
  return 'docs/build-a-bitch/biology-profiles/' + slug + '-biology-profile-v1.json';
}
function profileForModel(name) {
  var slug = slugForModelName(name);
  return PROFILE_SLUGS.indexOf(slug) !== -1 ? slug : null;
}

function fmtClock(tH) {
  var m = Math.floor(((tH % 24) + 24) % 24 * 60);
  var hh = Math.floor(m / 60), mm = m % 60;
  return (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm;
}
function fmtNum(v, dp) {
  var p = Math.pow(10, dp || 0);
  return String(Math.round(v * p) / p);
}

/* state() + limits -> panel rows. `frac` is a 0..1 bar against HER
 * limit where a limit exists; rows without a limit get frac null. */
function stateRows(st, L) {
  function row(id, label, text, frac) { return { id: id, label: label, text: text, frac: frac }; }
  return [
    row('stomach', 'Stomach', fmtNum(st.stomach_fill_ml) + ' / ' + fmtNum(L.gastricComfortMl) + ' mL (her comfort limit)',
      clamp(st.stomach_fill_ml / L.gastricComfortMl, 0, 1)),
    row('bladder', 'Bladder', fmtNum(st.bladder_ml) + ' / ' + fmtNum(L.bladderCapacityMl) + ' mL (her capacity)',
      clamp(st.bladder_ml / L.bladderCapacityMl, 0, 1)),
    row('bowel', 'Bowel load', fmtNum(st.rectal_g) + ' g (urge at ' + fmtNum(L.rectalUrgencyMl) + ' g, her rectal limit)',
      clamp(st.rectal_g / L.rectalMaxMl, 0, 1)),
    row('exertion', 'Exertion', fmtNum(st.exertion, 2) + ' (live axis — rescales her rates)', clamp(st.exertion, 0, 1)),
    row('fatigue', 'Fatigue', fmtNum(st.fatigue) + ' / ' + fmtNum(st.fatigue_ceiling) + ' (her ceiling)',
      clamp(st.fatigue / Math.max(1, st.fatigue_ceiling), 0, 1)),
    row('heart', 'Heart rate', fmtNum(st.heart_rate) + ' bpm', null),
    row('breath', 'Respiration', fmtNum(st.respiration) + ' /min', null),
    row('sweat', 'Sweat', fmtNum(st.sweat_thermal_ml) + ' mL thermal · skin conductance ' + fmtNum(st.sweat_gsr, 2), null),
    row('skin', 'Skin', 'flush ' + fmtNum(st.skin.flush, 2) + ' · pallor ' + fmtNum(st.skin.pallor, 2) +
      (st.skin.blush ? ' · blushing' : ''), null),
    row('arousal', 'Arousal axis', fmtNum(st.arousal, 2) + ' · lubrication ' + fmtNum(st.lubrication_level, 2) +
      ' (physical signs only — never a desire/consent read, r≈0.26)', clamp(st.arousal, 0, 1)),
    row('emetic', 'Emetic machine', st.emetic.phase + ' · load ' + fmtNum(st.emetic.load, 2) +
      ' / her threshold ' + fmtNum(st.emetic.threshold, 2), clamp(st.emetic.load / Math.max(0.05, st.emetic.threshold), 0, 1)),
    row('cycle', 'Cycle', 'day ' + st.cycle.day + ' · ' + st.cycle.phase, null)
  ];
}

/* AbdominalBulge inputs from engine state (litres). Bowel volume is
 * intestinal load + rectal load (~1 g ≈ 1 mL, the engine's own
 * threshold convention). */
function bulgeInputs(st) {
  return {
    gastricL: st.stomach_fill_ml / 1000,
    bowelL: (st.intestinal_load_ml + st.rectal_g) / 1000,
    bladderL: st.bladder_ml / 1000
  };
}

/* Engine face_stack -> ARKit channels (FaceCore names). Bilateral
 * channels take the same value on both sides, as the FACS sequence in
 * the engine specifies. */
function faceChannels(fs) {
  var w = {};
  function set(ch, v) { if (v > 0.001) w[ch] = clamp(v, 0, 1); }
  set('noseSneerLeft', fs.noseSneer); set('noseSneerRight', fs.noseSneer);
  set('mouthUpperUpLeft', fs.mouthUpperUp); set('mouthUpperUpRight', fs.mouthUpperUp);
  set('mouthShrugLower', fs.mouthShrugLower);
  set('browDownLeft', fs.browDown); set('browDownRight', fs.browDown);
  set('jawOpen', fs.jawOpen);
  set('eyeSquintLeft', fs.eyeSquint); set('eyeSquintRight', fs.eyeSquint);
  set('tongueOut', fs.tongueOut);
  return w;
}

/* Abdominal-bulge morph resolution by name. Returns [{i, name}] for
 * morph names that carry a belly/bulge deformation. */
var BULGE_PAT = /(bulge|belly|abdomen|pregnan)/i;
function resolveBulgeMorphs(names) {
  var out = [];
  (names || []).forEach(function (n, i) { if (n != null && BULGE_PAT.test(String(n))) out.push({ i: i, name: String(n) }); });
  return out;
}

/* One event -> one log line. Limit/reflex events carry source_field;
 * the line names it so the trace points at the profile field. */
function eventLine(e) {
  var line = fmtClock(e.t_h || 0) + '  ' + e.type;
  if (e.source_field) line += '  ← ' + e.source_field;
  else if (e.via) line += '  (via ' + e.via + ')';
  return line;
}

/* The same 24 h schedule the landed demo runs (demo-body-state.mjs):
 * same meals, same exercise block, same voluntary-gate policy. Run on
 * any two profiles, the traces diverge only through profile fields
 * and the live exertion axis — that divergence IS the proof. */
var SCHEDULE = [
  { at: 60, label: 'breakfast (+coffee)', run: function (b) { b.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, fermentable_g: 4, coffee: true, dominant_colour: 'oat-brown' }); } },
  { at: 180, label: 'coughing fit', run: function (b) { b.applyAbdominalSpike('cough'); } },
  { at: 240, label: 'water 250 mL', run: function (b) { b.drink(250); } },
  { at: 420, label: 'lunch', run: function (b) { b.eat({ volume_ml: 700, fat_g: 20, fiber_g: 8, fermentable_g: 12, dominant_colour: 'garden-green' }); } },
  { at: 540, label: 'water 250 mL', run: function (b) { b.drink(250); } },
  { at: 660, label: 'EXERCISE starts (exertion 0.85)', run: function (b) { b.setInputs({ exertion: 0.85 }); } },
  { at: 720, label: 'exercise ends', run: function (b) { b.setInputs({ exertion: 0.2 }); } },
  { at: 810, label: 'dinner', run: function (b) { b.eat({ volume_ml: 800, fat_g: 35, fiber_g: 5, fermentable_g: 3, dominant_colour: 'tomato-red' }); } },
  { at: 900, label: 'water + compliment + laughter', run: function (b) { b.drink(200); b.applySocialTrigger(); b.applyLaughter(); } },
  { at: 1020, label: 'sleep', run: function (b) { b.setInputs({ asleep: true }); } }
];
var MAJOR_EVENTS = ['eat', 'void', 'void_involuntary', 'stress_leak', 'giggle_void',
  'bowel_release', 'bowel_urge', 'bowel_urge_faded', 'gastrocolic_urge', 'bladder_urge',
  'sweat_onset', 'gastric_limit', 'emetic_prodrome', 'expulsion', 'blush',
  'rem_vasocongestion', 'flatus', 'menses_start'];

function runSchedule(createBodyState, profile) {
  var b = createBodyState(profile);
  for (var minute = 0; minute < 1440; minute++) {
    for (var s = 0; s < SCHEDULE.length; s++) if (SCHEDULE[s].at === minute) SCHEDULE[s].run(b);
    var asleep = minute >= 1020;
    b.tick(1, { asleep: asleep });
    var st = b.state();
    if (!asleep && st.bladder_ml >= b.limits.bladderCapacityMl * 0.75) b.voidBladder();
    if ((!asleep && minute < 660) || (!asleep && minute >= 720)) {
      if (st.rectal_g >= b.limits.rectalUrgencyMl) b.releaseBowel();
    }
  }
  return {
    subject: profile.subject,
    limits: {
      gastricComfortMl: b.limits.gastricComfortMl, bladderCapacityMl: b.limits.bladderCapacityMl,
      rectalUrgencyMl: Math.round(b.limits.rectalUrgencyMl), rectalMaxMl: Math.round(b.limits.rectalMaxMl),
      vomitThreshold: b.limits.vomitThreshold, fatigueCeiling: Math.round(b.limits.fatigueCeiling)
    },
    events: b.events.filter(function (e) { return MAJOR_EVENTS.indexOf(e.type) !== -1; }),
    final: b.state()
  };
}

/* Divergence summary between two runSchedule results: the first
 * major event whose type differs, plus both traces' event-type
 * counts. Pure string/data work — the panel renders it verbatim. */
function divergenceSummary(a, b) {
  function counts(r) {
    var c = {};
    r.events.forEach(function (e) { c[e.type] = (c[e.type] || 0) + 1; });
    return c;
  }
  var firstDiff = null;
  var n = Math.max(a.events.length, b.events.length);
  for (var i = 0; i < n; i++) {
    var ea = a.events[i], eb = b.events[i];
    if (!ea || !eb || ea.type !== eb.type) {
      firstDiff = {
        index: i,
        a: ea ? eventLine(ea) : '(no event)',
        b: eb ? eventLine(eb) : '(no event)'
      };
      break;
    }
  }
  return { countsA: counts(a), countsB: counts(b), firstDiff: firstDiff };
}

var api = {
  PROFILE_SLUGS: PROFILE_SLUGS, slugForModelName: slugForModelName,
  profileUrl: profileUrl, profileForModel: profileForModel,
  fmtClock: fmtClock, stateRows: stateRows, bulgeInputs: bulgeInputs,
  faceChannels: faceChannels, resolveBulgeMorphs: resolveBulgeMorphs,
  eventLine: eventLine, SCHEDULE: SCHEDULE, MAJOR_EVENTS: MAJOR_EVENTS,
  runSchedule: runSchedule, divergenceSummary: divergenceSummary
};
if (typeof module !== 'undefined' && module.exports) module.exports = api;
if (typeof window !== 'undefined') window.LabBiologyCore = api;

/* ---------- Lab registration (browser only) ---------- */
if (typeof window === 'undefined' || !window.PhysicsLab) return;
var Lab = window.PhysicsLab;
var UI = Lab.ui;

var ENGINE_BASE = 'docs/build-a-bitch/biology-runtime/';
var enginePromise = null;
function loadEngine() {
  if (!enginePromise) {
    enginePromise = Promise.all([
      import('./' + ENGINE_BASE + 'body-state.mjs'),
      import('./' + ENGINE_BASE + 'deformation.mjs')
    ]).then(function (mods) {
      return { Bio: mods[0].default || mods[0], Def: mods[1] };
    });
  }
  return enginePromise;
}
function ensureScript(src, present) {
  if (present()) return Promise.resolve();
  if (window.PerfLoad && window.PerfLoad.loadScript) return window.PerfLoad.loadScript(src);
  return Promise.reject(new Error('PerfLoad unavailable for ' + src));
}

var model = null, ctxRef = null, controlsEl = null;
var modelName = null, boundSlug = null, activeSlug = null;
var Bio = null, Def = null, body = null, bulge = null, profileJson = null;
var playing = true, speed = 10;             /* sim minutes per real second */
var SPEEDS = [1, 10, 60];
var accum = 0, uiClock = 0, breathPhase = 0;
var inputState = { arousal: 0, stress: 0, exertion: null };
var exerciseUntilMin = -1;
var morphDrivers = [];   /* {mesh, map: {channel: [{i, w}]}} via FaceCore */
var bulgeDrivers = [];   /* {mesh, i, name} */
var snapshot = [];       /* {mesh, index, value} */
var bones = {};          /* chest/spine/jaw -> {bone, rest} */
var drivenChannels = [], gapList = [];
var el = {};             /* panel element refs */
var lastEventCount = 0;

function collect() {
  morphDrivers = []; bulgeDrivers = []; snapshot = []; bones = {};
  drivenChannels = []; gapList = [];
  if (!model) return;
  var F = window.FaceCore || null;
  var seenSnap = {};
  function snap(mesh, idx) {
    var key = mesh.uuid + '@' + idx;
    if (seenSnap[key]) return;
    seenSnap[key] = 1;
    snapshot.push({ mesh: mesh, index: idx, value: mesh.morphTargetInfluences[idx] });
  }
  model.traverse(function (o) {
    if (o.isMesh && o.morphTargetInfluences && o.morphTargetInfluences.length && o.morphTargetDictionary) {
      var names = [];
      Object.keys(o.morphTargetDictionary).forEach(function (n) { names[o.morphTargetDictionary[n]] = n; });
      if (F) {
        var std = F.resolve(names);
        var map = {};
        Object.keys(std).forEach(function (ch) { map[ch] = [{ i: std[ch], w: 1 }]; });
        if (Object.keys(map).length) {
          morphDrivers.push({ mesh: o, map: map });
          Object.keys(map).forEach(function (ch) {
            if (drivenChannels.indexOf(ch) === -1) drivenChannels.push(ch);
            map[ch].forEach(function (e) { snap(o, e.i); });
          });
        }
      }
      resolveBulgeMorphs(names).forEach(function (hit) {
        bulgeDrivers.push({ mesh: o, i: hit.i, name: hit.name });
        snap(o, hit.i);
      });
    }
    if (o.isBone) {
      var bn = String(o.name || '').toLowerCase();
      if (!bones.chest && /chest|upperchest/.test(bn)) bones.chest = { bone: o, rest: o.rotation.clone() };
      else if (!bones.spine && /spine|abdomen/.test(bn)) bones.spine = { bone: o, rest: o.rotation.clone() };
      if (!bones.jaw && /(^|[^a-z])jaw([^a-z]|$)|lowerjaw/.test(bn)) bones.jaw = { bone: o, rest: o.rotation.clone() };
    }
  });
  /* gaps are computed from what the engine wants vs what resolved */
  var wanted = Object.keys(faceChannels({ noseSneer: 1, mouthUpperUp: 1, mouthShrugLower: 1, browDown: 1, jawOpen: 1, eyeSquint: 1, tongueOut: 1 }));
  var missing = wanted.filter(function (ch) { return drivenChannels.indexOf(ch) === -1; });
  if (bones.jaw && missing.indexOf('jawOpen') !== -1) {
    missing = missing.filter(function (ch) { return ch !== 'jawOpen'; });
    drivenChannels.push('jawOpen (jaw bone)');
  }
  if (missing.length) gapList.push('Face channels this rig cannot carry: ' + missing.join(', ') + ' — the engine still computes them; they show in the log/face values, not on the model.');
  if (!F) gapList.push('FaceCore not loaded — face channels not driven on the model this session.');
  if (!bulgeDrivers.length) gapList.push('No abdominal-bulge morph on this model — the deformation module still computes her focal bulge in mm; it shows as numbers in the panel, not on the body.');
  if (!bones.chest && !bones.spine) gapList.push('No chest/spine bone resolved — breathing shows as numbers (respiration rate), not chest motion.');
}

function currentInputs() {
  var inp = { arousal: inputState.arousal, stress: inputState.stress };
  if (inputState.exertion !== null) inp.exertion = inputState.exertion;
  return inp;
}

function startBody(json, slug) {
  profileJson = json; activeSlug = slug;
  body = Bio.createBodyState(json);
  bulge = new Def.AbdominalBulge({});
  lastEventCount = 0;
  accum = 0;
  if (el.profileLine) {
    el.profileLine.textContent = 'Profile: ' + json.subject + ' (' + slug + ') — limits from her fields: stomach ' +
      Math.round(body.limits.gastricComfortMl) + ' mL · bladder ' + Math.round(body.limits.bladderCapacityMl) +
      ' mL · rectal urge ' + Math.round(body.limits.rectalUrgencyMl) + ' g · vomit threshold ' + body.limits.vomitThreshold +
      ' · fatigue ceiling ' + Math.round(body.limits.fatigueCeiling) + '. DESIGN-SEED values (population-sampled design parameters, not measurements of a person).';
  }
  if (el.mismatch) {
    if (slug !== boundSlug) {
      el.mismatch.textContent = 'COMPARISON MODE: ' + json.subject + "'s biology profile is driving " + (modelName || 'this model') +
        "'s rig — her numbers on this body. Not a model swap; the model is unchanged.";
      el.mismatch.style.display = '';
    } else {
      el.mismatch.textContent = '';
      el.mismatch.style.display = 'none';
    }
  }
  refreshPanel(true);
}

function fetchProfile(slug) {
  return fetch(profileUrl(slug)).then(function (r) {
    if (!r.ok) throw new Error('profile fetch ' + r.status);
    return r.json();
  });
}

function applyDrives(st) {
  /* face: engine face_stack -> FaceCore-resolved morphs (+ jaw bone) */
  var w = faceChannels(st.face_stack);
  morphDrivers.forEach(function (md) {
    Object.keys(md.map).forEach(function (ch) {
      var v = w[ch] || 0;
      md.map[ch].forEach(function (e) { md.mesh.morphTargetInfluences[e.i] = Math.min(1, v * e.w); });
    });
  });
  if (bones.jaw && drivenChannels.indexOf('jawOpen (jaw bone)') !== -1) {
    bones.jaw.bone.rotation.x = bones.jaw.rest.x + (w.jawOpen || 0) * 0.5;
  }
  /* bulge: deformation module mm -> morph influence.
   * 14 mm = the CT-anchored full focal episode (deformation report);
   * influence 1 = the morph's own authored maximum. */
  if (bulge && bulgeDrivers.length) {
    var bs = bulge.getState();
    var inf = clamp(bs.anteriorProtrusionMm / 14, 0, 1);
    bulgeDrivers.forEach(function (d) { d.mesh.morphTargetInfluences[d.i] = inf; });
  }
  /* breathing: chest/spine bone at engine respiration rate */
  var b = bones.chest || bones.spine;
  if (b) {
    var s = Math.sin(breathPhase) * (0.012 + 0.03 * st.exertion);
    b.bone.rotation.x = b.rest.x + s;
  }
}

function refreshPanel(force) {
  if (!body || !el.rows) return;
  var st = body.state();
  el.clock.textContent = 'Day clock ' + fmtClock(st.t_h) + ' · ' + (playing ? 'running' : 'paused') + ' · ' + speed + ' min/s';
  var rows = stateRows(st, body.limits);
  rows.forEach(function (r) {
    var ref = el.rows[r.id];
    if (!ref) return;
    ref.text.textContent = r.label + ': ' + r.text;
    if (r.frac !== null && r.frac !== undefined) {
      ref.bar.style.width = Math.round(r.frac * 100) + '%';
      ref.barWrap.style.display = '';
    } else ref.barWrap.style.display = 'none';
  });
  if (bulge) {
    var bs = bulge.getState();
    el.bulgeLine.textContent = 'Abdominal bulge (deformation module): ' + fmtNum(bs.anteriorProtrusionMm, 1) +
      ' mm focal protrusion · ~' + fmtNum(bs.approxGirthGainMm, 1) + ' mm girth · shape: ' + bs.shapeClass +
      (bulgeDrivers.length ? ' · driving morph: ' + bulgeDrivers.map(function (d) { return d.name; }).join(', ') : ' · NOT on the model (no morph — see gaps)');
  }
  var fs = st.face_stack;
  el.faceLine.textContent = 'Engine face stack: jawOpen ' + fmtNum(fs.jawOpen, 2) + ' · eyeSquint ' + fmtNum(fs.eyeSquint, 2) +
    ' · noseSneer ' + fmtNum(fs.noseSneer, 2) + ' · tongueOut ' + fmtNum(fs.tongueOut, 2) +
    (drivenChannels.length ? ' · driven on model: ' + drivenChannels.join(', ') : ' · nothing driven on this rig');
  if (body.events.length !== lastEventCount || force) {
    lastEventCount = body.events.length;
    var lines = body.events.slice(-9).reverse().map(eventLine);
    el.log.textContent = lines.length ? lines.join('\n') : '(no events yet — feed her, or run the 24 h schedule)';
  }
}

function buildUI(elm) {
  elm.innerHTML = '';
  el = {};
  if (!model) { UI.note(elm, 'Load a model first'); return; }
  el.profileLine = UI.note(elm, 'Loading her biology profile…');
  el.mismatch = UI.note(elm, '');
  el.mismatch.style.display = 'none';
  el.mismatch.style.fontWeight = 'bold';

  var tr = UI.row(elm);
  el.playBtn = UI.button(tr, 'Pause', function () {
    playing = !playing;
    el.playBtn.textContent = playing ? 'Pause' : 'Play';
  });
  SPEEDS.forEach(function (sp) {
    var chip = UI.chip(tr, sp + ' min/s', sp === speed, function (on) {
      if (on) { speed = sp; refreshPanel(true); }
    });
    chip.addEventListener('click', function () {
      tr.querySelectorAll('.model-chip').forEach(function (c) {
        if (c !== chip) c.classList.remove('is-active');
      });
    });
  });
  el.clock = UI.note(elm, '');

  el.rows = {};
  stateRows({ stomach_fill_ml: 0, bladder_ml: 0, rectal_g: 0, exertion: 0, fatigue: 0, fatigue_ceiling: 1, heart_rate: 0, respiration: 0, sweat_thermal_ml: 0, sweat_gsr: 0, skin: { flush: 0, pallor: 0, blush: 0 }, arousal: 0, lubrication_level: 0, emetic: { phase: 'idle', load: 0, threshold: 1 }, cycle: { day: 1, phase: '' } },
    { gastricComfortMl: 1, bladderCapacityMl: 1, rectalUrgencyMl: 0, rectalMaxMl: 1 }).forEach(function (r) {
    var wrap = document.createElement('div');
    var text = document.createElement('div');
    text.className = 'lab-note';
    var barWrap = document.createElement('div');
    barWrap.style.cssText = 'height:6px;background:#22304a;border-radius:3px;overflow:hidden;margin:2px 0 6px;';
    var bar = document.createElement('div');
    bar.style.cssText = 'height:100%;width:0%;background:#7fd4ff;';
    barWrap.appendChild(bar);
    wrap.appendChild(text); wrap.appendChild(barWrap);
    elm.appendChild(wrap);
    el.rows[r.id] = { text: text, bar: bar, barWrap: barWrap };
  });
  el.bulgeLine = UI.note(elm, '');
  el.faceLine = UI.note(elm, '');

  var ir = UI.row(elm);
  UI.button(ir, 'Feed meal (650 mL)', function () { if (body) { body.eat({ volume_ml: 650, fat_g: 25, fiber_g: 6, fermentable_g: 4, coffee: true, dominant_colour: 'oat-brown' }); refreshPanel(true); } });
  UI.button(ir, 'Drink 250 mL', function () { if (body) { body.drink(250); refreshPanel(true); } });
  UI.button(ir, 'Exercise 10 min', function () {
    if (!body) return;
    inputState.exertion = 0.85;
    exerciseUntilMin = body.state().t_h * 60 + 10;
    if (ctxRef) ctxRef.toast('Exertion 0.85 for 10 sim-minutes — watch sweat, HR, fatigue move on HER rates');
  });
  UI.button(ir, 'Rest', function () { inputState.exertion = null; exerciseUntilMin = -1; });
  var ir2 = UI.row(elm);
  UI.button(ir2, 'Void bladder', function () { if (body) { body.voidBladder(); refreshPanel(true); } });
  UI.button(ir2, 'Release bowel', function () { if (body) { body.releaseBowel(); refreshPanel(true); } });
  UI.button(ir2, 'Defer bowel', function () { if (body) { body.deferBowel(); refreshPanel(true); } });
  UI.button(ir2, 'Gag probe', function () { if (body) { body.applyGagStimulus(0.6); refreshPanel(true); } });

  UI.slider(elm, 'Exertion (manual)', 0, 1, 0.05, 0, function (v) { inputState.exertion = v; exerciseUntilMin = -1; });
  UI.slider(elm, 'Arousal stimulus', 0, 1, 0.05, 0, function (v) { inputState.arousal = v; });
  UI.slider(elm, 'Stress', 0, 1, 0.05, 0, function (v) { inputState.stress = v; });

  var cr = UI.row(elm);
  var selLabel = document.createElement('span');
  selLabel.textContent = 'Driving profile: ';
  cr.appendChild(selLabel);
  var sel = document.createElement('select');
  PROFILE_SLUGS.forEach(function (slug) {
    var opt = document.createElement('option');
    opt.value = slug; opt.textContent = slug;
    sel.appendChild(opt);
  });
  if (boundSlug) sel.value = boundSlug;
  cr.appendChild(sel);
  el.profileSelect = sel;
  UI.button(cr, 'Use profile', function () {
    var slug = sel.value;
    fetchProfile(slug).then(function (json) { startBody(json, slug); if (ctxRef) ctxRef.toast('Now driving: ' + json.subject + "'s profile"); })
      .catch(function (e) { if (ctxRef) ctxRef.toast('Profile load failed: ' + e.message); });
  });
  UI.button(cr, 'Run 24 h on both profiles', function () {
    if (!Bio || !profileJson) return;
    var otherSlug = sel.value === activeSlug ? (activeSlug === 'megami' ? 'adri' : 'megami') : sel.value;
    fetchProfile(otherSlug).then(function (otherJson) {
      var a = runSchedule(Bio.createBodyState, profileJson);
      var b = runSchedule(Bio.createBodyState, otherJson);
      var d = divergenceSummary(a, b);
      var out = 'Same 24 h schedule, two profiles.\n' +
        a.subject + ': bladder ' + a.limits.bladderCapacityMl + ' mL · rectal urge ' + a.limits.rectalUrgencyMl + ' g · events ' + a.events.length + '\n' +
        b.subject + ': bladder ' + b.limits.bladderCapacityMl + ' mL · rectal urge ' + b.limits.rectalUrgencyMl + ' g · events ' + b.events.length + '\n';
      if (d.firstDiff) out += 'First divergence (event #' + (d.firstDiff.index + 1) + '):\n  ' + a.subject + ': ' + d.firstDiff.a + '\n  ' + b.subject + ': ' + d.firstDiff.b + '\n';
      out += b.subject + ' trace:\n' + b.events.slice(0, 10).map(eventLine).join('\n');
      el.compareOut.textContent = out;
    }).catch(function (e) { el.compareOut.textContent = 'Comparison failed: ' + e.message; });
  });
  el.compareOut = document.createElement('pre');
  el.compareOut.style.cssText = 'white-space:pre-wrap;font-size:11px;max-height:220px;overflow:auto;';
  elm.appendChild(el.compareOut);

  el.gaps = UI.note(elm, gapList.length ? 'Channel gaps on this rig (named, not faked): ' + gapList.join(' ') : 'Channel gaps: none — every engine output the panel drives has a channel on this rig.');
  var lh = document.createElement('h4');
  lh.textContent = 'Event log (newest first — ← names the profile field)';
  elm.appendChild(lh);
  el.log = document.createElement('pre');
  el.log.style.cssText = 'white-space:pre-wrap;font-size:11px;max-height:180px;overflow:auto;';
  elm.appendChild(el.log);
  refreshPanel(true);
}

var lab = {
  title: 'Biology — Body State',
  hint: '<b>Her body, live</b> — the body-state engine ticks <b>her own profile</b>: fills, exertion, fatigue, sweat, events — each traced to the profile field that caused it. Switch profiles to watch the same day diverge.',
  enter: function (ctx) {
    ctxRef = ctx; model = ctx.model;
    modelName = ctx.modelEntry ? ctx.modelEntry.name : null;
    boundSlug = modelName ? profileForModel(modelName) : null;
    if (!model) { ctx.toast('Load a model first'); return; }
    collect();
    if (controlsEl) buildUI(controlsEl);
    if (window.RigCore && Lab.boxOf) {
      model.updateMatrixWorld(true);
      var bb = Lab.boxOf(model);
      var h = bb.max.y - bb.min.y, c = bb.getCenter(new ctx.THREE.Vector3());
      ctx.controls.target.set(c.x, bb.min.y + h * 0.55, c.z);
      ctx.camera.position.set(c.x + h * 0.35, bb.min.y + h * 0.6, c.z + h * 1.1);
      ctx.controls.update();
    }
    Promise.all([
      loadEngine(),
      ensureScript('lab/core/face.js', function () { return !!window.FaceCore; }),
      ensureScript('lab/core/humanoid.js', function () { return !!window.HumanoidCore; })
    ]).then(function (eng) {
      Bio = eng[0].Bio; Def = eng[0].Def;
      collect();                      /* re-resolve now FaceCore is in */
      if (controlsEl) buildUI(controlsEl);
      if (!boundSlug) {
        if (el.profileLine) el.profileLine.textContent = 'No biology profile on file for "' + modelName + '" — pick any profile below to run in labelled comparison mode.';
        return;
      }
      return fetchProfile(boundSlug).then(function (json) {
        startBody(json, boundSlug);
        ctx.toast('Biology live: ' + json.subject + "'s profile");
      });
    }).catch(function (e) {
      if (el.profileLine) el.profileLine.textContent = 'Biology failed to start: ' + e.message;
      ctx.toast('Biology failed to start');
    });
  },
  exit: function () {
    snapshot.forEach(function (s) { s.mesh.morphTargetInfluences[s.index] = s.value; });
    Object.keys(bones).forEach(function (k) { bones[k].bone.rotation.copy(bones[k].rest); });
    morphDrivers = []; bulgeDrivers = []; snapshot = []; bones = {};
    body = null; bulge = null; profileJson = null;
    model = null; ctxRef = null; el = {};
  },
  buildControls: function (elm) { controlsEl = elm; if (model) buildUI(elm); else UI.note(elm, 'Load a model, then open this lab.'); },
  update: function (dt) {
    if (!body) return;
    var st0 = body.state();
    /* breathing phase advances on engine respiration; visual pacing
     * capped at 10x time speed so the cycle stays readable */
    breathPhase += dt * Math.min(speed, 10) * (st0.respiration / 60) * Math.PI * 2;
    if (playing) {
      accum += dt * speed;
      var steps = Math.floor(accum);
      if (steps > 0) {
        accum -= steps;
        var cap = Math.min(steps, 600);
        for (var i = 0; i < cap; i++) {
          if (exerciseUntilMin > 0 && body.state().t_h * 60 >= exerciseUntilMin) {
            inputState.exertion = null; exerciseUntilMin = -1;
          }
          body.tick(1, currentInputs());
        }
        if (bulge) bulge.tick(cap * 60, bulgeInputs(body.state()));
      }
    }
    applyDrives(body.state());
    uiClock += dt;
    if (uiClock > 0.25) { uiClock = 0; refreshPanel(false); }
  }
};
lab._state = function () {
  return {
    model: modelName, boundSlug: boundSlug, activeSlug: activeSlug,
    playing: playing, speed: speed,
    t_h: body ? body.state().t_h : null,
    events: body ? body.events.length : 0,
    drivenChannels: drivenChannels.slice(),
    bulgeMorphs: bulgeDrivers.map(function (d) { return d.name; }),
    gaps: gapList.slice()
  };
};
Lab.labs.biology = lab;
})();
