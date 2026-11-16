# Video 249 — Miss Anjela reel, tile 69

## Identity
- Tile: 69 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/1816499582995022/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v249.mp4` — 3256265 B, vp9, 720x1280, 30.000 fps, 10.300 s, 309 frames
- SHA-256: `cc4e89bff8f0107b60a34b79de4b9cd2d64cdbf3a12c3477440409fdebbd70e1`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track249.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/77/154/231/308)
- Single woman, alone, in a shower (white tiled wall), rear view, close-up on the upper body. She rinses and works through her long curly hair with both hands raised to her head (frames 0–308). A hair-washing / grooming clip, not a walk, dance, or stretch. The lower body is out of frame for most of the clip, which is why pose coverage is partial.
- Segments (Jay's segment rule): ONE segment, frames 0–308, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at threshold 0.4 found no cuts, consistent with the continuous shower shot in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (309 rows each, every frame)
- Pose, 33 landmarks: **233/309**
- Face mesh, 478 landmarks: **11/309**
- Face blendshapes, 52 categories: **11/309** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **11/309**
- Hands, 2x21: **266/309** frames with a hand.
- Silhouette + body parameters: **309 rows**; selfie mask on 309/309 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- An arms-raised grooming reference: both hands working through hair, upper-body rear view, with strong hand coverage (266/309). NOT a walk, dance, full-body, or face reference (face 11/309); NOT a contact/poke reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v249.mp4`, `track249.py`, `v249_pose.csv`, `v249_face_mesh.csv`, `v249_face_blendshapes.csv`, `v249_eyes_lips.csv`, `v249_hands.csv`, `v249_body_params.csv`, `video249_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
