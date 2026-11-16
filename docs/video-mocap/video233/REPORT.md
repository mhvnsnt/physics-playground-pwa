# Video 233 — Miss Anjela reel, tile 53

## Identity
- Tile: 53 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/1796869311259822/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v233.mp4` — 5330861 B, vp9, 720x1280, 30.000 fps, 15.211 s, 456 frames
- SHA-256: `ce467e84b0bafa66564cfe70519580aacb913571d2954a0487b6530220c7d323`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track233.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/113/227/341/455)
- Single woman, alone, outdoors by a pool in a bright multicolour bikini, long curly ponytail, bracelets. She stands in side view at the pool edge posing with small sways (frames 0–227), then walks away from the camera along the poolside in rear view (frame 455). A pose-then-walk clip, not a dance or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–455, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at threshold 0.4 found no cuts, consistent with the continuous poolside shot in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (456 rows each, every frame)
- Pose, 33 landmarks: **455/456**
- Face mesh, 478 landmarks: **46/456**
- Face blendshapes, 52 categories: **46/456** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **46/456**
- Hands, 2x21: **143/456** frames with a hand.
- Silhouette + body parameters: **456 rows**; selfie mask on 456/456 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A poolside pose-to-walk reference: held side-pose with small sway, then a rear-view walk. NOT a dance, pose-hold-only, or contact/poke reference; face is only partly tracked (46/456 frames, side/back angles), so it is a weak face reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v233.mp4`, `track233.py`, `v233_pose.csv`, `v233_face_mesh.csv`, `v233_face_blendshapes.csv`, `v233_eyes_lips.csv`, `v233_hands.csv`, `v233_body_params.csv`, `video233_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
