# Video 322 — Miss Anjela tile 141, fully tracked

## Identity
- Tile 141, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/3259745020892201/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v322.mp4` — 3,733,064 B, vp9, 720x1280, 30.0 fps, 6.759 s, 202 frames
- SHA-256: `4e0b3ab315837989a37a116aee32b063e4b24579aa36d695e1bfbd79e0055003`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track322.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman indoors (hallway/balcony at night), sparkly dress, pink bag. Posing with turns side-to-front, hand gestures, and a leg lift at the end.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–201, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Stats.json from the downloading worker corroborates file facts (6.759 s, 202 frames).
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (202 rows each, every frame at source fps)
- Pose, 33 landmarks: **202/202 detected**
- Face mesh, 478 landmarks: **120/202 detected**
- Face blendshapes, 52 categories: **120/202 detected**
- Eyes/lips derived table: **120/202 detected**
- Hands, 2x21: **197/202 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **202 rows; pose_detected 202, seg_detected 202**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- Indoor posing reference with turns and a leg lift. NOT a walk and NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
