# Landmark Harness — Pilot 1 (Daldri ← the woman in Jay's 3 photos)

**Date:** 2026-11-08 · **Phase 2, step 1–2 of the face-from-photo plan**
(`~/workspace/scan-pipeline/FACE-FROM-PHOTO-PLAN-2026-11-08.md` §3 Pilot 1, §6)

**Tool:** MediaPipe Face Landmarker, Apache 2.0, mediapipe 1.2.0, via the mocap venv
python (`~/workspace/video-mocap/venv/bin/python`), model
`~/workspace/video-mocap/face-mocap/face_landmarker.task` (already on disk — nothing
downloaded). Calling convention reused from the established mocap pipeline
(`mocap_pipeline.py`): `RunningMode.IMAGE`, `num_faces=1`,
`output_face_blendshapes=True`, `min_face_detection_confidence=0.5`, with
`LD_LIBRARY_PATH=~/workspace/video-mocap/lib` (the pipeline's own lib dir — the
first run failed on a missing `libEGL.so.1` until that path was set, exactly as
the pipeline's own shell scripts do it). CPU only, no Blender, no lock.
Landmarks only — no FLAME, SMPL/SMPL-X, BFM, DECA, EMOCA, MICA, or any other
parametric face model anywhere. Photos were not uploaded anywhere and were not
modified (read-only; SHA-256 of each source photo is recorded in its JSON).

## Files (all in `~/workspace/likeness-pilot1/landmarks/`)

| File | Size | SHA-256 (first 16) | Contents |
|---|---|---|---|
| `photo_1986.json` | 47,653 B | `ebb1ea1424bcf79f…` | 478 landmarks + 52 blendshapes + bbox, photo `1000181986_0_3rwg.jpg` |
| `photo_1985.json` | 47,682 B | `0e14e43bea7570ff…` | 478 landmarks + 52 blendshapes + bbox, photo `1000181985_1_qr70.jpg` |
| `photo_1984.json` | 47,655 B | `1d22a705db7ff76b…` | 478 landmarks + 52 blendshapes + bbox, photo `1000181984_2_5s3p.jpg` |
| `identity_landmarks.json` | 101,451 B | `213d8258feb9fd23…` | 468 averaged identity landmarks + per-landmark spread |
| `photo_1986_annotated.jpg` | 453,268 B | `4ff78c7b8a1e1fe…` | Landmarks drawn on the photo (green = clean, red = glasses-occluded) |
| `photo_1985_annotated.jpg` | 434,430 B | `d1b09f9bcaf7776a…` | Same |
| `photo_1984_annotated.jpg` | 481,284 B | `ec2bc1600791f43f…` | Same |
| `run_landmarks.py` | 5,809 B | `75f2e58113251d1d…` | The harness (re-runnable) |
| `average_identity.py` | 7,201 B | `4f9b40c592919322…` | The averaging script (re-runnable) |

## 1. Per-photo results — no failures

All three photos: **1 face detected, 478 landmarks (468 face + 10 iris), 52
blendshapes.** No photo failed, no partial face, no landmarks guessed or filled
in. All images 1152×2048 px.

| Photo | File | Landmarks | Faces | Face width (cheek 234→454) | Face bbox (w × h) |
|---|---|---|---|---|---|
| photo_1986 | `1000181986_0_3rwg.jpg` | 478 | 1 | **502.6 px** | 512.8 × 588.5 px |
| photo_1985 | `1000181985_1_qr70.jpg` | 478 | 1 | **429.1 px** | 451.0 × 491.9 px |
| photo_1984 | `1000181984_2_5s3p.jpg` | 478 | 1 | **591.2 px** | 648.3 × 725.9 px |

§6 gate in pixels (for the fitter): mean error ≤3% of face width = **≤15.1 px
(1986) / ≤12.9 px (1985) / ≤17.7 px (1984)**; no single landmark >6% =
**≤30.2 / ≤25.7 / ≤35.5 px** respectively. In the aligned identity frame the
mean face width is 0.4399 (normalised units), so the gate there is mean
≤0.0132, max ≤0.0264.

## 2. Blendshape gate — smile / jaw

| Photo | mouthSmileLeft | mouthSmileRight | jawOpen | mouthClose | eyeBlinkLeft | eyeBlinkRight | browInnerUp |
|---|---|---|---|---|---|---|---|
| photo_1986 | **0.4363** | **0.5582** | 0.0002 | 0.0000 | 0.2468 | 0.3735 | 0.5782 |
| photo_1985 | 0.0161 | 0.0038 | 0.0004 | 0.0001 | 0.1163 | 0.0859 | 0.7991 |
| photo_1984 | 0.0021 | 0.0009 | 0.0002 | 0.0000 | 0.0613 | 0.0735 | 0.9292 |

Jaw is closed in all three (jawOpen ≤ 0.0004) — no jaw gating was needed.

## 3. What was averaged, what was excluded, and why

- **AVERAGED (weight 1.0 each): photo_1985 + photo_1984.** Both are near-neutral
  (smile ≤ 0.016, jaw closed). These two make the identity average.
- **EXCLUDED (weight 0.0): photo_1986.** Clear smile — mouthSmileLeft 0.4363,
  mouthSmileRight 0.5582, visible smile in the photo. Including it would bake a
  smile into the neutral base (raised mouth corners, lifted cheeks). It is NOT
  deleted: its landmarks are kept in `photo_1986.json` and its spread
  contribution is recorded (see below), so the fitter can see exactly how much
  the smile moves each point.
- **Alignment before averaging:** the three photos are framed differently (face
  widths 429–591 px), so raw normalised coordinates were NOT averaged directly.
  Each set was aligned to the common frame by a 2D similarity transform
  (Procrustes on stable anchors — eye outer corners 33/263, inner corners
  133/362, nose tip 1) fitted to the mean anchor positions of the two neutral
  photos; z was scaled by the same factor. Alignment scales: 1986 ×0.9901
  (+4.54°), 1985 ×1.1980 (−5.28°), 1984 ×0.8524 (+3.75°). The head tilt in the
  photos is real (1984 is tilted ~10–15°) and is removed by this alignment, not
  by guessing.
- **Identity set = 468 landmarks only.** Iris landmarks 468–477 are NOT in the
  identity average: the eyes sit behind glasses in all 3 photos, so iris
  positions are unreliable.
- **Per-landmark spread** (in `identity_landmarks.json`, per landmark, as % of
  face width): spread across ALL 3 photos in the aligned frame — mean 2.70%,
  median 2.62%, max 7.67%. Least stable points are the right cheek/jaw outline
  (323: 7.67%, 361: 7.64%, 454: 7.54%, 356: 7.26%, 288: 7.22%) — exactly the
  points the smile in 1986 pulls. The fitter should treat those as the least
  certain outline points. A second spread field (`spread_within_averaged`) gives
  the spread across just the two neutral photos.

## 4. Glasses occlusion — eye/brow landmarks are DOWN-WEIGHT, not clean

The woman wears black rectangular glasses in ALL 3 photos, across the eyes and
brows. The eye/brow landmarks are measurements **through** the glasses lenses
and frames, not clean measurements. They are flagged `OCCLUDED / DOWN-WEIGHT`
in `identity_landmarks.json` (52 of the 468 identity landmarks) and drawn RED
in the annotated stills. The fitter must weight them lower than jaw/nose/lips
(plan §6.1) and report eye/brow errors separately.

| Group | Indices |
|---|---|
| Left eye outline | 33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246 |
| Right eye outline | 362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398 |
| Left iris | 468, 469, 470, 471, 472 |
| Right iris | 473, 474, 475, 476, 477 |
| Left brow | 70, 63, 105, 66, 107, 55, 65, 52, 53, 46 |
| Right brow | 296, 334, 293, 300, 276, 283, 282, 295, 285, 336 |

Flat list (62 indices incl. iris; 52 of them inside the 468 identity set):
`7, 33, 46, 52, 53, 55, 63, 65, 66, 70, 105, 107, 133, 144, 145, 153, 154, 155,
157, 158, 159, 160, 161, 163, 173, 246, 249, 263, 276, 282, 283, 285, 293, 295,
296, 300, 334, 336, 362, 373, 374, 380, 381, 382, 384, 385, 386, 387, 388, 390,
398, 466, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477`.

Two extra cautions for the fitter, read off the blendshapes, not guessed:
- **Brows are raised in all three photos** (browInnerUp 0.58 / 0.80 / 0.93). Brow
  height in the average carries a raised-brow expression on top of the
  occlusion — treat brow height as the weakest identity measurement of all.
- **Eyes are partly closed / squinting behind the glasses** (eyeBlinkLeft/Right
  up to 0.25 / 0.37 in 1986). Eye-opening height is not a clean identity
  measurement here either.

## 5. Annotated-still sanity check — looked at, all three

Landmarks sit **on the face features** in all three photos — jaw outline follows
the jaw, nose points sit on the nose, lip points sit on the lips, forehead
points sit on the forehead. **No drift onto hair, glasses frames, or
background** in any photo. Specifics, honestly:

- **1986 (close face shot):** cleanest of the three. Lip points track the smile
  well; eye points sit on the eyes visible through the lenses. Pass.
- **1985 (mid-shot, peace sign):** good. Head slightly turned, landmarks follow
  the turn; jaw outline and lips on-feature. Pass.
- **1984 (close shot, hand holding the glasses frame at the left temple):**
  good overall, with the expected weakness: the eye/brow points (red) sit
  slightly high relative to the eye on the viewer's-left eye — the cluster sits
  at the upper lid/lash line — and the brow points sit slightly above the brow
  on the viewer's-right side. That is the glasses occlusion showing, which is
  exactly why those indices are down-weighted rather than trusted. The
  unoccluded regions (jaw, nose, lips, cheeks) are on-feature. Pass with the
  occlusion caveat, not a clean pass on eyes/brows.

## 6. What the fitter gets

- `identity_landmarks.json`: 468 averaged (x, y, z) in the aligned frame, per-
  landmark spread (all-3 and within-averaged, in normalised units and % of face
  width), weights, excluded-photo record, occluded index lists, mean face width
  (0.4399 normalised) and the §6 gate expressed in those units (mean ≤0.0132,
  max ≤0.0264).
- Per-photo JSONs: full 478 landmarks + all 52 blendshapes + bbox + source
  SHA-256, so any number above can be re-checked.
- Honest limits carried forward: eye/brow shape is the weakest part of this fit
  (glasses in all 3 photos + raised brows + partial blink); the smile frame is
  excluded, not averaged in; the least-stable outline points are the right
  cheek/jaw (up to 7.7% of face width spread). A no-glasses photo from Jay
  would remove the biggest limit — worth asking for, not a blocker.
