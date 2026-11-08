# Video 327 — Miss Anjela tile 146, fully tracked

## Identity
- Tile 146, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/1469181188396755/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v327.mp4` — 2,213,254 B, vp9, 720x1280, 29.97 fps, 6.666 s, 199 frames
- SHA-256: `f9aa99b013355d0d3c791b4a291338a78d439ad546db710037cb68ef1d36e897`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track327.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 2 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman outdoors on a road, rear view throughout, grey romper, red bag, ponytail with pink tie. Walks away from the camera.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–198, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: VERIFIED FILE: an earlier file in this folder (AV1, 29.375 s, reel 2202628880599143 per its INFO) did NOT match the claimed reel and was quarantined as v327-UNVERIFIED-INFO-REEL.mp4. This report describes the fresh verified download of the claimed reel 1469181188396755 (VP9, 6.666 s). The old report is kept as REPORT-OLD-UNVERIFIED-FILE.md.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (199 rows each, every frame at source fps)
- Pose, 33 landmarks: **199/199 detected**
- Face mesh, 478 landmarks: **0/199 detected**
- Face blendshapes, 52 categories: **0/199 detected**
- Eyes/lips derived table: **0/199 detected**
- Hands, 2x21: **89/199 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **199 rows; pose_detected 199, seg_detected 199**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Rear-view outdoor road walk. Walk reference, rear view only. Face 0/199 — NOT a face reference, NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
