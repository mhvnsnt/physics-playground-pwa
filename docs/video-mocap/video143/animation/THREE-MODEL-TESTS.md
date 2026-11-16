# Video 143 face clip — three-model individual tests (STATUS: applies done, videos NOT yet rendered)

Source clip: `face_timeline.json` — 457 frames, 30 fps, 15.2333 s.
52 MediaPipe blendshape channels (including `_neutral`, always 0.0),
3-frame median smoothing on every channel, no values invented, no gaps
filled (all 457 frames detected=1). Plus derived 2D iris gaze
(`gaze_dx/dy`, estimates, not eye-tracker data) and eye-open values.
Timeline frame numbers below are the JSON `frame` field (0–456);
scene frames in the applied blends are timeline frame + 1.

## Strongest expression moments (smoothed timeline, re-verified 2026-11-04)

- Wide jaw: jawOpen smoothed max 0.8491 @ frame 366 (scene 367);
  jawOpen > 0.6 ranges: frames 103–129, 137–139, 310–342, 349–373, 395–410.
  (Raw CSV max was 0.8706 @ frame 367 — smoothing lowers the peak slightly.)
- Max pucker: mouthPucker smoothed max 0.9837 @ frame 443 (scene 444);
  > 0.6 ranges: 149–157, 428–456; > 0.9: 430–456 (sustained end pout).
- Brow raise: browInnerUp median 0.9561 (raw), smoothed max 0.9895 @ frame 389;
  brows are raised almost throughout the clip.
- Eye rolls / side glances: eyeLookOutLeft 0.9561 + eyeLookInRight 0.9534
  @ frame 138; eyeLookOutRight 0.7064 + eyeLookInLeft 0.7117 @ frame 240;
  eyeLookDownLeft 0.9051 @ frame 336.
- Smile: mouthSmileLeft max 0.9217 @ frame 175; mouthStretchRight 0.9457 @ frame 206.
- Blinks / sustained closure (eyeBlink > 0.5): left [16–17], [142–148],
  [151–153], [173–197], [199], [202], [204–208], [211–217], [250–252],
  [304–306], [332–342]; right [226–230], [232–247]. Long ranges are
  sustained eye closure/squint, not single blinks.

## TONGUE LIMITATION — stated per video, for all three models

MediaPipe's 52 blendshapes have NO tongue channel, and the subject's
tongue is visibly out in the source video. This timeline sends NO tongue
values to any model. Every one of the three test videos will therefore
have a STILL TONGUE unless a tongue layer is authored separately.
Do not fake tongue motion and do not claim it tracked.
- Adri: tongue morphs exist (`facs_bs_TongueOut` etc.) but receive nothing.
- Kiriko (original): tongue bones tongue01–04 exist but receive no keys.
- Qhala: no tongue keys exist on `qhala_head` at all.

## Per-model applies (all three applied, none yet rendered as video)

### 1. Adri — APPLIED, verified in stills only (video NOT rendered)
- Applied file: `adri/adri_face.blend` (252 MB), frames 1–457, mapped 51/51,
  missing keys []. Source: `~/workspace/bare-base-work/adri/adri_bare.blend`,
  object "Adri Mesh". Drivers removed for mapped keys in the working copy
  only (original untouched) — without this, keyframes were overridden and
  frame 368 looked identical to frame 1.
- Mapping: `adri_mapping.json` — all 51 active channels to Daz FACS keys
  (`facs_bs_*_div2`, `facs_cbs_*_div2`, `facs_BrowDown*`,
  `facs_BrowOuterUp*`); `_div2` keys keyed at min(1.0, 2× value).
- Unmapped: `_neutral` only (no key needed). Tongue: keys exist, no values.
- Stills verified: `adri/test/f0001.png` (neutral, front, bright, close-up)
  and `adri/test2/f0368.png` (jaw-open moment, teeth visible — re-checked
  2026-11-04: mouth open with teeth showing, brow raised). Frame 443
  (max pucker) was requested in the last render pass but did NOT land —
  only f0001 and f0368 exist in `adri/test2/`.
- Video owed: `adri/adri_face_test.mp4` (bright, plain background,
  face close-up, Adri alone).

### 2. Kiriko, ORIGINAL (SultryRenders) — APPLIED VIA BONES, test stills LOST, video NOT rendered
- Applied file: `kiriko/kiriko_face.blend` (28 MB), frames 1–457.
  Source: `~/workspace/bare-base-work/kiriko/kiriko_bare.blend`.
  NOT the curvy version, no substitution.
- Why bones, not shape keys: "Kiriko Mesh" has 415 keys but ZERO `facs_*`
  keys (Daz body/expression morphs, incl. 7 full-face eJCM expressions —
  Afraid, Angry, Flirting, Frown, Shock, Smile, Surprise — not per-channel
  controls). Her face is bone-driven: deform bones carry COPY_TRANSFORMS
  from the separate armature object "Kiriko_RIGIFY".
- Bone mapping (`apply_face_bones.py`, calibrated approximations to be
  judged from test renders, NOT exact retarget values):
  lowerJaw rotation X = −jawOpen×0.7; eye.L/R yaw = (lookOut−lookIn)×0.4
  (sign flipped per side), pitch = (lookUp−lookDown)×0.3; eyelidUpper
  rotation X = blink×0.6, eyelidLower = −blink×0.3; browInner/Mid/Outer
  rotation X = −browUp×0.3/0.2/0.3 + browDown×0.3/0.2/0.3;
  lipCorner.L/R location X = ±pucker×0.012 ∓ smile×0.010, Z = smile×0.008;
  lipUpperMiddle/lipLowerMiddle location Y = −pucker×0.010;
  lipLowerMiddle Z = −jaw×0.010.
- Unmapped / approximate: jawForward/Left/Right, mouthStretch,
  mouthFunnel, mouthPress/Roll/Shrug/Dimple, cheekSquint, noseSneer,
  mouthLeft/Right detail, cheekPuff (no direct cheek bones driven) —
  these have no per-channel bone counterpart and are NOT faked;
  if the bone test reads wrong on any channel, that channel is reported
  as unmapped for Kiriko, not adjusted silently.
- Tongue: tongue01–04 receive NO keys — still by design (see above).
- Test status: a low-memory test render (frames 1, 368, 443, 140) was
  started ~22:15 UTC and its output directory `kiriko/test/` is EMPTY —
  the VM restarted at ~22:28 UTC and that render did not survive.
  Test stills must be re-run before the video, and bone signs checked
  (jaw must OPEN, eyes must look the right way) before committing to
  a full render.
- Video owed: `kiriko/kiriko_face_test.mp4` (bright, plain background,
  face close-up, Kiriko alone).

### 3. Qhala — APPLIED, not yet test-rendered, video NOT rendered
- Applied file: `qhala/qhala_face.blend` (114 MB), frames 1–457, mapped 16/16,
  drivers removed for mapped keys. Source:
  `~/workspace/bare-base-work/qhala/qhala_bare.blend`, object "qhala_head"
  (37 keys).
- Mapping: `qhala_mapping.json` — browInnerUp/browOuterUp → "eyebrow up";
  browDown → "eyebrow down"; eyeBlink → "blink"; eyeWide → "eyes open";
  mouthSmile → "smile"; mouthSmile+jawOpen → "smile open";
  mouthPucker → "pucker"; jawOpen → "lips part"; cheekPuff → "cheeks puff";
  mouthFrown → "frown".
- Unmapped (no key exists on qhala_head): eyeLook in/out/up/down
  (NO eye-gaze keys — Qhala's video will NOT show the eye rolls/glances
  as eye movement; record this plainly on the video, do not fake it with
  head movement), jawForward/Left/Right, mouthStretch, mouthFunnel,
  mouthPress/Roll/Shrug/Dimple, cheekSquint, noseSneer, mouthLeft/Right
  detail, tongue (no tongue keys on qhala_head).
- Video owed: `qhala/qhala_face_test.mp4` (bright, plain background,
  face close-up, Qhala alone).

## What these videos do NOT test

Body, hands, head/neck rotation (clip is face-only, head stays in base
pose), tongue (see above), teeth/tongue-tip/lip-lick detail. No combined
split-screen video is a substitute for the three individual videos;
a comparison still afterwards is optional only.

## Render plan (quiet window — NOT run yet, and why)

As of 2026-11-04 ~22:32 UTC the VM had just restarted (uptime 4 min),
load average ~58, ~335 MiB free RAM, and many competing tracking jobs
running (videos 008, 035, 051, 112, 153, 154, 161, 169, plus a Blender
proof job). Starting Cycles renders in that state would OOM (exit 137,
as before) and compete with other jobs. Do NOT start these renders
until one Blender job can run alone with ≥ ~2 GiB free.

When the window opens, one model at a time, in this order:
1. Kiriko test stills first (sign check): `render_lowmem.py` with
   `--object "Kiriko Mesh" --outdir kiriko/test --frames 1,368,443,140
   --front=-Y --res 384 --samples 24 --denoise`.
   If jaw/eye signs read wrong, flip them in `apply_face_bones.py`
   once and re-test those frames only.
2. Qhala test stills: same script, object "qhala_head", same frames.
3. Adri pucker still (frame 443) to complete her set.
4. Then per model, sampled video frames via `render_lowmem.py` with
   no `--frames` (every 3rd scene frame = 153 frames) or every 6th
   (77 frames) if time is short — document which sampling was used —
   then `ffmpeg -framerate 24 -i f%04d.png -c:v libx264 -pix_fmt yuv420p
   <model>_face_test.mp4`. Bright lighting, plain (white) background,
   and face close-up framing come from `render_lowmem.py` itself
   (single sun + white world, camera at head + front×0.5).
5. Verify each mp4 with ffprobe (frame count, duration) and by viewing
   at least the jaw, pucker, and glance frames before claiming it done.

## Files in this folder

- `face_timeline.json` — the clip (457 frames, 30 fps).
- `build_timeline.py`, `apply_face_timeline.py` (shape keys),
  `apply_face_bones.py` (Kiriko bones), `render_face.py`,
  `render_lowmem.py` (low-memory Cycles render).
- `MAPPING.md` — model-agnostic mapping note.
- `adri_mapping.json`, `qhala_mapping.json` — per-model key maps.
- `adri/adri_face.blend`, `kiriko/kiriko_face.blend`,
  `qhala/qhala_face.blend` — applied working copies (originals untouched).
- This file — three-model test status. Private only, nothing pushed.

## Update 2026-11-04 late — Adri video attempt (no mp4 yet)

- Queued render aborted exit 134 on `libEGL.so.1` (post-restart system wipe).
  Fix proven: local symlink `video-mocap/lib/egl/libEGL.so.1 -> libEGL_mesa.so.0`
  with LD_LIBRARY_PATH — Blender then loads with no EGL abort.
- Test frame 368 then stalled 13+ min in script setup (memory thrash, ~400 MB
  free, competing sibling Blender job) and was killed cleanly; 0 frames.
- Full 153-frame Adri video NOT rendered. Next run needs a quiet window
  (>2 GB free, no competing Blender, EGL symlink) or the Kaggle free-GPU route
  (needs Jay's separate OK before any private blend upload).
- Full detail: `adri/adri_face_test_STATUS.md`. Stills f0001/f0368 still verified.
