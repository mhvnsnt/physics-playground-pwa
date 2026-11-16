/**
 * Tissue lattice — parameters + small XPBD-style soft-tissue step for living characters.
 * Ported from Jay's own repos (mhvnsnt), not commercial assets:
 *   Physics-sandbox-playground-/src/physics/deformable/{XPBDSolver,SimulationMesh,constraints/*}
 *   Physics-sandbox-playground-/src/physics/simulation-mesh/{DeformationMapping,SimulationMeshWorker}
 *   Funnel-and-rod-…/src/components/SoftFunnel.tsx
 *   Funnel-and-rod-…/src/store/physicsStore.ts
 *   Funnel-and-rod-…/src/hooks/useVolumetricBulge.ts
 *   Funnel-and-rod-…/src/utils/neurologicalRouter.ts
 *   Funnel-and-rod-…/src/store/hypothalamicController.ts
 * Connects to lab-life-systems LIFE + lab-body-loop + lab/core/xpbd.js.
 * Adults only; numbers only in player UI (chips), never graphic dumps.
 */
(function (root) {
  'use strict';

  function clamp(n, lo, hi) { return n < lo ? lo : (n > hi ? hi : n); }

  /* From Physics-sandbox XPBDSolver + SimulationMeshWorker defaults. */
  var XPBD = {
    substeps: 5,
    gravity: [0, -9.81, 0],
    damping: 0.01,
    maxParticles: 350,
    compliance: {
      distance: 0.001,
      bend: 0.05,
      volume: 0.001,
      internalDistance: 0.005
    }
  };

  /* From Funnel-and-rod physicsStore + SoftFunnel elastic-plastic yield. */
  var FUNNEL = {
    stiffness: 0.15,
    damping: 0.85,
    plasticityLimit: 0.5,          // → plasticityThreshold = 1 + 2*limit = 2.0 rest-length ratio
    hyperElasticity: 0.5,
    tearingThreshold: 2.5,         // stretch length before link breaks (sim units)
    yieldRate: 0.05,
    volumePreservation: 1.0,
    fluidViscosityDefault: 0.1,
    /* Mixed-viscosity weights from physicsStore fluid tick (game numbers). */
    fluidWeights: {
      transudate: 0.1, cervical: 0.4, bartholin: 0.8, skene: 0.05, smegma: 0.9, menstrual: 0.6,
      analMucus: 0.9, sebum: 0.5, bile: 0.2, purulent: 0.8, interstitial: 0.2
    },
    traumaFrictionGate: 1.2,
    nerveSignalSpeedMs: 50.0       // neurologicalRouter SIGNAL_SPEED m/s
  };

  /* Soft-tissue strain clamps for character skin (game). Extreme but physical:
   * plasticity onset ~2× rest, tear clamp 2.5× (Funnel SoftFunnel).
   * Outside research for human soft-tissue engineering strain (doc cites real papers):
   * skin often fails ~1.0–1.5 engineering strain depending on site/orientation —
   * we KEEP Funnel's sim thresholds as the interactive feel, and document the gap. */
  var TISSUE_LIMITS = {
    stretchElasticMax: 1.0 + FUNNEL.plasticityLimit * 2, // 2.0
    stretchTear: FUNNEL.tearingThreshold,                // 2.5
    compressMin: 0.55,
    volumeStrainMax: 0.35,
    bulgeRadiusScale: 1.5,                               // useVolumetricBulge
    jiggle: { stiffness: 60, damping: 1.4, gravity: -9.8 },
    softXpbd: { stiffness: 12, damping: 0.12, pressure: 0.8 }
  };

  function defaultTissue() {
    return {
      stretch: 1.0,
      volumeStrain: 0,
      bulge: 0,
      plasticity: 0,
      torn: false,
      viscosity: FUNNEL.fluidViscosityDefault,
      friction: 0.4,
      trauma: 0,
      latticeEnergy: 0,
      fluids: {
        transudate: 0, bartholin: 0, skene: 0, cervical: 0.05,
        analMucus: 0.1, sebum: 0, interstitial: 0
      }
    };
  }

  function ensureTissue(life) {
    if (!life.tissue) life.tissue = defaultTissue();
    return life.tissue;
  }

  /** Mixed viscosity from Funnel physicsStore fluid blend (game). */
  function mixViscosity(fluids) {
    var f = fluids || {};
    var vag = (f.transudate || 0) * 0.1 + (f.cervical || 0) * 0.4 + (f.bartholin || 0) * 0.8 + (f.skene || 0) * 0.05;
    var anal = (f.analMucus || 0) * 0.9 + (f.sebum || 0) * 0.5;
    var path = (f.interstitial || 0) * 0.2;
    var vol = (f.transudate || 0) + (f.cervical || 0) + (f.bartholin || 0) + (f.skene || 0) + (f.analMucus || 0) + (f.sebum || 0) + (f.interstitial || 0) + 0.01;
    return (vag + anal + path) / vol;
  }

  /**
   * Advance tissue from body-loop snapshot (S, I, neuro) + optional item pressure.
   * Returns tissue state; clamps stretch to Funnel tear/plasticity limits.
   */
  function stepTissue(life, opts) {
    opts = opts || {};
    var t = ensureTissue(life);
    var dt = opts.dt == null ? 1 : opts.dt;
    var S = (life.body && life.body.S) || 0;
    var I = opts.I == null ? 0 : clamp(opts.I, 0, 1);
    var adult = life.adult;
    if (adult && (adult.stopped || !adult.consentOn)) I = 0;

    /* Hypothalamic-clock stand-in = saturation S (connects funnel autonomic → LIFE). */
    var clock = S;
    var fluids = t.fluids;
    if (clock > 0.3) fluids.transudate = clamp(fluids.transudate + clock * 0.05 * dt, 0, 1);
    else fluids.transudate = clamp(fluids.transudate - 0.01 * dt, 0, 1);
    if (clock > 0.2 && clock < 0.6) fluids.bartholin = clamp(fluids.bartholin + 0.1 * dt, 0, 1);
    else if (clock > 0.8) fluids.bartholin = clamp(fluids.bartholin + 0.2 * dt, 0, 1);
    else fluids.bartholin = clamp(fluids.bartholin - 0.02 * dt, 0, 1);
    if (clock > 0.95) fluids.skene = clamp(fluids.skene + 0.3 * dt, 0, 1);
    else fluids.skene = clamp(fluids.skene - 0.05 * dt, 0, 1);
    if (I > 0.5) fluids.analMucus = clamp(fluids.analMucus + 0.05 * dt, 0, 1);
    else fluids.analMucus = clamp(fluids.analMucus - 0.01 * dt, 0.1, 1);
    if (clock > 0.6 || I > 0.7) fluids.sebum = clamp(fluids.sebum + 0.08 * dt, 0, 1);
    if (t.trauma > 0.4) fluids.interstitial = clamp(fluids.interstitial + t.trauma * 0.1 * dt, 0, 1);
    else fluids.interstitial = clamp(fluids.interstitial - 0.02 * dt, 0, 1);

    t.viscosity = mixViscosity(fluids);
    var totalVol = fluids.transudate + fluids.bartholin + fluids.skene + fluids.analMucus + fluids.sebum + fluids.interstitial + 0.01;
    t.friction = Math.max(0.05, 1.0 - totalVol * 0.5);

    /* Stretch / bulge from stimulation + volume pressure (SoftFunnel + useVolumetricBulge). */
    var targetStretch = 1.0 + I * 0.55 + S * 0.35;
    t.stretch += (targetStretch - t.stretch) * Math.min(1, 0.4 * dt);
    var plasticityThreshold = TISSUE_LIMITS.stretchElasticMax;
    if (t.stretch > TISSUE_LIMITS.stretchTear) {
      t.torn = true;
      t.stretch = TISSUE_LIMITS.stretchTear;
    } else if (t.stretch > plasticityThreshold) {
      t.plasticity = clamp(t.plasticity + (t.stretch - plasticityThreshold) * FUNNEL.yieldRate * dt, 0, 1);
      /* Yield: rest length creeps — represented as plasticity meter, stretch eases back toward elastic max. */
      t.stretch += (plasticityThreshold - t.stretch) * FUNNEL.yieldRate;
    } else {
      t.torn = false;
    }
    t.stretch = clamp(t.stretch, TISSUE_LIMITS.compressMin, TISSUE_LIMITS.stretchTear);

    t.volumeStrain = clamp(S * 0.25 + I * 0.2 + t.plasticity * 0.15, 0, TISSUE_LIMITS.volumeStrainMax);
    t.bulge = clamp(t.volumeStrain * TISSUE_LIMITS.bulgeRadiusScale, 0, 1);

    /* Lattice energy — XPBD damping feel (sandbox damping 0.01 + funnel tissue damping). */
    var kick = I * 0.5 + (opts.itemKick || 0);
    t.latticeEnergy = clamp(t.latticeEnergy * Math.exp(-XPBD.damping * 40 * dt) * FUNNEL.damping + kick, 0, 1);

    if (t.friction * (1 + I) > FUNNEL.traumaFrictionGate) {
      t.trauma = clamp(t.trauma + (t.friction * (1 + I) - FUNNEL.traumaFrictionGate) * 0.01 * dt, 0, 1);
    } else {
      t.trauma = clamp(t.trauma - 0.02 * dt, 0, 1);
    }

    /* Feed soft deform into body if present. */
    if (life.body) {
      life.body.deform = clamp(Math.max(life.body.deform || 0, (t.stretch - 1) / (TISSUE_LIMITS.stretchTear - 1)), 0, 1);
      life.body.fluidVol = clamp(Math.max(life.body.fluidVol || 0, totalVol / 3), 0, 1);
      if (life.body.jiggle) life.body.jiggle.energy = clamp(Math.max(life.body.jiggle.energy || 0, t.latticeEnergy), 0, 1);
      if (life.body.soft) {
        life.body.soft.stretch = life.body.deform;
        life.body.soft.pressure = TISSUE_LIMITS.softXpbd.pressure + t.volumeStrain;
      }
    }
    return snapshotTissue(life);
  }

  function snapshotTissue(life) {
    var t = ensureTissue(life);
    return {
      stretch: t.stretch,
      volumeStrain: t.volumeStrain,
      bulge: t.bulge,
      plasticity: t.plasticity,
      torn: !!t.torn,
      viscosity: t.viscosity,
      friction: t.friction,
      trauma: t.trauma,
      latticeEnergy: t.latticeEnergy,
      fluids: {
        transudate: t.fluids.transudate, bartholin: t.fluids.bartholin, skene: t.fluids.skene,
        analMucus: t.fluids.analMucus, interstitial: t.fluids.interstitial
      },
      limits: {
        elasticMax: TISSUE_LIMITS.stretchElasticMax,
        tear: TISSUE_LIMITS.stretchTear,
        volumeMax: TISSUE_LIMITS.volumeStrainMax
      },
      xpbd: XPBD
    };
  }

  function zeroTissue(life) {
    var t = ensureTissue(life);
    t.stretch = 1.0;
    t.volumeStrain = 0;
    t.bulge = 0;
    t.latticeEnergy = 0;
    t.torn = false;
    /* Plasticity / trauma decay on Stop, not instant erase — body recovers. */
    t.plasticity = clamp(t.plasticity * 0.5, 0, 1);
    t.trauma = clamp(t.trauma * 0.5, 0, 1);
    t.fluids.transudate *= 0.5;
    t.fluids.bartholin *= 0.5;
    t.fluids.skene = 0;
    return snapshotTissue(life);
  }

  function tissueChips(life) {
    var s = snapshotTissue(life);
    var chips = [];
    if (s.stretch > 1.05) chips.push({ id: 'stretch', label: 'stretch', value: Math.round((s.stretch - 1) * 100) });
    if (s.bulge > 0.05) chips.push({ id: 'bulge', label: 'bulge', value: Math.round(s.bulge * 100) });
    if (s.viscosity > 0.15) chips.push({ id: 'visc', label: 'visc', value: Math.round(s.viscosity * 100) });
    if (s.latticeEnergy > 0.05) chips.push({ id: 'lattice', label: 'lattice', value: Math.round(s.latticeEnergy * 100) });
    if (s.plasticity > 0.05) chips.push({ id: 'yield', label: 'yield', value: Math.round(s.plasticity * 100) });
    return chips;
  }

  /**
   * Tiny 2D lattice step for tests / offline video frames (no THREE).
   * Distance constraints + volume (quad) approx; clamps to tear limit.
   */
  function stepLattice2D(particles, springs, opts) {
    opts = opts || {};
    var dt = opts.dt || 1 / 60;
    var sub = opts.substeps || XPBD.substeps;
    var damp = opts.damping != null ? opts.damping : XPBD.damping;
    var comp = opts.compliance != null ? opts.compliance : XPBD.compliance.distance;
    var g = opts.gravity != null ? opts.gravity : XPBD.gravity[1];
    var h = dt / sub;
    var s, i, a, b, dx, dy, len, rest, C, alpha, dLam, nx, ny, wSum;
    for (s = 0; s < sub; s++) {
      for (i = 0; i < particles.length; i++) {
        a = particles[i];
        if (a.pin) continue;
        a.px = a.x; a.py = a.y;
        a.vy += g * h;
        a.x += a.vx * h; a.y += a.vy * h;
      }
      for (i = 0; i < springs.length; i++) {
        var sp = springs[i];
        a = particles[sp.i]; b = particles[sp.j];
        dx = b.x - a.x; dy = b.y - a.y;
        len = Math.sqrt(dx * dx + dy * dy) || 1e-9;
        rest = sp.rest;
        /* Plasticity / tear clamps from SoftFunnel. */
        if (len > TISSUE_LIMITS.stretchTear * rest) {
          sp.broken = true;
          continue;
        }
        if (sp.broken) continue;
        if (len > TISSUE_LIMITS.stretchElasticMax * rest) {
          rest = rest + (len - TISSUE_LIMITS.stretchElasticMax * rest) * FUNNEL.yieldRate;
          sp.rest = rest;
        }
        C = len - rest;
        alpha = comp / (h * h);
        wSum = (a.pin ? 0 : 1) + (b.pin ? 0 : 1);
        if (!wSum) continue;
        dLam = (-C - alpha * (sp.lambda || 0)) / (wSum + alpha);
        sp.lambda = (sp.lambda || 0) + dLam;
        nx = dx / len; ny = dy / len;
        if (!a.pin) { a.x -= nx * dLam; a.y -= ny * dLam; }
        if (!b.pin) { b.x += nx * dLam; b.y += ny * dLam; }
      }
      for (i = 0; i < particles.length; i++) {
        a = particles[i];
        if (a.pin) continue;
        a.vx = (a.x - a.px) / h * (1 - damp);
        a.vy = (a.y - a.py) / h * (1 - damp);
      }
    }
    return particles;
  }

  var api = {
    XPBD: XPBD,
    FUNNEL: FUNNEL,
    TISSUE_LIMITS: TISSUE_LIMITS,
    defaultTissue: defaultTissue,
    ensureTissue: ensureTissue,
    mixViscosity: mixViscosity,
    stepTissue: stepTissue,
    snapshotTissue: snapshotTissue,
    zeroTissue: zeroTissue,
    tissueChips: tissueChips,
    stepLattice2D: stepLattice2D,
    SOURCES: [
      'Physics-sandbox-playground-/src/physics/deformable/XPBDSolver.ts',
      'Physics-sandbox-playground-/src/physics/deformable/constraints/{Distance,Bend,Volume,ShapeMatching}Constraint.ts',
      'Physics-sandbox-playground-/src/physics/simulation-mesh/DeformationMapping.ts',
      'Physics-sandbox-playground-/src/physics/simulation-mesh/SimulationMeshWorker.ts',
      'Funnel-and-rod-…/src/components/SoftFunnel.tsx',
      'Funnel-and-rod-…/src/store/physicsStore.ts',
      'Funnel-and-rod-…/src/hooks/useVolumetricBulge.ts',
      'Funnel-and-rod-…/src/utils/neurologicalRouter.ts',
      'Funnel-and-rod-…/src/store/hypothalamicController.ts',
      'lab/core/xpbd.js (in-repo port)'
    ]
  };

  root.PhysicsLabTissueLattice = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
