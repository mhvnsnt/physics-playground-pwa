# Video 313 — Miss Anjela tile 132, fully tracked

## Identity
- Tile 132, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1690898059749037/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v313.mp4` — 3,031,128 B, vp9, 720x1280, 30.0 fps, 12.833 s, 385 frames
- SHA-256: `aa68c5ddb9e67fe0ea80fed8321388829d04f16877cf72e02cf53945822b6c06`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track313.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors at night in a parking area, pink knit two-piece, long dark hair. Over-shoulder look at the camera, then she walks away, rear view.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–384, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (385 rows each, every frame at source fps)
- Pose, 33 landmarks: **385/385 detected**
- Face mesh, 478 landmarks: **14/385 detected**
- Face blendshapes, 52 categories: **14/385 detected**
- Eyes/lips derived table: **14/385 detected**
- Hands, 2x21: **20/385 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **385 rows; pose_detected 385, seg_detected 385**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Rear-view night outdoor walk; walk reference. NOT a face reference (face 14/385) and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
