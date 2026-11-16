# Video 279 — Miss Anjela tile 98, fully tracked

## Identity
- Tile 98 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1407523261088487/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v279.mp4` — 2165729 B, vp9, 684x1082, 30.0 fps, 6.333 s, 190 frames
- SHA-256: `3fe3c5ac25e0de9f66559e0c6eecc6168ea05fb0f717a54d349b94a8c95a095b`
- Tracking ran on v279.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track279.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/47/95/142/189)
- Single woman, alone, outdoors in a paved courtyard with parked cars and white buildings, seen from behind for the whole clip. Long curly magenta/red hair, brown long-sleeve flared mini dress, high heels, small brown handbag.
- One continuous take, no cuts: she walks away from the camera across the courtyard. A rear-view walking clip, not a pose, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–189, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (190 rows each, every frame)
- Pose, 33 landmarks: **190/190**
- Face mesh, 478 landmarks: **0/190**
- Face blendshapes, 52 categories: **0/190** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **0/190**
- Hands, 2x21: **19/190** frames with a hand.
- Silhouette + body parameters: **190 rows**.

## Face numbers
- Blendshape medians: not computed (no blendshape rows) — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view outdoor walking reference: walking away from camera in heels, one hand carrying a small handbag, natural arm swing.
- Face is 0/190 because she never faces the camera and her long hair covers her head; it is NOT a face/expression reference. Hands are only 19/190 (hands mostly holding the bag or occluded at her sides); it is NOT a hand reference.
- NOT a frontal-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW WALK.
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v279.mp4`, `track279.py`, `v279_pose.csv`, `v279_face_mesh.csv`, `v279_face_blendshapes.csv`, `v279_eyes_lips.csv`, `v279_hands.csv`, `v279_body_params.csv`, frame checks in `frames/`, `video279_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
