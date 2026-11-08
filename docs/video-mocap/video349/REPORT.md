# Video 349 — Miss Anjela tile 168, fully tracked

## Identity
- Tile 168, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/934060835966943/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v349.mp4` — 5,563,223 B, vp9, 720x1280, 30.0 fps, 11.913 s, 357 frames
- SHA-256: `4d49f70d651c40e7b984592acafae7fe967ef27f068db39106c6413701bb2202`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track349.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on a street, patterned romper, heels. Posing and walking, turns, over-shoulder looks, walking along the street.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–356, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (357 rows each, every frame at source fps)
- Pose, 33 landmarks: **357/357 detected**
- Face mesh, 478 landmarks: **10/357 detected**
- Face blendshapes, 52 categories: **10/357 detected**
- Eyes/lips derived table: **10/357 detected**
- Hands, 2x21: **318/357 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **357 rows; pose_detected 357, seg_detected 357**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Street walk + posing, mixed angles. Walk/posing reference. Face 10/357 — NOT a face reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
