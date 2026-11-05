/**
 * Drive loop — mind ↔ body relationships as GAME NUMBERS.
 * Outside research (cited in docs/living-systems/body-mind-drive-loop.md):
 *   Bancroft & Janssen Dual Control (SES/SIS excitation vs inhibition)
 *   Berridge wanting vs liking (incentive salience → craving vs satisfaction)
 *   Desire→arousal→plateau as stage parameters (not clinical copy)
 *   Flow / absorption (Csikszentmihalyi) + consensual BDSM autotelic absorption
 *     (Ambler et al. 2017; Wuyts et al. 2020) → consented `headspace` meter
 *   Interoception: body (S/heat/heart/breath/stretch) feeds mind weights;
 *     mind drives (seeking/bonding/craving/inhibition/headspace) feed body I.
 * His Funnel-and-rod (NOT BioMechania): hypothalamicController, neurologicalRouter,
 *   useAutonomicSystem (saturation/heat/HR/breath), AutonomicFACS, BiologicalControllers.
 * Not medical advice. Not therapy/hypnosis treatment. Adults + consent + Stop only.
 */
(function (root) {
  'use strict';

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }

  var STAGES = ['idle', 'desire', 'arousal', 'plateau', 'resolution'];

  function defaultDrives() {
    return {
      /* Dual control (Bancroft/Janssen) — trait-ish setpoints + state. */
      excitation: 45,   /* SES-like 0..100 */
      inhibition: 40,   /* SIS-like 0..100 */
      /* Berridge: wanting vs liking */
      craving: 10,      /* wanting / incentive salience */
      satisfaction: 30, /* liking */
      /* Care / pair-bond abstracts (not real chemistry doses) */
      seeking: 35,
      bonding: 40,
      soothing: 25,
      /* Consented absorption / headspace (flow cousin). 0 unless consentOn. */
      headspace: 0,
      absorption: 0,
      /* Seduction influence accumulated over consented encounters */
      seduction: 0,
      stage: 'idle',
      stageT: 0
    };
  }

  function ensureDrives(life) {
    if (!life.drives) life.drives = defaultDrives();
    return life.drives;
  }

  /** Interoception readout from body + tissue → mind-facing numbers. */
  function interoception(life) {
    var b = life.body || {};
    var t = life.tissue || {};
    var S = b.S || 0;
    return {
      S: S,
      heat: b.heat != null ? b.heat : 37,
      heart: b.heart != null ? b.heart : 72,
      breath: b.breath != null ? b.breath : 14,
      stretch: t.stretch != null ? t.stretch : 1,
      strain: t.volumeStrain != null ? t.volumeStrain : 0,
      jiggle: (b.jiggle && b.jiggle.energy) || 0,
      trauma: t.trauma || 0
    };
  }

  /**
   * Body → mind: raise/lower drive weights from interoception.
   * High S/heat/heart → more craving + seeking; high trauma/stretch tear → inhibition.
   */
  function bodyInfluencesMind(life, dt) {
    dt = dt == null ? 1 : dt;
    var d = ensureDrives(life);
    var io = interoception(life);
    var adult = life.adult || {};
    /* Excitation rises with S and jiggle energy; inhibition with trauma / Stop / stress neuro. */
    d.excitation = clamp(d.excitation + (io.S * 8 + io.jiggle * 4 - 1) * dt, 0, 100);
    d.inhibition = clamp(d.inhibition + (io.trauma * 12 + (io.stretch > 2 ? 6 : 0) - 0.5) * dt, 0, 100);
    if (adult.stopped) d.inhibition = clamp(d.inhibition + 15 * dt, 0, 100);
    /* Wanting (craving) tracks incentive from S + seduction; liking (satisfaction) from successful reactions. */
    d.craving = clamp(d.craving + (io.S * 10 + d.seduction * 0.05 - 1.5) * dt, 0, 100);
    d.seeking = clamp(d.seeking + (io.S * 6 - d.inhibition * 0.04) * dt, 0, 100);
    /* Headspace only while consentOn and intensity rising — absorption like flow, not therapy. */
    if (adult.consentOn && !adult.stopped && (adult.intensity || 0) > 25) {
      var rise = (d.excitation - d.inhibition) * 0.08 + io.S * 6;
      d.headspace = clamp(d.headspace + rise * dt, 0, 100);
      d.absorption = clamp(d.absorption + (d.headspace > 40 ? 5 : 1) * dt, 0, 100);
      if (d.headspace > 55) d.craving = clamp(d.craving + 4 * dt, 0, 100);
      if (d.headspace > 70) d.seeking = clamp(d.seeking + 3 * dt, 0, 100);
    } else if (!adult.consentOn || adult.stopped) {
      d.headspace = clamp(d.headspace - 20 * dt, 0, 100);
      d.absorption = clamp(d.absorption - 15 * dt, 0, 100);
    }
    /* Stage machine from drive balance (desire→arousal→plateau→resolution). */
    var net = d.excitation - d.inhibition + d.craving * 0.3;
    var next = 'idle';
    if (adult.stopped || !adult.consentOn) next = (d.stage === 'plateau' || d.stage === 'arousal') ? 'resolution' : 'idle';
    else if (net > 80 && io.S > 0.55) next = 'plateau';
    else if (net > 45 && io.S > 0.2) next = 'arousal';
    else if (net > 20 || d.craving > 35) next = 'desire';
    if (next !== d.stage) { d.stage = next; d.stageT = 0; }
    else d.stageT += dt;
    /* Sync neuro game numbers on body if present. */
    if (life.body && life.body.neuro) {
      life.body.neuro.drive = clamp((d.excitation + d.craving) / 2, 0, 100);
      life.body.neuro.craving = d.craving;
      life.body.neuro.bonding = clamp(d.bonding, 0, 100);
      life.body.neuro.stress = clamp(d.inhibition * 0.6 + (io.trauma * 40), 0, 100);
      life.body.neuro.comfort = clamp(d.soothing + d.satisfaction * 0.4, 0, 100);
    }
    return snapshot(life);
  }

  /**
   * Mind → body: drives alter stimulation input multiplier for LIFE saturation step.
   */
  function mindInfluencesBodyInput(life, baseI) {
    var d = ensureDrives(life);
    var adult = life.adult || {};
    if (adult.stopped || ((baseI > 0.2) && !adult.consentOn)) return 0;
    var exc = d.excitation / 100;
    var inh = d.inhibition / 100;
    var head = d.headspace / 100;
    /* Dual control: net gain = excitation − inhibition; headspace boosts responsivity. */
    var gain = clamp(0.55 + exc * 0.55 - inh * 0.45 + head * 0.25, 0.15, 1.6);
    /* Wanting amplifies cue-triggered response; liking does not (Berridge). */
    gain *= (1 + d.craving / 200);
    return clamp((baseI || 0) * gain, 0, 1);
  }

  /** After a reaction / bond event — update liking, bonding, seduction. */
  function noteEncounter(life, opts) {
    opts = opts || {};
    var d = ensureDrives(life);
    var adult = life.adult || {};
    var reaction = opts.reactionId || '';
    var positive = /satisfied|joyful|into-it|curious|over-attracted|obsessed/.test(reaction);
    var negative = /not-into-it|stop|shy/.test(reaction);
    if (adult.consentOn && positive) {
      d.satisfaction = clamp(d.satisfaction + (opts.deltaSat || 6), 0, 100);
      d.bonding = clamp(d.bonding + (opts.deltaBond || 4), 0, 100);
      d.soothing = clamp(d.soothing + 3, 0, 100);
      d.seduction = clamp(d.seduction + (opts.seductionDelta != null ? opts.seductionDelta : 5), 0, 100);
      /* Repeated consented encounters slowly raise trait excitation, lower inhibition a bit. */
      d.excitation = clamp(d.excitation + 1.5, 0, 100);
      d.inhibition = clamp(d.inhibition - 0.8, 0, 100);
    }
    if (negative) {
      d.satisfaction = clamp(d.satisfaction - 4, 0, 100);
      d.inhibition = clamp(d.inhibition + 5, 0, 100);
      d.craving = clamp(d.craving - 3, 0, 100);
    }
    if (reaction === 'obsessed' || reaction === 'over-attracted') {
      d.craving = clamp(d.craving + 8, 0, 100);
      d.seeking = clamp(d.seeking + 6, 0, 100);
    }
    bodyInfluencesMind(life, opts.dt == null ? 1 : opts.dt);
    return snapshot(life);
  }

  function clearHeadspace(life) {
    var d = ensureDrives(life);
    d.headspace = 0;
    d.absorption = 0;
    if (d.stage === 'arousal' || d.stage === 'plateau' || d.stage === 'desire') d.stage = 'resolution';
    d.craving = clamp(d.craving * 0.6, 0, 100);
    d.excitation = clamp(d.excitation - 8, 0, 100);
    return snapshot(life);
  }

  /** Weights patch for pickReaction — excitation/inhibition/headspace/craving. */
  function reactionWeightMods(life) {
    var d = ensureDrives(life);
    var mods = {
      satisfied: 0, joyful: 0, curious: 0, shy: 0,
      'into-it': 0, 'over-attracted': 0, obsessed: 0,
      'not-into-it': 0, stop: 0
    };
    var net = d.excitation - d.inhibition;
    if (net > 20) { mods['into-it'] += 8; mods.satisfied += 4; mods.curious += 3; }
    if (net < -10) { mods['not-into-it'] += 8; mods.shy += 6; }
    if (d.craving > 50) { mods['over-attracted'] += 6; mods.obsessed += 4; mods.curious += 4; }
    if (d.headspace > 40) { mods['into-it'] += 10; mods.satisfied += 6; mods.shy -= 4; }
    if (d.headspace > 70) { mods.obsessed += 5; mods['over-attracted'] += 5; }
    if (d.seduction > 40) { mods.joyful += 4; mods.satisfied += 4; }
    if (d.bonding > 60) { mods.satisfied += 5; mods['into-it'] += 3; }
    return mods;
  }

  function snapshot(life) {
    var d = ensureDrives(life);
    var io = interoception(life);
    return {
      excitation: d.excitation, inhibition: d.inhibition,
      craving: d.craving, satisfaction: d.satisfaction,
      seeking: d.seeking, bonding: d.bonding, soothing: d.soothing,
      headspace: d.headspace, absorption: d.absorption,
      seduction: d.seduction, stage: d.stage, stageT: d.stageT,
      intero: io
    };
  }

  function driveChips(life) {
    var s = snapshot(life);
    var chips = [];
    if (s.stage && s.stage !== 'idle') chips.push({ id: 'stage', label: s.stage, value: Math.round(s.stageT) });
    if (s.craving > 25) chips.push({ id: 'want', label: 'want', value: Math.round(s.craving) });
    if (s.satisfaction > 40) chips.push({ id: 'like', label: 'like', value: Math.round(s.satisfaction) });
    if (s.headspace > 15) chips.push({ id: 'space', label: 'space', value: Math.round(s.headspace) });
    if (s.bonding > 50) chips.push({ id: 'bond', label: 'bond', value: Math.round(s.bonding) });
    if (s.seduction > 20) chips.push({ id: 'seduce', label: 'seduce', value: Math.round(s.seduction) });
    return chips.slice(0, 6);
  }

  var api = {
    STAGES: STAGES,
    defaultDrives: defaultDrives,
    ensureDrives: ensureDrives,
    interoception: interoception,
    bodyInfluencesMind: bodyInfluencesMind,
    mindInfluencesBodyInput: mindInfluencesBodyInput,
    noteEncounter: noteEncounter,
    clearHeadspace: clearHeadspace,
    reactionWeightMods: reactionWeightMods,
    snapshot: snapshot,
    driveChips: driveChips
  };

  root.PhysicsLabDriveLoop = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
