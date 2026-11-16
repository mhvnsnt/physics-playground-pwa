# FULL-BODY LIFE DIAGNOSIS — Pond W1 hip-thrust clip (video 471, frames 1868–2103)

Date: 2026-11-08. Clip: 236 frames @ 30 fps = 7.87 s. Source: `~/workspace/video-mocap/video471/v471.mp4`
(720×1280, 30 fps, 3,621 frames). Render: v7 smooth bake
`~/workspace/models-do-top15/out/v471-pond-v7smooth.blend` (NOT opened — Blender lock contested),
viewed as `v471-pond-thrusts-smooth-roll.mp4` (side view) and
`v471-pond-thrusts-smooth-roll-feetend.mp4` / `frames-w1-feetend-zoom/` (feet-end view, 50% zoom),
both 540×960, 236 frames.

Method: every number below is measured from a real file named next to it. No Blender was run.
Render pixel numbers come from silhouette segmentation of the uniform-grey renders
(threshold |pixel − 191| > 28) and from direct viewing of the frames listed. Source numbers come
from the tracking CSVs in `~/workspace/video-mocap/video471/`. Where a file has no data for an
item, that is stated as a blocker — no number was invented.

## Files verified on disk

| File | Status |
|---|---|
| `video-mocap/video471/v471.mp4` | PRESENT, 29 MB, 720×1280, 30 fps, 3,621 frames |
| `video-mocap/video471/v471_pose.csv` | PRESENT, 3.3 MB, pose detected 236/236 frames in W1 |
| `video-mocap/video471/v471_hands.csv` | PRESENT — hands detected 99/236 frames in W1 |
| `video-mocap/video471/v471_face_blendshapes.csv` + `v471_eyes_lips.csv` | PRESENT — face detected 5/236 frames in W1 |
| `video-mocap/video471/v471_body_params.csv` + `v471_body_regions.csv` | PRESENT — but see blockers: `breast_cy`/`chest_cy` are constant 0.5 placeholders, buttock + mons columns are entirely blank |
| `pond-boots-work/w1-smoothing/frames-w1-feetend-zoom/` | PRESENT, 236 PNGs, frame_1868.png … frame_2103.png, 540×960 |
| `pond-boots-work/w1-smoothing/ground-471.json` | PRESENT (step top, floor, contact — cited §7) |
| `pond-boots-work/w1-smoothing/FEETEND-ZOOM-REPORT.md`, `FOOT-GROUND-SYSTEM.md`, `333-EVEN-BETTER-REPORT.md` | PRESENT — used as design, not re-measured; 333's elbow numbers are NOT copied (333 is standing, W1 is lying) |
| `models-do-top15/out/v471-pond-v7smooth.blend` + `.json` | PRESENT (17 MB) — NOT opened; the `.json` was read |
| `shape-key-survey/SHAPE-KEY-SURVEY-2026-11-08.md` + `face_lists.txt` | PRESENT — Pond's 53 keys listed verbatim in §5 |
| `pond-boots-work/w1-smoothing/v471-pond-w1v7-frames/` (side-view render frames, named in the task) | **MISSING — does not exist.** Substituted: all 236 frames extracted from `models-do-top15/out/v471-pond-thrusts-smooth-roll.mp4` (same 236 frames, 540×960, 30 fps) to `/tmp/diag471/side/f0001.png … f0236.png` |
| `pond-boots-work/w1-smoothing/frames-w1-feetend/` | EXISTS but holds only 2 files (`frame_1985.png`, `frame_1985_zoom.png`) — not a frame set |

## What W1 actually is (source, f1868–2103)

Not a plain hip thrust. It is a **single-leg hip thrust with a sit-up between reps**:
4 thrust tops at f1895, f1945, f1998, f2046 and 5 bottoms at f1870, f1925, f1976, f2027, f2078
(hip_cy peaks, `v471_pose.csv`). Top-to-top intervals 50 / 53 / 48 frames, mean **50.3 frames =
1.68 s = 35.8 thrusts/min**. At the tops one leg is raised vertical and the source woman holds
its foot/ankle with one hand; the other foot stays planted. At the bottoms (viewed: source
f1976, f2056) she **sits up ~45°, both feet on the floor, both hands resting on her chest/breast**.
Hip rise source: hip_cy 0.505–0.527 at tops vs 0.585–0.590 at bottoms, mean difference
**0.0719 normalised = ~92 px** on the 1,280-high source frame (full hip_cy range 0.0992 = 127 px).

## 1. ELBOW — one arm's forearm points the wrong way; the angle itself is not broken

### Source (`v471_pose.csv`, 2D shoulder–elbow–wrist angle, 180° = straight)

| | R elbow (visibility mean 0.978 — reliable) | L elbow (visibility mean 0.262 — UNRELIABLE) |
|---|---|---|
| Mean / median | 96.1° / 73.8° | 136.5° / 157.5° |
| Min / max | **45.2° at f2056** / 179.8° | 9.5° at f1963 / 179.2° |
| Frames < 60° | **57**: clusters **1933–1961** and **2036–2063** | 25: f1929, f1957–1968, f2012–2017, f2031, f2060–2064 |
| At thrust tops | f1895 172.9°, **f1945 55.3°**, f1998 174.9°, **f2046 50.1°** | f1895 174.3°, f1945 171.7°, f1998 161.2°, f2046 171.3° |
| At bottoms | f1870 78.4°, f1925 59.6°, f1976 68.5°, f2027 70.8°, f2078 74.5° | 133–164° |
| Elbow height rel shoulder (elbow_y − shoulder_y, norm; + = below shoulder) | mean +0.0268, median +0.0460, range −0.0789…+0.0785 (≈ ±101 px @1,280 h) | mean +0.0064, range −0.0808…+0.0741 (unreliable) |
| Forearm 2D cross-product sign | negative 232/236 frames | negative 229/236 — no sign flip in the source |

The source R elbow flexes rhythmically and deeply (45–60°) at two of the four thrust tops
(f1945, f2046) and is near-straight (~173–175°) at the other two (f1895, f1998). The L elbow
is effectively untracked: visibility < 0.5 in **186/236 frames**, and its 9.5° minimum at
f1963 is tracker collapse, not a real bend — **no L-elbow number in this window is trustworthy**.

### Render (side view `v471-pond-thrusts-smooth-roll.mp4`, feet-end zoom frames)

- Pixel elbow angle of the near-camera arm at f1976, estimated from the 3× crop of the
  side frame (shoulder ≈ (157,450), elbow ≈ (190,523), wrist ≈ (233,463) in 540×960 coords):
  **~60° (±10° eyeball error)** — i.e. the bend *magnitude* matches the source R elbow at
  f1976 (68.5°). The elbow is **not** broken in angle.
- What is wrong is the forearm's **direction / destination**. In the source the hand lands
  somewhere: on the raised shin at the tops, resting on the chest at the bottoms. In the
  render the hand never lands anywhere:
  - Tops (side f0078 = f1945, f0189 = f2056; feet-end f1945, f2056): the hand floats in the
    air beside/above the breast, fingers splayed upward, elbow pointing down — the forearm
    folds back **over the shoulder line** instead of forward to the raised leg. The far arm
    reaches toward the raised leg but its hand is open and splayed, not gripping the shin.
  - Bottoms (side f0109 = f1976, f0160 = f2027, f0211 = f2078 — all three viewed): the hand
    floats beside the breast with a visible gap to the body; in the source at the same frames
    both hands rest **on** the chest/breast with elbows at her sides.
- From Jay's feet-end view this reads as the elbow bending backwards: the forearm points
  up past the head while the elbow points down, the reverse of the source's forearm-across-
  the-body.
- **Which anatomical arm?** All evidence points to the **RIGHT arm** — the raised hand in
  the feet-end view is image-right, which is her right with the camera at the feet end
  looking at her on her back; the source R elbow is the reliably tracked, deeply bending
  one (45.2° at f2056); and the v7 bake's hinge signs are asymmetric
  (`v471-pond-v7smooth.json`: `lowerArm_L: −1, lowerArm_R: +1`). **NOT proven**: L/R can
  only be settled by the Blender probe of the bake (later phase — do not treat this as
  confirmed). The mechanism is already documented in `FOOT-GROUND-SYSTEM.md` §1.4 for
  video 333: aim solves the forearm's direction but the elbow pole is unconstrained, so
  the elbow flips; W1 shows the same defect class in a lying pose, measured fresh here.

## 2. HANDS + FINGERS — source hands move, render fingers are a rigid open palm

### Source (`v471_hands.csv`)

- Hands detected **99/236 frames (41.9%)**: 1 hand in 59 frames, 2 hands in 40, **no hand in
  137 frames**. Detected ranges: f1881, f1883–1886, f1906, f1933–1934, f1936–1955, f1966–1983,
  f2001, f2005, f2007, f2017, f2035–2038, **f2053–2094**, f2098, f2102–2103.
- Finger curl is **NOT reliably measurable from this CSV**: fingertip-to-wrist distance as a
  multiple of palm length (wrist→MCP9) — index 0.97–4.43 (median 2.06), middle 0.22–5.79
  (median 1.98), ring 0.56–8.54 (median 1.74), pinky 0.20–8.76 (median 1.42). A real fingertip
  cannot sit 8.8 palm-lengths from the wrist; values > ~2.5 are hand-swap/occlusion tracking
  failures. What the CSV does prove is that the source hands *change place*: on the raised
  foot at the tops, on the chest at the bottoms (visible in source frames f1895/f1976/f2056).
- `v471-pond-v7smooth.json`: `hand_rows_detected: 1439` (whole video) is a count only — **no
  finger-curl channel is listed anywhere in the bake** (face channels are listed; fingers are not).

### Render

- Fingers are **straight and spread in every frame viewed**: feet-end f1868, f1895, f1945,
  f1976, f2056, f2103; side f0028, f0078, f0109, f0160, f0189, f0211. No curl change frame to
  frame. The hand is a rigid open palm — 3× crops show the same flat splayed hand at f1895
  (4 straight fingers, slight spread) and f2056 (wider spread with a V gap between index and
  middle, thumb out). Finger *spread* changes a little with hand orientation; finger *curl*
  is zero throughout. **Verdict: fingers frozen (rigid) in the render while the source hand
  repositions every rep and the source finger detail is mostly untracked — the render adds
  no finger life at all.**

## 3. BREASTS — move rigidly with the torso in the render; no jiggle separable anywhere

### Source (`v471_body_params.csv`, `v471_body_regions.csv`)

- Chest width (mask): mean 401.5 px, **range 223.0 px**; normalised mean 0.5576, range 0.3097
  (58.4% of median). Breast width L: 101–281 px (mean 181.6, std 43.2); R: 214–413 px
  (mean 281.0, std 29.9). These are **pose/foreshortening widths, not jiggle** — the chest
  is widest at the thrust tops (chest_width_norm 0.594/0.701/0.562/0.694) and narrowest at
  the bottoms (0.479/0.478/0.468/0.485/0.458) because the torso rotates toward the camera.
- **Blocker:** `breast_L_cy` / `breast_R_cy` / `chest_cy` in `v471_body_regions.csv` are a
  constant **0.5 (std 0.0) in all 236 rows** — placeholders, not measurements. There is no
  source breast-centroid track, so a like-for-like breast-displacement comparison
  (render px vs source px) is **not possible from these files**.

### Render (side view, silhouette bands, 540×960)

- Chest top-edge y (x-band 150–215): range **116 px** (min 338, max 454, std 27.1); at tops
  424–451, at bottoms 370–420. The breast moves ~50 px between tops and bottoms — but as
  part of the whole torso translating, not as deformation: the breast keeps the **same
  rounded profile** in viewed frames f0028 (top) vs f0109/f0189 (bottoms); it is translated,
  not reshaped.
- Chest ROI mean frame-to-frame change 10.96 grey-levels/frame vs whole-frame baseline 3.04 —
  driven by the arms/hands passing through the ROI and torso translation, not by breast
  deformation. No independent breast jiggle signal is separable in this view.
- **Verdict: breasts hang stiff — they ride the torso as a rigid block. No gravity sag or
  thrust jiggle is visible or measurable in the render.**

## 4. STOMACH — no breath or thrust movement distinct from rigid torso motion

### Source

- Waist width (mask, `v471_body_params.csv`): mean 392.2 px, **range 240.0 px**; normalised
  range 0.3334 (63.9% of median). Waist correlates with hip_cy at **−0.666** and chest with
  hip_cy at **−0.721** — the waist/chest widths are thrust-dominated, not breath.
  Chest vs waist widths correlate at 0.924.

### Render (side view)

- Belly top-edge y (x-band 230–300): range **156 px** (min 336, max 492, std 24.2) — but with
  **no top/bottom separation**: tops 368–430, bottoms 386–432. The band is crossed by the
  raised leg and arms, so the range is not abdominal movement.
- Belly ROI mean frame-to-frame change 7.09 vs whole-frame 3.04 — again whole-torso motion
  through a fixed ROI, not stomach deformation.
- **Verdict: the stomach shows no thrust-locked or breath-locked movement of its own in the
  render. It moves only because the whole torso moves.**

## 5. FACE — source face is 97.9% unmeasured; Pond has no key for the main expressions; render face is effectively frozen

### Source face (`v471_face_blendshapes.csv`, `v471_eyes_lips.csv`)

- **Face detected in only 5 of 236 frames: f1916, f1920, f2017, f2018, f2030.** The other
  **231 frames have blank blendshapes (0.0)** — the face track is essentially missing for
  this window. A re-track or manual watch is needed for the other 231 frames; nothing about
  her expression there can be stated from these CSVs.
- The 5 measurable frames show (blendshape 0–1):
  - **Lips pursed/pressed, not smiling:** mouthPucker **0.949 at f1916**, 0.46 at f2030;
    mouthPressLeft 0.563 at f1920, mouthPressRight 0.420 at f2018; mouthShrugLower **0.877**
    and mouthShrugUpper **0.828 at f2018**; mouthFunnel 0.322 at f1916; mouthSmileLeft max
    **0.024**, mouthSmileRight max **0.026** — essentially no smile anywhere.
  - **Brow effort:** browDownLeft 0.364 / browDownRight 0.468 at f1916, browInnerUp 0.220 at
    f1916; browOuterUpRight up to 0.362 at f2017.
  - **Blink:** eyeBlinkLeft 0.392 at f2030, eyeBlinkRight 0.378 at f1916; eye open
    (`eyes_lips`) L 0.248–0.394, R 0.195–0.312 across the 5 frames.
  - **Gaze swings:** eyeLookUpLeft 0.759 / eyeLookUpRight 0.989 at f1916, then
    eyeLookDownLeft 0.904 / eyeLookDownRight 0.909 at f2017; eyeSquintLeft 0.531 at f2017,
    eyeSquintRight 0.756 at f1920; eyeWide max 0.205.
  - **Jaw barely open:** jawOpen max **0.126 at f1916** (eyes_lips jaw_open 0.012 max).
  - Lip-pucker ratio (`eyes_lips`, not a 0–1 blendshape): 3.44 at f1916 … 21.42 at f2018.
- In the source stills (f1976, f2056) her face is visible in profile/three-quarter, looking
  down, mouth closed — consistent with the 5-frame record (no smile, jaw near shut), but
  that is 2 stills, not a track.

### Pond's 53 keys vs the source expressions (`face_lists.txt`, all on the `tsuyu` mesh)

Full key list: Blink; brows-angry/.L/.R, brows-cheerful/.L/.R, brows-doubt-left/right,
brows-lower/.L/.R, brows-sad/.L/.R, brows-serious/.L/.R, brows-upper/.L/.R;
eye-blink-happy-left/right, eye-blink-left/right, eyes-blink-happy;
eyes-look-down/left/right/up, eyes-surprised; mouth-a/ch/e, mouth-frown/.L/.R,
mouth-grin/.L/.R, mouth-grin2, mouth-o, mouth-smile/.L/.R, mouth-u, mouth-widen/.L/.R;
teeth-lower/upper, tongue-out/out2. 103 face bones, 224-bone rig. Blink keys are
driver-driven (survey). Shipped GLB keeps 66 morphs.

| Source expression (5-frame record) | Pond key? |
|---|---|
| Blink | **YES** — Blink, eye-blink-left/right, eye-blink-happy-left/right, eyes-blink-happy (driver-driven) |
| Brow down | **YES (nearest)** — brows-lower/.L/.R |
| Brow inner up | **NO exact key** — nearest brows-sad / brows-serious / brows-upper |
| Brow outer up | **NO exact key** — nearest brows-upper / brows-cheerful |
| Gaze up/down (lookUp 0.99, lookDown 0.91) | **YES** — eyes-look-up/down/left/right |
| Squint (0.53–0.76) | **NO** — no squint key (only eyes-surprised) |
| Eye wide (0.21) | **NO** — only eyes-surprised |
| Jaw open (0.126) | **NO** — no jaw key at all; only vowel shapes mouth-a/e/o/u |
| Lip pucker (0.949) | **NO exact key** — nearest mouth-u / mouth-o / mouth-widen |
| Mouth press (0.42–0.56), mouth shrug (0.81–0.88), mouth funnel (0.32), mouth dimple, mouth roll, mouth close, mouth left/right, mouth stretch | **NO — none of these exist on Pond** |
| Smile (0.024–0.026, i.e. absent) | YES — mouth-smile/.L/.R, mouth-grin/.L/.R, mouth-grin2 (moot: source barely smiles) |
| Frown | YES — mouth-frown/.L/.R |
| Tongue out / teeth | YES — tongue-out/out2, teeth-lower/upper (source shows neither in the 5 frames) |
| Cheek puff / cheek squint / nose sneer | **NO** — no cheek or nose keys at all |

- **MISSING (no key exists):** jawOpen, mouthPucker (exact), mouthPress, mouthShrugLower/Upper,
  mouthFunnel, mouthDimple, mouthRoll, mouthClose, mouthLeft/Right, mouthLowerDown,
  mouthUpperUp, mouthStretch (exact), eyeSquint, eyeWide, browInnerUp (exact),
  browOuterUp (exact), cheekPuff, cheekSquint, noseSneer, jawForward/Left/Right.
- The v7 bake makes it worse: `v471-pond-v7smooth.json` records **`face_rows_keyed: 13` for the
  whole 3,621-frame video** — i.e. only 5 keyed face rows inside W1 — with 43 channels keyed
  and 9 skipped (cheekPuff, jawForward/Left/Right, mouthDimpleLeft/Right, mouthFunnel,
  noseSneerLeft/Right). Pond's face in the render can therefore only change on 5 frames out
  of 236.
- **Render observed:** feet-end f1895 — eyes open, irises visible (face ~40 px wide, mouth
  hidden behind the raised leg); feet-end f2056 — eyes narrowed/closed-looking in the still
  (blink **cannot be confirmed** from stills). Side view — face hidden by hair in every
  frame viewed. **Verdict: no expression change is measurable in the render; the face is
  effectively static for the whole clip.**

## 6. MUSCLE + FULL BODY — legs move, everything above the hips is frozen or wrong

Per-part, source (`v471_pose.csv` / `v471_body_regions.csv`) vs render (side + feet-end views):

| Part | Source movement in W1 | Render |
|---|---|---|
| **Spine / torso** | Torso lean (`body_regions`) mean −114.2°, **range 60.7°** (−163.0…−102.3). She sits up ~45° at every bottom. | **FROZEN reclined.** At all three viewed bottoms (side f1976, f2027, f2078) she is still lying flat; the sit-up is missing entirely. Torso translates as a rigid block (see §3/§4). |
| **Shoulders** | L shoulder_y range 0.0618 norm (79 px); R 0.1066 (137 px) | Move only with the rigid torso; no independent shoulder roll/shrug visible. |
| **Neck / head** | nose_y range 0.0421 norm (54 px); head turns to look down at the bottoms | Head buried in hair in side view; face visible only as a ~40 px patch in feet-end view. No head-turn track in the render. |
| **Arms** | R elbow 45–180° (see §1); L elbow untracked | One arm floats with the forearm folded over the shoulder (§1); the other reaches toward the raised leg with an open, non-gripping hand. Neither hand ever contacts the body. |
| **Hands / fingers** | Reposition every rep (foot → chest); finger detail mostly untracked (§2) | Rigid open palms, zero curl (§2). |
| **Thighs** | Knee angle L 74.1–145.5° (range 71.3°), R 65.3–154.4° (range 89.0°) | **MOVE — the one part that works.** Raised-leg foot top-edge (side silhouette, x-band 380–500): tops 354–363 px, bottoms 434–455 px — ~85 px of travel, in phase with the source. Silhouette height range 139 px is mostly this leg. |
| **Calves / feet** | Ankle_y range 0.35 norm (~448 px); heel_y range 0.39; foot_y range 0.44–0.45 | Feet move with the legs, but the "planted" foot is not planted: side silhouette lowest point is **613–630 px at tops vs 565–589 px at bottoms** — the down foot drops ~50 px at the thrust tops, where the source foot stays on the floor (see §7). |
| **Toes** | Foot/toe landmarks move with the foot (foot_y range 0.44 norm) | No toe flexion visible in any viewed frame; toes are a rigid shape on the foot. Toe spread changes only with foot orientation. |
| **Breasts / stomach** | Widths swing with the thrust (see §3/§4) | Rigid with the torso (§3, §4). |
| **Glutes** | No track (see §7) | No deformation visible (§7). |
| **Hair** | — (source hair is a curly afro, moves with the head) | Pond's long green hair is a rigid mass in the render: it holds the same shape at tops and bottoms in all viewed frames; no swing, settle, or secondary motion. (Measured by viewing only — no hair track exists in the CSVs.) |

## 7. GLUTES + FLOOR — she floats; the pelvis sags when it should rise; no glute deformation

### Source (`ground-471.json`, from `v471_pose.csv`)

- Shoulders on the step: step-top level **y = 0.4578** (shoulder median).
- Feet on the floor: floor L **y = 0.6231**, R **y = 0.6397**.
- Foot contact: L **64.4% (152/236 frames)**, R **70.3% (166/236)**; heel height above floor
  median L 0.0162 / R 0.0054 norm, max 0.379 / 0.391 (the raised foot).
- **Blocker:** there is no source glute-deformation number at all — `buttock_L/R_cy`,
  `buttock_L/R_w_px`, `mons_cy`, `mons_w_px` in `v471_body_regions.csv` are **entirely blank
  (0/236 non-blank)**; `buttock_visible` is 0/236 and the lobe/crack fields read
  "NOT VISIBLE as separation line in side profile" in all 236 rows. The source camera is a
  side profile; glute flattening cannot be measured from these files.

### Render — the float

- **There is NO floor and NO bench/step prop in the render at all** — confirmed in every
  frame viewed in both views (uniform grey background) and already recorded in
  `FEETEND-ZOOM-REPORT.md`: "she floats against grey — no floor/bench yet". The gap between
  her back/pelvis and any surface is therefore not a number of pixels — it is **undefined:
  there is nothing to touch**. Her lowest body point (side silhouette ymax, 960-high frame)
  sits at 552–651 px with empty grey below it in every frame.
- Lowest body point (side silhouette): tops **613–630 px**, bottoms **565–589 px**,
  overall range 99 px; f1868 595 px, f2103 609 px. The lowest point is ~50 px LOWER at the
  thrust tops than at the bottoms.
- Whole-body centroid (side silhouette cy): tops mean **503.5 px**, bottoms mean **482.4 px**
  — the body sits ~21 px LOWER at the thrust tops. **That is inverted vs the source**, where
  the hips RISE ~92 px at the tops (hip_cy §above). In the render the leg goes up but the
  torso/pelvis sag down; the hip thrust is backwards for the pelvis.
- Pelvis-band underside (side silhouette, x-band 300–370): tops 537–577 px, bottoms 515–529 px
  (~40–50 px lower at tops) — same sag, with the caveat that the down-leg thigh crosses this
  band, so it is a band measurement, not a clean pelvis landmark.
- Feet-end view: silhouette width is **constant 179–185 px (range 6 px, std 1.9) across all
  236 frames** — no lateral spread/settle is visible from the feet end; height range is
  279 px (270–549), driven by the raised leg.
- **Glute deformation: none visible.** The buttock keeps the same rounded profile at tops
  and bottoms in viewed side frames (f0028 vs f0109 vs f0189); the glute ROI mean
  frame-to-frame change is **1.25 grey-levels/frame — the lowest of any ROI measured**
  (chest 10.96, belly 7.09, whole-frame 3.04), i.e. the glute region's pixels change least.
  No flattening, spreading, or contact deformation anywhere, because there is no surface
  and no deformation system in the bake.
- **Does her back touch anything in the render? No — nothing exists for it to touch.**

## 8. BREATHING — not cleanly measurable in this 7.9 s window; best candidate 15/min, low confidence

(`v471_body_params.csv` + `v471_pose.csv`, W1, 236 frames @ 30 fps)

- Chest/waist widths are **thrust-dominated**: correlation with hip_cy −0.721 (chest) and
  −0.666 (waist); raw FFT top is **0.636 Hz = 38.1/min**, which is the thrust rate
  (35.8/min, §above) within one FFT bin — not breathing.
- After removing a linear thrust fit (hip_cy), the residual FFT top is **0.254 Hz =
  15.3 breaths/min in BOTH the chest and the waist residuals** — the only frequency that
  survives the thrust removal in both channels. But: the window holds only **2 cycles** at
  0.254 Hz (FFT bin width 0.127 Hz), the thrust fit explains only R² = 0.519 (chest) /
  0.444 (waist) of the width variance, residual std is 0.055/0.056 normalised (~40 px @ 720 w),
  and the smoothed-residual peaks are irregular (13 peaks in 7.9 s — not a clean breath train).
- **Verdict: breathing rate cannot be cleanly measured from these files. Best candidate is
  ~15 breaths/min, with an uncertainty of roughly ±8/min, and the breath AMPLITUDE is not
  separable from thrust/pose rotation and tracker noise — no amplitude number is given
  because none can be defended.** The breathing layer therefore has no measured amplitude
  target from W1; it needs a longer still window or a chest-landmark track before a number
  is set. (For scale only, and not a breath measurement: chest width is 0.56–0.70 at the
  thrust tops vs 0.46–0.49 at the bottoms — that swing is torso rotation, not breath.)

## Summary verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Elbow | DEFECT CONFIRMED (fresh W1 measurement, not copied from 333). Bend magnitude is fine (~60° render vs 68.5° source at f1976); the forearm points the wrong way — hand floats in the air instead of landing on the chest/shin. Probably the RIGHT arm; L/R unproven without the Blender probe. Prime suspect: asymmetric `lowerArm` hinge signs in the v7 bake (L −1 / R +1). |
| 2 | Hands + fingers | FROZEN in the render (rigid open palms, zero curl, all 236 frames). Source hands detected only 99/236 frames; finger curl unmeasurable from the CSV (ratios to 8.8× palm = tracking failure). |
| 3 | Breasts | STIFF — ride the torso as a rigid block; no jiggle separable. Source has no breast-centroid track (constant-0.5 placeholder) so no like-for-like comparison exists. |
| 4 | Stomach | NO independent movement in the render; source waist width is thrust-dominated. |
| 5 | Face | EFFECTIVELY FROZEN in the render (5 keyed face rows in W1). Source face measured in only 5/236 frames: pursed/pressed lips, brow effort, gaze up→down, blink, jaw barely open, no smile. Pond has NO key for pucker, press, shrug, funnel, squint, jaw-open, or any cheek/nose move. |
| 6 | Full body | LEGS MOVE; spine/torso frozen (sit-up missing at all 3 viewed bottoms); shoulders/neck/head rigid with the torso; toes rigid; hair rigid. |
| 7 | Glutes + floor | FLOATING — no floor/bench prop exists in the render; pelvis sags ~21 px (centroid) at the thrust tops where the source hips rise ~92 px (inverted); no glute deformation visible; no source glute track exists (blank columns). |
| 8 | Breathing | NOT MEASURABLE cleanly in this window. Candidate ~15/min, ±~8/min, amplitude unknown. Do not set the breathing-layer amplitude from W1. |

## What the later Blender probe must answer (not done here — lock contested)

1. L/R of the flipped elbow, from the bake's arm bones (confirm or overturn the right-arm inference).
2. Whether any finger, breast/jiggle, breathing, or glute driver exists in the v7 bake at all
   (the `.json` lists none — verify against the blend).
3. Why the sit-up is missing: is the spine/head track in the bake flat at the bottoms, or is
   the render camera hiding it? (Side view says flat; confirm from the curves.)
4. The pelvis sag: hip-bone Y curve at the thrust tops vs the source hip_cy.

## Sources (every number traces to one of these)

- `~/workspace/video-mocap/video471/v471_pose.csv` (pose, elbows, hips, knees, torso lean via
  `v471_body_regions.csv`)
- `~/workspace/video-mocap/video471/v471_hands.csv`, `v471_face_blendshapes.csv`,
  `v471_eyes_lips.csv`, `v471_body_params.csv`, `v471_body_regions.csv`
- `~/workspace/pond-boots-work/w1-smoothing/ground-471.json`
  (step top 0.4578; floor L 0.6231 / R 0.6397; contact L 64.4% / R 70.3%)
- `~/workspace/models-do-top15/out/v471-pond-v7smooth.json`
  (`face_rows_keyed: 13`; `hand_rows_detected: 1439`; `limb_hinge_sign` lowerArm L −1 / R +1;
  43 face channels keyed, 9 skipped)
- `~/workspace/models-do-top15/out/v471-pond-thrusts-smooth-roll.mp4` (side view, frames
  extracted to `/tmp/diag471/side/`) and `~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-zoom/`
  (feet-end view) — silhouette/band/ROI pixel measurements in §3/§4/§6/§7, grey threshold
  |pixel − 191| > 28, 540×960
- `~/workspace/shape-key-survey/SHAPE-KEY-SURVEY-2026-11-08.md` and `face_lists.txt`
  (Pond's 53 keys, 103 face bones, 224-bone rig, blink driver-driven)
- `~/workspace/pond-boots-work/w1-smoothing/FOOT-GROUND-SYSTEM.md` §1.2/§1.4 and
  `FEETEND-ZOOM-REPORT.md` (design + prior float note; 333 numbers not reused)
