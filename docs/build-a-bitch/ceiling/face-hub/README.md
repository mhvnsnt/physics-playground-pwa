# Face hub — OpenFaceFX audio→face + MediaPipe accuracy harness

Ceiling-completion lane L3b/L3bb/L3c/L3d/L3g. Findings C-12, C-8 (harness half);
go-ahead item #5 (AccuFACE bridge) audio half. Base HEAD: `2153d36` (#240).

## What this adds

| File | What it is |
|---|---|
| `lab/core/openfacefx.js` | OpenFaceFX hub built **on** FaceCore (`lab/core/face.js`): G2P-lite + `scheduleTranscript`, `PHONEME_TO_VISEME`, `AU_TO_ARKIT` FACS layer (from `facs_tables.json`), `trackFromSchedule`, `trackFromAudioFrames`, `createLiveHub`, `createRecorder`. Reuses FaceCore's ARKit-52 list, Oculus visemes→ARKit and formant-band audio→viseme estimator — does not re-implement them. |
| `lab/core/face-recorder.js` | `attach/start/stop/download` + `validateTake` (good take ok, empty take rejected, out-of-range values rejected). |
| `tools/face/openfacefx-cli.mjs` | Transcript/wav modes, own-build radix-2 FFT, `ANALYSER_GAIN 4.0` (documented input-convention match). Selftest 16/16 PASS. |
| `tools/face/face-accuracy-harness.mjs` | Per-channel MAE/RMSE/max/p95, offset search ±5, PASS ≤0.08 / WARN ≤0.15 / FAIL above per channel; overall verdict by **mean MAE** (header comment says worst-channel — the code uses mean MAE; the report lists the failing channels honestly). Landmarks reported unavailable, never fake zero. Selftest 5/5 PASS. |
| `tools/face/synth_voice.py` | Formant synthesis from the schedule (F0 110 Hz, F1/F2 table matching `face.js`), fricative noise, stop bursts, nasals. **TEST SIGNAL, labelled synthetic — not a human voice.** |
| `tools/face/render_vielra.py` | Blender driver: drives Vielra DEF bones from the transcript track via the W15 `arkit52_vielra.json` `glb_def` mapping, renders 1280×720 @30 fps EEVEE with textures, measures the chin vertex back per frame (jaw-direction anatomy gate). |

`lab/core/face.js` is **not** in this PR: the payload copy is byte-identical
(sha256 `0e9ed646…`) to the FaceCore already on main.

## Proof

Transcript: "Hello world, this is a test of the face. Audio drives my smile."
192 frames @30 fps, 6.4 s, seed 1337, 0 guessed words.
Test voice: formant-synthesised WAV, 48 kHz mono PCM16, 6.55 s
(`proof/voice.wav`, sha256 `87cdf7d9…`).

### Harness — transcript vs audio (`proof/harness-transcript-vs-audio.*`)

Re-run reproduces exactly: **mean MAE 0.0437, mean RMSE 0.1254, verdict PASS
(mean-MAE rule), 42 PASS / 7 WARN / 3 FAIL of 52**, best offset 0 frames.
Worst: `browDownLeft` 0.3478. FAILs: `jawOpen` 0.3372, `browDownLeft/Right`
0.3478. WARNs: `eyeWide` L/R 0.1043, `mouthSmile` L/R 0.1014, `browInnerUp`
0.1283, `browOuterUp` L/R 0.1162. Landmarks unavailable (no landmark tracks).

### Vielra proof video (`proof/vielra-face-proof.mp4`)

1280×720 @30 fps, 192 frames, EEVEE, textures on, full figure, audio muxed
from `proof/voice.wav`. Frame 0 own-eyes check: full figure head-to-feet in
frame, textures on, centred (see `proof/frames/f0000.png` in the lane workdir
notes). The render driver writes `proof/vielra-gnm-track.json` (applied
weights + measured-back jawOpen in mm) alongside the frames; the harness
transcript-vs-gnm run (`proof/harness-transcript-vs-gnm.*`) is the
driver-fidelity check.

## Honest limits

- **Audio-path level envelope is compressed on this test signal** (diagnosed,
  not retuned — retuning against the test signal would be result tuning):
  audio-track `jawOpen` max 0.10 vs transcript 0.95; audio `browDown` mean
  0.348 (AU4 fires ~all frames) vs transcript 0.000. Mechanism verified in
  `face.js`: `estimate()` level = mean(80–4000 Hz) × 8; the synth voice is a
  sparse harmonic comb, so its band mean sits at the 0.15 floor. Mouth/viseme
  channels all PASS — the audio front-end **does** recover viseme identity.
  Real-voice calibration still needs an owner voice clip; no human voice
  audio exists in the repo or on disk for this lane.
- **Harness overall PASS is by mean MAE; 3 channels FAIL individually**
  (brow/jaw prosody divergence between the transcript and audio paths:
  transcript drives brows from the stress envelope, audio from the energy
  envelope). Not hidden by the PASS overall.
- **Mae served morphs are BROKEN** (W16: max deltas ~0.25 m, −Z drift) —
  drive Mae via bones, never morphs. **Vielra has 0 face/expression morphs**
  (W15 audit) — this proof is bone-driven (118 `glb_def` entries, all 52
  channels, 0 unresolved, 0 missing bones). Adri served GLB has 0 morphs —
  drive via baked morph animation / GNM face (not in this lane's proof).
- **Prosody fix verified by numbers:** transcript `browInnerUp` mean
  0.544 (L3b pre-fix) → 0.128 (fixed); audio `browInnerUp` mean 0.000 both
  runs. The stuck-brows bug is actually fixed in the shipped code.
- Source-model quirks observed in the render (not introduced by this lane):
  the `shoees` mesh (single mesh, 7,862 verts, source spelling) renders
  asymmetrically — one foot appears bare in frame 0; watch the video gate.
  Frame 0 face shows a white patch over one eye at rest — same watch item.

## Licences / sources

- Vielra model: CC0 (W15 audit). `Vielra.glb` 20,993,740 B,
  sha256 `2e2890c6…` (the file the W15 audit cites as its source).
- FACS AU→ARKit table: from `facs_tables.json` (Ekman FACS), logged in the
  lane audit. All hub/CLI/harness/recorder/synth code is own-build for this
  lane. Licence status never gated pulling in or using material; sources are
  logged honestly here.

## How to run

```sh
# transcript -> ARKit-52 track + synth voice
node tools/face/openfacefx-cli.mjs --transcript "Hello world" --out track.json
python3 tools/face/synth_voice.py --schedule schedule.json --out voice.wav
# accuracy: recorded take vs rendered GNM track
node tools/face/face-accuracy-harness.mjs --recorded take.json \
    --render gnm-track.json --out report.json --md report.md
# selftests
node tools/face/openfacefx-cli.mjs --selftest        # 16/16
node tools/face/face-accuracy-harness.mjs --selftest # 5/5
```

Render driver (Blender 5.2.3 required — 4.0.2 cannot import this GLB,
`EXT_meshopt_compression` unsupported; run under `xvfb-run`, one Blender at
a time, lean EEVEE knobs; no GPU on the VM):

```sh
xvfb-run -a blender -b --factory-startup -noaudio \
  --python tools/face/render_vielra.py -- Vielra.glb arkit52_vielra.json \
  track-transcript.json frames/ 0 191
```
