#!/usr/bin/env python3
"""Formant-synthesis test voice for the OpenFaceFX hub (own-build, MIT).

Reads a phoneme schedule emitted by tools/face/openfacefx-cli.mjs
(--schedule-out schedule.json) and renders a 16-bit PCM WAV whose
spectrum carries the same viseme sequence the hub scheduled.

This is a TEST SIGNAL, not a human voice and not a TTS voice: each
vowel event is a glottal pulse train (F0 110 Hz + harmonics) shaped by
the vowel's F1/F2 formants (the same formant table lab/core/face.js
uses: aa [800,1200], E [500,1900], ih [300,2300], oh [500,850],
ou [320,800]); fricatives are band-limited noise; stops are a short
silence + burst; nasals are low, quiet formants. No speech model, no
recorded voice, no external service. The point of the signal is that
the hub's audio path (FaceCore.estimate on the real spectrum) can be
checked against the transcript path on identical timing: if the two
paths agree on viseme identity, the audio front-end works.

Usage:
  python3 tools/face/synth_voice.py schedule.json voice.wav [--sr 16000]
"""
import argparse, json, math, struct, sys
import numpy as np

FORMANTS = {'aa': (800, 1200), 'E': (500, 1900), 'ih': (300, 2300),
            'oh': (500, 850), 'ou': (320, 800)}
# viseme -> (kind, params): vowel formants, fricative centre freq, or stop/nasal
VISEME_SOUND = {
    'sil': ('sil', 0.0), 'PP': ('stop', None), 'FF': ('fric', 4000),
    'TH': ('fric', 2500), 'DD': ('stop', None), 'kk': ('stop', None),
    'CH': ('fric', 3000), 'SS': ('fric', 5500), 'nn': ('nasal', None),
    'RR': ('vowel', (400, 900)), 'aa': ('vowel', FORMANTS['aa']),
    'E': ('vowel', FORMANTS['E']), 'ih': ('vowel', FORMANTS['ih']),
    'oh': ('vowel', FORMANTS['oh']), 'ou': ('vowel', FORMANTS['ou']),
}


def synth(schedule, sr=16000, f0=110.0):
    dur = schedule['duration'] + 0.15
    n = int(dur * sr)
    out = np.zeros(n, dtype=np.float64)
    rng = np.random.default_rng(20261117)
    for ev in schedule['events']:
        t0, t1 = ev['t0'], ev['t1']
        i0, i1 = int(t0 * sr), min(n, int(t1 * sr))
        if i1 <= i0:
            continue
        kind, param = VISEME_SOUND.get(ev['viseme'], ('vowel', FORMANTS['aa']))
        seg = np.zeros(i1 - i0)
        t = np.arange(i1 - i0) / sr
        # 10 ms raised-cosine ramps so events join without clicks
        ramp = min(len(seg), int(0.01 * sr))
        env = np.ones(len(seg))
        if ramp > 1:
            env[:ramp] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ramp) / ramp)
            env[-ramp:] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(ramp, 0, -1) / ramp)
        if kind == 'vowel':
            f1, f2 = param
            # glottal pulse train: harmonic series at f0, decaying 1/k,
            # up to 4 kHz so the 80-4000 Hz band the estimator reads is
            # filled the way real voiced speech fills it (a sparse
            # 12-harmonic train leaves the band mean below the gate).
            # Formants are ADDITIVE (strong F1/F2 peaks, the vowel's
            # identity) — an earlier multiplicative-AM version buried
            # them in sidebands and the estimator saw no vowel at all.
            pulse = np.zeros(len(seg))
            for k in range(1, int(4000 // f0) + 1):
                pulse += (1.0 / k) * np.sin(2 * np.pi * f0 * k * t)
            form = (0.9 * np.sin(2 * np.pi * f1 * t)
                    + 0.6 * np.sin(2 * np.pi * f2 * t)
                    + 0.3 * np.sin(2 * np.pi * 2500 * t))
            breath = rng.standard_normal(len(seg)) * 0.05
            seg = 0.35 * pulse + 0.55 * form + breath
        elif kind == 'fric':
            noise = rng.standard_normal(len(seg))
            # crude bandpass around centre: difference of moving averages
            w = max(1, int(sr / (param * 2)))
            k = np.ones(w) / w
            smooth = np.convolve(noise, k, mode='same')
            seg = 0.35 * (noise - smooth)
        elif kind == 'nasal':
            seg = 0.25 * np.sin(2 * np.pi * 250 * t) + 0.12 * np.sin(2 * np.pi * 1000 * t)
        elif kind == 'stop':
            # 60% silence, then a 15 ms burst at the release
            burst = np.zeros(len(seg))
            b0 = int(len(seg) * 0.6)
            blen = min(len(seg) - b0, int(0.015 * sr))
            if blen > 0:
                burst[b0:b0 + blen] = rng.standard_normal(blen) * 0.6
            seg = burst
        else:
            seg = np.zeros(len(seg))
        out[i0:i1] += seg * env
    # normalise to -3 dBFS peak, write PCM16
    peak = np.max(np.abs(out))
    if peak > 0:
        out = out / peak * 0.7
    return (out * 32767).astype(np.int16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('schedule')
    ap.add_argument('wav')
    ap.add_argument('--sr', type=int, default=48000)  # browser sample rate: the hub's estimator is tuned at 48 kHz
    args = ap.parse_args()
    schedule = json.load(open(args.schedule))
    pcm = synth(schedule, args.sr)
    n = len(pcm)
    with open(args.wav, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + n * 2) + b'WAVE')
        f.write(b'fmt ' + struct.pack('<IHHIIHH', 16, 1, 1, args.sr, args.sr * 2, 2, 16))
        f.write(b'data' + struct.pack('<I', n * 2))
        f.write(pcm.tobytes())
    print(f"wrote {args.wav}: {n} samples @ {args.sr} Hz = {n / args.sr:.2f}s, "
          f"{schedule['events'].__len__()} phoneme events, peak {np.max(np.abs(pcm))}")


if __name__ == '__main__':
    main()
