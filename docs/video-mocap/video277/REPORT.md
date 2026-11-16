# Video 277 — Miss Anjela tile 96, fully tracked

## Identity
- Tile 96 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1673876851042921/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v277.mp4` — 1762487 B, vp9, 720x1280, 29.99 fps, 4.635 s, 139 frames
- SHA-256: `7191655d1ffe74db3dfca0fb93c192d05d0b7cc09a942efa5433b045c857a8cf`
- Tracking ran on v277.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track277.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/34/69/104/138)
- Single woman, alone, outdoors on a paved path with greenery behind her, seen from behind for almost the whole clip. Grey mesh-patterned short romper, bright pink slides, red bag, long dark ponytail.
- One continuous take, no cuts: she walks away from the camera, bends forward mid-clip (hands toward her legs), then stands again. A rear-view walk-and-bend clip, not a frontal pose, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–138, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (139 rows each, every frame)
- Pose, 33 landmarks: **139/139**
- Face mesh, 478 landmarks: **8/139**
- Face blendshapes, 52 categories: **8/139** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **8/139**
- Hands, 2x21: **133/139** frames with a hand.
- Silhouette + body parameters: **139 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0001, 'mouthPucker': 0.1209, 'mouthSmileLeft': 0.0482, 'mouthSmileRight': 0.0931, 'browInnerUp': 0.0416} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view outdoor movement reference: walking away from camera plus a forward bend and return to standing — useful for rear-view walk and bend poses.
- Face is only 8/139 because she faces away from the camera for the whole clip; it is NOT a face/expression reference. Hands are well tracked (133/139).
- NOT a frontal-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW WALK + BEND.
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v277.mp4`, `track277.py`, `v277_pose.csv`, `v277_face_mesh.csv`, `v277_face_blendshapes.csv`, `v277_eyes_lips.csv`, `v277_hands.csv`, `v277_body_params.csv`, frame checks in `frames/`, `video277_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
