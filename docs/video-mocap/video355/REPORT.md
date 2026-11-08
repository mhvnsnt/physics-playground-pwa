# Video 355 — Miss Anjela tile 174, fully tracked

## Identity
- Tile 174, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1733428204610723/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.
- H.264 working copy: `v355-h264.mp4` (AV1 original returns 0 frames in OpenCV here, so tracking ran on the copy; the original is kept as-is).

## File facts (verified with ffprobe + sha256sum)
- File: `v355.mp4` — 4,394,597 B, av1, 1440x2560, 30.0 fps, 8.152 s, 244 frames
- SHA-256: `5aed548ba1a0ab96d7bbe94c38ecc37a31873518ea8291291eaa21f27b979441`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track355.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors (parking area/street), grey romper, red bag, phone. Walks, turns, over-shoulder looks.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–243, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: AV1 original (1440x2560); tracking ran on the H.264 working copy, original kept as-is.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (244 rows each, every frame at source fps)
- Pose, 33 landmarks: **244/244 detected**
- Face mesh, 478 landmarks: **58/244 detected**
- Face blendshapes, 52 categories: **58/244 detected**
- Eyes/lips derived table: **58/244 detected**
- Hands, 2x21: **154/244 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **244 rows; pose_detected 244, seg_detected 244**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Street/parking walk + posing, mixed angles. Walk/posing reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
