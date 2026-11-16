# Video 316 — Miss Anjela tile 135, fully tracked

## Identity
- Tile 135, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1651222303384844/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v316.mp4` — 1,449,938 B, vp9, 720x1280, 30.0 fps, 10.733 s, 322 frames
- SHA-256: `b4d8391541d1e05227faf388a1d141c06c848e7dda89facc018e867d9820220a`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track316.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 2 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- TWO people on a bed indoors: a man sitting up on his phone and a woman lying against him. On-screen chat bubbles suggest a relationship-argument skit. Mostly still/lying, small shifts only.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–321, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Group video: lead-subject-only. On-screen chat text is paraphrased, not quoted.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (322 rows each, every frame at source fps)
- Pose, 33 landmarks: **319/322 detected**
- Face mesh, 478 landmarks: **0/322 detected**
- Face blendshapes, 52 categories: **0/322 detected**
- Eyes/lips derived table: **0/322 detected**
- Hands, 2x21: **322/322 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **322 rows; pose_detected 319, seg_detected 322**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- GROUP video (two people) — tracker is lead-subject-only, so counts describe one tracked subject, never both. NOT a walk, dance, or poke reference. Face 0/322 (faces turned/down).
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
