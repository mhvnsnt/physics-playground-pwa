# Video 285 — Miss Anjela tile 104, fully tracked

## Identity
- Tile 104 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/1138961221826164/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v285.mp4` — 743655 B, vp9, 720x1280, 24.0 fps, 7.917 s, 190 frames
- SHA-256: `6192dc022d85223710b4b5294c2f2d6deffd705b694a971afc3a44a76e92e0d3`
- Tracking ran on v285.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track285.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/47/95/142/189)
- Single woman, alone, indoors, seen from behind for the whole clip. Hair in a low bun, backless black satin-style dress, thin necklace.
- One continuous take, no cuts: she walks away from the camera through a corridor past elevators and into a room at the end. A rear-view walking clip, not a pose, dance, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–189, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (190 rows each, every frame)
- Pose, 33 landmarks: **190/190**
- Face mesh, 478 landmarks: **1/190**
- Face blendshapes, 52 categories: **1/190** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **1/190**
- Hands, 2x21: **95/190** frames with a hand.
- Silhouette + body parameters: **190 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0006, 'mouthPucker': 0.9022, 'mouthSmileLeft': 0.0007, 'mouthSmileRight': 0.0, 'browInnerUp': 0.0346} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A rear-view indoor walking reference: walking away from camera through a corridor and into a room, natural arm swing. Note the source is 24 fps, not 30 — frame timing differs from the 30 fps clips.
- Face is 1/190 because she faces away from the camera for the whole clip; it is NOT a face/expression reference. (The single tracked face frame's blendshape medians are meaningless alone and are not quoted as a pattern.)
- NOT a frontal-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW WALK (24 fps).
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v285.mp4`, `track285.py`, `v285_pose.csv`, `v285_face_mesh.csv`, `v285_face_blendshapes.csv`, `v285_eyes_lips.csv`, `v285_hands.csv`, `v285_body_params.csv`, frame checks in `frames/`, `video285_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
