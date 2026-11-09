/* Physics Playground — LAB: Biology Runtime (emission-pattern layer).
 *
 * EMISSION PATTERNS — the temporal shape of bodily emissions and their
 * whole-body coupling. Research doc: docs/build-a-bitch/EMISSION-PATTERNS.md;
 * data tables: emission-patterns-data.mjs (every anchor labelled
 * MEASURED / DERIVED / CONVENTION / LORE / NEVER_MEASURED).
 * BIOLOGICAL-MATERIALS.md answers WHAT an emission is made of; this layer
 * answers HOW it unfolds in time.
 *
 *   emissionPattern(system, profile, snapshot, drivers)
 *     system   — 'squirt' | 'female_ejaculate' | 'male_ejaculate' |
 *                'emesis' | 'void' | 'stress_leak' | 'bowel_event' |
 *                'let_down' | 'menstrual_gush' | 'rate_state'
 *     profile  — a landed biology-profile/v1 JSON ({subject, profile:{...}});
 *                per-character variance reads her fields only
 *                (bladder_capacity_class, gastric_capacity_class,
 *                pelvic_floor_tone_class, vomit_threshold,
 *                lubrication_rate_gain, stool_form_typical, ...)
 *     snapshot — body-state-like snapshot; every field optional:
 *                { bladderMl, gastricMl, rectalMl, milkMl, pooledMl,
 *                  arousal01, orgasmPattern: 'I'|'II'|'none' }
 *     drivers  — scenario drivers; every field optional:
 *                { stimulus01, intensity01, exertion01, stress01,
 *                  abstinenceDays, interrupted, postureChange,
 *                  feedDurationMin, system (for rate_state) }
 *
 *     → { system, pattern_class, pulses, total_volume_ml, duration_s,
 *         coupled_response_ref, confidence_label, velocity_status,
 *         notes[] }
 *       pulses: [{ t_offset_s, volume_ml, velocity_ms|null,
 *                  pressure_mmhg|null, kind, amplitude01? }]
 *       kind: 'retch' (volume ALWAYS 0 — Iqbal phase rule) | 'expulsion' |
 *             'contraction' | 'gush' | 'flow_segment'
 *
 *   rateCurve(system, profile, drivers) — for the §6 rate systems
 *   (emotional_sweat, thermal_sweat, saliva, tears_basal, tears_reflex,
 *   sebum, lubrication, cervical_mucus):
 *     → { system, onset_latency_s|null, ramp, saturation, unit,
 *         confidence_label, notes[] }
 *
 * PURE + DETERMINISTIC: same inputs → same output, always. No RNG, no
 * clock. Orgasmic pulse timing is IMPORTED from organ-reactivity.mjs
 * (PelvicContractionTrain — Bohlen's one-generator train); this module
 * never reimplements the train.
 *
 * VELOCITY POLICY (binding): a velocity value appears ONLY where a
 * measurement or a shown derivation exists (voiding exit velocity =
 * DERIVED from Qmax ÷ meatal cross-section). Everywhere else
 * velocity_ms is null and velocity_status is 'never-measured'.
 * The popular semen "28 mph" figure is LORE and is used nowhere.
 *
 * DESIGN RULE: emission patterns are reflex/state outputs. Female
 * genital–subjective arousal concordance is r≈0.26 — no output of this
 * module may be read as indicating desire or consent.
 */

import { PelvicContractionTrain } from './organ-reactivity.mjs';
import { PATTERN_CLASSES, ANCHORS, COUPLING } from './emission-patterns-data.mjs';

export { PATTERN_CLASSES, COUPLING };

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const clamp01 = (v) => clamp(v, 0, 1);
const round3 = (v) => Math.round(v * 1000) / 1000;

// Profile fields are {value, class, confidence, ...} objects (landed schema).
const pv = (profile, name, fallback) => {
  const f = profile?.profile?.[name];
  return f && typeof f.value === 'number' ? f.value : fallback;
};

/** Run the imported pelvic train once and return its contraction events. */
function trainEvents(pattern, intensity01) {
  const train = new PelvicContractionTrain({ pattern, intensity01 });
  return train.tick(200);
}

function base(system) {
  return {
    system,
    pattern_class: 'rate_flow',
    pulses: [],
    total_volume_ml: 0,
    duration_s: 0,
    coupled_response_ref: null,
    confidence_label: 'DERIVED',
    velocity_status: null,
    notes: [],
  };
}

/** Distribute `total` over `n` pulses with geometric decay (fatigue +
 *  reservoir depletion are separate terms in the doc; volume decay here
 *  is their product on the volume axis). Strictly decreasing for n > 1. */
function decayVolumes(total, n, decay) {
  if (n <= 1) return [round3(total)];
  const w = [];
  let sum = 0;
  for (let i = 0; i < n; i++) { const x = Math.pow(decay, i); w.push(x); sum += x; }
  const vols = w.map((x) => (total * x) / sum);
  // keep the series strictly decreasing after rounding
  for (let i = 1; i < n; i++) if (vols[i] >= vols[i - 1]) vols[i] = Math.max(0, vols[i - 1] - 0.001);
  const rounded = vols.map(round3);
  // rounding must never push the series sum past the (possibly capped) total
  const excess = round3(rounded.reduce((a, b) => a + b, 0) - total);
  if (excess > 0) rounded[rounded.length - 1] = round3(rounded[rounded.length - 1] - excess);
  return rounded;
}

/* ------------------------------------------------------------------ */
/* Systems                                                             */
/* ------------------------------------------------------------------ */

function squirt(profile, snapshot, drivers) {
  const out = base('squirt');
  const cap = pv(profile, 'bladder_capacity_class', 420);
  const bladderMl = snapshot.bladderMl ?? cap * 0.6;
  const tone = pv(profile, 'pelvic_floor_tone_class', 35);
  const [bLo, bHi] = ANCHORS.squirt.volumeBandMl;
  out.coupled_response_ref = 'orgasm';
  out.velocity_status = ANCHORS.squirt.velocityStatus;
  out.confidence_label = 'MEASURED band (Pastor & Chmel 2018; Salama 2015 mechanism) / DERIVED distribution';
  if (bladderMl <= 0) {
    out.pattern_class = 'dribble';
    out.notes.push('bladder empty in snapshot — no squirt event possible (Salama: the fluid IS bladder content)');
    return out;
  }
  // Position inside the measured band: fuller bladder → larger event;
  // higher pelvic-floor tone → smaller fraction (relaxation-gated driver, §2.4).
  const fillFrac = clamp01(bladderMl / Math.max(cap, 1));
  const toneN = clamp01((tone - 15) / 45);
  let desired = bLo + (bHi - bLo) * (1 - toneN) * (0.35 + 0.65 * fillFrac);
  // HARD BOUND (Salama): the event cannot exceed what the bladder holds.
  const total = round3(Math.min(desired, bladderMl));
  const pattern = snapshot.orgasmPattern ?? 'I';
  const events = trainEvents(pattern, drivers.intensity01 ?? 0.8);
  const arousal = snapshot.arousal01 ?? 0.7;
  let n = 1 + Math.round(clamp01(arousal) * (ANCHORS.squirt.pulsesPerOrgasm[1] - 1));
  n = clamp(n, 1, ANCHORS.squirt.pulsesPerOrgasm[1]);
  if (events.length > 0) n = Math.min(n, Math.max(1, events.length));
  const vols = decayVolumes(total, n, 0.72);
  out.total_volume_ml = round3(vols.reduce((a, b) => a + b, 0));
  if (n === 1) {
    out.pattern_class = 'continuous_stream';
    out.pulses = [{ t_offset_s: 0, volume_ml: vols[0], velocity_ms: null, pressure_mmhg: null, kind: 'gush' }];
    out.duration_s = round3(total / 22); // DERIVED pacing — labelled, not a measurement
    out.notes.push('single gush; duration paced at a DERIVED 22 mL/s — no instrumented flow rate exists');
  } else {
    out.pattern_class = 'repeated_bursts';
    out.pulses = vols.map((v, i) => ({
      t_offset_s: round3(events[i] ? events[i].t : i * 0.7),
      volume_ml: v, velocity_ms: null, pressure_mmhg: null, kind: 'gush',
      amplitude01: events[i] ? round3(events[i].amplitude01) : undefined,
    }));
    const last = out.pulses[out.pulses.length - 1];
    out.duration_s = round3(last.t_offset_s + total / 22 / n);
    out.notes.push('burst cluster rides the first pelvic-train contractions (imported train timing)');
  }
  if (total >= bladderMl) out.notes.push('volume bounded by snapshot bladder fill (Salama bound enforced)');
  out.notes.push('repeat events inside the refill window shrink — bladder refills 50–60 mL/h day (body-state)');
  return out;
}

function femaleEjaculate(profile, snapshot, drivers) {
  const out = base('female_ejaculate');
  const gain = pv(profile, 'lubrication_rate_gain', 1.0);
  const [tLo, tHi] = ANCHORS.femaleEjaculate.typicalMl;
  out.coupled_response_ref = 'orgasm';
  out.velocity_status = ANCHORS.femaleEjaculate.velocityStatus;
  out.confidence_label = 'MEASURED few-mL class (Pastor & Chmel 2018); high-end claims contested';
  // Skene output scales with her landed lubrication gain (design coupling,
  // labelled DERIVED): low-gain profiles sit at the bottom of the band.
  const total = round3(tLo + (tHi - tLo) * clamp01(gain / 2.4));
  const pattern = snapshot.orgasmPattern ?? 'I';
  const events = trainEvents(pattern, drivers.intensity01 ?? 0.8);
  if (total <= 4 || events.length < 2) {
    out.pattern_class = 'single_burst';
    out.pulses = [{ t_offset_s: 0, volume_ml: total, velocity_ms: null, pressure_mmhg: null, kind: 'expulsion' }];
    out.duration_s = 1;
  } else {
    out.pattern_class = 'repeated_bursts';
    const n = 3;
    const vols = decayVolumes(total, n, 0.7);
    out.pulses = vols.map((v, i) => ({
      t_offset_s: round3(events[i] ? events[i].t : i * 0.7),
      volume_ml: v, velocity_ms: null, pressure_mmhg: null, kind: 'expulsion',
      amplitude01: events[i] ? round3(events[i].amplitude01) : undefined,
    }));
    out.duration_s = round3(out.pulses[n - 1].t_offset_s + 0.6);
  }
  out.total_volume_ml = total;
  out.notes.push('PSA-positive Skene fluid — a SEPARATE phenomenon from squirting (Pastor & Chmel 2018); never merged with the bladder event');
  return out;
}

function maleEjaculate(profile, snapshot, drivers) {
  const out = base('male_ejaculate');
  const [tLo, tHi] = ANCHORS.maleEjaculate.totalMl;
  out.coupled_response_ref = 'orgasm';
  out.velocity_status = ANCHORS.maleEjaculate.velocityStatus;
  out.confidence_label = 'MEASURED volume band (WHO); pulse timing LABEL (M&J uninstrumented); velocity NEVER MEASURED';
  const abst = drivers.abstinenceDays ?? 2;
  const repeatPenalty = drivers.repeatWithinWindow ? 0.35 : 0;
  const frac = clamp01(0.25 + 0.12 * abst - repeatPenalty);
  const total = round3(tLo + (tHi - tLo) * frac);
  // First 2–3 contractions carry the bulk; later pulses are progressively
  // emptier ("dry" pulses). Weights are DERIVED bookkeeping over the band.
  const weights = [0.34, 0.28, 0.2, 0.08, 0.05, 0.05];
  out.pattern_class = 'repeated_bursts';
  out.pulses = weights.map((w, i) => ({
    t_offset_s: round3(i * 0.8), // M&J ~0.8 s label — timing label only
    volume_ml: round3(total * w), velocity_ms: null, pressure_mmhg: null, kind: 'contraction',
  }));
  out.total_volume_ml = round3(out.pulses.reduce((a, p) => a + p.volume_ml, 0));
  out.duration_s = round3(0.8 * (weights.length - 1) + 0.8);
  out.notes.push('emission ≠ expulsion: emission phase precedes with no external event');
  out.notes.push(ANCHORS.maleEjaculate.velocityLore);
  return out;
}

function emesis(profile, snapshot, drivers) {
  const out = base('emesis');
  const threshold = pv(profile, 'vomit_threshold', 0.5);
  const gastricCap = pv(profile, 'gastric_capacity_class', 1000);
  const stimulus = drivers.stimulus01 ?? 0.8;
  out.coupled_response_ref = 'emesis';
  out.velocity_status = ANCHORS.emesis.velocityStatus;
  out.confidence_label = 'MEASURED pressures + series band (Iqbal 2008; GAG-VOMIT-SCIENCE) / DERIVED distribution';
  if (stimulus < threshold) {
    out.pattern_class = 'stepped';
    out.notes.push(`stimulus ${stimulus} below her vomit_threshold ${threshold} — no emetic event (per-character limit is profile data, never a global constant)`);
    return out;
  }
  const gastricMl = snapshot.gastricMl ?? gastricCap * 0.75;
  const [sLo, sHi] = ANCHORS.emesis.seriesTotalMl;
  const stimN = clamp01((stimulus - threshold) / Math.max(1 - threshold, 0.01));
  const target = Math.min(gastricMl * 0.85, sLo + (sHi - sLo) * (0.3 + 0.7 * stimN));
  const expulsions = 3;
  const vols = decayVolumes(target, expulsions, ANCHORS.emesis.declinePerExpulsion);
  const retchMean = ANCHORS.emesis.retchPressureMmhg.mean;
  const expMean = ANCHORS.emesis.expulsionPressureMmhg.mean;
  const pulses = [];
  let t = 0;
  const cadence = 1.2; // retch cadence pacing — DERIVED presentation, pressures are the measured part
  const retch = () => { pulses.push({ t_offset_s: round3(t), volume_ml: 0, velocity_ms: null, pressure_mmhg: retchMean, kind: 'retch' }); t += cadence; };
  const expel = (v) => { pulses.push({ t_offset_s: round3(t), volume_ml: v, velocity_ms: null, pressure_mmhg: expMean, kind: 'expulsion' }); t += cadence * 1.5; };
  const leadRetches = 2 + Math.floor(stimulus * 3);
  for (let i = 0; i < leadRetches; i++) retch();
  expel(vols[0]);
  retch(); retch();
  expel(vols[1]);
  retch();
  expel(vols[2]);
  retch(); // trailing dry retch
  out.pulses = pulses;
  out.total_volume_ml = round3(vols.reduce((a, b) => a + b, 0));
  out.duration_s = round3(t);
  out.pattern_class = expulsions > 1 ? 'stepped' : 'repeated_bursts';
  out.notes.push('PHASE RULE: retch pulses carry volume 0 — retching expels nothing (Iqbal 2008)');
  out.notes.push(`velocity never measured; DERIVED range ${ANCHORS.emesis.derivedVelocityMs[0]}–${ANCHORS.emesis.derivedVelocityMs[1]} m/s from the ~1.2 m bulk-range datum — carried as a note, never as a pulse value`);
  out.notes.push('series volume bounded by snapshot gastric fill, declining per expulsion');
  return out;
}

function voiding(profile, snapshot, drivers) {
  const out = base('void');
  const cap = pv(profile, 'bladder_capacity_class', 420);
  const bladderMl = snapshot.bladderMl ?? cap * 0.8;
  const [qLo, qHi] = ANCHORS.void.qmaxMlS;
  out.velocity_status = 'derived';
  out.confidence_label = 'MEASURED flow bands (uroflowmetry) / DERIVED exit velocity + detrusor conversion';
  // Qmax is volume-dependent: rises with fill to ~400 mL, then the
  // overstretched detrusor gets less efficient (MEASURED curve shape).
  const eff = bladderMl <= 400 ? clamp01(bladderMl / 400) : Math.max(0.6, 1 - (bladderMl - 400) / 800);
  const qmax = qLo + (qHi - qLo) * eff;
  const qave = qmax * 0.62; // bell-curve average — DERIVED
  const [evLo, evHi] = ANCHORS.void.exitVelocityMs;
  const exitV = round3(evLo + (evHi - evLo) * eff);
  const [dLo, dHi] = ANCHORS.void.detrusorBandCmh2o;
  const detrusorMmhg = Math.round((dLo + (dHi - dLo) * eff) * 0.7355); // cmH2O → mmHg
  if (drivers.interrupted) {
    out.pattern_class = 'stepped';
    const parts = [0.45, 0.35, 0.2];
    let t = 0;
    out.pulses = parts.map((f) => {
      const v = round3(bladderMl * f);
      const seg = { t_offset_s: round3(t), volume_ml: v, velocity_ms: exitV, pressure_mmhg: detrusorMmhg, kind: 'flow_segment' };
      t += v / qave + 2.5; // flow time + interruption gap
      return seg;
    });
    out.duration_s = round3(t - 2.5);
    out.notes.push('stepped voiding: flow falls to zero and resumes (straining / underactivity / interruption)');
  } else {
    out.pattern_class = 'continuous_stream';
    out.pulses = [{ t_offset_s: 0, volume_ml: round3(bladderMl), velocity_ms: exitV, pressure_mmhg: detrusorMmhg, kind: 'flow_segment' }];
    out.duration_s = round3(bladderMl / Math.max(qave, 1));
    out.notes.push(`bell-shaped flow curve: Qmax ${round3(qmax)} mL/s reached in the first ~30% of the trace (MEASURED shape)`);
  }
  out.total_volume_ml = round3(bladderMl);
  out.notes.push('exit velocity DERIVED: Qmax ÷ meatal cross-section 0.3–0.5 cm² — computed, not measured');
  if (drivers.completeEmptying) out.notes.push('complete-emptying variant (e.g. giggle incontinence — case literature only, profile-gated, never a default)');
  return out;
}

function stressLeak(profile, snapshot, drivers) {
  const out = base('stress_leak');
  const cap = pv(profile, 'bladder_capacity_class', 420);
  const bladderMl = snapshot.bladderMl ?? cap * 0.5;
  const exertion = drivers.exertion01 ?? 0.7;
  out.pattern_class = 'dribble';
  out.coupled_response_ref = 'exertion';
  out.confidence_label = 'MEASURED class bound (<50 mL, body-state stress_leak)';
  const vol = round3(Math.min(bladderMl, 5 + exertion * 40, ANCHORS.void.stressLeakMaxMl - 1));
  out.pulses = vol > 0 ? [{ t_offset_s: 0, volume_ml: vol, velocity_ms: null, pressure_mmhg: null, kind: 'flow_segment' }] : [];
  out.total_volume_ml = vol;
  out.duration_s = vol > 0 ? 1 : 0;
  out.notes.push('pressure-spike leak past a pelvic-floor threshold — no detrusor contraction, zero-duration class event');
  return out;
}

function bowelEvent(profile, snapshot, drivers) {
  const out = base('bowel_event');
  const rectalMl = snapshot.rectalMl ?? 150;
  const bristol = pv(profile, 'stool_form_typical', 4);
  out.confidence_label = 'MEASURED thresholds (RAIR ~20 mL; rectal sensation ranges, fluids inventory) / DERIVED distribution';
  out.notes.push('RAIR relaxes the internal sphincter at ~20 mL distension (organ layer); urge fades in 1–2 min if deferred');
  if (bristol <= 2) {
    out.pattern_class = 'stepped';
    const parts = [0.5, 0.3, 0.2];
    let t = 0;
    out.pulses = parts.map((f) => {
      const seg = { t_offset_s: round3(t), volume_ml: round3(rectalMl * f), velocity_ms: null, pressure_mmhg: null, kind: 'expulsion' };
      t += 45;
      return seg;
    });
    out.duration_s = round3(t - 45 + 20);
    out.notes.push(`fragmented evacuation — her typical Bristol ${bristol} (hard classes fragment; stepped urge series)`);
  } else {
    out.pattern_class = 'single_burst';
    out.pulses = [{ t_offset_s: 0, volume_ml: round3(rectalMl), velocity_ms: null, pressure_mmhg: null, kind: 'expulsion' }];
    out.duration_s = 20;
    out.notes.push('single coordinated event: rectal fill over her urge threshold + RAIR + pressure coordination');
  }
  out.total_volume_ml = round3(out.pulses.reduce((a, p) => a + p.volume_ml, 0));
  out.notes.push('volume is rectal-content bounded (snapshot); mass≈volume at stool density ~1 g/mL (DERIVED bookkeeping)');
  return out;
}

function letDown(profile, snapshot, drivers) {
  const out = base('let_down');
  out.confidence_label = 'MEASURED (oxytocin pulsatility: Lincoln & Wakerley; Rossoni 2008)';
  out.velocity_status = 'never-measured';
  if ((drivers.stress01 ?? 0) > 0.7) {
    out.pattern_class = 'repeated_bursts';
    out.notes.push('let-down INHIBITED by stress/pain (MEASURED mechanism) — no pulses this window');
    return out;
  }
  const feedMin = drivers.feedDurationMin ?? 12;
  const available = snapshot.milkMl ?? 80;
  const [latLo, latHi] = ANCHORS.letDown.firstLatencyS;
  const latency = (latLo + latHi) / 2;
  const intervalMin = 9; // inside the MEASURED 5–15 min oxytocin-pulse band
  const vols = [];
  let remaining = available;
  for (let k = 0; ; k++) {
    const tS = latency + k * intervalMin * 60;
    if (tS >= feedMin * 60 || remaining <= 1) break;
    const v = round3(available * 0.22 * Math.pow(0.85, k));
    vols.push({ tS, v });
    remaining -= v;
  }
  out.pattern_class = 'repeated_bursts';
  out.pulses = vols.map(({ tS, v }) => ({ t_offset_s: round3(tS), volume_ml: v, velocity_ms: null, pressure_mmhg: null, kind: 'gush' }));
  out.total_volume_ml = round3(vols.reduce((a, x) => a + x.v, 0));
  out.duration_s = vols.length ? round3(vols[vols.length - 1].tS + 20) : 0;
  out.notes.push('pulsatility is REQUIRED: continuous oxytocin fatigues the myoepithelium and let-down stops (MEASURED)');
  out.notes.push('triggerable by cry/thought/sight/orgasm — oxytocin is shared machinery with the orgasm coupling row');
  return out;
}

function menstrualGush(profile, snapshot, drivers) {
  const out = base('menstrual_gush');
  out.confidence_label = 'MEASURED mechanism (pooling) / DERIVED per-gush volume';
  if (!drivers.postureChange) {
    out.pattern_class = 'rate_flow';
    out.notes.push('no gush artefact without a posture change — base menstrual flow is a rate_flow (see rateCurve day-profile in EMISSION-PATTERNS §7)');
    return out;
  }
  const pooled = snapshot.pooledMl ?? 12;
  out.pattern_class = 'single_burst';
  out.pulses = [{ t_offset_s: 0, volume_ml: round3(pooled), velocity_ms: null, pressure_mmhg: null, kind: 'gush' }];
  out.total_volume_ml = round3(pooled);
  out.duration_s = 3;
  out.notes.push('pooled fluid releasing on posture change, riding the underlying rate flow');
  return out;
}

/* ------------------------------------------------------------------ */
/* Public API                                                          */
/* ------------------------------------------------------------------ */

export function emissionPattern(system, profile, snapshot = {}, drivers = {}) {
  switch (system) {
    case 'squirt': return squirt(profile, snapshot, drivers);
    case 'female_ejaculate': return femaleEjaculate(profile, snapshot, drivers);
    case 'male_ejaculate': return maleEjaculate(profile, snapshot, drivers);
    case 'emesis': return emesis(profile, snapshot, drivers);
    case 'void': return voiding(profile, snapshot, drivers);
    case 'stress_leak': return stressLeak(profile, snapshot, drivers);
    case 'bowel_event': return bowelEvent(profile, snapshot, drivers);
    case 'let_down': return letDown(profile, snapshot, drivers);
    case 'menstrual_gush': return menstrualGush(profile, snapshot, drivers);
    case 'rate_state': {
      const out = base('rate_state');
      out.pattern_class = 'rate_flow';
      out.rate = rateCurve(drivers.system ?? 'emotional_sweat', profile, drivers);
      out.notes.push('rate systems have no event — onset/ramp/saturation live in rateCurve');
      return out;
    }
    default: throw new Error(`unknown emission system: ${system}`);
  }
}

export function rateCurve(system, profile, drivers = {}) {
  const R = ANCHORS.rates;
  const mid = ([a, b]) => round3((a + b) / 2);
  switch (system) {
    case 'emotional_sweat':
      return { system, onset_latency_s: mid(R.emotionalSweat.onsetLatencyS), ramp: `sharp — peak at ${mid(R.emotionalSweat.peakS)} s`, saturation: 'site-limited (palms/soles/axilla)', unit: 'skin-conductance class', confidence_label: 'MEASURED — fastest involuntary response in the body (1–3 s latency)', notes: ['temperature-independent'] };
    case 'thermal_sweat':
      return { system, onset_latency_s: 180, ramp: 'minutes-scale ramp', saturation: `${R.thermalSweatMaxLPerH[0]}–${R.thermalSweatMaxLPerH[1]} L/h (unacclimatised → acclimatised)`, unit: 'L/h', confidence_label: 'MEASURED maxima / DERIVED onset pacing', notes: [] };
    case 'saliva': {
      const stim = drivers.stimulated ? R.salivaMlMin.stimulated : R.salivaMlMin.rest;
      return { system, onset_latency_s: 2, ramp: 'seconds (gustatory/cephalic)', saturation: `${stim[0]}–${stim[1]} mL/min${drivers.stimulated ? '' : ' at rest'} (max ~${R.salivaMlMin.max})`, unit: 'mL/min', confidence_label: 'MEASURED', notes: [] };
    }
    case 'tears_basal':
      return { system, onset_latency_s: null, ramp: 'continuous', saturation: `${R.tearsBasalUlMin} µL/min`, unit: 'µL/min', confidence_label: 'MEASURED', notes: [] };
    case 'tears_reflex':
      return { system, onset_latency_s: 2, ramp: 'seconds', saturation: `~${R.tearsReflexMultiplier}× basal`, unit: 'µL/min', confidence_label: 'MEASURED order; NO published crying-episode volume exists (gap)', notes: ['wired layer emits rate × duration, labelled DERIVED — never a claimed measured total'] };
    case 'sebum':
      return { system, onset_latency_s: null, ramp: 'none — slow endocrine drift, week–month timescale', saturation: 'androgen-driven baseline (profile sebum_level_class)', unit: 'rate class', confidence_label: 'MEASURED ABSENCE — no acute response exists; an acute stress-sebum claim was checked and EXCLUDED', notes: [] };
    case 'lubrication': {
      const onset = pv(profile, 'lubrication_onset_s', null);
      return { system, onset_latency_s: onset ?? mid(R.lubricationOnsetS), ramp: 'onset measured; flow CURVE unvalidated — biggest rate gap in the inventory', saturation: 'profile lubrication_rate_gain (design parameter)', unit: 'gain class', confidence_label: 'MEASURED onset / DERIVED curve', notes: [] };
    }
    case 'cervical_mucus':
      return { system, onset_latency_s: null, ramp: 'days (cycle-driven)', saturation: `${R.mucusMgPerDay.baseline[0]}–${R.mucusMgPerDay.baseline[1]} mg/day → ~${R.mucusMgPerDay.ovulation} mg/day at ovulation`, unit: 'mg/day', confidence_label: 'MEASURED', notes: [] };
    default: throw new Error(`unknown rate system: ${system}`);
  }
}

export default { PATTERN_CLASSES, COUPLING, emissionPattern, rateCurve };
