# Video 259 — Miss Anjela tile 78, fully tracked

## Identity
- Tile 78 of the Miss Anjela Facebook Reels grid, profile 61574768731891.
- Canonical reel: https://www.facebook.com/reel/3537094796451917/
- Owner: Miss Anjela (Reels grid profile 61574768731891). No caption returned by yt-dlp, none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v259.mp4` — 1199064 B, vp9, 720x1280, 30.0 fps, 5.533 s, 166 frames
- SHA-256: `eb2a823d2d7a399d1837d4019fd9ff4bf5e369ba141dfbb2bc8cde21fd90c548`
- Tracking ran on v259.mp4 directly (codec reads fine in OpenCV on this VM; no H.264 copy needed).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track259.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/41/83/124/165)
- Single woman, alone, in a long red dress with a high slit and strappy heels, carrying a small pink bag, long straight dark hair.
- One continuous take, no cuts: she walks toward and past the camera through a decorated indoor room (fireplace, wreath, garland), then outside at night along a building front, and walks away toward a parked car (rear view at the end). A walking clip, front to side to rear view as she moves.
- Segments (Jay's segment rule): ONE segment, frames 0–165, FEMALE, single subject. (The scene detector flagged frame 0 only, which is just the first frame, not a cut.) No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (166 rows each, every frame)
- Pose, 33 landmarks: **163/166**
- Face mesh, 478 landmarks: **44/166**
- Face blendshapes, 52 categories: **44/166** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV and must never be invented.
- Eyes/lips derived table: **44/166**
- Hands, 2x21: **85/166** frames with a hand.
- Silhouette + body parameters: **166 rows**.

## Face numbers
- Blendshape medians: {'jawOpen': 0.0002, 'mouthPucker': 0.1663, 'mouthSmileLeft': 0.012, 'mouthSmileRight': 0.0215, 'browInnerUp': 0.2748} — tracker-threshold values, not verified rates.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never cm.
- Not-visible body parts are recorded NOT VISIBLE / NOT MEASURABLE in the CSV notes, never estimated.
- Tissue jiggle: NOT MEASURED unless a dedicated displacement analysis is recorded here — width variation alone is pose/camera motion, not tissue displacement.

## Blender/gameplay lesson (only what is visible)
- A real walking reference: full-body walk in heels, front view turning to side and then rear view as she walks away, natural arm swing with a small bag in one hand.
- Face is only tracked on 44/166 frames (face turns away / gets small as she walks off), so it is NOT a reliable face/expression reference; mouth mostly closed on the tracked frames (jawOpen median 0.0002), pucker median 0.1663, smile medians ~0.01–0.02 — effectively no smile.
- NOT a held-pose, dance, or stretch reference; NOT a poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, WALK (front-to-rear).
- No retarget is claimed (tracking CSVs are not playable clips). No ARKit/Rokoko claims — this is MediaPipe.

## Deliverables in this folder
- `v259.mp4`, `track259.py`, `v259_pose.csv`, `v259_face_mesh.csv`, `v259_face_blendshapes.csv`, `v259_eyes_lips.csv`, `v259_hands.csv`, `v259_body_params.csv`, frame checks in `frames/`, `video259_motion_notes.json`, `INDEX-UPDATE.md`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed. No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
