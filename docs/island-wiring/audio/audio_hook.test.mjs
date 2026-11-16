// Tests for audio_hook.mjs — run: node --test audio_hook.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { loadManifest, slot, resolveTrigger, breathParams, oceanParams } from './audio_hook.mjs';

test('manifest: 12 slots, no file claimed that we do not have', () => {
  const m = loadManifest();
  assert.equal(m.slots.length, 12);
  const owed = m.slots.filter((s) => s.fileStatus.startsWith('OWED'));
  const wired = m.slots.filter((s) => s.fileStatus.startsWith('WIRED'));
  assert.equal(owed.length, 10);
  assert.equal(wired.length, 2); // breath_idle + ocean_bed_synth (procedural)
  // Every slot names its licence; BBC RemArc is never a shipped file.
  for (const s of m.slots) assert.ok(s.licence, `${s.id} has no licence`);
  assert.ok(!m.slots.some((s) => /BBC/.test(s.licence) && s.fileStatus.startsWith('WIRED')));
});

test('resolveTrigger: areas resolve to beds; OWED files fall back, never fake', () => {
  const beach = resolveTrigger({ kind: 'enter-area', area: 'beach' });
  assert.equal(beach.ok, true);
  assert.equal(beach.slot, 'beach_waves');
  assert.equal(beach.file, null); // no file staged
  assert.equal(beach.fallback, 'ocean_bed_synth');
  assert.equal(resolveTrigger({ kind: 'enter-area', area: 'lake' }).slot, 'lake_calm');
  assert.equal(resolveTrigger({ kind: 'enter-area', area: 'forest' }).slot, 'forest_birds');
  assert.equal(resolveTrigger({ kind: 'enter-area', area: 'village' }).slot, 'village_day');
  assert.equal(resolveTrigger({ kind: 'night-falls' }).slot, 'night_crickets');
  assert.equal(resolveTrigger({ kind: 'footstep', surface: 'sand' }).slot, 'footsteps_sand');
  assert.equal(resolveTrigger({ kind: 'footstep', surface: 'grass' }).slot, 'footsteps_grass');
  assert.equal(resolveTrigger({ kind: 'ui-tap' }).slot, 'ui_click');
  assert.equal(resolveTrigger({ kind: 'splash' }).slot, 'splash');
  assert.equal(resolveTrigger({ kind: 'close-up' }).slot, 'breath_idle');
  assert.equal(resolveTrigger({ kind: 'dialogue-line' }).slot, 'voice_lines');
  assert.equal(resolveTrigger({ kind: 'enter-area', area: 'moon' }).ok, false);
  assert.equal(resolveTrigger({ kind: 'teleport' }).ok, false);
});

test('breathParams: rate rises with stage; cycle matches breaths-per-minute', () => {
  const u = breathParams('Unaware');
  const i = breathParams('Insatiable');
  assert.equal(u.ok, true);
  assert.equal(u.breathsPerMin, 14);
  assert.equal(i.breathsPerMin, 27);
  assert.ok(i.cycleSec < u.cycleSec); // faster breathing = shorter cycle
  assert.ok(Math.abs(u.cycleSec - 60 / 14) < 0.01);
  // Depth grows with stage (quieter at Unaware, fuller at Insatiable).
  const uDepth = u.graph.find((n) => n.node === 'breathLfo').depth;
  const iDepth = i.graph.find((n) => n.node === 'breathLfo').depth;
  assert.ok(iDepth > uDepth);
  assert.equal(breathParams('Asleep').ok, false);
});

test('oceanParams: brown-noise bed with a slow swell LFO', () => {
  const o = oceanParams();
  assert.equal(o.ok, true);
  const noise = o.graph.find((n) => n.node === 'noise');
  assert.equal(noise.noise, 'brown');
  const lfo = o.graph.find((n) => n.node === 'swellLfo');
  assert.ok(lfo.freqHz > 0 && lfo.freqHz < 0.2); // slow swell, ~12 s period
});
