# Video 166 — TRACKED (mocap + study, restart job 2026-11-05)

## Identity
- Share: https://www.facebook.com/share/r/1YiMtzceJo/
- Canonical reel: https://www.facebook.com/reel/1866677831364735/
- Owner/caption: unknown (original yt-dlp run returned no owner/caption; nothing invented).
- Original yt-dlp failure (preserved in FAILED.md): `[facebook] 1866677831364735: Cannot parse data` on share, canonical reel, and mobile-watch forms. File on disk was recovered by a sibling route before this job; this job did NOT re-download it.

## File facts (verified with ffprobe + sha256sum)
- File: `v166.mp4` — 2,974,697 B, H.264, 720×1280, 30 fps, 19.200 s, 574 frames
- SHA-256: `f22c2df2b2a01559240922805ab1c1375a87e7e764fe9625c3132f766332bec9`
- Tracker: MediaPipe Tasks API (pose, face, hands, selfie segmenter), every frame at source 30 fps, via `track166.py` (video-168 tracker pattern). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python. (An earlier partial run's progress log was superseded by this completed run's `track166.log`; no checkpoint file was deleted.)

## Content (frame checks 0/143/287/431/573)
- Single woman, alone, bent-over on dip bars in a pink-walled room (large speaker, disco lights), hip movement, face down toward the floor for the whole clip. One continuous take, no cuts.
- Segments (segment rule, ffmpeg scene detection threshold 0.4, `segments.json`): ONE segment, frames 0–573, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — do not use for belly-poke parameters.**

## Tracks (574 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **488/574**
- Face mesh, 478 landmarks: **16/574 — NOT usable as a face reference** (face down/out of frame for almost the whole clip; no face numbers are quoted as clip character below)
- Face blendshapes, 52 categories: **16/574** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: **16/574**
- Hands, 2×21: **88/574** frames with a hand — hands on the bars, intermittently tracked
- Silhouette + body parameters: **574 rows**; selfie mask on 574/574

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians (bent-over projections, NOT frontal anatomical widths): shoulder 0.4928, hip 0.2422 (normalised).
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 515, chest 387, waist 357, hip 314 (420–485 rows with a mask width; bent-over pose merges rows, medians only, with caution).
- Thigh gap: median 0 px on 46 rows with a thigh row — **thigh gap effectively NOT MEASURABLE as a frontal gap** (bent-over pose, legs together in projection).
- Hip-centre range includes out-of-frame values (x up to 1.0111) — a tracker artefact in this bent-over framing, NOT a clean movement path; no path claim is made from it.
- Tissue jiggle: **NOT MEASURED** — width variation here is pose/movement dominated, not isolated tissue displacement. No jiggle proxy number is claimed from this 2D track.

## Blender/gameplay lesson (only what is visible)
- A bent-over bars-pose / hip-movement reference: useful for bent-over posing and hip-motion timing, NOT a walk, dance routine, frontal-face, hand, or poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, BENT-OVER (bars, pink room).

## Deliverables in this folder
- `v166.mp4`, `track166.py`, `track166.log`, `v166_pose.csv`, `v166_face_mesh.csv`, `v166_face_blendshapes.csv`, `v166_eyes_lips.csv`, `v166_hands.csv`, `v166_body_params.csv`, frame checks in `frames/` (check_0/143/287/431/573), `video166_motion_notes.json`, `segments.json`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Face track is 16 frames only — do not use as face reference.
