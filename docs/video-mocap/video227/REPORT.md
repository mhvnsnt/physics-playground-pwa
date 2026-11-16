# Video 227 — Miss Anjela reel, tile 47

## Identity
- Tile: 47 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/2189948298263036/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v227.mp4` — 9618314 B, vp9, 720x1280, 30.000 fps, 24.267 s, 728 frames
- SHA-256: `fa34a96df85a47de545255757fac7d1deb37e6ccfc09b35a0c6cb9bcf136bf59`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track227.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/182/364/546/727)
- Single woman, alone, in a white short-sleeve crop top, grey shorts, pink patterned headscarf, and glasses. One continuous take, no cuts: she walks away from the camera through a bedroom (frame 0, rear view), reaches a sliding glass door to a patio (frame 182), continues walking outside past a table-tennis table (frame 364, rear/side view), and ends walking toward the camera on a stone path by a pool (frame 727, frontal, head down). A natural walk clip, not a dance, pose-hold, or stretch.
- Segments (Jay's segment rule): ONE segment, frames 0–727, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at thresholds 0.4/0.3/0.2 found no cuts, consistent with the continuous walk seen in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (728 rows each, every frame)
- Pose, 33 landmarks: **712/728**
- Face mesh, 478 landmarks: **0/728**
- Face blendshapes, 52 categories: **0/728** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **0/728**
- Hands, 2x21: **344/728** frames with a hand.
- Silhouette + body parameters: **728 rows**; selfie mask on 728/728 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A real walking reference: rear-view walk with natural arm swing and hip sway, turning to a frontal walk at the end. NOT a dance, pose-hold, or contact/poke reference; NOT a face reference (face untracked throughout).
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v227.mp4`, `track227.py`, `v227_pose.csv`, `v227_face_mesh.csv`, `v227_face_blendshapes.csv`, `v227_eyes_lips.csv`, `v227_hands.csv`, `v227_body_params.csv`, `video227_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/` (check_0/182/364/546/727).
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
