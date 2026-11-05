/**
 * Body loop — one perception→mind→package→anim→body→reaction→memory cycle.
 * Extends lab-life-systems LIFE (S/heat/heart/breath/pelvicPulse/wetness/jiggle)
 * and lab-scaling-physics defaults. Neurochemistry as GAME NUMBERS only
 * (drive, comfort, stress, bonding, craving) — not medical advice, no fake citations.
 * Adults only, consensual; Stop zeroes adult intensity. No graphic player text.
 */
(function (root) {
  'use strict';

  var LIFE = {
    breathRest: 14, breathExerted: 18,
    heartRest: 72, heartMax: 100,
    heatBase: 37, heatMax: 40.5,
    jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
    softbody: { stiffness: 12, damping: 0.12, pressure: 0.8 },
    saturationStep: function (S, I, dt) {
      return Math.max(0, Math.min(1, S + (-0.10 * S + 0.50 * I * (1 - S)) * dt));
    },
    heat: function (S) { return 37 + 3.5 * S * S; },
    heart: function (S) { return 72 + 28 * S; },
    breath: function (S) { return 14 + 4 * S; },
    pelvicPulse: function (S) { return 0.02 + 0.06 * S; },
    wetnessRoughness: function (S) { return 0.6 - 0.58 * S; },
    intensityDecay: function (v, dt, rate) { return Math.max(0, v - (rate == null ? 0.25 : rate) * dt); }
  };

  /* Known phone-scale toys under examples/toys/ and examples/props/. */
  var TOY_CATALOG = {
    BaseballBat: { file: 'examples/toys/BaseballBat_phone.glb', drive: 0.08, jiggleKick: 0.15 },
    BenWa: { file: 'examples/toys/BenWa_phone.glb', drive: 0.22, jiggleKick: 0.35 },
    CokeBottle: { file: 'examples/toys/CokeBottle_phone.glb', drive: 0.12, jiggleKick: 0.2 },
    CokeCan: { file: 'examples/toys/CokeCan_phone.glb', drive: 0.1, jiggleKick: 0.18 },
    Corncob: { file: 'examples/toys/Corncob_phone.glb', drive: 0.14, jiggleKick: 0.22 },
    DoggyDong: { file: 'examples/toys/DoggyDong_phone.glb', drive: 0.28, jiggleKick: 0.4 },
    DoubleEnder: { file: 'examples/toys/DoubleEnder_phone.glb', drive: 0.3, jiggleKick: 0.42 },
    FloorDildo: { file: 'examples/toys/FloorDildo_phone.glb', drive: 0.26, jiggleKick: 0.38 },
    HairBrush: { file: 'examples/toys/HairBrush_phone.glb', drive: 0.1, jiggleKick: 0.16 },
    HorseDilder: { file: 'examples/toys/HorseDilder_phone.glb', drive: 0.32, jiggleKick: 0.45 },
    LubeTube: { file: 'examples/toys/LubeTube_phone.glb', drive: 0.06, jiggleKick: 0.05 },
    MagicWand: { file: 'examples/toys/MagicWand_phone.glb', drive: 0.34, jiggleKick: 0.5 },
    Hitachi: { file: 'examples/toys/MagicWand_phone.glb', drive: 0.36, jiggleKick: 0.55 },
    Sharpie: { file: 'examples/toys/Sharpie_phone.glb', drive: 0.08, jiggleKick: 0.12 },
    AnalHook: { file: 'examples/props/AnalHook_phone.glb', drive: 0.24, jiggleKick: 0.36 },
    /* On-disk props already collected (examples/props/) — land into USE path. */
    CandyCorn: { file: 'examples/props/candycorn_phone.glb', drive: 0.1, jiggleKick: 0.14 },
    CumGeometry: { file: 'examples/props/cum_geometry_phone.glb', drive: 0.05, jiggleKick: 0.08 },
    Fusta: { file: 'examples/props/fusta_phone.glb', drive: 0.18, jiggleKick: 0.28 },
    HTST: { file: 'examples/props/htst_variant2_phone.glb', drive: 0.2, jiggleKick: 0.3 },
    MilkingMachine: { file: 'examples/props/milking_machine_v1.03.glb', drive: 0.3, jiggleKick: 0.4 },
    OWTBP: { file: 'examples/props/owtbp_phone.glb', drive: 0.22, jiggleKick: 0.34 },
    Speculum: { file: 'examples/props/speculum_phone.glb', drive: 0.16, jiggleKick: 0.22 }
  };

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }

  function defaultNeuro() {
    return { drive: 20, comfort: 55, stress: 15, bonding: 40, craving: 10 };
  }

  function defaultBody() {
    return {
      S: 0,
      heat: LIFE.heatBase,
      heart: LIFE.heartRest,
      breath: LIFE.breathRest,
      pelvicPulse: LIFE.pelvicPulse(0),
      wetnessRoughness: LIFE.wetnessRoughness(0),
      jiggle: { stiffness: LIFE.jiggle.stiffness, damping: LIFE.jiggle.damping, gravity: LIFE.jiggle.gravity, energy: 0 },
      soft: { stiffness: LIFE.softbody.stiffness, damping: LIFE.softbody.damping, pressure: LIFE.softbody.pressure, stretch: 0 },
      fluidVol: 0,
      deform: 0,
      neuro: defaultNeuro(),
      lastItem: null
    };
  }

  function ensureBody(life) {
    if (!life.body) life.body = defaultBody();
    if (!life.body.neuro) life.body.neuro = defaultNeuro();
    if (!life.body.jiggle) life.body.jiggle = { stiffness: 60, damping: 1.4, gravity: -9.8, energy: 0 };
    return life.body;
  }

  /** Advance physiology one step. I = stimulation input 0..1. */
  function stepBody(life, I, dt) {
    var b = ensureBody(life);
    dt = dt == null ? 1 : dt;
    I = clamp(I == null ? 0 : I, 0, 1);
    /* Stop / no consent → force I=0 and decay intensity path. */
    var adult = life.adult;
    if (adult && (adult.stopped || !adult.consentOn)) I = 0;
    b.S = LIFE.saturationStep(b.S, I, dt);
    b.heat = LIFE.heat(b.S);
    b.heart = LIFE.heart(b.S);
    b.breath = LIFE.breath(b.S);
    b.pelvicPulse = LIFE.pelvicPulse(b.S);
    b.wetnessRoughness = LIFE.wetnessRoughness(b.S);
    /* Soft-tissue stretch / fluid volume track S; jiggle energy kicks with I. */
    b.deform = clamp(0.15 * b.S + 0.05 * I, 0, 1);
    b.soft.stretch = b.deform;
    b.fluidVol = clamp(b.S * 0.7 + I * 0.2, 0, 1);
    b.jiggle.energy = clamp(b.jiggle.energy * Math.exp(-LIFE.jiggle.damping * 0.05 * dt) + I * 0.55, 0, 1);
    /* Neuro game numbers — influence mind/relate weights upstream. */
    var n = b.neuro;
    n.drive = clamp(n.drive + (I * 18 - 2) * dt, 0, 100);
    n.craving = clamp(n.craving + (I * 10 - 1.5) * dt, 0, 100);
    n.comfort = clamp(n.comfort + ((I > 0.3 ? 4 : -1) - (adult && adult.stopped ? 8 : 0)) * dt, 0, 100);
    n.stress = clamp(n.stress + ((adult && adult.stopped ? 12 : 0) + (n.drive > 80 ? 3 : -1)) * dt, 0, 100);
    if (adult && adult.consentOn && I > 0) n.bonding = clamp(n.bonding + 3 * dt, 0, 100);
    return snapshot(life);
  }

  function snapshot(life) {
    var b = ensureBody(life);
    var adult = life.adult || { intensity: 0, consentOn: false, stopped: false };
    return {
      S: b.S, heat: b.heat, heart: b.heart, breath: b.breath,
      pelvicPulse: b.pelvicPulse, wetnessRoughness: b.wetnessRoughness,
      deform: b.deform, fluidVol: b.fluidVol,
      jiggleEnergy: b.jiggle.energy,
      jiggle: { stiffness: b.jiggle.stiffness, damping: b.jiggle.damping, gravity: b.jiggle.gravity, energy: b.jiggle.energy },
      neuro: { drive: b.neuro.drive, comfort: b.neuro.comfort, stress: b.neuro.stress, bonding: b.neuro.bonding, craving: b.neuro.craving },
      intensity: adult.intensity || 0,
      consentOn: !!adult.consentOn,
      stopped: !!adult.stopped,
      lastItem: b.lastItem
    };
  }

  /** Map adult intensity 0..100 + reaction into stimulation input. */
  function inputFromInteract(kind, intensity, reactionId) {
    var base = 0;
    if (kind === 'poke' || kind === 'tickle') base = 0.15;
    else if (kind === 'grab') base = 0.22;
    else if (kind === 'talk') base = 0.05;
    else if (kind === 'kink' || kind === 'posed' || kind === 'item') base = 0.35;
    else base = 0.1;
    var boost = (intensity || 0) / 100 * 0.5;
    if (reactionId === 'into-it' || reactionId === 'satisfied' || reactionId === 'joyful') boost += 0.1;
    if (reactionId === 'over-attracted' || reactionId === 'obsessed') boost += 0.2;
    if (reactionId === 'not-into-it' || reactionId === 'stop') return 0;
    return clamp(base + boost, 0, 1);
  }

  function applyInteractToBody(life, kind, opts) {
    opts = opts || {};
    var adult = life.adult || { intensity: 0, consentOn: false, stopped: false };
    if (adult.stopped || ((kind === 'kink' || kind === 'posed' || kind === 'item') && !adult.consentOn)) {
      return stepBody(life, 0, opts.dt == null ? 1 : opts.dt);
    }
    var I = inputFromInteract(kind, adult.intensity, opts.reactionId);
    var itemKick = 0;
    if (opts.itemId && TOY_CATALOG[opts.itemId]) {
      I = clamp(I + TOY_CATALOG[opts.itemId].drive, 0, 1);
      ensureBody(life).lastItem = opts.itemId;
      itemKick = TOY_CATALOG[opts.itemId].jiggleKick;
      ensureBody(life).jiggle.energy = clamp(ensureBody(life).jiggle.energy + itemKick, 0, 1);
    }
    /* Mind → body: dual-control / craving / headspace gain (lab-drive-loop). */
    try {
      var DL = root.PhysicsLabDriveLoop;
      if (DL) I = DL.mindInfluencesBodyInput(life, I);
    } catch (eMindGain) {}
    var snap = stepBody(life, I, opts.dt == null ? 1 : opts.dt);
    try {
      var TL = root.PhysicsLabTissueLattice;
      if (TL) {
        var tissue = TL.stepTissue(life, { I: I, dt: opts.dt == null ? 1 : opts.dt, itemKick: itemKick });
        snap.tissue = tissue;
        life.tissueSnap = tissue;
      }
    } catch (eT) {}
    /* Body → mind interoception (drives update from S/heat/stretch). */
    try {
      var DL2 = root.PhysicsLabDriveLoop;
      if (DL2) snap.drives = DL2.bodyInfluencesMind(life, opts.dt == null ? 1 : opts.dt);
    } catch (eBM) {}
    return snap;
  }

  function zeroAdultBody(life) {
    if (!life.adult) life.adult = { consentOn: false, intensity: 0, stopped: true, kinkBeat: false };
    life.adult.intensity = 0;
    life.adult.consentOn = false;
    life.adult.stopped = true;
    life.adult.kinkBeat = false;
    var b = ensureBody(life);
    b.S = LIFE.saturationStep(b.S, 0, 2);
    b.jiggle.energy = 0;
    b.deform = clamp(b.deform * 0.5, 0, 1);
    b.fluidVol = clamp(b.fluidVol * 0.5, 0, 1);
    b.neuro.drive = clamp(b.neuro.drive - 15, 0, 100);
    b.neuro.craving = clamp(b.neuro.craving - 10, 0, 100);
    b.neuro.stress = clamp(b.neuro.stress + 5, 0, 100);
    b.heat = LIFE.heat(b.S);
    b.heart = LIFE.heart(b.S);
    b.breath = LIFE.breath(b.S);
    b.pelvicPulse = LIFE.pelvicPulse(b.S);
    b.wetnessRoughness = LIFE.wetnessRoughness(b.S);
    try {
      var TL0 = root.PhysicsLabTissueLattice;
      if (TL0) life.tissueSnap = TL0.zeroTissue(life);
    } catch (eZ) {}
    try {
      var DL0 = root.PhysicsLabDriveLoop;
      if (DL0) life.driveSnap = DL0.clearHeadspace(life);
    } catch (eHS) {}
    return snapshot(life);
  }

  /** Small HUD chips only — never a fullscreen log. */
  function bodyChips(life) {
    var s = snapshot(life);
    var chips = [];
    if (s.S > 0.05) chips.push({ id: 'S', label: 'S', value: Math.round(s.S * 100) });
    if (s.jiggleEnergy > 0.05) chips.push({ id: 'jiggle', label: 'jiggle', value: Math.round(s.jiggleEnergy * 100) });
    if (s.neuro.drive > 30) chips.push({ id: 'drive', label: 'drive', value: Math.round(s.neuro.drive) });
    if (s.neuro.bonding > 50) chips.push({ id: 'bond', label: 'bond', value: Math.round(s.neuro.bonding) });
    if (s.intensity > 0) chips.push({ id: 'inten', label: 'inten', value: Math.round(s.intensity) });
    if (s.stopped) chips.push({ id: 'stop', label: 'Stop', value: 0 });
    try {
      var TL1 = root.PhysicsLabTissueLattice;
      if (TL1 && life) {
        var tc = TL1.tissueChips(life);
        for (var i = 0; i < tc.length && chips.length < 8; i++) chips.push(tc[i]);
      }
    } catch (eC) {}
    try {
      var DL1 = root.PhysicsLabDriveLoop;
      if (DL1 && life) {
        var dc = DL1.driveChips(life);
        for (var j = 0; j < dc.length && chips.length < 8; j++) chips.push(dc[j]);
      }
    } catch (eD) {}
    return chips;
  }


  /** Continuous toy use: while life.activeItem set, keep driving S/heat/jiggle/tissue. */
  function tickActiveItem(life, dt) {
    if (!life || !life.activeItem) return snapshot(life);
    var until = life.itemUseUntilMs || 0;
    var now = (typeof performance !== 'undefined' ? performance.now() : Date.now());
    if (until && now > until) {
      life.activeItem = null;
      life.itemUseUntilMs = 0;
      return snapshot(life);
    }
    var adult = life.adult || {};
    if (adult.stopped || !adult.consentOn) {
      life.activeItem = null;
      return zeroAdultBody(life);
    }
    return applyInteractToBody(life, 'item', { itemId: life.activeItem, reactionId: life.itemReaction || 'into-it', dt: dt == null ? 0.05 : dt });
  }

  function listToys() {
    return Object.keys(TOY_CATALOG).map(function (id) {
      return { id: id, file: TOY_CATALOG[id].file, drive: TOY_CATALOG[id].drive };
    });
  }

  var api = {
    LIFE: LIFE,
    TOY_CATALOG: TOY_CATALOG,
    defaultBody: defaultBody,
    defaultNeuro: defaultNeuro,
    ensureBody: ensureBody,
    stepBody: stepBody,
    snapshot: snapshot,
    inputFromInteract: inputFromInteract,
    applyInteractToBody: applyInteractToBody,
    zeroAdultBody: zeroAdultBody,
    bodyChips: bodyChips,
    listToys: listToys,
    tickActiveItem: tickActiveItem
  };

  root.PhysicsLabBodyLoop = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
