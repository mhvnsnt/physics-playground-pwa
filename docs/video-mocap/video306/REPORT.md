# Video 306 — Miss Anjela tile 125, fully tracked

## Identity
- Tile 125, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1113742304503259/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v306.mp4` — 5,685,639 B, vp9, 720x1280, 30.0 fps, 10.288 s, 308 frames
- SHA-256: `65490fe2c266bb13db9fc4140ba6eb912979dbf1eaf2bf111270ccefd054ae2c`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track306.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman indoors (hallway/balcony area), long curly dark hair, sparkly short dress, pink handbag. She turns, then walks away from the camera through a doorway, rear view for most of the clip.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–307, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (308 rows each, every frame at source fps)
- Pose, 33 landmarks: **307/308 detected**
- Face mesh, 478 landmarks: **18/308 detected**
- Face blendshapes, 52 categories: **18/308 detected**
- Eyes/lips derived table: **18/308 detected**
- Hands, 2x21: **186/308 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **308 rows; pose_detected 307, seg_detected 308**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Rear-view indoor walk through a doorway; walk reference, rear view only. NOT a face reference (face 18/308) and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
