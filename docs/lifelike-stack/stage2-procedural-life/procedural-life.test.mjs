// Tests for the Stage 2 procedural life layer. Run: node --test procedural-life.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { createProceduralLife, breathsPerMinFor, stageForLust, RESEARCH, STAGE_THRESHOLDS } from './procedural-life.mjs';

function runSim(seed, seconds, drive = {}) {
  const life = createProceduralLife({ seed, ...drive });
  let d = null;
  const dt = 1 / 60;
  for (let i = 0; i < seconds * 60; i++) d = life.update(dt);
  return { life, last: d };
}

test('stage thresholds mirror the lust engine (0/20/40/60/85)', () => {
  assert.deepEqual(STAGE_THRESHOLDS, { Unaware: 0, Curious: 20, Awakened: 40, Frenzy: 60, Insatiable: 85 });
  assert.equal(stageForLust(0), 'Unaware');
  assert.equal(stageForLust(19), 'Unaware');
  assert.equal(stageForLust(20), 'Curious');
  assert.equal(stageForLust(59), 'Awakened');
  assert.equal(stageForLust(85), 'Insatiable');
});

test('breath rate: rest 12-16/min, rises with lust, never pegs the 40 lab max', () => {
  assert.ok(breathsPerMinFor({ lust: 0 }) >= 12 && breathsPerMinFor({ lust: 0 }) <= 16);
  const frenzy = breathsPerMinFor({ lust: 70 });
  assert.ok(frenzy >= 20 && frenzy <= 28, `frenzy breath ${frenzy}`);
  assert.ok(breathsPerMinFor({ lust: 100 }) <= 30, 'insatiable clamped to stage max 30, never 40');
  assert.ok(breathsPerMinFor({ lust: 0, exertion: 1 }) > breathsPerMinFor({ lust: 0 }));
});

test('seeded run is deterministic', () => {
  const a = runSim(42, 30);
  const b = runSim(42, 30);
  assert.deepEqual(a.life.events(), b.life.events());
  assert.deepEqual(a.last, b.last);
});

test('measured rates over 180 s at rest: blink 12-24/min, saccades 1.5-5.5/s, breath 12-16/min', () => {
  const { life } = runSim(7, 180);
  const r = life.rates(180);
  assert.ok(r.blinkPerMin >= 12 && r.blinkPerMin <= 24, `blink ${r.blinkPerMin}/min`);
  assert.ok(r.saccadesPerSec >= 1.5 && r.saccadesPerSec <= 5.5, `saccades ${r.saccadesPerSec}/s`);
  assert.ok(r.breathsPerMin >= 12 && r.breathsPerMin <= 16, `breath ${r.breathsPerMin}/min`);
  assert.ok(r.weightShifts >= 10, `weight shifts ${r.weightShifts} in 180 s`);
  assert.ok(r.sighs >= 1, `sighs ${r.sighs} in 180 s`);
});

test('blink closure is fast-close / slow-open and inside 100-400 ms', () => {
  const life = createProceduralLife({ seed: 3 });
  const dt = 1 / 120;
  let sawBlink = false, closeFrames = 0, openFrames = 0, phase = 'idle';
  for (let i = 0; i < 120 * 120 && !sawBlink; i++) {
    const d = life.update(dt);
    if (d.blink.active && phase === 'idle') { phase = 'closing'; }
    if (phase === 'closing') { closeFrames++; if (d.blink.value >= 1) phase = 'opening'; }
    else if (phase === 'opening') { openFrames++; if (d.blink.value <= 0 && d.blink.active === false) { sawBlink = true; } }
  }
  assert.ok(sawBlink, 'a blink completed');
  const closeS = closeFrames / 120, openS = openFrames / 120;
  assert.ok(closeS < openS, `close ${closeS}s should be faster than open ${openS}s`);
  assert.ok(closeS + openS >= 0.1 && closeS + openS <= 0.4, `closure ${closeS + openS}s inside 100-400 ms`);
});

test('eyes move first, head follows only past ~15 deg, shoulders only for large turns', () => {
  const life = createProceduralLife({ seed: 5 });
  // Small gaze target (10 deg): eyes move, head stays ~0.
  life.setGazeTarget(10 * Math.PI / 180, 0);
  let d = null;
  for (let i = 0; i < 60; i++) d = life.update(1 / 60);
  assert.ok(Math.abs(d.gaze.yaw) > 0.1, 'eyes turned to the 10 deg target');
  assert.ok(Math.abs(d.head.yaw) < 0.01, `head stayed still for 10 deg gaze (got ${d.head.yaw})`);
  assert.ok(Math.abs(d.shoulders.yaw) < 0.005, 'shoulders stayed still');
  // Large gaze target (30 deg): eyes snap this frame, head lags then follows.
  life.setGazeTarget(30 * Math.PI / 180, 0);
  const first = life.update(1 / 60);
  assert.ok(Math.abs(first.gaze.yaw) > 0.05, 'eyes moved in the first frame after the target jump');
  assert.ok(Math.abs(first.head.yaw) < Math.abs(first.gaze.yaw) * 0.2, 'head lagged the eyes in frame 1');
  for (let i = 0; i < 180; i++) d = life.update(1 / 60);
  assert.ok(Math.abs(d.head.yaw) > 0.05, `head followed the 30 deg gaze (got ${d.head.yaw})`);
});

test('eyelids track eyeball pitch', () => {
  const life = createProceduralLife({ seed: 5 });
  life.setGazeTarget(0, 15 * Math.PI / 180); // look up
  let d = null;
  for (let i = 0; i < 120; i++) d = life.update(1 / 60);
  assert.ok(d.blink.lidPitchTrack > 0.1, `looking up lifts lids (track ${d.blink.lidPitchTrack})`);
});

test('layer keeps running while walking, breath rises', () => {
  const life = createProceduralLife({ seed: 9 });
  life.setDrive({ walking: true, exertion: 0.6 });
  let d = null;
  for (let i = 0; i < 60 * 60; i++) d = life.update(1 / 60);
  assert.ok(d.breathRate > 14, `walking breath ${d.breathRate}/min above rest`);
  assert.ok(d.blink.active !== undefined && life.rates(60).saccadesPerSec > 0, 'saccades keep running while walking');
});

test('all deltas are bounded (additive, never replaces the base pose)', () => {
  const { last } = runSim(11, 60, { lust: 90 });
  // Rotation deltas only (head/shoulders/spine/pelvis/gaze/arms) — the
  // 0..1 weights (inhale, blink value, variant weight) are checked
  // separately below, they are not angles.
  const rots = [
    last.head.yaw, last.head.pitch, last.head.roll,
    last.shoulders.yaw, last.shoulders.pitch,
    last.spine.pitch, last.spine.yaw, last.spine.roll,
    last.pelvis.roll, last.pelvis.yaw, last.pelvis.kneeSoften,
    last.gaze.yaw, last.gaze.pitch,
    last.arms.shoulderDrop, last.arms.armOut,
  ];
  assert.ok(Math.max(...rots.map(Math.abs)) < 0.35, `max |rotation delta| ${Math.max(...rots.map(Math.abs))}`);
  for (const v of [last.breath.inhale, last.blink.value, last.variant.weight]) {
    assert.ok(v >= 0 && v <= 1, `weight ${v} in 0..1`);
  }
  assert.ok(Math.abs(last.head.yaw) < 0.5 && Math.abs(last.spine.pitch) < 0.2);
});

test('idle variants change over time and weight shifts alternate sides', () => {
  const { life } = runSim(13, 120);
  const variants = life.events().filter((e) => e.type === 'variant-change');
  assert.ok(variants.length >= 1, 'at least one variant change in 120 s');
  const shifts = life.events().filter((e) => e.type === 'weight-shift');
  assert.ok(shifts.length >= 5, 'weight shifts happen every few seconds');
  assert.ok(new Set(shifts.map((s) => s.side)).size === 2, 'shifts go both ways');
});

test('micro-sway is not a repeating sine: noise at t and t+37 s differs', () => {
  const a = createProceduralLife({ seed: 21 });
  const b = createProceduralLife({ seed: 21 });
  let da = null, db = null;
  for (let i = 0; i < 60; i++) da = a.update(1 / 60);
  for (let i = 0; i < 37 * 60; i++) db = b.update(1 / 60);
  assert.notEqual(da.spine.roll.toFixed(4), db.spine.roll.toFixed(4), 'sway does not repeat on a short loop');
});
