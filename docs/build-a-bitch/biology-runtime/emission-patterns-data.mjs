// emission-patterns-data.mjs — the measured anchors behind EMISSION-PATTERNS.md.
// Every value carries its label: MEASURED / DERIVED / CONVENTION / LORE /
// NEVER_MEASURED. No unlabelled numbers. Companion doc: EMISSION-PATTERNS.md.

export const PATTERN_CLASSES = [
  'single_burst', 'repeated_bursts', 'continuous_stream', 'stepped', 'dribble', 'rate_flow',
];

export const ANCHORS = {
  squirt: {
    volumeBandMl: [15, 110],            // MEASURED range, review literature (Pastor & Chmel 2018; Inoue 2022); Salama 2015 mechanism
    mechanism: 'bladder event — ultrasound: empty after void, refilled during arousal, emptied after squirt (Salama 2015, n=7)',
    velocityStatus: 'never-measured',
    pulsesPerOrgasm: [1, 4],            // DERIVED from case/review descriptions: one gush or a small burst cluster
  },
  femaleEjaculate: {
    typicalMl: [1, 10],                 // MEASURED few-mL class (Pastor & Chmel 2018); claims to 30–50 exist, contested
    claimedMaxMl: 50,
    psaPositive: true,                  // MEASURED (case biochemistry, Rubio-Casillas & Jannini 2011)
    velocityStatus: 'never-measured',
  },
  maleEjaculate: {
    totalMl: [1.5, 5],                  // MEASURED population band (WHO lower reference 1.4 mL)
    bulkPulses: [2, 3],                 // first contractions carry the bulk (established physiology)
    velocityStatus: 'never-measured',   // the "28 mph" figure is LORE (2005 popular media), no instrumented study located
    velocityLore: '28 mph / 45 km/h — LORE, not used anywhere in the logic',
  },
  emesis: {
    retchPressureMmhg: { mean: 69, max: 281 },       // MEASURED (Iqbal 2008)
    expulsionPressureMmhg: { mean: 82, max: 290 },   // MEASURED (Iqbal 2008)
    seriesTotalMl: [400, 1350],                       // MEASURED band (GAG-VOMIT-SCIENCE)
    velocityStatus: 'never-measured',
    derivedVelocityMs: [2, 3],                        // DERIVED from the only bulk-range datum (~1.2 m) — shown as derivation, not measurement
    declinePerExpulsion: 0.55,                        // DERIVED series shape: each expulsion ~55% of the previous
  },
  void: {
    qmaxMlS: [20, 36],                  // MEASURED women (uroflowmetry literature / Liverpool nomogram)
    qaveMlS: [15, 18],                  // MEASURED women
    peakAtFraction: 0.3,                // MEASURED: Qmax reached in first ~30% of trace
    detrusorBandCmh2o: [20, 40],        // MEASURED band, female pressure-flow studies
    exitVelocityMs: [0.5, 0.8],         // DERIVED: Qmax / meatal cross-section 0.3–0.5 cm²
    stressLeakMaxMl: 50,                // MEASURED class bound (<50 mL, body-state stress_leak)
  },
  bowel: {
    medianStoolGPerDay: 128,            // MEASURED population median (fluids inventory)
    flatusLPerDay: [0.5, 1.5],          // MEASURED
    flatusPassagesPerDay: [7, 20],      // MEASURED
    rairThresholdMl: 20,                // MEASURED (organ layer)
  },
  letDown: {
    oxytocinBurstIntervalMin: [5, 15],  // MEASURED (Lincoln & Wakerley; Rossoni 2008)
    firstLatencyS: [30, 120],           // MEASURED
    pulsatilityRequired: true,          // MEASURED mechanism: continuous oxytocin fatigues myoepithelium
  },
  rates: {
    emotionalSweat: { onsetLatencyS: [1, 3], peakS: [3, 5] },        // MEASURED — fastest involuntary response
    thermalSweatMaxLPerH: [1, 3],                                     // MEASURED (unacclimatised → acclimatised)
    salivaMlMin: { rest: [0.3, 0.4], stimulated: [1.5, 2], max: 7 },  // MEASURED
    tearsBasalUlMin: 1.2,                                             // MEASURED
    tearsReflexMultiplier: 100,                                       // MEASURED order
    sebumAcute: null,                                                 // MEASURED ABSENCE — no acute response; slow endocrine only
    lubricationOnsetS: [10, 30],                                      // MEASURED onset; flow CURVE unvalidated (gap)
    mucusMgPerDay: { baseline: [20, 60], ovulation: 600 },            // MEASURED
  },
};

// §9 coupling matrix as data. timings are qualitative clocks from the landed
// research; labels ride on every row.
export const COUPLING = {
  orgasm: {
    face: { pattern: 'AU42+AU43+AU4+AU26 (real footage)', label: 'MEASURED', source: 'Fernández-Dols 2011' },
    faceStylistic: { pattern: 'eye roll-back / wide o-face', label: 'CONVENTION', source: 'no clinical evidence; PNAS 2018 measured representations only' },
    pupils: { change: '+~20% diameter', label: 'MEASURED' },
    hrBpm: { plateau: [100, 160], orgasm: [110, 180], label: 'MEASURED' },
    systolicMmhgRise: [30, 80],
    respirationPerMin: '>40 at peak',
    flush: { prevalence: '50–75% of women', spread: 'epigastrium → torso → neck → face', fadeMin: 5, label: 'MEASURED' },
    neurochem: {
      oxytocin: 'peak at orgasm (~2.5→4.4 pg/mL class)',
      catecholamines: 'transient peak AT orgasm (Exton 1999)',
      prolactin: 'orgasm-dependent rise, ~400% greater intercourse vs masturbation, elevated at 60 min (Brody & Krüger 2006)',
      betaEndorphin: 'plasma UNAFFECTED by orgasm (Exton 1999) — MEASURED ABSENCE, never wired as a rush',
    },
    resolution: { platformMin: [5, 10], fullWithOrgasmMin: [15, 30], fullWithoutOrgasmH: [2, 6], label: 'MEASURED' },
    knockOns: ['squirt if bladder filled', 'void release at high fill', 'let-down via shared oxytocin', 'uterine activity'],
  },
  emesis: {
    prodrome: ['salivation surge', 'lacrimation', 'pallor', 'cold sweat'],
    face: { pattern: 'closed stack AU9+AU10+AU17+AU4; AU25/26 + AU19/27 only at expulsion peak', label: 'MEASURED' },
    post: ['vagal rebound (HR/BP dip)', 'exhaustion', 'sweat film', 'gastric reservoir emptied → gastrocolic reset'],
  },
  exertion: { knockOns: ['stress-leak dribble', 'bowel urge advance inside gastrocolic window', 'thermal sweat ramp'] },
  meal: { knockOns: ['gastrocolic urge 15–90 min post-meal (fat/coffee amplify)'] },
};

export default { PATTERN_CLASSES, ANCHORS, COUPLING };
