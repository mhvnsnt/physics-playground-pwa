# Video 320 — Miss Anjela tile 139, fully tracked

## Identity
- Tile 139, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1473214901291983/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v320.mp4` — 31,987,371 B, vp9, 720x1280, 30.0 fps, 101.267 s, 3038 frames
- SHA-256: `fa31c54aedabaeee25a269f2af192693b46ff5954158cce714635f107c951f99`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track320.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman in a kitchen cooking: steaks in a pan, moving around the kitchen, bending, turning, tasting food. Mid-clip the camera moves to a close-up of the food (pan/tray) and back — a camera move, not a cut (scene detector found no cuts above 0.4).
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–3037, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Long clip: 3,038 frames (~101 s). Pose detection drops on 940 frames (camera moves, back views, close-ups) — recorded, not filled.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (3038 rows each, every frame at source fps)
- Pose, 33 landmarks: **2098/3038 detected**
- Face mesh, 478 landmarks: **692/3038 detected**
- Face blendshapes, 52 categories: **692/3038 detected**
- Eyes/lips derived table: **692/3038 detected**
- Hands, 2x21: **1598/3038 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **3038 rows; pose_detected 2098, seg_detected 2988**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Daily-activity kitchen reference: moving, bending, turning, reaching. NOT a walk, dance, or poke reference. The food close-up is a camera move inside the same continuous clip, kept and labelled, not a separate segment.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
