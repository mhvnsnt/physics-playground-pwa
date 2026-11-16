# Video 238 — Miss Anjela reel, tile 58

## Identity
- Tile: 58 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/1101499469192749/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v238.mp4` — 1656747 B, vp9, 720x988, 30.000 fps, 6.767 s, 203 frames
- SHA-256: `eb277a8853681333f2b186bf41b66881595cdb8218ce82a065df04ba9b99cfa4`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track238.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/50/101/151/202)
- Single lead woman on a stage at a night concert/club event, in a white long-sleeve outfit with white knee socks and sneakers, very long braids, sunglasses. She dances and poses on stage in front of a crowd holding phones (frames 0–202). A stage dance/pose clip. The crowd is background only — the tracker follows the lead subject only, and no crowd member is tracked.
- Segments (Jay's segment rule): ONE segment, frames 0–202, FEMALE, single lead subject (crowd in background, untracked). No male lead footage, no non-person cutaway. Nothing averaged across subjects. Scene-cut detection at threshold 0.4 found no cuts, consistent with the continuous stage shot in the frame checks.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (203 rows each, every frame)
- Pose, 33 landmarks: **201/203**
- Face mesh, 478 landmarks: **0/203**
- Face blendshapes, 52 categories: **0/203** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **0/203**
- Hands, 2x21: **139/203** frames with a hand.
- Silhouette + body parameters: **203 rows**; selfie mask on 203/203 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- A stage dance/pose reference: bending, stepping, and posing for a crowd, with strong pose (201/203) and hand (139/203) coverage. NOT a walk or contact/poke reference; face untracked (0/203, sunglasses + angles), so it is NOT a face reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v238.mp4`, `track238.py`, `v238_pose.csv`, `v238_face_mesh.csv`, `v238_face_blendshapes.csv`, `v238_eyes_lips.csv`, `v238_hands.csv`, `v238_body_params.csv`, `video238_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
