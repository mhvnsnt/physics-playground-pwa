# Video 360 — Miss Anjela tile 151, fully tracked

## Identity
- Tile 151, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/3365552886950822/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v360.mp4` — 923,134 B, vp9, 720x1280, 30.0 fps, 9.173 s, 275 frames
- SHA-256: `801fdebee91c6cd1a62c4e1bbb4dcca0ee2095647483e6793cbbb3795e48f329`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track360.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman indoors, mirror selfie, black outfit, bob haircut. Posing, turning side-to-rear, over-shoulder looks.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–274, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (275 rows each, every frame at source fps)
- Pose, 33 landmarks: **275/275 detected**
- Face mesh, 478 landmarks: **92/275 detected**
- Face blendshapes, 52 categories: **92/275 detected**
- Eyes/lips derived table: **92/275 detected**
- Hands, 2x21: **198/275 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **275 rows; pose_detected 275, seg_detected 275**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Indoor mirror posing with turns. Posing reference. NOT a walk and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
