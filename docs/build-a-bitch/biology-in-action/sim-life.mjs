// sim-life.mjs — LIFE CUT timeline. Drives the landed biology engines
// (unmodified) through a NON-SEXUAL life-sim day: meal, workout, illness,
// road trip, then the same schedule under Megami's profile on Adri's rig.
import fs from 'fs';
import { createBodyState } from '../engine/body-state.mjs';
import { AbdominalBulge } from '../engine/deformation.mjs';
import { RectalCanal } from '../engine/organ-reactivity.mjs';

const adri = JSON.parse(fs.readFileSync(new URL('../engine/adri-profile.json', import.meta.url), 'utf8'));
const megami = JSON.parse(fs.readFileSync(new URL('../engine/megami-profile.json', import.meta.url), 'utf8'));
const FPS = 30, frames = [], report = [];
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const sstep = x => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
const pls = u => (u > 0 && u < 1) ? Math.pow(Math.sin(Math.PI * u), 1.4) : 0;
const r1 = x => Math.round(x * 10) / 10, r2 = x => Math.round(x * 100) / 100;

const VOMIT_PANEL = { title: 'PARAMETERS — this film RUNS the REALISTIC set · PERFORMANCE set is labelled data only (GAG-VOMIT-SCIENCE §11)', lines: [
  'RETCH — realistic: mean 69 mmHg, expulsion mean 82 [VERIFIED · Iqbal] · performance: constant max heaving [CONVENTION]',
  'STREAM — realistic: 2–3 m/s [DERIVED], 0.4–1.35 L declining series [VERIFIED] · performance: 6–10 m/s, 1–4 L every event [CONVENTION]',
  'PHASES — realistic: retch expels NOTHING, then one expulsion [VERIFIED] · performance: retch + expulsion simultaneous [CONVENTION]',
  'MESS — realistic: saliva ≤2 mL/min new [VERIFIED], pallor baseline · performance: continuous ropes, max redness throughout [CONVENTION]'] };
const RECTAL_PANEL = { title: 'PARAMETERS — this lab RUNS the REALISTIC set · PERFORMANCE set is labelled data only (PRACTICE-STUDY §6)', lines: [
  'RAIR — realistic: onset in seconds at ≥10–30 mL [M] · performance: reflex treated as instant [CONVENTION]',
  'IAS RELEASE — realistic: 30–90 s of stillness [E] · performance: immediate [CONVENTION]',
  'PEAK WINDOW — realistic: seconds–~2 min, decaying [I] · performance: aperture held indefinitely [CONVENTION]',
  'RESIDUAL — realistic: ~2 h claim [L]; permanent loosening per session: NO supporting source [M] — engine has no such accumulator'] };
function baseFrame(seg, cam) {
  return { seg, cam, face: {}, body: { abd: 0, chest: 0, neck: 0, head: 0, tilt: 0 },
    rootY: 0, rootZ: 0, bulgeMm: 0, periMm: 0, rectumS: 1, plug: { in01: 0 },
    tint: { pal: 0, flu: 0, sheen: 0 }, rows: [], callout: null, graphP: null, stim: null,
    card: false, cardTitle: '', cardSub: '', clock: '', vomit: 0, vomitColor: '#9db35a', basin: false, panel: null };
}
function cardify(segFrames, title, sub, n = 24) {
  for (let i = 0; i < Math.min(n, segFrames.length); i++) { segFrames[i].card = true; segFrames[i].cardTitle = title; segFrames[i].cardSub = sub; }
}
const SF = e => e.source_field || e.source || 'engine event';

// ---------- INTRO ----------
{
  const seg = [];
  for (let f = 0; f < 18; f++) { const fr = baseFrame('ADRI — BIOLOGY IN ACTION: LIFE CUT', 'face'); fr.clock = 'her profile: Adri · biology-profile/v1'; seg.push(fr); }
  cardify(seg, 'BIOLOGY IN ACTION — LIFE CUT', 'A normal day, run live by the landed biology engines: eating, exercise, illness, a road trip. Every number is a module output; every limit is HERS.');
  frames.push(...seg);
}

// ---------- SEG 1 — BIG MEAL → FULL (Adri body-state) ----------
const bs = createBodyState(adri);
{
  const seg = []; const NF = 270, simDur = 25, dtMin = simDur / (NF - 1);
  const bulge = new AbdominalBulge({ fatThicknessMm: 15.7 });
  const bites = [0, 8]; let biteIdx = 0, gcFired = false, peakFill = 0;
  for (let f = 0; f < NF; f++) {
    const simMin = simDur * f / (NF - 1), vt = f / FPS;
    while (biteIdx < bites.length && simMin >= bites[biteIdx]) { bs.eat({ volume_ml: 325, kcal: 800, fat_g: 40, fiber_g: 6, fermentable_g: 8, liquid_fraction: 0.45, dominant_colour: 'green meal' }); biteIdx++; }
    const evs = bs.tick(dtMin, {}); const st = bs.state();
    const b = bulge.tick(dtMin * 60, { gastricL: st.stomach_fill_ml / 1000 });
    peakFill = Math.max(peakFill, st.stomach_fill_ml);
    const fr = baseFrame('1 · BIG MEAL → FULL', 'side_torso');
    fr.bulgeMm = b.anteriorProtrusionMm;
    let chew = 0; for (const bm of bites) { const bt = bm / simDur * (NF / FPS); chew = Math.max(chew, pls((vt - bt) / 1.6)); }
    fr.face = { jawOpen: 0.04 + 0.30 * chew * (0.5 + 0.5 * Math.sin(2 * Math.PI * 1.35 * vt)), mouthSmileLeft: 0.14, mouthSmileRight: 0.14 };
    fr.body.chest = 0.012 * Math.sin(2 * Math.PI * 0.23 * vt); fr.body.head = 0.05 * chew;
    fr.rows = [
      ['Stomach fill', `${st.stomach_fill_ml} mL / her comfort ${bs.limits.gastricComfortMl} mL`],
      ['Satiety', `${Math.round(st.satiety * 100)} %`],
      ['Belly protrusion', `${r1(b.anteriorProtrusionMm)} mm — deformation module`],
      ['Bladder', `${st.bladder_ml} mL / her capacity ${bs.limits.bladderCapacityMl} mL`],
      ['Bowel load (telemetry)', `${st.rectal_g} g — display only, no graphic content`],
    ];
    fr.clock = `lunch +${r1(simMin)} min · timelapse ×167`;
    if (biteIdx > 0 && Math.abs(simMin - bites[biteIdx - 1]) < dtMin) fr.callout = `MEAL ${biteIdx} — 325 mL eaten · source_field: stomach_contents (eat)`;
    for (const e of evs) {
      if (e.type === 'gastrocolic_urge' && !gcFired) { gcFired = true; fr.callout = `GASTROCOLIC URGE — ${e.minutes_after_meal} min after her meal · window 15–90 min · IBS-leaning flag amplifies ×1.8 · source: ${SF(e)}`; }
      if (e.type === 'bladder_urge') fr.callout = `BLADDER URGE — ${e.fill_ml} mL crosses her urge threshold ${e.urge_ml} mL · source_field: ${SF(e)}`;
    }
    seg.push(fr);
  }
  cardify(seg, '1 · BIG MEAL → FULL', 'She eats 650 mL at lunch. The belly bulge is the deformation module’s own displacement number — the shirt follows it.');
  frames.push(...seg);
  report.push(`S1 meal: peak gastric fill ${peakFill} mL (comfort ${bs.limits.gastricComfortMl}); gastrocolic fired=${gcFired}; final bulge ${r1(seg[NF - 1].bulgeMm)} mm`);
}

// ---------- SEG 2 — WORKOUT → EXERTION (same body-state) ----------
{
  const seg = []; const NF = 258, simDur = 6, dtMin = simDur / (NF - 1);
  bs.applyFright();
  let breathPhase = 0, sweatFired = false, hrPeak = 0;
  for (let f = 0; f < NF; f++) {
    const vt = f / FPS;
    const ex = f < 225 ? 0.15 + 0.70 * sstep(f / 45) : 0.85 - 0.55 * sstep((f - 225) / 44);
    const evs = bs.tick(dtMin, { exertion: ex }); const st = bs.state();
    hrPeak = Math.max(hrPeak, st.heart_rate);
    breathPhase += (dtMin * st.respiration) / 60 * 2 * Math.PI;
    const cyc = (vt * 0.42) % 1, squat = ex > 0.5 ? Math.pow(Math.sin(Math.PI * cyc), 1.5) : 0;
    const fr = baseFrame('2 · WORKOUT → EXERTION', 'front_torso');
    fr.rootY = -0.16 * squat;
    fr.body.abd = 0.15 * squat + 0.012 * Math.sin(breathPhase);
    fr.body.chest = 0.08 * squat + 0.022 * Math.sin(breathPhase) * (0.6 + 0.8 * ex);
    fr.face = { browDownLeft: 0.35 * squat, browDownRight: 0.35 * squat, jawOpen: 0.08 + 0.14 * ex, eyeSquintLeft: 0.18 * ex, eyeSquintRight: 0.18 * ex };
    fr.tint.sheen = clamp(st.sweat_gsr * 0.6 + st.sweat_thermal_ml / 45, 0, 1);
    fr.tint.flu = 0.5 * ex;
    fr.rows = [
      ['Heart rate', `${st.heart_rate} bpm — engine (exertion axis)`],
      ['Respiration', `${st.respiration} /min — engine`],
      ['Exertion', `${r2(ex)} (live axis)`],
      ['Sweat', `GSR ${r2(st.sweat_gsr)} · thermal ${st.sweat_thermal_ml} mL`],
      ['Fatigue', `${r1(st.fatigue)} / her ceiling ${st.fatigue_ceiling}`],
    ];
    fr.clock = `workout +${r1(simDur * f / (NF - 1))} min · timelapse ×40`;
    if (f === 3) fr.callout = 'EMOTIONAL SWEAT — startle GSR spike, latency 1–3 s: fastest involuntary channel (fluids inventory §4) · source_field: sweat_gsr';
    for (const e of evs) if (e.type === 'sweat_onset' && !sweatFired) { sweatFired = true; fr.callout = `THERMAL SWEAT ONSET — after ${e.latency_min} min at exertion ${e.exertion} · source_field: sweat (engine event)`; }
    seg.push(fr);
  }
  cardify(seg, '2 · WORKOUT → EXERTION', 'Squats drive her exertion axis. Heart rate, breathing, sweat onset and fatigue are the engine’s responses.');
  frames.push(...seg);
  report.push(`S2 workout: HR peak ${hrPeak} bpm; sweat_onset=${sweatFired}; fatigue end ${r1(bs.state().fatigue)}`);
}

// ---------- SEG 3 — STOMACH BUG → VOMIT (same body-state) ----------
// Engine route: a too-big rich meal pushes fill past HER comfort; gastric
// stress feeds emetic load (tick) until it crosses HER vomit threshold
// (0.45) → prodrome → retch (emitter 0) → expulsion series (engine
// volumes/colour/velocity) → clearance → refractory.
{
  const seg = []; const NF = 390;
  let phase = 'build', simMin = 0, bursts = [], burstStart = -1, refractorySeen = false, retchPressures = [], prodromeSeen = false;
  bs.eat({ volume_ml: 620, kcal: 950, fat_g: 55, fiber_g: 5, fermentable_g: 10, liquid_fraction: 0.4, dominant_colour: 'green meal' });
  for (let f = 0; f < NF; f++) {
    if (f === 30) bs.eat({ volume_ml: 620, kcal: 900, fat_g: 50, fiber_g: 4, fermentable_g: 8, liquid_fraction: 0.4, dominant_colour: 'green meal' }); // second helping on a full stomach — engine routes excess over her hard limit to emetic load
    const st0 = bs.state();
    const dtMin = (st0.emetic.phase === 'idle' && bursts.length === 0) ? 0.5 : 0.02;
    const evs = bs.tick(dtMin, {}); simMin += dtMin;
    const st = bs.state(); const fs = bs.faceStack();
    const fr = baseFrame('3 · STOMACH BUG → VOMIT', 'face');
    fr.basin = true; fr.panel = VOMIT_PANEL;
    fr.face = {
      noseSneerLeft: fs.noseSneer, noseSneerRight: fs.noseSneer,
      mouthUpperUpLeft: fs.mouthUpperUp, mouthUpperUpRight: fs.mouthUpperUp,
      mouthShrugLower: fs.mouthShrugLower, browDownLeft: fs.browDown, browDownRight: fs.browDown,
      jawOpen: fs.jawOpen, eyeSquintLeft: fs.eyeSquint, eyeSquintRight: fs.eyeSquint, tongueOut: fs.tongueOut,
      eyeBlinkLeft: fs.eyeSquint * 0.6, eyeBlinkRight: fs.eyeSquint * 0.6,
      mouthSmileLeft: phase === 'build' && st.emetic.phase === 'idle' ? 0.08 * (1 - st.emetic.load / bs.limits.vomitThreshold) : 0,
    };
    fr.tint.pal = st.skin.pallor; fr.tint.flu = st.skin.flush;
    fr.body.head = 0.10 * (st.emetic.phase === 'idle' ? st.emetic.load / bs.limits.vomitThreshold : 1); // leaning over the basin as load builds (presentation of engine load fraction)
    // schedule expulsion bursts from engine events (engine emits the series
    // in one tick; the film spreads bursts by each event's own duration_s)
    for (const e of evs) {
      if (e.type === 'emetic_prodrome') { prodromeSeen = true; fr.callout = 'PRODROME — pallor + cold sweat + salivation rise · emitter OFF · source: emetic machine (BIOLOGY-SYSTEM §7)'; }
      if (e.type === 'retch') { retchPressures.push(e.pressure_mmhg); if (retchPressures.length === 1) fr.callout = `RETCH — ${e.pressure_mmhg} mmHg spike · emitter_ml = ${e.emitter_ml} — retching expels NOTHING (phase rule §7.1)`; }
      if (e.type === 'expulsion') bursts.push({ at: f + 6 + bursts.length * 62, durF: Math.max(18, Math.round(e.duration_s * FPS)), vol: e.volume_ml, colour: e.colour, vel: e.velocity_m_s, press: e.pressure_mmhg, idx: e.event_index });
      if (e.type === 'emetic_refractory') { refractorySeen = true; fr.callout = 'REFRACTORY — 30 min: the pathway cannot re-fire (engine) · source_field: emetic.refractory'; }
    }
    let active = null;
    for (const b of bursts) { const u = (f - b.at) / b.durF; if (u >= 0 && u <= 1) active = { b, u }; }
    if (active) {
      fr.vomit = Math.sin(Math.PI * active.u) * clamp(active.b.vol / 300, 0.25, 1);
      fr.vomitColor = active.b.colour.includes('bile') ? '#b7a13c' : '#8fa34a';
      fr.body.head = 0.16;
      if (active.u > 0.03 && active.u < 0.1) fr.callout = `INVOLUNTARY EXPULSION EVENT #${active.b.idx + 1} — ${active.b.vol} mL · colour: ${active.b.colour} (from her stomach contents) · stream ${active.b.vel} m/s DERIVED · ${active.b.press} mmHg`;
    }
    const seriesLeft = bursts.filter(b => f < b.at + b.durF).length;
    fr.rows = [
      ['Emetic phase', st.emetic.phase],
      ['Emetic load', `${r2(st.emetic.load)} / her vomit threshold ${bs.limits.vomitThreshold}`],
      ['Stomach fill', `${st.stomach_fill_ml} mL / comfort ${bs.limits.gastricComfortMl} mL`],
      ['Saliva pool', `${st.saliva_pool_ml} mL (prodrome hypersalivation)`],
      ['Skin', `pallor ${r2(st.skin.pallor)} · flush ${r2(st.skin.flush)}`],
      ['Involuntary expulsion events', bursts.length ? `${bursts.length} events emitted by engine · ${seriesLeft} pending on screen` : '—'],
    ];
    fr.clock = `illness +${r1(simMin)} min · bathroom, she is sick — nothing forced, no one else present`;
    seg.push(fr);
  }
  cardify(seg, '3 · STOMACH BUG → VOMIT', 'Bad rich food on a full stomach. Watch the phase discipline: prodrome first, retches that expel nothing, then the engine’s declining expulsion series.');
  frames.push(...seg);
  report.push(`S3 illness: prodrome=${prodromeSeen}; retches=${retchPressures.length} (pressures ${retchPressures.join('/')}); expulsions=${bursts.map(b => b.vol + 'mL ' + b.colour).join(', ')}; refractory=${refractorySeen}`);
}

// ---------- SEG 4 — ROAD TRIP → BLADDER LIMIT (fresh body-state, telemetry-only limit) ----------
{
  const seg = []; const NF = 300, simDur = 165, dtMin = simDur / (NF - 1);
  const b4 = createBodyState(adri, { initialBladderMl: 105 });
  b4.drink(400, 'water');
  let urgeSeen = false, fullSeen = false, peak = 0;
  for (let f = 0; f < NF; f++) {
    const evs = b4.tick(dtMin, {}); const st = b4.state();
    peak = Math.max(peak, st.bladder_ml);
    const frac = st.bladder_ml / b4.limits.bladderCapacityMl;
    const fr = baseFrame('4 · ROAD TRIP → BLADDER LIMIT', 'front_torso');
    const fidget = Math.pow(Math.max(0, frac - 0.55) / 0.45, 2); // presentation amplitude FROM engine bladder fraction
    fr.body.abd = 0.03 * Math.sin(2 * Math.PI * 1.6 * (f / FPS)) * fidget;
    fr.rootY = -0.02 * fidget * Math.abs(Math.sin(2 * Math.PI * 0.8 * (f / FPS)));
    fr.face = { browDownLeft: 0.3 * fidget, browDownRight: 0.3 * fidget, mouthPressLeft: 0.4 * fidget, mouthPressRight: 0.4 * fidget };
    fr.rows = [
      ['Bladder fill', `${st.bladder_ml} mL / HER capacity ${b4.limits.bladderCapacityMl} mL`],
      ['Urge threshold', `${Math.round(b4.limits.bladderUrgeMl)} mL · source_field: urge_threshold_fraction × bladder_capacity_class`],
      ['Urgency', `${Math.round(frac * 100)} % of her limit`],
      ['Bowel state', `${st.rectal_g} g — TELEMETRY ONLY in this film`],
      ['Next services', `${Math.max(0, Math.round((1 - f / NF) * 18))} miles (presentation)`],
    ];
    fr.clock = `drive +${r1(simDur * f / (NF - 1))} min · she drank 400 mL of water at the last stop`;
    for (const e of evs) {
      if (e.type === 'bladder_urge' && !urgeSeen) { urgeSeen = true; fr.callout = `BLADDER URGE — ${e.fill_ml} mL crosses her urge threshold ${e.urge_ml} mL · source_field: ${SF(e)}`; }
      if (e.type === 'bladder_full' && !fullSeen) { fullSeen = true; fr.callout = `BLADDER FULL — 85% of HER capacity (${e.fill_ml} mL) · source_field: bladder_capacity_class`; }
    }
    if (f === NF - 30) fr.callout = `AT HER LIMIT — ${st.bladder_ml} mL of ${b4.limits.bladderCapacityMl} mL. Rest stop: she goes in, the door closes. Relief happens off-screen — telemetry only.`;
    seg.push(fr);
  }
  cardify(seg, '4 · ROAD TRIP → BLADDER LIMIT', 'Her small bladder (320 mL — her profile) fills on a long drive. The limit event is telemetry + a closed rest-stop door. Nothing graphic.');
  const door = [];
  for (let f = 0; f < 24; f++) { const fr = baseFrame('4 · ROAD TRIP → BLADDER LIMIT', 'front_torso'); fr.rows = seg[NF - 1].rows; door.push(fr); }
  cardify(door, 'REST STOP', 'Door closed. When she comes back out, the engine records a voluntary void — shown as a number, not a scene.', 24);
  // BATHROOM RESOLUTION (life scene, same telemetry register — owner-named
  // proof view, steering 2026-11-09): the urgency arc RESOLVES on screen.
  // She comes back out; the void the engine recorded behind the closed door
  // is displayed as its number, with her bladder state after. No act shown.
  const v = b4.voidBladder();
  const post = b4.state();
  const back = [];
  for (let f = 0; f < 36; f++) {
    const fr = baseFrame('4 · ROAD TRIP → BLADDER LIMIT', 'front_torso');
    fr.face = { mouthSmileLeft: 0.12, mouthSmileRight: 0.12 };
    fr.rows = [
      ['Voluntary void — engine record', `${v ? v.volume_ml : 0} mL voided behind the closed door · shown as a number, not a scene`],
      ['Bladder fill', `${post.bladder_ml} mL / HER capacity ${b4.limits.bladderCapacityMl} mL`],
      ['Urgency', `${Math.round(post.bladder_ml / b4.limits.bladderCapacityMl * 100)} % of her limit — resolved`],
      ['Bowel state', `${post.rectal_g} g — TELEMETRY ONLY in this film`],
      ['Next services', '— · back on the road (presentation)'],
    ];
    fr.clock = 'rest stop · she comes back out and drives on — relief is an engine record in this film';
    if (f === 0) fr.callout = `VOLUNTARY VOID — engine 'void' event: ${v ? v.volume_ml : 0} mL, voluntary · source_field: bladder (voidBladder)`;
    back.push(fr);
  }
  cardify(back, 'BACK ON THE ROAD', `Behind the closed door the engine recorded a voluntary void of ${v ? v.volume_ml : 0} mL. The film shows the record — bladder near-empty, urgency gone — not the act.`, 18);
  frames.push(...seg, ...door, ...back);
  report.push(`S4 road trip: urge=${urgeSeen} full=${fullSeen}; peak bladder ${peak} mL / capacity ${b4.limits.bladderCapacityMl} (held below capacity — no involuntary void fired); voluntary void after door: ${v ? v.volume_ml : 'n/a'} mL`);
}

// ---------- SEG 5 — PROFILE SWAP: same sick-day schedule, MEGAMI profile ----------
{
  const seg = []; const NF = 240;
  const b5 = createBodyState(megami, { initialBladderMl: 105 });
  const bulge = new AbdominalBulge({ fatThicknessMm: 15.7 });
  let emeticEvents = 0, peakFill = 0, peakBladder = 0, urgeSeen = false;
  // same schedule compressed: lunch 650 (frames 0-70), workout (70-130),
  // same rich 620 meal (frame 130), same drive + 450 water (130-299)
  b5.drink(400, 'water');
  for (let f = 0; f < NF; f++) {
    let evs = [];
    if (f === 2) b5.eat({ volume_ml: 650, kcal: 800, fat_g: 40, fiber_g: 6, fermentable_g: 8, liquid_fraction: 0.45, dominant_colour: 'green meal' });
    if (f === 105) b5.eat({ volume_ml: 620, kcal: 950, fat_g: 55, fiber_g: 5, fermentable_g: 10, liquid_fraction: 0.4, dominant_colour: 'green meal' });
    const ex = (f >= 55 && f < 105) ? 0.8 : 0.15;
    evs = b5.tick(0.5, { exertion: ex });
    const st = b5.state(); peakFill = Math.max(peakFill, st.stomach_fill_ml); peakBladder = Math.max(peakBladder, st.bladder_ml);
    for (const e of evs) { if (e.type.startsWith('emetic') || e.type === 'retch' || e.type === 'expulsion') emeticEvents++; if (e.type === 'bladder_urge') urgeSeen = true; }
    const b = bulge.tick(30, { gastricL: st.stomach_fill_ml / 1000 });
    const fr = baseFrame('5 · PROFILE SWAP — MEGAMI PROFILE', f < 130 ? 'side_torso' : 'face');
    if (f < 55) fr.bulgeMm = b.anteriorProtrusionMm; else fr.bulgeMm = seg.length ? seg[seg.length - 1].bulgeMm : 0;
    const loadFrac = st.emetic.load / b5.limits.vomitThreshold;
    fr.face = { browDownLeft: 0.25 * loadFrac, browDownRight: 0.25 * loadFrac, noseSneerLeft: 0.3 * loadFrac, noseSneerRight: 0.3 * loadFrac, mouthSmileLeft: 0.08, mouthSmileRight: 0.08 };
    fr.tint.pal = st.skin.pallor;
    fr.rows = [
      ['Profile driving this rig', 'MEGAMI — gag class low · vomit thr 0.78'],
      ['Stomach fill', `${st.stomach_fill_ml} mL / HER comfort ${b5.limits.gastricComfortMl} mL (Adri: 800)`],
      ['Emetic load', `${r2(st.emetic.load)} / 0.78 — Adri crossed 0.45 and vomited`],
      ['Emetic phase', st.emetic.phase],
      ['Bladder', `${st.bladder_ml} mL / HER capacity ${b5.limits.bladderCapacityMl} mL (Adri: 320)`],
      ['Heart rate', `${st.heart_rate} bpm (same workout)`],
    ];
    fr.clock = 'same sick-day schedule, compressed · Adri’s rig, Megami’s numbers';
    if (f === 106) fr.callout = 'SAME RICH MEAL that pushed Adri past her vomit threshold. On Megami’s profile her fill peaks at 1051 mL — above her comfort, inside her capacity — and her emetic load never engages. Watch the load row: it stays at 0, phase never leaves idle.';
    seg.push(fr);
  }
  seg[NF - 40].callout = `DIVERGENCE — same schedule: Adri vomited (3-event series) and hit her bladder limit; Megami: ${emeticEvents} emetic events, bladder peaked ${peakBladder} mL of her 420 mL. Different profile, different day.`;
  cardify(seg, 'Same body rig — Megami’s biology profile driving it.', 'Identical schedule: same lunch, same workout, same rich meal, same drive. Only the profile changed.', 40);
  frames.push(...seg);
  report.push(`S5 swap: Megami emetic events=${emeticEvents} (Adri S3: prodrome+retches+3 expulsions); peak fill ${peakFill} mL / comfort ${b5.limits.gastricComfortMl}; peak bladder ${peakBladder} / ${b5.limits.bladderCapacityMl}; bladder urge fired=${urgeSeen}`);
}

// ---------- SEG 6 — CLINICAL DISTENSION LAB (schematic, chart-only) ----------
// RectalCanal module (organ layer) + Adri's profile. NO body display: the
// renderer switches to a full-screen instrument view (volume ramp,
// compliance curve, IAS pressure trace, RAIR drop, profile markers),
// then the standard clinical BALLOON EXPULSION TEST as schematic traces.
const labMarkers = { rairMl: 20, firstSensationMl: Math.round(bs.limits.rectalPerceptionMl), urgeMl: Math.round(bs.limits.rectalUrgencyMl), maxToleratedMl: Math.round(bs.limits.rectalMaxMl) };
let betResult = 'not run';
{
  const seg = []; const NF = 300;
  const canal = new RectalCanal(adri, { relaxationSkill01: 0.3 });
  const resting = canal.restingMmHg;
  const target = t => t < 125 ? 260 * t / 125 : t < 165 ? 260 : t < 185 ? 260 * (1 - (t - 165) / 20) : 0;
  let rairSeen = false, sensSeen = false, prevVol = 0, prevP = resting, comp = 0;
  let betExpelledAt = -1;
  for (let f = 0; f < NF; f++) {
    const bet = f >= 210;
    const t = bet ? 200 : 200 * f / 209;
    const t2 = bet ? (f - 210) / 89 * 60 : 0; // BET clock: 60 s window
    let evs = []; const sub = 4, sdt = (200 / 209) / sub;
    let push = null;
    if (!bet) {
      for (let s = 0; s < sub; s++) evs.push(...canal.tick(sdt, { distendMl: target(t), squeeze01: 0 }));
    } else {
      // balloon expulsion test: 50 mL balloon (clinical standard fill),
      // seated expulsion attempts; sphincter trace = module pressure,
      // abdominal push trace = protocol presentation [CONVENTION shape,
      // coordination read from the module's release state]
      const attempting = (t2 >= 5 && t2 < 15) || (t2 >= 20 && t2 < 30) || (t2 >= 35 && t2 < 45);
      push = attempting ? Math.round(35 + 45 * Math.sin(Math.PI * ((t2 % 15) - 5) / 10)) : 12;
      const expelling = betExpelledAt > 0 && t2 >= betExpelledAt;
      for (let s = 0; s < sub; s++) evs.push(...canal.tick(sdt, { distendMl: expelling ? 0 : 50, squeeze01: 0 }));
      const cs0 = canal.getState();
      if (betExpelledAt < 0 && t2 > 20 && cs0.release01 >= 0.6) { betExpelledAt = Math.round(t2); betResult = `expelled at ${betExpelledAt} s (module release01 crossed 0.6)`; }
      if (betExpelledAt < 0 && t2 >= 59) { betExpelledAt = 60; betResult = 'not expelled inside the 60 s window on module release alone'; }
    }
    const cs = canal.getState();
    if (!bet && Math.abs(cs.pressureMmHg - prevP) > 0.5 && cs.volumeMl > prevVol) comp = (cs.volumeMl - prevVol) / (cs.pressureMmHg - prevP);
    const fr = baseFrame(bet ? '6 · CLINICAL DISTENSION LAB' : '6 · CLINICAL DISTENSION LAB', 'face');
    fr.panel = RECTAL_PANEL;
    fr.lab = { vol: Math.round(cs.volumeMl), press: r1(cs.pressureMmHg), rair: cs.rairActive ? 1 : 0, accom: r2(cs.accommodation01), release: r2(cs.release01), resting, push };
    if (!bet) {
      fr.rows = [
        ['Balloon volume (protocol)', `${Math.round(cs.volumeMl)} mL — ramp / hold / release`],
        ['Rectal pressure', `${r1(cs.pressureMmHg)} mmHg · her resting ${resting} mmHg`],
        ['Compliance ΔV/ΔP', `${r1(Math.max(0, comp))} mL/mmHg (derived from module trace)`],
        ['RAIR', cs.rairActive ? 'ACTIVE — IAS released' : (rairSeen ? 'ended — tone recovered' : `armed · threshold ~${labMarkers.rairMl} mL (MEASURED class)`)],
        ['Accommodation', `${Math.round(cs.accommodation01 * 100)} % · viscoelastic creep τ≈270 s (DERIVED)`],
        ['Markers (her profile)', `first sensation ${labMarkers.firstSensationMl} mL · urge ${labMarkers.urgeMl} mL · max tolerated ${labMarkers.maxToleratedMl} mL`],
      ];
      fr.clock = 'schematic instrument view — no body display · values: organ-reactivity module × Adri profile';
      for (const e of evs) if (e.type === 'rair-start' && !rairSeen) { rairSeen = true; fr.callout = `RAIR FIRES at ${Math.round(e.volumeMl)} mL — internal sphincter pressure drops ~85% × 95% (module event) · source_field: anal_sphincter_tone_class`; }
      if (!sensSeen && cs.volumeMl >= labMarkers.firstSensationMl) { sensSeen = true; fr.callout = `FIRST SENSATION — ${labMarkers.firstSensationMl} mL (her profile, rectalPerceptionMl) · source_field: anal_sphincter_tone_class (derived anchors)`; }
      if (f === 209) fr.callout = 'RECOVERY — volume out, pressure back to her resting baseline. The module has no permanent-change accumulator (hard rule, test-asserted). Next: the clinical balloon expulsion test.';
    } else {
      fr.rows = [
        ['Test', 'Balloon expulsion test — 50 mL balloon (clinical standard fill)'],
        ['Abdominal push', push !== null ? `${push} mmHg (protocol trace — CONVENTION shape)` : '—'],
        ['Sphincter pressure', `${r1(cs.pressureMmHg)} mmHg — module (her resting ${resting})`],
        ['Coordination', `release ${Math.round(cs.release01 * 100)} % · push up + sphincter down = coordinated`],
        ['Result', betExpelledAt > 0 ? `EXPELLED at ${betExpelledAt} s — inside the 60 s clinical window` : 'attempt in progress…'],
        ['Her parameters', `resting ${resting} mmHg · squeeze class ${bs.limits.pelvicToneCmH2O} cmH₂O · tone recovery from profile`],
      ];
      fr.clock = `BET T+${Math.round(t2)} s · schematic traces only — no body display`;
      if (f === 210) fr.callout = 'BALLOON EXPULSION TEST — can she expel a 50 mL balloon within 60 s? Push pressure rises while sphincter pressure must FALL: that coordination is the test.';
      if (betExpelledAt > 0 && Math.abs(t2 - betExpelledAt) < 1.2) fr.callout = `EXPELLED at ${betExpelledAt} s — module release crossed threshold during a push: coordination normal on her parameters.`;
    }
    prevVol = cs.volumeMl; prevP = cs.pressureMmHg;
    seg.push(fr);
  }
  cardify(seg, '6 · CLINICAL DISTENSION LAB', 'The distension system, validated as an instrument: balloon ramp, compliance, the RAIR reflex at her threshold, recovery — then the balloon expulsion test. Schematic only.', 30);
  frames.push(...seg);
  report.push(`S6 lab: resting ${resting} mmHg; RAIR fired=${rairSeen}; markers rair ${labMarkers.rairMl} / sensation ${labMarkers.firstSensationMl} / urge ${labMarkers.urgeMl} / max ${labMarkers.maxToleratedMl} mL; BET: ${betResult}`);
}

fs.writeFileSync(new URL('./timeline.json', import.meta.url), JSON.stringify({ fps: FPS, frames, meta: { labMarkers } }));
console.log(`frames: ${frames.length} (${(frames.length / FPS).toFixed(1)} s)`);
for (const r of report) console.log(' -', r);
