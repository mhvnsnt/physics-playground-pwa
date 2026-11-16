# Video 256 — Miss Anjela tile 75, fully tracked

## Identity
- Tile 75 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1576284067515990/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v256.mp4` — 1385535 B, vp9, 720x1280, 30.0 fps, 14.467 s, 434 frames
- SHA-256: `8f0166a9e4b917d86c2e20ca355b34d72b97bb594b19526ec54abb4797c96744`
- Tracking ran on v256.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track256.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks [0, 108, 217, 325, 433])
- Segment table (Jay's segment rule): ONE segment, frames 0–433, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Single woman, alone, indoors (grey wall, white door with frosted panels behind her), facing the camera for the whole clip. Green strapless "JAMAICA" top, gold bikini-style bottom, long dark ponytail over one shoulder, tattoos on both arms, long light-coloured nails.
- One continuous take, no cuts: she stands facing the camera with small hip sway and weight shift, arms mostly at her sides, holding a pout toward the camera. A frontal posing clip, not a walk, dance, or stretch.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (434 rows each, every frame)
- Pose, 33 landmarks: **434/434**
- Face mesh, 478 landmarks: **434/434**
- Face blendshapes, 52 categories: **434/434** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **434/434**
- Hands, 2x21: **232/434** frames with a hand.
- Silhouette + body parameters: **434 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0195, 'mouthPucker': 0.5594, 'mouthSmileLeft': 0.001, 'mouthSmileRight': 0.0008, 'browInnerUp': 0.529} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A frontal held-pose reference: standing pose, small hip sway and weight shift, sustained pout (mouthPucker median 0.5594), raised brows (browInnerUp median 0.529), mouth mostly closed (jawOpen median 0.0195), effectively no smile (smile medians ~0.001).
- NOT a walk, dance, stretch, or locomotion reference; NOT a hand reference for the frames hands are out of view (hands tracked 232/434); NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, FRONTAL.
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v256.mp4`, `track256.py`, `v256_pose.csv`, `v256_face_mesh.csv`, `v256_face_blendshapes.csv`, `v256_eyes_lips.csv`, `v256_hands.csv`, `v256_body_params.csv`, frame checks in `frames/`, `video256_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
