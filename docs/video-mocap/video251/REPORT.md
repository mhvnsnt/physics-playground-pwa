# Video 251 — Miss Anjela reel, tile 70

## Identity
- Tile: 70 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/1678318120387794/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v251.mp4` — 6323791 B, vp9, 720x1280, 30.000 fps, 18.167 s, 545 frames
- SHA-256: `4e7099d695fa4513dfe4648f9a06e15e60586ae82b5bd3f7f673417e0b177549`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track251.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/136/272/408/544)
- Single lead woman at a beach in a black-and-white bikini, long curly ponytail, bracelets. She stands at the water's edge in side view (frame 0), raises both arms and dances/poses facing the camera (frame 272), then walks toward the camera along the sand (frame 544). A beach pose-dance-walk clip, not a stretch. Other beachgoers swim in the distant background (frame 0) — background only, untracked; the tracker follows the lead subject only.
- Segments (Jay's segment rule): ONE segment, frames 0–544, FEMALE, single lead subject (distant background beachgoers untracked). No male lead footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at threshold 0.4 found no cuts, consistent with the continuous beach shot in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (545 rows each, every frame)
- Pose, 33 landmarks: **545/545**
- Face mesh, 478 landmarks: **191/545**
- Face blendshapes, 52 categories: **191/545** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **191/545**
- Hands, 2x21: **246/545** frames with a hand.
- Silhouette + body parameters: **545 rows**; selfie mask on 545/545 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A beach pose-dance-walk reference: side pose, arms-raised dance, and frontal walk, with full pose coverage (545/545). NOT a contact/poke reference; face partial (191/545, head-down/side angles for much of the clip).
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v251.mp4`, `track251.py`, `v251_pose.csv`, `v251_face_mesh.csv`, `v251_face_blendshapes.csv`, `v251_eyes_lips.csv`, `v251_hands.csv`, `v251_body_params.csv`, `video251_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
