# Video 301 — Miss Anjela tile 120, fully tracked

## Identity
- Tile 120, chunk 106–139, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/4622089704786874/
- Owner: not returned by the download (no uploader/caption recorded); none invented.
- Note: this video was already tracked (all six CSVs, tracker script, and contact sheet on disk) when the resume worker picked it up; only REPORT.md, the motion-notes JSON, and INDEX-UPDATE.md were missing. Those three were finished from the existing CSVs and frame checks. Nothing was re-tracked.

## File facts (verified with ffprobe + sha256sum)
- File: `v301.mp4` — 4,354,080 B, VP9, 720×1280, 30 fps, 17.433 s, 523 frames
- SHA-256: `c3c1d2c832374e6dbed875ac4cd9d943b0ae63d1baec1ecf8d81a994a9bf4b2b`
- VP9 reads in OpenCV on this VM, so tracking ran on v301.mp4 directly; no H.264 working copy was needed.
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source 30 fps, via `track301.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/130/261/392/522, contact sheet `v301_sheet.jpg`)
- One woman, alone, indoors in front of a white curtain with a purple pattern, a dark room behind her. Blue-and-white striped halter crop top, blue drawstring shorts, hair pulled back, a small tattoo on the upper chest, long pink nails.
- She poses and sways in place facing the camera: weight shifting side to side, one hand resting on her thigh and sliding down it, the other hand behind her back at times, small smiles and a relaxed mouth, head tilts. A posing clip, not a walk, dance routine, or stretch.
- Segments (segment rule): ONE segment, frames 0–522, FEMALE, single subject. No cuts at the 0.4 scene threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (523 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **523/523 detected**
- Face mesh, 478 landmarks: **523/523 detected**
- Face blendshapes, 52 categories: **523/523 detected** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and no tongue values are invented.
- Eyes/lips derived table: **523/523 detected**
- Hands, 2×21: **523/523 detected** (hands stay in frame, on the thigh / behind the back)
- Silhouette + body parameters: **523 rows**; selfie mask on 523/523.

## Face numbers
- jawOpen median 0.0008 / max 0.1327 — mouth effectively closed throughout, brief small openings only.
- mouthPucker median 0.2169 / max 0.8550 — a pursed-lip look at moments, not sustained.
- mouthSmile medians L 0.3657 / R 0.4211, maxima L 0.6909 / R 0.7451 — a warm, fairly even smile through much of the clip.
- browInnerUp median 0.2927 / max 0.7203 — brows mildly raised at times.
- browDown medians ~0.0034–0.0037 — effectively absent; not a frowning clip.
- eyeBlink medians L 0.2980 / R 0.2913 — tracker-threshold medians only, not a verified blink rate.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians: shoulder 0.4270, hip 0.3093 (normalised units) — frontal-view projections, NOT anatomical widths.
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 409.0, chest 573.0, waist 480.0, hip 502.0, thigh 537.0. These are mask rows in a close frontal framing and the chest/thigh rows catch arms and legs together; medians only, with caution.
- Thigh gap: median 0 px (legs together in this frontal posing stance for most of the clip; max 155 px when the stance opens briefly) — a pixel value from the mask, NOT a body measurement.
- Hip-centre x range 0.5525–0.6503, y 0.6700–0.7406 — small side-to-side sway in a held posing spot, not a walk path.
- Buttock separation: the tracker records "NOT VISIBLE as separation line in side profile" on all 523 frames, and this is a frontal clip, so buttock separation is **NOT VISIBLE / NOT MEASURABLE** — no separation measurement is claimed. (The CSV's `buttock_view` column still carries a placeholder string from the tracker; the frame checks, not that placeholder, decide the view: frontal.)
- Tissue jiggle: **NOT MEASURED** — width variation here is posing sway, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- An indoor frontal posing reference: weight shift side to side, hand resting and sliding on the thigh, hand behind the back, relaxed smile, mild brow raise, hair pulled back so the face reads clearly.
- NOT a walk, dance, stretch, or locomotion reference; NOT a rear-view reference; NOT a hand reference beyond thigh-resting poses; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, FRONTAL POSE/SWAY INDOORS.

## Deliverables in this folder
- `v301.mp4`, `track301.py`, `v301_pose.csv`, `v301_face_mesh.csv`, `v301_face_blendshapes.csv`, `v301_eyes_lips.csv`, `v301_hands.csv`, `v301_body_params.csv`, `v301_sheet.jpg` (frame checks 0/130/261/392/522), `video301_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
