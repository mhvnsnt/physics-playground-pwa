# Video 354 — Miss Anjela tile 173, fully tracked

## Identity
- Tile 173, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/2074640796494835/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v354.mp4` — 8,508,025 B, vp9, 720x1280, 30.0 fps, 17.811 s, 533 frames
- SHA-256: `5fa0a90c69131561fed5681104c397310288f5411c2f794b5d5a0e4df7bbfc51`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track354.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman standing in a pool, yellow two-piece, flowers in curly hair. Posing, turning, hand gestures, turning to rear view.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–532, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.

- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (533 rows each, every frame at source fps)
- Pose, 33 landmarks: **533/533 detected**
- Face mesh, 478 landmarks: **401/533 detected**
- Face blendshapes, 52 categories: **401/533 detected**
- Eyes/lips derived table: **401/533 detected**
- Hands, 2x21: **470/533 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **533 rows; pose_detected 533, seg_detected 533**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Pool posing, frontal-to-rear. Posing reference. NOT a walk and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
