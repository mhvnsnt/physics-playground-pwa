# Video 359 — Miss Anjela tile 150, fully tracked

## Identity
- Tile 150, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1437763628301439/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v359.mp4` — 4,732,348 B, vp9, 720x1280, 30.0 fps, 7.92 s, 237 frames
- SHA-256: `048fa9297c3fdf4d815638602e43801a916f3de163419855fe700010b48083f8`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track359.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on dry grass/field, turquoise dress, braids. Walks, turns, walks away, turns back toward the camera at the end.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–236, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (237 rows each, every frame at source fps)
- Pose, 33 landmarks: **237/237 detected**
- Face mesh, 478 landmarks: **61/237 detected**
- Face blendshapes, 52 categories: **61/237 detected**
- Eyes/lips derived table: **61/237 detected**
- Hands, 2x21: **208/237 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **237 rows; pose_detected 237, seg_detected 237**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Outdoor field walk with turns. Walk reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
