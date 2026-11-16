# Video 143 face clip — model-agnostic mapping note

Source: `face_timeline.json` — 457 frames, 30 fps, 15.23 s, 52 MediaPipe
blendshape channels (including `_neutral`, always 0.0) + derived 2D iris gaze
(`gaze_dx/dy`, estimates, not eye-tracker data) + eye-open values.
Smoothing: 3-frame median filter on every channel (see `build_timeline.py`);
no values invented, no gaps filled (all 457 frames detected).

## Standard face controls and how they map

| MediaPipe channel | Standard control | Notes |
|---|---|---|
| jawOpen, jawForward, jawLeft, jawRight | Jaw open / thrust / shift | jawOpen is the headline channel (max 0.8706 @ frame 367) |
| mouthPucker, mouthFunnel | Lip pucker | pucker max 0.9842 @ frame 442, sustained 430–456 |
| mouthStretchLeft/Right | Lip stretch (wide mouth) | stretch right max 0.9516 @ frame 206 |
| mouthSmileLeft/Right, mouthFrownLeft/Right | Smile / frown | smile peaks ~0.94 @ frame 174 |
| mouthClose, mouthPress, mouthRoll, mouthShrug, mouthDimple, mouthLeft/Right, mouthUpperUp, mouthLowerDown | Lip detail | map where the model has them; otherwise unmapped |
| browInnerUp, browOuterUpLeft/Right, browDownLeft/Right | Brow raise / lower | browInnerUp median 0.9561 — brows are raised almost throughout |
| eyeBlinkLeft/Right | Blink / lid close | see blink episodes in the JSON; long ranges are sustained closure, not single blinks |
| eyeLookIn/Out/Up/DownLeft/Right, eyeSquint, eyeWide | Eye gaze / squint / wide | gaze_dx/dy in the JSON are the 2D iris estimates; eyeLook channels are the blendshape equivalents |
| cheekPuff, cheekSquintLeft/Right | Cheek puff / squint | |
| noseSneerLeft/Right | Nose sneer | |
| _neutral | Neutral | always 0.0 in this clip |

## Channels with NO counterpart in MediaPipe's set

- **TONGUE — no channel at all.** MediaPipe's 52 blendshapes contain no tongue
  control, and the subject's tongue is visibly out in the source video.
  **Any test on a model will have a still tongue unless a tongue layer is
  authored separately. Do not fake tongue motion and do not claim it tracked.**
  (Adri's own rig does carry tongue morphs — `facs_bs_TongueOut` etc. — but
  this timeline sends them nothing, so they stay at 0.)
- **Teeth / tongue tip / lip-lick detail** — likewise absent from the set.
- **Head rotation / neck** — the clip is face-only; head pose is not tracked
  here, so the test model's head stays in its base pose.

## Per-model mapping (measured from the files, 2026-11-04)

### Adri — DIRECT, near-complete (shape keys, `adri_bare.blend`, object "Adri Mesh")
Adri carries Daz FACS keys whose names match MediaPipe channels:
`facs_bs_<Channel>_div2` (most channels), `facs_cbs_<Channel>_div2`
(blink, look-up/down, eyes-wide, jaw), `facs_BrowDownLeft/Right`,
`facs_BrowOuterUpLeft/Right`, `facs_bs_BrowInnerUpLeft/Right_div2`.
Mapping used: strip the `facs_`/`facs_bs_`/`facs_cbs_` prefix and `_div2`
suffix, match channel name. `_div2` keys are half-strength morphs, so they
are keyed at min(1.0, 2× value) — documented amplitude compensation, not
invented motion. Unmapped: `_neutral` (no key needed), eyeLook channels
beyond the cbs set are covered by the cbs look keys; tongue keys exist
but receive no values (see tongue note above).

### Qhala — PARTIAL (shape keys, `qhala_bare.blend`, object "qhala_head")
Plain-name keys only (37). Mapping used:
browInnerUp/browOuterUp → "eyebrow up"; browDown → "eyebrow down";
eyeBlink → "blink"; eyeWide → "eyes open"; mouthSmile → "smile";
mouthSmile+jawOpen → "smile open"; mouthPucker → "pucker";
jawOpen → "lips part"; cheekPuff → "cheeks puff";
mouthFrown → "frown". Unmapped (no key exists): eyeLook in/out/up/down
(no eye-gaze keys on the head object), jawForward/Left/Right,
mouthStretch, mouthFunnel, mouthPress/Roll/Shrug/Dimple, cheekSquint,
noseSneer, mouthLeft/Right detail, tongue (no tongue keys on qhala_head).

### Kiriko (original) — BONE-DRIVEN, partial (see test notes)
Kiriko's bare file carries NO `facs_*` shape keys on "Kiriko Mesh"
(415 keys are Daz body/expression morphs, incl. 7 full-face eJCM
expressions — Afraid, Angry, Flirting, Frown, Shock, Smile, Surprise —
not per-channel controls). Her face is driven by Genesis face bones
(lowerJaw, brow inner/mid/outer, eyelid upper/lower sets, lip bones,
lEye/rEye). Bone mapping is approximate by nature: jawOpen drives
lowerJaw rotation, eyeLook drives eye-bone rotation, eyeBlink drives
eyelid bones, brow channels drive brow bones, mouthPucker drives lip
bones — with calibrated amplitudes that must be judged from the test
video, not claimed as exact. Full per-bone table is in the Kiriko test
notes below. If the bone test reads wrong, Kiriko is reported as
unmapped for those channels, not faked.
