# Video 250 — Melissa Coleman reel, downloaded first try, fully tracked

## Identity
- Share: https://www.facebook.com/share/r/1EJ1kxDdQw/
- Canonical reel: https://www.facebook.com/reel/1453891306717644/
- Owner (yt-dlp uploader): Melissa Coleman. Title returned: "Melissa Coleman on Reels". No separate caption returned, none invented.
- Numbering note: this job first claimed 185, then 186, then 192 — all three collided with the Miss Anjela batch job working the same range at the same time. The sibling claims for 185 (reel 1622987725565977), 186 (reel 1504236776095530), and 192 (reel 1873236180755017) were restored from their FAILED.md evidence, and this video was moved to 250, far ahead of the batch range. The file hash below proves the video250 file is the 1EJ1kxDdQw download.

## File facts (verified with ffprobe + sha256sum)
- File: `v250.mp4` — 1,069,580 B, VP9, 720×1280, 30 fps, 10.833 s, 325 frames
- SHA-256: `070c8f51a8aa88ba6a42814d3e4c14254d8025b2b1b7c809ed50507cf2b16633`
- VP9 reads all 325 frames in OpenCV on this VM, so tracking ran on v250.mp4 directly; no H.264 working copy was needed.
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source 30 fps, via `track250.py` (adapted from the video-168 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/81/162/243/324)
- Single woman, alone, indoors (room with a white door, grey walls, wood floor). Green oversized hoodie, light-coloured shorts, long dark braids, dark headscarf early in the clip.
- One continuous take, no cuts: she stands mostly rear/side to camera looking over her shoulder at camera, with small hip sway and weight shift, then turns toward camera near the end (frame 324 check is frontal, arms out). A posing clip, not a walk, dance routine, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–324, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (325 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **325/325**
- Face mesh, 478 landmarks: **325/325**
- Face blendshapes, 52 categories: **325/325** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **325/325**
- Hands, 2×21: **1/325** frames with a hand — hands are out of frame or behind the body for almost the whole clip (rear-view posing, arms down/at sides); framing, not proof of no hands, nothing filled in.
- Silhouette + body parameters: **325 rows**; selfie mask on 325/325.

## Face numbers
- jawOpen median 0.0263 / max 0.3173 — mouth mostly closed; jawOpen > 0.2 on only 45 frames (brief open-mouth moments, not a wide-jaw clip).
- mouthPucker median 0.1067 / max 0.7490 — pucker > 0.5 on 40 frames (moments, not sustained).
- mouthSmile medians ~0.0002–0.0003, maxima ~0.02 — effectively no smile; not a smiling clip.
- browInnerUp median 0.6073 / max 0.7682 — brows held raised throughout.
- browDown medians ~0.000–0.0002 — absent; not a frowning clip.
- Eye-open median L 0.2119 / R 0.3124 (left/right gap is a 3/4 over-shoulder angle artefact, not anatomy). Gaze (2D iris estimate) dx median L −0.125 / R −0.064 — side glance, consistent with the over-shoulder look.
- Blink events (blendshape > 0.5 crossings): L 4, R 3 — tracker-threshold counts, not a verified blink rate.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians, rear/side-view projections (NOT frontal anatomical widths): shoulder 0.1772, hip 0.1938.
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 261, chest 343, waist 358, hip 464. Hip/waist rows are wide in rear view and may merge adjacent pixels at those rows — medians only, with caution. CSV circumference columns are π × row width, pixels only.
- Thigh rows: 292/325 frames; thigh gap median 0 px, nonzero on only 2/292 rows (max 107 px) — thighs touch/overlap: **thigh gap effectively NOT MEASURABLE as a frontal gap** (rear view, legs together).
- Knees visible ≥ 0.5: left 292/325, right 325/325. Ankles visible ≥ 0.5: left 84/325, right 51/325 — calf widths NOT MEASURABLE (legs mostly below frame / cropped).
- Hip-centre x range 0.1126–0.4165, y 0.7076–0.7826 — small sway in a held pose plus the end turn, not a walk path.
- Buttocks visible in rear view; lobe separation is visible in the frame checks, but **no separation measurement is claimed** from this 2D video and no 3D depth is claimed.
- Tissue jiggle: **NOT MEASURED** — width variation here is pose sway, camera angle, and the end turn, motion-dominated, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view held-pose / over-shoulder-look reference with a turn-to-front at the end: standing pose, small hip sway and weight shift, head turns, brief pout moments, raised brows, side glance at camera.
- NOT a walk, dance, stretch, or locomotion reference; NOT a frontal-face reference for most of the clip (face is 3/4 over-shoulder until the end turn); NOT a hand reference (hands untracked); NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW (turn-to-front at end).

## Deliverables in this folder
- `v250.mp4`, `track250.py`, `v250_pose.csv`, `v250_face_mesh.csv`, `v250_face_blendshapes.csv`, `v250_eyes_lips.csv`, `v250_hands.csv`, `v250_body_params.csv`, frame checks in `frames/` (check_0/81/162/243/324), `video250_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
