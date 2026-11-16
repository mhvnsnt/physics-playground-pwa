# Video 163 — TRACKED (mocap + study, restart job 2026-11-05)

## Identity
- Share: https://www.facebook.com/share/r/1ADYhF21ZP/
- Canonical reel: https://www.facebook.com/reel/1478702627455120/
- Owner/caption: unknown (original yt-dlp run returned no owner/caption; nothing invented).
- Original yt-dlp failure (preserved in FAILED.md): `[facebook] 1478702627455120: Cannot parse data` on share, canonical reel, and mobile-watch forms. File on disk was recovered by a sibling route before this job; this job did NOT re-download it.

## File facts (verified with ffprobe + sha256sum)
- File: `v163.mp4` — 2,767,590 B, H.264, 720×1280, 25 fps, 33.550 s, 837 frames
- SHA-256: `a44ef72623c80ba0f9784c3864e41448cfaf82dc195a1a335be79c66af4212fe`
- Tracker: MediaPipe Tasks API (pose, face, hands, selfie segmenter), every frame at source 25 fps, via `track163.py` (video-168 tracker pattern). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.

## Content (frame checks 0/209/418/627/836)
- Single woman, alone, in a garage (garage door, pink side wall, treadmill/elliptical in background), bent-over posing/movement holding bars, turning from front-bent to side during the clip. One continuous take, no cuts.
- Segments (segment rule, ffmpeg scene detection threshold 0.4, `segments.json`): ONE segment, frames 0–836, FEMALE, single subject. No male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- **No poke, press, or dent appears — do not use for belly-poke parameters.**

## Tracks (837 rows each, every frame at 25 fps)
- Pose, 33 landmarks: **757/837**
- Face mesh, 478 landmarks: **3/837 — NOT usable as a face reference** (face is down/away from camera for almost the whole clip; no face numbers are quoted as clip character below)
- Face blendshapes, 52 categories: **3/837** — verified: **no tongue column** in this tracker's blendshape output, so tongue motion is not in any CSV
- Eyes/lips derived table: **3/837**
- Hands, 2×21: **21/837** frames with a hand — hands mostly on the bars / out of frame; framing, not proof of no hands, nothing filled in
- Silhouette + body parameters: **837 rows**; selfie mask on 683/837

## Body parameters — honesty rules (normalised/pixel units only, NOT cm; no 3D depth)
- Pose widths, medians (projections in bent-over/side views, NOT frontal anatomical widths): shoulder 0.2455, hip 0.1374 (normalised).
- Silhouette mask row medians, pixels on a 720 px frame (NOT body measurements): shoulder 441, chest 430, waist 414, hip 294 (611/610/606 rows with a mask width; bent-over pose merges rows, medians only, with caution).
- Thigh gap: median 0 px on 121 rows with a thigh row — **thigh gap effectively NOT MEASURABLE as a frontal gap** (bent-over pose, legs together in projection).
- Hip-centre range: x 0.3470–0.8303, y 0.6235–0.7763 — wide x range is the front-to-side turn plus bent-over sway, not a walk path.
- Tissue jiggle: **NOT MEASURED** — width variation here is pose/turn/camera-angle dominated, not isolated tissue displacement. Hip/buttock-region movement is visible in the frame checks but no jiggle proxy number is claimed from this 2D track.

## Blender/gameplay lesson (only what is visible)
- A bent-over held-pose / sway reference with a front-to-side turn: useful for bent-over posing and hip-sway timing, NOT a walk, dance routine, frontal-face, hand, or poke/contact reference.
- Any clip from it must be labelled FEMALE, SINGLE-SUBJECT, BENT-OVER (garage, bars).

## Deliverables in this folder
- `v163.mp4`, `track163.py`, `track163.log`, `v163_pose.csv`, `v163_face_mesh.csv`, `v163_face_blendshapes.csv`, `v163_eyes_lips.csv`, `v163_hands.csv`, `v163_body_params.csv`, frame checks in `frames/` (check_0/209/418/627/836), `video163_motion_notes.json`, `segments.json`.
- Model task files copied here for the run: `face_landmarker.task`, `hand_landmarker.task`, `selfie_segmenter.tflite` (pose task read from `~/workspace/video-mocap/pose_landmarker.task`).

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Face track is 3 frames only — do not use as face reference.
