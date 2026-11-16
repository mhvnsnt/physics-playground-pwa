# Video 240 — Miss Anjela reel, tile 60

## Identity
- Tile: 60 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/2182536522474651/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v240.mp4` — 3488118 B, vp9, 720x1280, 30.000 fps, 7.269 s, 214 frames
- SHA-256: `72ec310b4f6f007c82e69fd730d9a934c9724762aa64669b3540e8603b90c088`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track240.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/53/106/140/155/162/170/200/213)
- Single woman, alone, in a black-and-white polka-dot outfit, long curly hair, walking outdoors. Part 1 (frames 0–~162): a night walk on a paved street, toward and then past the camera. Part 2 (frames ~163–213): a daytime walk in rear view on the same street (overpass, orange barrier, potted plants). The join is bracketed between frames 155 and 170 by frame checks (frame 162 is blurred/transitional); ffmpeg scene-cut detection at threshold 0.4 found no cut, so the exact cut frame is NOT asserted — the two parts are split here on the visual night/day change, not on a detector hit.
- Segments (Jay's segment rule): TWO segments, both FEMALE, single subject — frames 0–~162 night walk, frames ~163–213 day walk. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects or across the two parts.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (214 rows each, every frame)
- Pose, 33 landmarks: **214/214**
- Face mesh, 478 landmarks: **0/214**
- Face blendshapes, 52 categories: **0/214** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **0/214**
- Hands, 2x21: **131/214** frames with a hand.
- Silhouette + body parameters: **214 rows**; selfie mask on 214/214 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A two-part walk reference (night + day, same outfit/street): use the parts separately, never averaged across the cut. NOT a dance or contact/poke reference; face untracked (0/214, back/side angles), so it is NOT a face reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v240.mp4`, `track240.py`, `v240_pose.csv`, `v240_face_mesh.csv`, `v240_face_blendshapes.csv`, `v240_eyes_lips.csv`, `v240_hands.csv`, `v240_body_params.csv`, `video240_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
