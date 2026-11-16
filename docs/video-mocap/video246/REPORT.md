# Video 246 — Miss Anjela reel, tile 66

## Identity
- Tile: 66 (Miss Anjela tiles 38–174 batch, chunk 38–71)
- Canonical reel: https://www.facebook.com/reel/2318265125602624/
- Profile: Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Owner/caption: not returned by the no-login download; none invented.

## File facts (verified with ffprobe + sha256sum)
- File: `v246.mp4` — 723601 B, vp9, 720x1280, 30.000 fps, 8.333 s, 250 frames
- SHA-256: `a4533ff8ce581902f19e4ad4b11cdab15b99365feb0118724afee15a7fa8ab7d`
- No H.264 copy needed (vp9 reads in OpenCV on this VM).
- Tracker: MediaPipe Tasks API (pose_landmarker, face_landmarker, hand_landmarker, selfie segmenter), every frame at source fps, via `track246.py` (adapted from track250.py: only video path and output filenames changed). Run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/62/124/186/249)
- Single woman, alone, indoors in a kitchen/living area, in a black bodysuit, hair in a top bun. She starts in close side view (frame 0), steps back to a full frontal view, and dances in place with arm movements, hip sway, and smiles (frames 124–249). A short dance/pose clip, not a walk or stretch.
- Segments (Jay's segment rule): ffmpeg scene-cut detection at threshold 0.4 flagged frame 1, but frame checks show one continuous shot in one room with no location or subject change, so this is recorded as ONE segment, frames 0–249, FEMALE, single subject — the frame-1 flag is a detector artefact at the clip start, noted here rather than hidden. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (250 rows each, every frame)
- Pose, 33 landmarks: **250/250**
- Face mesh, 478 landmarks: **94/250**
- Face blendshapes, 52 categories: **94/250** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: **94/250**
- Hands, 2x21: **196/250** frames with a hand.
- Silhouette + body parameters: **250 rows**; selfie mask on 250/250 rows.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- All body numbers in the CSVs are 2D pixel projections from this video, never anatomy and never centimetres.
- Body parts not visible in this clip are recorded NOT VISIBLE / NOT MEASURABLE in the notes, never estimated.
- No retarget claimed: these CSVs are tracking data, not playable animation clips.
- No ARKit/Rokoko claims: this is MediaPipe tracking only.

## Blender/gameplay lesson (only what the tracks support)
- An indoor dance/pose reference: frontal dance with arm movement, hip sway, and smiles, with full pose coverage (250/250) and good hand coverage (196/250). NOT a walk or contact/poke reference.
- Any clip from it must be labelled with its segment label(s) above once frame checks confirm them.

## Deliverables in this folder
- `v246.mp4`, `track246.py`, `v246_pose.csv`, `v246_face_mesh.csv`, `v246_face_blendshapes.csv`, `v246_eyes_lips.csv`, `v246_hands.csv`, `v246_body_params.csv`, `video246_motion_notes.json`, `INDEX-UPDATE.md`, frame checks in `frames/`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
