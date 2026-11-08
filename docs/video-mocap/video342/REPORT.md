# Video 342 — Miss Anjela tile 161, fully tracked

## Identity
- Tile 161, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/28372519665773939/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v342.mp4` — 2,276,433 B, vp9, 720x1280, 30.0 fps, 18.467 s, 554 frames
- SHA-256: `699554e94f7d8d0a91507f38f009d4c865d4c99dbf2cfab5f568a9b80a20cd87`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track342.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 2 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman in a gym, rear view, brown bodysuit, headphones, using a dip/knee-raise machine: legs lifting while gripping the bars.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–553, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Face 0/554 (rear view, headphones, head down).
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (554 rows each, every frame at source fps)
- Pose, 33 landmarks: **554/554 detected**
- Face mesh, 478 landmarks: **0/554 detected**
- Face blendshapes, 52 categories: **0/554 detected**
- Eyes/lips derived table: **0/554 detected**
- Hands, 2x21: **1/554 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **554 rows; pose_detected 554, seg_detected 554**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Gym exercise reference (dip-station leg raises), rear view. NOT a walk, face, or poke reference. Hands 1/554 is a TRACKER MISS: her hands are gripping the bars throughout but the hand landmarker almost never fires on grips — recorded as a miss, not as 'no hands'.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
