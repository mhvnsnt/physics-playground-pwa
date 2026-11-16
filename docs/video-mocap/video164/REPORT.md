# Video 164 — TRACKED (mocap + study, restart job 2026-11-05)

## Identity
- Share: https://www.facebook.com/share/r/19UTAYesSw/
- Canonical reel: https://www.facebook.com/reel/2143240119612149/
- Owner/caption: unknown (original yt-dlp run returned no owner/caption; nothing invented).
- Original yt-dlp failure (preserved in FAILED.md): `[facebook] 2143240119612149: Cannot parse data` on share, canonical reel, and mobile-watch forms. File on disk was recovered by a sibling route before this job; this job did NOT re-download it.

## File facts (verified with ffprobe + sha256sum)
- File: `v164.mp4` — 9,993,186 B, H.264, 720×1280, 30 fps, 59.140 s, 1,770 frames
- SHA-256: `9b8f689b0893a6ad7d0b75dde6e2d91b3e0e401fba74d6b4f9fef9a046899869`
- Tracker: MediaPipe Tasks API (pose, face, hands, selfie segmenter), every frame at source 30 fps, via `track164.py` (video-168 tracker pattern). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/442/885/1327/1769)
- Single woman, alone, rear view, standing/bouncing on a mini-trampoline in a pink-walled room, stepping and swaying her hips, arms mostly down/at sides. One continuous take, no cuts.
- Segments (segment rule, ffmpeg scene detection threshold 0.4, `segments.json`): ONE segment, frames 0–1769, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — do not use for belly-poke parameters.**

## Tracks (1,770 rows each, every frame at 30 fps)
- Pose, 33 landmarks: **1770/1770**
- Face mesh, 478 landmarks: **0/1770 — NOT a face reference** (rear view throughout; face never faces the camera)
- Face blendshapes, 52 categories: **0/1770** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: **0/1770**
- Hands, 2×21: **260/1770** frames with a hand — arms at sides, hands intermittently in frame
- Silhouette + body parameters: **1770 rows**; selfie mask on 1770/1770

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians (rear-view projections, NOT frontal anatomical widths): shoulder 0.2158, hip 0.1464 (normalised).
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 195, chest 233, waist 236, hip 229 (all 1,770 rows).
- Thigh gap: median 0 px on all 1,770 rows — **thigh gap effectively NOT MEASURABLE as a frontal gap** (rear view, legs together in projection).
- Hip-centre range: x 0.4817–0.5873, y 0.4402–0.5681 — small sway/bounce range on the trampoline, not a walk path.
- Tissue jiggle: **NOT MEASURED** — width variation here is bounce/step/sway dominated, not isolated tissue displacement. No jiggle proxy number is claimed from this 2D track.

## Blender/gameplay lesson (only what is visible)
- A rear-view trampoline bounce/step reference with hip sway: useful for bounce timing and hip-sway on a spring surface, NOT a walk, dance routine, frontal-face, hand, or poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, REAR-VIEW (trampoline).

## Deliverables in this folder
- `v164.mp4`, `track164.py`, `track164.log`, `v164_pose.csv`, `v164_face_mesh.csv`, `v164_face_blendshapes.csv`, `v164_eyes_lips.csv`, `v164_hands.csv`, `v164_body_params.csv`, frame checks in `frames/` (check_0/442/885/1327/1769), `video164_motion_notes.json`, `segments.json`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Face track is 0 frames — do not use as face reference.
