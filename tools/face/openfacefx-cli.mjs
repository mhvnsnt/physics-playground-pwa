#!/usr/bin/env node
/* OpenFaceFX CLI (own-build, MIT) — the Node half of lab/core/openfacefx.js.
 *
 *   node tools/face/openfacefx-cli.mjs --transcript "Hello world" \
 *       [--wav voice.wav] [--fps 30] [--out track.json] [--schedule-out schedule.json]
 *
 * Modes:
 *   transcript-only: schedule from text (G2P-lite + viseme timing) ->
 *     ARKit-52 track. Deterministic; the reference take for the proof.
 *   --wav: decode 16-bit PCM WAV, FFT each frame (radix-2, own-build),
 *     run the same FaceCore formant estimator the browser hub uses, and
 *     blend: transcript owns viseme identity, audio owns level/timing.
 *     Without --transcript, audio-only estimation drives the track.
 *   --selftest: runs the hub's pure functions (schedule, viseme map,
 *     blink determinism, track shape) and exits 0/1. No audio needed.
 *
 * Output is the harness track format:
 *   { meta: {...}, fps, frames: [ { t, weights: { <52 ARKit>: 0..1 } } ] }
 */
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(import.meta.url);
const OpenFaceFX = require('../../lab/core/openfacefx.js');
const FaceCore = require('../../lab/core/face.js');

function parseArgs(argv) {
  const o = { fps: 30, gate: 0.05 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--transcript') o.transcript = argv[++i];
    else if (a === '--wav') o.wav = argv[++i];
    else if (a === '--fps') o.fps = parseFloat(argv[++i]);
    else if (a === '--out') o.out = argv[++i];
    else if (a === '--schedule-out') o.scheduleOut = argv[++i];
    else if (a === '--duration') o.duration = parseFloat(argv[++i]);
    else if (a === '--wpm') o.wpm = parseFloat(argv[++i]);
    else if (a === '--blink-seed') o.blinkSeed = parseInt(argv[++i], 10);
    else if (a === '--selftest') o.selftest = true;
    else if (a === '--help') o.help = true;
  }
  return o;
}

/* --- minimal 16-bit PCM WAV reader (no dependencies) --- */
function readWav(path) {
  const buf = fs.readFileSync(path);
  if (buf.toString('ascii', 0, 4) !== 'RIFF' || buf.toString('ascii', 8, 12) !== 'WAVE') {
    throw new Error('not a RIFF/WAVE file: ' + path);
  }
  let off = 12, fmt = null, dataOff = 0, dataLen = 0;
  while (off + 8 <= buf.length) {
    const id = buf.toString('ascii', off, off + 4);
    const size = buf.readUInt32LE(off + 4);
    if (id === 'fmt ') {
      fmt = { audioFormat: buf.readUInt16LE(off + 8), channels: buf.readUInt16LE(off + 10),
              sampleRate: buf.readUInt32LE(off + 12), bitsPerSample: buf.readUInt16LE(off + 22) };
    } else if (id === 'data') { dataOff = off + 8; dataLen = size; break; }
    off += 8 + size + (size % 2);
  }
  if (!fmt) throw new Error('no fmt chunk in ' + path);
  if (fmt.audioFormat !== 1 || fmt.bitsPerSample !== 16) {
    throw new Error(`unsupported WAV: format ${fmt.audioFormat}, ${fmt.bitsPerSample}-bit (need PCM 16-bit)`);
  }
  const n = Math.floor(dataLen / 2 / fmt.channels);
  const samples = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let c = 0; c < fmt.channels; c++) s += buf.readInt16LE(dataOff + (i * fmt.channels + c) * 2);
    samples[i] = s / fmt.channels / 32768;
  }
  return { sampleRate: fmt.sampleRate, samples };
}

/* --- radix-2 FFT (own-build), returns linear magnitudes --- */
function fftMagnitudes(frame) {
  const n = frame.length;
  const re = new Float64Array(n), im = new Float64Array(n);
  for (let i = 0; i < n; i++) re[i] = frame[i];
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { const t = re[i]; re[i] = re[j]; re[j] = t; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = -2 * Math.PI / len;
    const wr = Math.cos(ang), wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let cwr = 1, cwi = 0;
      for (let k = 0; k < len / 2; k++) {
        const ur = re[i + k], ui = im[i + k];
        const vr = re[i + k + len / 2] * cwr - im[i + k + len / 2] * cwi;
        const vi = re[i + k + len / 2] * cwi + im[i + k + len / 2] * cwr;
        re[i + k] = ur + vr; im[i + k] = ui + vi;
        re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi;
        const nwr = cwr * wr - cwi * wi; cwi = cwr * wi + cwi * wr; cwr = nwr;
      }
    }
  }
  const out = new Float32Array(n / 2);
  for (let i = 0; i < n / 2; i++) out[i] = Math.sqrt(re[i] * re[i] + im[i] * im[i]) / n;
  return out;
}

function audioFramesFromWav(wav, fps) {
  const { sampleRate, samples } = wav;
  const frameLen = 2048;
  const hop = Math.floor(sampleRate / fps);
  const frames = [];
  const win = new Float32Array(frameLen);
  for (let i = 0; i < frameLen; i++) win[i] = 0.54 - 0.46 * Math.cos(2 * Math.PI * i / (frameLen - 1)); // Hamming
  /* ANALYSER_GAIN: input-convention match, not result tuning.
   * FaceCore.estimate was tuned against Web Audio AnalyserNode
   * magnitudes, where a full-scale sine reads ~1.0 linear in its peak
   * bin. This CLI's FFT divides by N (Hamming), so the same sine
   * reads ~0.27. x4 aligns the two conventions (0.27 -> ~1.08);
   * without it the estimator's gate never opens even on loud vowels.
   * The browser path is unaffected (it already receives AnalyserNode
   * magnitudes). Verified by the debug run in the L3b lane notes:
   * pure 800 Hz sine, amp 0.5 -> FFT bin 0.119, AnalyserNode ~0.5. */
  const ANALYSER_GAIN = 4.0;
  const nFrames = Math.floor((samples.length - frameLen) / hop) + 1;
  for (let f = 0; f < nFrames; f++) {
    const start = f * hop;
    const frame = new Float32Array(frameLen);
    for (let i = 0; i < frameLen; i++) frame[i] = (samples[start + i] || 0) * win[i];
    const mags = fftMagnitudes(frame);
    for (let i = 0; i < mags.length; i++) mags[i] *= ANALYSER_GAIN;
    frames.push({ mags, sr: sampleRate });
  }
  return frames;
}

function selftest() {
  const fails = [];
  const ok = (cond, name) => { console.log((cond ? 'PASS' : 'FAIL') + ' ' + name); if (!cond) fails.push(name); };
  ok(OpenFaceFX.faceCoreLoaded, 'FaceCore loads in Node');
  ok(OpenFaceFX.ARKIT52.length === 52, 'ARKit-52 list has 52 channels');
  ok(OpenFaceFX.phonemeToViseme('AA') === 'aa', 'AA -> aa viseme');
  ok(OpenFaceFX.phonemeToViseme('P') === 'PP', 'P -> PP viseme');
  ok(OpenFaceFX.phonemeToViseme('SH') === 'CH', 'SH -> CH viseme');
  const g = OpenFaceFX.g2pWord('hello');
  ok(!g.guessed && g.phonemes.join(' ') === 'HH AH0 L OW0', 'hello in G2P dictionary');
  const gz = OpenFaceFX.g2pWord('zqxj');
  ok(gz.guessed, 'unknown word flagged as guessed');
  const s = OpenFaceFX.scheduleTranscript('Hello world, this is a test.', { wpm: 150 });
  ok(s.events.length > 0 && s.duration > 0, 'schedule has events and duration');
  ok(s.guessedWords.length === 0, 'test sentence has no guessed words: ' + JSON.stringify(s.guessedWords));
  const s2 = OpenFaceFX.scheduleTranscript('Hello world.', { wpm: 150 });
  ok(Math.abs(s.duration - s2.duration) > 0, 'longer transcript -> longer schedule');
  const tr = OpenFaceFX.trackFromSchedule(s, { fps: 30 });
  ok(tr.frames.length === Math.ceil(s.duration * 30), 'track frame count matches duration*fps');
  ok(Object.keys(tr.frames[0].weights).length === 52, 'track frames carry 52 channels');
  const jawMax = Math.max(...tr.frames.map(f => f.weights.jawOpen));
  ok(jawMax > 0.3, 'jawOpen peaks during speech (max ' + jawMax.toFixed(2) + ')');
  const blinkFrames = tr.frames.filter(f => f.weights.eyeBlinkLeft > 0.5).length;
  ok(blinkFrames >= 1, 'AU45 blink scheduler fires (frames ' + blinkFrames + ')');
  const b1 = OpenFaceFX.blinkTimes(10, 42), b2 = OpenFaceFX.blinkTimes(10, 42);
  ok(JSON.stringify(b1) === JSON.stringify(b2), 'blink times deterministic per seed');
  const est = FaceCore.estimate(new Float32Array(1024).fill(0), 16000, 0.05);
  ok(est.viseme === 'sil', 'silence estimates as sil');
  console.log(fails.length ? `\nSELFTEST FAILED: ${fails.length} failure(s)` : '\nSELFTEST OK');
  process.exit(fails.length ? 1 : 0);
}

function main() {
  const o = parseArgs(process.argv.slice(2));
  if (o.help || (!o.transcript && !o.wav && !o.selftest)) {
    console.log('usage: node tools/face/openfacefx-cli.mjs --transcript "..." [--wav voice.wav] [--fps 30] [--out track.json] [--schedule-out schedule.json]\n       node tools/face/openfacefx-cli.mjs --selftest');
    process.exit(o.help ? 0 : 2);
  }
  if (o.selftest) selftest();
  let schedule = null;
  if (o.transcript) {
    schedule = OpenFaceFX.scheduleTranscript(o.transcript, { wpm: o.wpm, duration: o.duration, blinkSeed: o.blinkSeed });
    if (o.scheduleOut) fs.writeFileSync(o.scheduleOut, JSON.stringify(schedule, null, 2));
    console.log(`schedule: ${schedule.events.length} phoneme events, ${schedule.duration.toFixed(2)}s, guessed words: ${JSON.stringify(schedule.guessedWords)}`);
  }
  let track;
  if (o.wav) {
    const wav = readWav(o.wav);
    console.log(`wav: ${wav.sampleRate} Hz, ${(wav.samples.length / wav.sampleRate).toFixed(2)}s`);
    const frames = audioFramesFromWav(wav, o.fps);
    track = OpenFaceFX.trackFromAudioFrames(frames, { fps: o.fps, schedule, gate: o.gate, blinkSeed: o.blinkSeed });
    track.meta.wav = o.wav;
    track.meta.transcript = o.transcript || null;
  } else {
    track = OpenFaceFX.trackFromSchedule(schedule, { fps: o.fps, blinkSeed: o.blinkSeed });
  }
  const out = o.out || 'openfacefx-track.json';
  fs.writeFileSync(out, JSON.stringify(track, null, 2));
  const jawMax = Math.max(...track.frames.map(f => f.weights.jawOpen));
  console.log(`track: ${track.frames.length} frames @ ${track.fps} fps, jawOpen max ${jawMax.toFixed(2)} -> ${out}`);
}
main();
