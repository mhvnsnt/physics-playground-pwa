# Video 326 — Miss Anjela tile 145, fully tracked

## Identity
- Tile 145, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/2950417048656003/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v326.mp4` — 6,191,091 B, vp9, 720x1280, 30.0 fps, 10.474 s, 313 frames
- SHA-256: `6c3af0a4a4dfe72e17d8a62d56327aa5fc99fe6082a947507090f6cd98e1e831`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track326.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on a road/parking area, grey romper, pink sandals, red bag. Walks toward the camera, turns, and walks away.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–312, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Stats.json from the downloading worker corroborates file facts and tile/reel (tile 145).
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (313 rows each, every frame at source fps)
- Pose, 33 landmarks: **313/313 detected**
- Face mesh, 478 landmarks: **27/313 detected**
- Face blendshapes, 52 categories: **27/313 detected**
- Eyes/lips derived table: **27/313 detected**
- Hands, 2x21: **245/313 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **313 rows; pose_detected 313, seg_detected 313**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Outdoor walk, front-to-rear, carrying a bag. Walk reference. Face 27/313 (mostly rear view) — NOT a face reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
