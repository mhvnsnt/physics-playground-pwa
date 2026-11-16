# Video 336 — Miss Anjela tile 155, fully tracked

## Identity
- Tile 155, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1102514022142449/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v336.mp4` — 2,415,007 B, h264, 720x1280, 30.0 fps, 13.0 s, 390 frames
- SHA-256: `9fe9d6cb599b0bb85a80ca3d04663ff0e6314a6c55f7cfe9f77c0b5380cd51a3`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track336.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on a patio with big windows, checkered two-piece, sunglasses, curly dark hair. Talking/gesturing to the camera, light dance moves in place, hand gestures.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–389, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (390 rows each, every frame at source fps)
- Pose, 33 landmarks: **390/390 detected**
- Face mesh, 478 landmarks: **229/390 detected**
- Face blendshapes, 52 categories: **229/390 detected**
- Eyes/lips derived table: **229/390 detected**
- Hands, 2x21: **295/390 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **390 rows; pose_detected 390, seg_detected 390**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Talking + gesture + light in-place dance reference, frontal. NOT a walk and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
