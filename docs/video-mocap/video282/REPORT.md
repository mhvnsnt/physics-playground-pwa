# Video 282 — Miss Anjela tile 101, fully tracked

## Identity
- Tile 101 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1096925289892509/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v282.mp4` — 1969426 B, vp9, 720x1280, 30.0 fps, 9.1 s, 273 frames
- SHA-256: `8c47586f76064edb826053e70c0a23b2ec8e6ee5fbb80626d43ba11cbd704c17`
- Tracking ran on v282.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track282.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/68/136/204/272)
- Single woman, alone, indoors, seen from behind for the whole clip. Long curly dark hair, bright orange/pink tie-dye romper with ruffled shorts, pink handbag, heels.
- One continuous take, no cuts: she opens a door with a key card, then walks away from the camera down a hotel-style corridor. A rear-view walking clip, not a pose, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–272, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (273 rows each, every frame)
- Pose, 33 landmarks: **273/273**
- Face mesh, 478 landmarks: **1/273**
- Face blendshapes, 52 categories: **1/273** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **1/273**
- Hands, 2x21: **180/273** frames with a hand.
- Silhouette + body parameters: **273 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0041, 'mouthPucker': 0.8502, 'mouthSmileLeft': 0.0, 'mouthSmileRight': 0.0, 'browInnerUp': 0.0106} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view indoor walking reference: door-opening with a key card, then walking away down a corridor in heels, handbag in hand, natural arm swing.
- Face is 1/273 because she faces away from the camera for the whole clip; it is NOT a face/expression reference. Hands are well tracked (180/273), including the door-opening reach.
- NOT a frontal-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW WALK + DOOR OPEN.
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v282.mp4`, `track282.py`, `v282_pose.csv`, `v282_face_mesh.csv`, `v282_face_blendshapes.csv`, `v282_eyes_lips.csv`, `v282_hands.csv`, `v282_body_params.csv`, frame checks in `frames/`, `video282_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
