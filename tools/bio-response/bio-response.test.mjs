// Bio-response tests — STAGED ONLY. Run: node --test bio-response.test.mjs
// (from ~/workspace/bio-response/).
// Same node quirk as the lust-engine tests: the module is a browser ES module
// in a folder with no package.json, so the test copies the REAL .js byte-for-byte
// to a .mjs file in the OS temp dir and imports that copy.
import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const HERE = new URL('.', import.meta.url).pathname;
const COPY = join(tmpdir(), 'bio-response-under-test.mjs');
copyFileSync(join(HERE, 'bio-response.js'), COPY);
const bio = await import(pathToFileURL(COPY).href);

function state(over = {}) {
  return bio.createBioState({ id: 'qhala', ...over });
}
function tickTo(s, toyId, seconds, intensity = 0.9, zone = null) {
  const events = [];
  for (let i = 0; i < seconds; i++) {
    events.push(...bio.tickBio(s, { toyId, intensity, zone }, 1));
  }
  return events;
}

// --- Lubrication: onset 10-30 s after effective stimulation [MEASURED M&J 1966] ---
test('lubrication: nothing before 10 s of effective stimulation', () => {
  const s = state();
  tickTo(s, 'wand', 9);
  assert.equal(s.fluidState, 'dry');
  assert.equal(s.lubrication, 0);
});

test('lubrication: wetting starts by 10 s, wet by 30 s', () => {
  const s = state();
  tickTo(s, 'wand', 10);
  assert.equal(s.fluidState, 'wetting');
  tickTo(s, 'wand', 25);
  assert.equal(s.fluidState, 'wet');
  assert.equal(s.lubrication, 1);
});

test('lubrication: no onset without contact or at low intensity', () => {
  const s = state();
  tickTo(s, 'wand', 40, 0); // intensity 0 = no contact
  assert.equal(s.fluidState, 'dry');
  const s2 = state();
  tickTo(s2, 'wand', 40, 0.1); // below the 0.3 effective threshold [PROPOSED]
  assert.equal(s2.fluidState, 'dry');
});

// --- Deep-zone gate: needs high arousal first [MEASURED principle, 0.7 PROPOSED] ---
test('deep zone: refused at low arousal, allowed at high arousal', () => {
  const s = state();
  const refused = bio.tickBio(s, { toyId: 'dildoLarge', zone: 'deep', intensity: 0.9 }, 1);
  assert.equal(refused[0].type, 'deep-refused');
  assert.equal(s.arousal, 0);
  const s2 = state({ arousal: 0.8 });
  const allowed = bio.tickBio(s2, { toyId: 'dildoLarge', zone: 'deep', intensity: 0.9 }, 1);
  assert.ok(!allowed.some((e) => e.type === 'deep-refused'));
  assert.ok(s2.arousal > 0.8);
});

// --- Orgasm: contraction series 0.8 s intervals, 3-15 count, pelvis-first ---
test('orgasm: contraction count within 3-15, first interval 0.8 s', () => {
  for (let i = 0; i < 10; i++) {
    const s = state();
    const events = bio.startOrgasm(s, 0.9);
    const org = events.find((e) => e.type === 'orgasm');
    assert.ok(org.contractions >= 3 && org.contractions <= 15, `count ${org.contractions}`);
    assert.ok(org.delayS >= 2 && org.delayS <= 4, `delay ${org.delayS}`);
    const c = s.contractionSeries;
    assert.equal(c.length, org.contractions);
    assert.ok(Math.abs((c[1].at - c[0].at) - 0.8) < 0.001, 'first interval is 0.8 s');
    assert.equal(c[0].group, 'pelvicFloor', 'pelvis first');
    assert.ok(c[0].strength >= c[c.length - 1].strength, 'strength fades across the series');
  }
});

test('orgasm: mild intensity gives 3-5 contractions, intense gives 8-15', () => {
  for (let i = 0; i < 10; i++) {
    const mild = state();
    bio.startOrgasm(mild, 0.2);
    assert.ok(mild.contractionSeries.length >= 3 && mild.contractionSeries.length <= 5);
    const intense = state();
    bio.startOrgasm(intense, 0.95);
    assert.ok(intense.contractionSeries.length >= 8 && intense.contractionSeries.length <= 15);
  }
});

test('orgasm: arousal drops but not to zero; sensitivity window set', () => {
  const s = state({ arousal: 1 });
  bio.startOrgasm(s, 0.9);
  assert.equal(s.arousal, 0.3);
  assert.equal(s.orgasmCount, 1);
  assert.ok(s.sensitiveUntil > s.clock);
  // Stimulation during the sensitivity window is refused, not arousing.
  const events = bio.tickBio(s, { toyId: 'wand', intensity: 0.9 }, 1);
  assert.equal(events[0].type, 'too-sensitive');
});

// --- Fluids: two separate events, per-character, bladder-gated ---
test('fluids: no ejaculate without the per-character flag', () => {
  const s = state({ ejaculates: false });
  const events = bio.startOrgasm(s, 0.9);
  assert.ok(!events.some((e) => e.type === 'fluid-ejaculate'));
});

test('fluids: ejaculate fires with the flag, volume is the n=1 case value', () => {
  const s = state({ ejaculates: true });
  const events = bio.startOrgasm(s, 0.9);
  const ev = events.find((e) => e.type === 'fluid-ejaculate');
  assert.ok(ev);
  assert.equal(ev.volumeMl, 0.9);
  assert.equal(ev.source, 'prostate/Skene');
});

test('fluids: no squirt without bladder fill, even with the flag', () => {
  const s = state({ squirts: true, bladder: 0.2 });
  const events = bio.startOrgasm(s, 0.9);
  assert.ok(!events.some((e) => e.type === 'fluid-squirt'));
});

test('fluids: squirt fires with flag + full bladder, then bladder empties', () => {
  const s = state({ squirts: true, bladder: 0.9 });
  const events = bio.startOrgasm(s, 0.9);
  const ev = events.find((e) => e.type === 'fluid-squirt');
  assert.ok(ev);
  assert.equal(ev.volumeMl, 121);
  assert.deepEqual(ev.volumeRangeMl, [50, 900]);
  assert.equal(ev.source, 'bladder');
  assert.ok(s.bladder < 0.2);
});

test('fluids: resolution disperses lubrication', () => {
  const s = state({ fluidState: 'resolution', lubrication: 0.5, inOrgasm: true });
  bio.fluidTick(s, 15 * 60, false); // 15 min [MEASURED]
  assert.equal(s.lubrication, 0);
  assert.equal(s.fluidState, 'dry');
});

// --- Vitals: endpoints measured, never above the lab ceiling ---
test('vitals: resting ~70, plateau 100-160, never above 180', () => {
  assert.equal(bio.vitalsForArousal(0).heartRateBpm, 70);
  const mid = bio.vitalsForArousal(0.5);
  assert.ok(mid.heartRateBpm >= 100 && mid.heartRateBpm <= 160);
  const peak = bio.vitalsForArousal(1);
  assert.ok(peak.heartRateBpm <= 180);
  assert.ok(peak.breathsPerMin <= 41);
});

// --- Lust wiring: suggestions only, capped at +6 and stage caps ---
test('lust delta: orgasm suggests at most +6, refused suggests 0', () => {
  assert.equal(bio.lustDeltaForEvent({ type: 'orgasm' }, 0), 3); // Unaware cap is 3
  assert.equal(bio.lustDeltaForEvent({ type: 'orgasm' }, 50), 6); // Awakened cap 6
  assert.equal(bio.lustDeltaForEvent({ type: 'orgasm' }, 90), 6);
  assert.equal(bio.lustDeltaForEvent({ type: 'deep-refused' }, 50), 0);
  assert.equal(bio.lustDeltaForEvent(null, 50), 0);
});

test('lust stages mirror the lust engine thresholds 0/20/40/60/85', () => {
  assert.equal(bio.stageForLust(0), 'Unaware');
  assert.equal(bio.stageForLust(19), 'Unaware');
  assert.equal(bio.stageForLust(20), 'Curious');
  assert.equal(bio.stageForLust(40), 'Awakened');
  assert.equal(bio.stageForLust(60), 'Frenzy');
  assert.equal(bio.stageForLust(85), 'Insatiable');
});

// --- Toy profiles: measured vs proposed is honest ---
test('toy profiles: wand carries measured numbers; shape bonuses are proposed (measured null)', () => {
  assert.deepEqual(bio.TOY_PROFILES.wand.measured.freqHz, [89, 101]);
  assert.equal(bio.TOY_PROFILES.wand.measured.accelMs2, 186);
  assert.equal(bio.TOY_PROFILES.dildoStraight.measured, null);
  assert.equal(bio.TOY_PROFILES.dildoCurved.measured, null);
  assert.equal(bio.TOY_PROFILES.dildoTextured.measured, null);
  assert.equal(bio.TOY_PROFILES.plug.measured, null);
  assert.equal(bio.TOY_PROFILES.suction.measured, null);
  assert.ok(bio.TOY_PROFILES.cucumber.measured.bursts === 24);
});

test('rhythm lookup: measured bands only, null where nothing is measured', () => {
  assert.equal(bio.rhythmForToy('cucumber').videos[0], 'masturhub-109026');
  assert.equal(bio.rhythmForToy('plug').freqHz[0], 1.5);
  assert.equal(bio.rhythmForToy('dildoStraight'), null);
  assert.equal(bio.rhythmForToy('does-not-exist'), null);
});

// --- Belly hook: refuses without a measured threshold, like belly-bulge-hook ---
test('belly hook: threshold owed (null) refuses to fire; measured threshold + displacement fires', () => {
  const hook = bio.createBellyHook();
  assert.equal(hook.threshold, null);
  const refused = bio.handleBellyDisplacement(hook, { displacementM: 0.137, area: 'belly' });
  assert.equal(refused.fired, false);
  assert.equal(refused.reason, 'threshold-owed');
  const hook2 = bio.createBellyHook({ threshold: 0.1, thresholdSource: 'deformation test' });
  const fired = bio.handleBellyDisplacement(hook2, { displacementM: 0.137, area: 'belly' });
  assert.equal(fired.fired, true);
  const below = bio.handleBellyDisplacement(hook2, { displacementM: 0.05, area: 'belly' });
  assert.equal(below.fired, false);
  assert.equal(below.reason, 'below-threshold');
  const wrong = bio.handleBellyDisplacement(hook2, { displacementM: 0.137, area: 'chest' });
  assert.equal(wrong.reason, 'wrong-area');
});

// --- Arousal: builds with stimulation, decays without it ---
test('arousal: builds with contact, decays without', () => {
  const s = state();
  tickTo(s, 'wand', 30);
  assert.ok(s.arousal > 0);
  const before = s.arousal;
  bio.tickBio(s, { toyId: 'wand', intensity: 0 }, 10);
  assert.ok(s.arousal < before);
});
