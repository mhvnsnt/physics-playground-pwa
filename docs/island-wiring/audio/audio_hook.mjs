// audio_hook.mjs — tiny staged playback hook (island game, Group 2 / audio).
// Two things only:
//   1. resolveTrigger(event) — look a game event up in audio_manifest.json and
//      say which slot should play, how, and whether its file actually exists
//      (OWED slots resolve to the SYNTH fallback or to silence-never-a-fake-file).
//   2. Procedural Web Audio beds (own code, no files): a breathing bed whose
//      rate/depth follow the stage breath rates, and an ocean bed (filtered
//      noise) used on the beach until a verified CC0 waves file lands.
// The hook returns *parameters* (node graph description), not sound: the game
// builds the real AudioContext graph from them. That keeps this module testable
// in Node with no audio hardware and no downloaded files.
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HERE = dirname(fileURLToPath(import.meta.url));

// Stage breath rates, shared with the animation stage map (breaths per minute).
export const BREATH_PER_MIN = { Unaware: 14, Curious: 14, Awakened: 18, Frenzy: 24, Insatiable: 27 };

export function loadManifest(path = join(HERE, 'audio_manifest.json')) {
  return JSON.parse(readFileSync(path, 'utf8'));
}
export function slot(manifest, id) {
  return manifest.slots.find((s) => s.id === id) ?? null;
}

// Game event -> audio slot. `event` is { kind, area, stage, surface, ... }.
export function resolveTrigger(event, manifest = loadManifest()) {
  const pick = (id) => {
    const s = slot(manifest, id);
    if (!s) return { ok: false, reason: `no slot ${id}` };
    // An OWED file slot never claims a file: it resolves to its fallback.
    if (s.fileStatus.startsWith('OWED'))
      return { ok: true, slot: id, file: null, status: 'OWED',
               fallback: id === 'beach_waves' ? 'ocean_bed_synth'
                 : id === 'breath_idle' ? 'breath_idle'
                 : null,
               note: 'No verified file staged yet — use the synth fallback or silence, never a fake file.' };
    return { ok: true, slot: id, file: null, status: s.fileStatus, fallback: null };
  };
  switch (event.kind) {
    case 'enter-area':
      if (event.area === 'beach') return pick('beach_waves');
      if (event.area === 'lake') return pick('lake_calm');
      if (event.area === 'forest') return pick('forest_birds');
      if (event.area === 'village') return pick('village_day');
      return { ok: false, reason: `unknown area ${event.area}` };
    case 'night-falls': return pick('night_crickets');
    case 'footstep': return pick(event.surface === 'sand' ? 'footsteps_sand' : 'footsteps_grass');
    case 'ui-tap': return pick('ui_click');
    case 'splash': return pick('splash');
    case 'close-up': return pick('breath_idle');
    case 'dialogue-line': return pick('voice_lines');
    default: return { ok: false, reason: `unknown event kind ${event.kind}` };
  }
}

// Breathing bed, Web Audio parameters. One slow gain LFO ("breath") shapes a
// soft filtered-noise + low sine "chest" tone; inhale = gain up, exhale = down.
// cycleSec = 60 / breaths-per-minute; depth grows with stage (0.15 -> 0.4).
export function breathParams(stage) {
  const bpm = BREATH_PER_MIN[stage];
  if (bpm === undefined) return { ok: false, reason: `unknown stage ${stage}` };
  const cycleSec = 60 / bpm;
  const depth = { Unaware: 0.15, Curious: 0.18, Awakened: 0.25, Frenzy: 0.35, Insatiable: 0.4 }[stage];
  return { ok: true, stage, breathsPerMin: bpm, cycleSec: Math.round(cycleSec * 100) / 100,
    graph: [
      { node: 'noise', type: 'bufferSource', loop: true, filter: { type: 'bandpass', freqHz: 400, q: 0.8 }, gain: 0.05 },
      { node: 'chest', type: 'oscillator', wave: 'sine', freqHz: 70, gain: 0.03 },
      { node: 'breathLfo', type: 'lfo', wave: 'sine', freqHz: Math.round((1 / cycleSec) * 1000) / 1000,
        target: 'master.gain', depth, note: 'inhale = gain up, exhale = gain down' },
      { node: 'master', type: 'gain', gain: 0.2 },
    ] };
}

// Ocean bed, Web Audio parameters: looped brown-noise buffer through a
// lowpass filter whose cutoff slowly sweeps (waves rolling in and out).
export function oceanParams() {
  return { ok: true, graph: [
    { node: 'noise', type: 'bufferSource', loop: true, noise: 'brown' },
    { node: 'swellLfo', type: 'lfo', wave: 'sine', freqHz: 0.08, target: 'lowpass.frequency', depthHz: 250 },
    { node: 'lowpass', type: 'biquad', filter: 'lowpass', freqHz: 500, q: 0.5 },
    { node: 'master', type: 'gain', gain: 0.25 },
  ] };
}
