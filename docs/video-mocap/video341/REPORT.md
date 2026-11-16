# Video 341 — Miss Anjela tile 160, fully tracked

## Identity
- Tile 160, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/2178885306397359/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v341.mp4` — 6,084,928 B, vp9, 720x1280, 30.0 fps, 34.53 s, 1035 frames
- SHA-256: `a0b3bc97709e2a588d53d2b5891d7680b1f150c1b3f0f13c38932e88c6d2be34`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track341.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman indoors, bathroom mirror selfie, cap, olive top, grey leggings, phone in hand. Posing, small dance moves in place, adjusting her cap.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–1034, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Long clip: 1,035 frames (~34.5 s).
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (1035 rows each, every frame at source fps)
- Pose, 33 landmarks: **1035/1035 detected**
- Face mesh, 478 landmarks: **817/1035 detected**
- Face blendshapes, 52 categories: **817/1035 detected**
- Eyes/lips derived table: **817/1035 detected**
- Hands, 2x21: **1035/1035 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **1035 rows; pose_detected 1035, seg_detected 1035**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Indoor mirror posing + small in-place dance reference. NOT a walk and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
