# Video 353 — Miss Anjela tile 172, fully tracked

## Identity
- Tile 172, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1619857743183724/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v353.mp4` — 2,501,789 B, vp9, 720x1280, 30.0 fps, 4.533 s, 136 frames
- SHA-256: `1ba1c5aba2fdaf15bb81551ebc06bc94e82cd043000060fa0a0098d594033b15`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track353.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 2 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on a street, rear view, patterned romper, heels. Walks away from the camera down the street.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–135, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (136 rows each, every frame at source fps)
- Pose, 33 landmarks: **136/136 detected**
- Face mesh, 478 landmarks: **0/136 detected**
- Face blendshapes, 52 categories: **0/136 detected**
- Eyes/lips derived table: **0/136 detected**
- Hands, 2x21: **122/136 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **136 rows; pose_detected 136, seg_detected 136**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Rear-view street walk. Walk reference. Face 0/136 — NOT a face reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
