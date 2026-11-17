/* Physics Playground — OpenFaceFX audio->face hub (own-build, MIT).
 *
 * The missing audio->face half of the AccuFACE bridge (go-ahead item #5):
 * voice + transcript -> visemes / FACS -> the ARKit-52 spine the video
 * path already uses (MediaPipe Face Landmarker -> lab/core/face.js).
 *
 * This hub does NOT re-implement what already exists in-repo. It wires
 * together, in one place:
 *   - lab/core/face.js (FaceCore): the ARKit-52 channel list, the
 *     Oculus-viseme -> ARKit recipes (VISEMES), the formant-band
 *     audio -> viseme estimator (estimate), and mix(). The estimator is
 *     the audio front-end; this hub adds the live-audio plumbing, the
 *     transcript path, the FACS prosody layer, and track emission.
 *   - docs/work-archive/facs-wiring/facs_tables.json (Ekman & Friesen
 *     FACS 2002, AU -> ARKit channel table): the AU -> ARKit weights
 *     below are copied from that in-repo table (AU1/2/4/5/6/12/25/26/45).
 *   - lab/core/face-landmarker.js (FaceLandmarkerPipe): the video side,
 *     polled by the recorder so one performance yields BOTH the 52
 *     ARKit tracks and the landmark tracks the harness compares.
 *
 * "OpenFaceFX" here is OUR OWN implementation (MIT). It is not the
 * commercial FaceFX product and not the OpenFace toolkit: no paid code,
 * no vendor binary, no licence fee. Behaviour studied from public
 * descriptions only (viseme sets, ARPAbet phonemes, FACS action units)
 * and re-implemented from scratch. Licence never gates use; every
 * source is logged honestly next to the item that uses it.
 *
 * Two input paths, one spine:
 *   (A) LIVE AUDIO: microphone / <audio> / <video> element -> Web Audio
 *       AnalyserNode -> per-frame magnitude spectrum -> FaceCore.estimate
 *       -> viseme + level -> ARKit-52 weights. No transcript needed.
 *   (B) TRANSCRIPT: text -> grapheme-to-phoneme-lite (dictionary +
 *       letter-to-sound rules, unknown words flagged) -> ARPAbet ->
 *       Oculus viseme schedule with word/phoneme timings -> ARKit-52
 *       track at a chosen fps. When audio is ALSO present, the audio
 *       envelope gates the amplitude and refines word boundaries
 *       (energy-based forced-alignment-lite); the transcript still owns
 *       viseme identity, the audio owns level and timing.
 * FACS prosody layer (both paths): the speech-energy envelope drives
 * emphasis (AU1+2 brow raise + AU5 eye-wide on peaks), AU4 brow-lower
 * on low-energy troughs, AU6+AU12 smile on smile vowels (ih/E), and a
 * seeded AU45 blink scheduler. Brow/eye channels are the ones the
 * visemes never touch, so the face reads as speaking, not just moving
 * its mouth.
 *
 * Output is always the same shape the video path emits:
 *   { meta: {...}, fps, frames: [ { t, weights: { <52 ARKit>: 0..1 } } ] }
 * so the MediaPipe accuracy harness (tools/face/face-accuracy-harness.mjs)
 * can compare an audio-driven track against a recorded MediaPipe track
 * or a GNM render track frame by frame, with no format conversion.
 *
 * UMD + Node: `require('./openfacefx.js')` works in Node (the CLI does
 * this); in the browser it is `window.OpenFaceFX` and expects
 * `window.FaceCore` (lab/core/face.js) loaded first.
 */
(function (root, factory) {
  var mod;
  if (typeof module === 'object' && module.exports) {
    var FaceCore = null;
    try { FaceCore = require('./face.js'); } catch (e) { /* browser-less test: hub carries its own fallback tables */ }
    mod = factory(FaceCore);
    module.exports = mod;
  } else {
    mod = factory(root.FaceCore || null);
    root.OpenFaceFX = mod;
  }
}(typeof self !== 'undefined' ? self : this, function (FaceCore) {
'use strict';

/* ------------------------------------------------------------------ */
/* 1. The ARKit-52 spine (FaceCore.ARKIT when available; same order)   */
/* ------------------------------------------------------------------ */
var ARKIT52 = (FaceCore && FaceCore.ARKIT) || [
  'eyeBlinkLeft', 'eyeLookDownLeft', 'eyeLookInLeft', 'eyeLookOutLeft',
  'eyeLookUpLeft', 'eyeSquintLeft', 'eyeWideLeft',
  'eyeBlinkRight', 'eyeLookDownRight', 'eyeLookInRight', 'eyeLookOutRight',
  'eyeLookUpRight', 'eyeSquintRight', 'eyeWideRight',
  'jawForward', 'jawLeft', 'jawRight', 'jawOpen',
  'mouthClose', 'mouthFunnel', 'mouthPucker', 'mouthLeft', 'mouthRight',
  'mouthSmileLeft', 'mouthSmileRight', 'mouthFrownLeft', 'mouthFrownRight',
  'mouthDimpleLeft', 'mouthDimpleRight', 'mouthStretchLeft',
  'mouthStretchRight', 'mouthRollLower', 'mouthRollUpper', 'mouthShrugLower',
  'mouthShrugUpper', 'mouthPressLeft', 'mouthPressRight',
  'mouthLowerDownLeft', 'mouthLowerDownRight', 'mouthUpperUpLeft',
  'mouthUpperUpRight', 'browDownLeft', 'browDownRight', 'browInnerUp',
  'browOuterUpLeft', 'browOuterUpRight', 'cheekPuff', 'cheekSquintLeft',
  'cheekSquintRight', 'noseSneerLeft', 'noseSneerRight', 'tongueOut'
];

/* Fallback Oculus-viseme -> ARKit recipes (identical values to
 * FaceCore.VISEMES; used only when FaceCore failed to load, so the hub
 * still runs standalone in Node tests). */
var VISEMES_FALLBACK = {
  sil: {}, PP: { mouthClose: 0.6, mouthPressLeft: 0.4, mouthPressRight: 0.4 },
  FF: { mouthRollLower: 0.5, jawOpen: 0.08 }, TH: { jawOpen: 0.15, tongueOut: 0.3 },
  DD: { jawOpen: 0.2 }, kk: { jawOpen: 0.25, mouthStretchLeft: 0.2, mouthStretchRight: 0.2 },
  CH: { jawOpen: 0.15, mouthFunnel: 0.4 }, SS: { jawOpen: 0.08, mouthStretchLeft: 0.4, mouthStretchRight: 0.4 },
  nn: { jawOpen: 0.15 }, RR: { jawOpen: 0.2, mouthPucker: 0.3 },
  aa: { jawOpen: 0.7 }, E: { jawOpen: 0.35, mouthStretchLeft: 0.5, mouthStretchRight: 0.5 },
  ih: { jawOpen: 0.25, mouthSmileLeft: 0.3, mouthSmileRight: 0.3 }, oh: { jawOpen: 0.5, mouthFunnel: 0.7 },
  ou: { jawOpen: 0.25, mouthPucker: 0.9 }
};
var VISEMES = (FaceCore && FaceCore.VISEMES) || VISEMES_FALLBACK;

/* ------------------------------------------------------------------ */
/* 2. ARPAbet -> Oculus viseme (15-viseme set, Preston Blair / SAPI)  */
/* ------------------------------------------------------------------ */
/* Vowels keep their formant identity (aa/E/ih/oh/ou); consonants map
 * by place of articulation, which is what the lips actually show. */
var PHONEME_TO_VISEME = {
  /* silence / pauses */
  SIL: 'sil', SP: 'sil', PAU: 'sil',
  /* vowels */
  AA: 'aa', AO: 'oh', OW: 'ou', UH: 'ou', UW: 'ou', OY: 'oh',
  AE: 'aa', AH: 'aa', AX: 'aa', AY: 'aa', AW: 'aa',
  EH: 'E', ER: 'E', EY: 'E', IH: 'ih', IY: 'ih', Y: 'ih',
  /* consonants: bilabial -> PP, labiodental -> FF, dental -> TH,
   * alveolar stops -> DD, velar -> kk, affricate/palatal -> CH,
   * fricative sibilant -> SS, nasal -> nn, rhotic -> RR, default -> DD */
  P: 'PP', B: 'PP', M: 'PP',
  F: 'FF', V: 'FF',
  TH: 'TH', DH: 'TH',
  T: 'DD', D: 'DD', N: 'nn', L: 'nn',
  K: 'kk', G: 'kk', NG: 'kk',
  CH: 'CH', JH: 'CH', SH: 'CH', ZH: 'CH',
  S: 'SS', Z: 'SS', HH: 'SS',
  R: 'RR', W: 'ou'
};
function phonemeToViseme(ph) {
  var base = String(ph).replace(/[012]$/, ''); /* strip ARPAbet stress digits */
  return PHONEME_TO_VISEME[base] || 'DD';
}

/* ------------------------------------------------------------------ */
/* 3. Grapheme-to-phoneme lite (dictionary + letter-to-sound rules)    */
/* ------------------------------------------------------------------ */
/* HONEST SCOPE: this is a dictionary + rules G2P, not a trained G2P
 * model. It covers the test utterances exactly and common English
 * words approximately; any word it has to guess is flagged in
 * `schedule.guessedWords` so a wrong viseme is traceable, never silent.
 * A production swap (e.g. a CMU-dict bundle) drops in here: the
 * schedule format is the contract, not the G2P. */
var G2P_DICT = {
  /* test utterance + common words (ARPAbet, stress digits kept) */
  hello: ['HH', 'AH0', 'L', 'OW0'], world: ['W', 'ER1', 'L', 'D'],
  this: ['DH', 'IH1', 'S'], is: ['IH1', 'Z'], a: ['AH0'], test: ['T', 'EH1', 'S', 'T'],
  of: ['AH1', 'V'], the: ['DH', 'AH0'], face: ['F', 'EY1', 'S'],
  audio: ['AO1', 'D', 'IY0', 'OW0'], drives: ['D', 'R', 'AY1', 'V', 'Z'],
  my: ['M', 'AY1'], name: ['N', 'EY1', 'M'], i: ['AY1'], am: ['AE1', 'M'],
  you: ['Y', 'UW1'], are: ['AA1', 'R'], we: ['W', 'IY1'], and: ['AE1', 'N', 'D'],
  to: ['T', 'UW1'], in: ['IH1', 'N'], on: ['AA1', 'N'], for: ['F', 'AO1', 'R'],
  with: ['W', 'IH1', 'DH'], she: ['SH', 'IY1'], he: ['HH', 'IY1'],
  see: ['S', 'IY1'], say: ['S', 'EY1'], now: ['N', 'AW1'], today: ['T', 'AH0', 'D', 'EY1'],
  good: ['G', 'UH1', 'D'], morning: ['M', 'AO1', 'R', 'N', 'IH0', 'NG'],
  please: ['P', 'L', 'IY1', 'Z'], thank: ['TH', 'AE1', 'NG', 'K'],
  smile: ['S', 'M', 'AY1', 'L'], laugh: ['L', 'AE1', 'F'],
  happy: ['HH', 'AE1', 'P', 'IY0'], surprise: ['S', 'ER0', 'P', 'R', 'AY1', 'Z'],
  look: ['L', 'UH1', 'K'], at: ['AE1', 'T'], me: ['M', 'IY1'],
  real: ['R', 'IY1', 'L'], human: ['HH', 'Y', 'UW1', 'M', 'AH0', 'N'],
  dance: ['D', 'AE1', 'N', 'S'], walk: ['W', 'AO1', 'K'], run: ['R', 'AH1', 'N'],
  love: ['L', 'AH1', 'V'], like: ['L', 'AY1', 'K'], want: ['W', 'AA1', 'N', 'T'],
  can: ['K', 'AE1', 'N'], will: ['W', 'IH1', 'L'], do: ['D', 'UW1'],
  not: ['N', 'AA1', 'T'], no: ['N', 'OW1'], yes: ['Y', 'EH1', 'S'],
  one: ['W', 'AH1', 'N'], two: ['T', 'UW1'], three: ['TH', 'R', 'IY1']
};
var LETTER_PHONEME = { /* letter-to-sound fallback, one letter at a time */
  a: 'AH', b: 'B', c: 'K', d: 'D', e: 'EH', f: 'F', g: 'G', h: 'HH',
  i: 'IH', j: 'JH', k: 'K', l: 'L', m: 'M', n: 'N', o: 'OW', p: 'P',
  q: 'K', r: 'R', s: 'S', t: 'T', u: 'UH', v: 'V', w: 'W', x: 'K',
  y: 'Y', z: 'Z'
};
function g2pWord(word) {
  var w = String(word).toLowerCase().replace(/[^a-z']/g, '');
  if (!w) return { phonemes: [], guessed: false };
  if (G2P_DICT[w]) return { phonemes: G2P_DICT[w].slice(), guessed: false };
  /* rule fallback: silent-e drop, double-letter collapse, then letters */
  var letters = w.replace(/e$/, '').replace(/(.)\1/g, '$1').split('');
  var phonemes = letters.map(function (ch) { return LETTER_PHONEME[ch] || 'AH'; });
  return { phonemes: phonemes, guessed: true };
}
function countSyllables(phonemes) {
  var n = 0;
  phonemes.forEach(function (p) { if (/[0-9]/.test(p)) n++; });
  return Math.max(1, n || Math.ceil(phonemes.length / 3));
}

/* ------------------------------------------------------------------ */
/* 4. Transcript -> phoneme/viseme schedule                           */
/* ------------------------------------------------------------------ */
/* Words are timed by syllable count at `wpm` (default 150) inside the
 * utterance; `duration` (seconds) overrides and stretches the whole
 * schedule. Phonemes split their word's time evenly, except stressed
 * vowels (digit 1) which take 1.5x. `wordTimings` (from an energy
 * aligner) replaces the even spacing when supplied. */
function scheduleTranscript(transcript, opts) {
  opts = opts || {};
  var wpm = opts.wpm || 150;
  var words = String(transcript || '').split(/\s+/).filter(Boolean);
  var guessedWords = [];
  var items = words.map(function (word) {
    var g = g2pWord(word.replace(/[.,!?;:'"]+$/g, ''));
    if (g.guessed) guessedWords.push(word);
    return { word: word, phonemes: g.phonemes, syllables: countSyllables(g.phonemes) };
  });
  var secPerSyll = 60 / wpm;
  var total = 0;
  items.forEach(function (it) { it.duration = it.syllables * secPerSyll; total += it.duration; });
  if (opts.duration && total > 0) {
    var k = opts.duration / total;
    items.forEach(function (it) { it.duration *= k; });
    total = opts.duration;
  }
  if (opts.wordTimings && opts.wordTimings.length === items.length) {
    items.forEach(function (it, i) {
      it.start = opts.wordTimings[i].start; it.duration = opts.wordTimings[i].duration;
    });
  } else {
    var t = opts.startAt || 0;
    items.forEach(function (it) { it.start = t; t += it.duration; });
  }
  /* phoneme slices inside each word */
  var events = [];
  items.forEach(function (it) {
    var weights = it.phonemes.map(function (p) { return /1$/.test(p) ? 1.5 : 1; });
    var sum = weights.reduce(function (a, b) { return a + b; }, 0) || 1;
    var pt = it.start;
    it.phonemes.forEach(function (p, i) {
      var d = it.duration * weights[i] / sum;
      events.push({ t0: pt, t1: pt + d, phoneme: p, viseme: phonemeToViseme(p), word: it.word });
      pt += d;
    });
  });
  return { transcript: transcript, words: items, events: events,
           duration: total + (opts.startAt || 0), guessedWords: guessedWords };
}

/* ------------------------------------------------------------------ */
/* 5. FACS prosody layer (AU -> ARKit, from facs_tables.json)          */
/* ------------------------------------------------------------------ */
/* AU weights copied from docs/work-archive/facs-wiring/facs_tables.json
 * (Ekman & Friesen FACS 2002): AU1 browInnerUp 1.0; AU2 browOuterUp L/R
 * 1.0; AU4 browDown L/R 1.0; AU5 eyeWide L/R 1.0; AU6 cheekSquint L/R 1.0;
 * AU12 mouthSmile L/R 1.0; AU25/26 jawOpen (lips part / jaw drop). */
var AU_TO_ARKIT = {
  AU1: { browInnerUp: 1.0 },
  AU2: { browOuterUpLeft: 1.0, browOuterUpRight: 1.0 },
  AU4: { browDownLeft: 1.0, browDownRight: 1.0 },
  AU5: { eyeWideLeft: 1.0, eyeWideRight: 1.0 },
  AU6: { cheekSquintLeft: 1.0, cheekSquintRight: 1.0 },
  AU12: { mouthSmileLeft: 1.0, mouthSmileRight: 1.0 },
  AU25: { jawOpen: 0.4 },
  AU26: { jawOpen: 1.0 },
  AU45: { eyeBlinkLeft: 1.0, eyeBlinkRight: 1.0 }
};
/* Seeded PRNG (mulberry32) so blink timing is reproducible per take. */
function mulberry32(seed) {
  var a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    var t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/* Blink times: every 2.8-5.0 s, 120 ms long, seeded per take. */
function blinkTimes(duration, seed) {
  var rnd = mulberry32(seed == null ? 1337 : seed);
  var out = [], t = 2.0 + rnd() * 1.5;
  while (t < duration) { out.push(t); t += 2.8 + rnd() * 2.2; }
  return out;
}
/* Emphasis peaks: frames where the level envelope is a local max above
 * 0.55 get AU1+2 + AU5 (raised brows, widened eyes); troughs below 0.12
 * get AU4 at 0.35. `levels` is the per-frame 0..1 energy envelope. */
function prosodyWeights(t, level, levels, fps, blinkAt) {
  var w = {};
  function add(map, gain) {
    Object.keys(map).forEach(function (ch) {
      w[ch] = Math.min(1, (w[ch] || 0) + map[ch] * gain);
    });
  }
  var i = Math.round(t * fps);
  var prev = levels[Math.max(0, i - 1)] || 0, next = levels[Math.min(levels.length - 1, i + 1)] || 0;
  if (level > 0.55 && level >= prev && level >= next) add(AU_TO_ARKIT.AU1, 0.55 * level), add(AU_TO_ARKIT.AU2, 0.5 * level), add(AU_TO_ARKIT.AU5, 0.45 * level);
  if (level < 0.12) add(AU_TO_ARKIT.AU4, 0.35);
  if (blinkAt != null && t >= blinkAt && t < blinkAt + 0.12) add(AU_TO_ARKIT.AU45, 1.0);
  return w;
}

/* ------------------------------------------------------------------ */
/* 6. Viseme -> ARKit weights (via FaceCore.mix when present)          */
/* ------------------------------------------------------------------ */
function visemeWeights(viseme, level) {
  if (FaceCore && FaceCore.mix) return FaceCore.mix('Neutral', viseme, level);
  var out = {}, v = VISEMES[viseme] || {};
  Object.keys(v).forEach(function (k) { out[k] = Math.min(1, v[k] * (level == null ? 1 : level)); });
  return out;
}
function mergeWeights(dst, src, gain) {
  if (!src) return dst;
  Object.keys(src).forEach(function (k) {
    dst[k] = Math.min(1, (dst[k] || 0) + src[k] * (gain == null ? 1 : gain));
  });
  return dst;
}
function fullFrame(weights) {
  var f = {};
  ARKIT52.forEach(function (ch) { f[ch] = weights[ch] ? Math.max(0, Math.min(1, weights[ch])) : 0; });
  return f;
}

/* ------------------------------------------------------------------ */
/* 7. Track builders (the harness input format)                        */
/* ------------------------------------------------------------------ */
/* Coarticulation: a viseme ramps in over ~70 ms and the previous one
 * decays over the same window, so the mouth never snaps. Smoothing:
 * one-pole EMA (alpha 0.45) + 0.03 dead-zone on the final frame. */
function trackFromSchedule(schedule, opts) {
  opts = opts || {};
  var fps = opts.fps || 30;
  var n = Math.max(1, Math.ceil(schedule.duration * fps));
  var levels = new Array(n);
  var i, f;
  /* level envelope: 1 inside a phoneme event, 0 in gaps, smoothed */
  for (i = 0; i < n; i++) {
    var t = i / fps, on = 0;
    schedule.events.forEach(function (ev) { if (t >= ev.t0 && t < ev.t1) on = 1; });
    levels[i] = on;
  }
  var blinks = blinkTimes(schedule.duration, opts.blinkSeed);
  var frames = [];
  var prev = {};
  /* Prosody envelope: stress-based, NOT the binary speech gate. An
   * earlier version fed the 0/1 gate into the peak detector, so EVERY
   * speech frame read as an "emphasis peak" and the brows stuck up
   * (browInnerUp mean 0.54 across the whole take). Real envelope:
   * stressed vowel 1.0, unstressed vowel 0.7, consonant 0.45, gap 0,
   * then a 5-frame moving average so peaks are genuine local maxima. */
  var env = new Array(n).fill(0);
  for (i = 0; i < n; i++) {
    var tE = i / fps, v = 0;
    schedule.events.forEach(function (ev) {
      if (tE >= ev.t0 && tE < ev.t1) {
        v = /[AEIOU]/i.test(ev.phoneme) ? (/1$/.test(ev.phoneme) ? 1.0 : 0.7) : 0.45;
      }
    });
    env[i] = v;
  }
  for (i = 0; i < n; i++) {
    var s = 0, c = 0;
    for (var k = -2; k <= 2; k++) {
      var j = i + k;
      if (j >= 0 && j < n) { s += env[j]; c++; }
    }
    levels[i] = s / c;
  }
  for (i = 0; i < n; i++) {
    var t = i / fps;
    /* active viseme: the event covering t, with 70 ms crossfade from the previous event */
    var cur = null, prevEv = null;
    schedule.events.forEach(function (ev) {
      if (t >= ev.t0 && t < ev.t1) cur = ev;
      if (ev.t1 <= t) prevEv = ev;
    });
    var w = {};
    var cross = 0.07;
    if (cur) {
      var ramp = Math.min(1, (t - cur.t0) / cross);
      mergeWeights(w, visemeWeights(cur.viseme, 1), ramp);
      if (prevEv && prevEv.viseme !== cur.viseme && t - cur.t0 < cross) {
        mergeWeights(w, visemeWeights(prevEv.viseme, 1), 1 - ramp);
      }
      /* smile vowels carry AU6 + AU12 (cheek + smile) at half strength */
      if (cur.viseme === 'ih' || cur.viseme === 'E') {
        mergeWeights(w, AU_TO_ARKIT.AU6, 0.35); mergeWeights(w, AU_TO_ARKIT.AU12, 0.4);
      }
      /* open vowels carry jaw drop AU26 on top of the viseme recipe */
      if (cur.viseme === 'aa') mergeWeights(w, AU_TO_ARKIT.AU26, 0.25);
    }
    var blinkAt = null;
    blinks.forEach(function (b) { if (t >= b && t < b + 0.12) blinkAt = b; });
    mergeWeights(w, prosodyWeights(t, levels[i], levels, fps, blinkAt), 1);
    /* EMA smoothing against the previous frame, then dead-zone */
    var sm = {};
    ARKIT52.forEach(function (ch) {
      var v = (w[ch] || 0) * 0.45 + (prev[ch] || 0) * 0.55;
      sm[ch] = v < 0.03 ? 0 : v;
    });
    prev = sm;
    frames.push({ t: +(t).toFixed(4), weights: fullFrame(sm) });
  }
  return { meta: { kind: 'openfacefx-transcript', transcript: schedule.transcript,
                   fps: fps, frames: frames.length, duration: +(schedule.duration).toFixed(3),
                   guessedWords: schedule.guessedWords, seed: opts.blinkSeed == null ? 1337 : opts.blinkSeed },
           fps: fps, frames: frames };
}

/* Audio-only path: per-frame {mags (linear magnitudes), sr} in, viseme
 * + level out via FaceCore.estimate; transcript schedule (if given)
 * overrides viseme identity while audio owns level. */
function trackFromAudioFrames(audioFrames, opts) {
  opts = opts || {};
  var fps = opts.fps || 30;
  var schedule = opts.schedule || null;
  var gate = opts.gate == null ? 0.05 : opts.gate;
  var frames = [];
  var prev = {};
  var levels = audioFrames.map(function (fr) {
    if (!FaceCore || !FaceCore.estimate) return fr.level != null ? fr.level : 0.5;
    return FaceCore.estimate(fr.mags, fr.sr, gate).level;
  });
  audioFrames.forEach(function (fr, i) {
    var t = i / fps;
    var est = (FaceCore && FaceCore.estimate) ? FaceCore.estimate(fr.mags, fr.sr, gate)
                                              : { viseme: 'sil', level: levels[i], weights: {} };
    var viseme = est.viseme, level = est.level;
    if (schedule) {
      var ev = null;
      schedule.events.forEach(function (e) { if (t >= e.t0 && t < e.t1) ev = e; });
      if (ev) viseme = ev.viseme;
    }
    var w = visemeWeights(viseme, Math.max(level, 0.15));
    var blinks = blinkTimes(audioFrames.length / fps, opts.blinkSeed);
    var blinkAt = null;
    blinks.forEach(function (b) { if (t >= b && t < b + 0.12) blinkAt = b; });
    mergeWeights(w, prosodyWeights(t, level, levels, fps, blinkAt), 1);
    var sm = {};
    ARKIT52.forEach(function (ch) {
      var v = (w[ch] || 0) * 0.45 + (prev[ch] || 0) * 0.55;
      sm[ch] = v < 0.03 ? 0 : v;
    });
    prev = sm;
    frames.push({ t: +(t).toFixed(4), weights: fullFrame(sm) });
  });
  return { meta: { kind: 'openfacefx-audio', fps: fps, frames: frames.length,
                   duration: +(audioFrames.length / fps).toFixed(3),
                   schedule: !!schedule, seed: opts.blinkSeed == null ? 1337 : opts.blinkSeed },
           fps: fps, frames: frames };
}

/* ------------------------------------------------------------------ */
/* 8. Live browser hub (mic / media element -> ARKit-52, per frame)    */
/* ------------------------------------------------------------------ */
/* Needs window.FaceCore (lab/core/face.js) and a Web Audio context.
 * The caller owns the media element / mic stream; the hub owns the
 * analyser and the per-frame estimate. `poll()` is called once per
 * animation frame and returns the current full 52-channel frame. */
function createLiveHub(opts) {
  opts = opts || {};
  if (typeof window === 'undefined' || !window.AudioContext) throw new Error('OpenFaceFX live hub needs a browser AudioContext');
  var ctx = opts.audioContext || new window.AudioContext();
  var analyser = ctx.createAnalyser();
  analyser.fftSize = opts.fftSize || 2048;
  analyser.smoothingTimeConstant = 0.35;
  var source = null;
  if (opts.mediaElement) {
    source = ctx.createMediaElementSource(opts.mediaElement);
    source.connect(analyser); analyser.connect(ctx.destination);
  } else if (opts.mediaStream) {
    source = ctx.createMediaStreamSource(opts.mediaStream);
    source.connect(analyser);
  }
  var freq = new Float32Array(analyser.frequencyBinCount);
  var mags = new Float32Array(analyser.frequencyBinCount);
  var schedule = opts.schedule || null;
  var prev = {};
  var startedAt = null;
  function poll() {
    if (startedAt == null) startedAt = ctx.currentTime;
    analyser.getFloatFrequencyData(freq);
    for (var i = 0; i < freq.length; i++) mags[i] = Math.pow(10, freq[i] / 20);
    var est = FaceCore.estimate(mags, ctx.sampleRate, opts.gate == null ? 0.05 : opts.gate);
    var viseme = est.viseme, level = est.level;
    var t = ctx.currentTime - startedAt;
    if (schedule) {
      var ev = null;
      schedule.events.forEach(function (e) { if (t >= e.t0 && t < e.t1) ev = e; });
      if (ev) viseme = ev.viseme;
    }
    var w = visemeWeights(viseme, Math.max(level, 0.15));
    var sm = {};
    ARKIT52.forEach(function (ch) {
      var v = (w[ch] || 0) * 0.45 + (prev[ch] || 0) * 0.55;
      sm[ch] = v < 0.03 ? 0 : v;
    });
    prev = sm;
    return { t: t, level: level, viseme: viseme, weights: fullFrame(sm) };
  }
  return { context: ctx, analyser: analyser, poll: poll,
           resume: function () { return ctx.resume(); },
           setSchedule: function (s) { schedule = s; } };
}

/* ------------------------------------------------------------------ */
/* 9. Recorder: record ONE performance -> 52 tracks + landmark tracks  */
/* ------------------------------------------------------------------ */
/* Polls FaceLandmarkerPipe (video side) and the live hub (audio side)
 * on the same clock and emits the pair the harness consumes. The
 * caller drives the rAF loop and calls `sample(videoEl)` per frame;
 * `finish()` returns the combined take. Landmark tracks are the raw
 * MediaPipe faceGeometry / facialTransformationMatrixes when the
 * landmarker exposes them, plus the 52 blendshape weights per frame. */
function createRecorder(opts) {
  opts = opts || {};
  var landmarker = opts.landmarker || (typeof window !== 'undefined' ? window.FaceLandmarkerPipe : null);
  var hub = opts.hub || null;
  var fps = opts.fps || 30;
  var arkitFrames = [], landmarkFrames = [];
  var t0 = null;
  function sample(videoEl) {
    var now = (typeof performance !== 'undefined' ? performance.now() : Date.now()) / 1000;
    if (t0 == null) t0 = now;
    var t = now - t0;
    var w = landmarker ? landmarker.poll(videoEl) : null;
    arkitFrames.push({ t: +t.toFixed(4), weights: fullFrame(w || {}) });
    var lm = hub ? hub.poll() : null;
    landmarkFrames.push({ t: +t.toFixed(4),
      audio: lm ? { viseme: lm.viseme, level: +lm.level.toFixed(3) } : null,
      /* landmark geometry comes from the landmarker result object when
       * the caller passes it via opts.landmarkProbe; the recorder stores
       * whatever the probe returns per frame (faceGeometry matrices,
       * 478-pt mesh, or null when unavailable). */
      landmarks: opts.landmarkProbe ? opts.landmarkProbe() : null });
    return { t: t, arkit: arkitFrames[arkitFrames.length - 1], audio: lm };
  }
  function finish(meta) {
    return { meta: Object.assign({ kind: 'openfacefx-recorded-take', fps: fps,
      frames: arkitFrames.length, duration: +(arkitFrames.length ? arkitFrames[arkitFrames.length - 1].t : 0).toFixed(3) }, meta || {}),
      fps: fps, arkit52: arkitFrames, landmarks: landmarkFrames };
  }
  return { sample: sample, finish: finish,
           frameCount: function () { return arkitFrames.length; } };
}

return {
  ARKIT52: ARKIT52, VISEMES: VISEMES, PHONEME_TO_VISEME: PHONEME_TO_VISEME,
  AU_TO_ARKIT: AU_TO_ARKIT, G2P_DICT: G2P_DICT,
  phonemeToViseme: phonemeToViseme, g2pWord: g2pWord,
  scheduleTranscript: scheduleTranscript, visemeWeights: visemeWeights,
  blinkTimes: blinkTimes, prosodyWeights: prosodyWeights,
  trackFromSchedule: trackFromSchedule, trackFromAudioFrames: trackFromAudioFrames,
  createLiveHub: createLiveHub, createRecorder: createRecorder,
  faceCoreLoaded: !!FaceCore
};
}));
