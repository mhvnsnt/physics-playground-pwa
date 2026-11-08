# Video 325 — Miss Anjela tile 144, fully tracked

## Identity
- Tile 144, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.
- Canonical reel: https://www.facebook.com/reel/2332635360805528/
- Owner: Miss Anjela (grid page). No uploader/caption recorded from the grid; none invented.
- Download route: pinned route, first try, `python3 -m yt_dlp` on the reel URL (mobile-watch form on failure where noted in the batch log). No FDown needed for this video.


## File facts (verified with ffprobe + sha256sum)
- File: `v325.mp4` — 8,507,679 B, vp9, 720x1280, 30.0 fps, 42.067 s, 1262 frames
- SHA-256: `cf622d35d9bbdef6bd4c03b9f32d987ad42a8018a6bed7691a171f4f05fb52b6`
- Tracker: MediaPipe Tasks API (pose landmarker 33 + face landmarker 478 mesh + 52 blendshapes + eyes/lips + hand landmarker 2x21 + selfie segmenter), every frame at source fps, via `track325.py` (adapted from the video-250 tracker). Working combo: `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python.
- Tracker-output note: this tracker's blendshape output has **no tongue column** (verified: 54 blendshape columns, tongue present = False), so tongue motion is not in any CSV and no tongue values are invented.

## Content (contact sheet from actual frames: first / quarter / half / three-quarter / last)
- Single woman indoors, close-up torso selfie, black sleeveless top, beaded waist chain, braids, tattoos. Swaying/posing close to the camera, with on-screen promo text about the beads.
- Segments (segment rule, ffmpeg scene detection threshold 0.4): ONE segment, frames 0–1261, FEMALE, single subject. No cuts above threshold, no male footage, no group footage, no non-person cutaway. Nothing averaged across subjects.
- Special note: Close-crop: mask/body widths are crop spans, never anatomy. On-screen promo text paraphrased, not quoted.
- **No poke, press, or dent appears — this video teaches no dent/press timing and must not be used for belly-poke parameters.**

## Tracks (1262 rows each, every frame at source fps)
- Pose, 33 landmarks: **815/1262 detected**
- Face mesh, 478 landmarks: **141/1262 detected**
- Face blendshapes, 52 categories: **141/1262 detected**
- Eyes/lips derived table: **141/1262 detected**
- Hands, 2x21: **513/1262 frames with a hand** — hands leave frame or go behind the body at times; nothing filled in for the other frames.
- Silhouette + body parameters: **1262 rows; pose_detected 815, seg_detected 1262**.
- Body numbers are 2D pixel projections / normalised units ONLY, never cm, never anatomy. Thigh gap, widths and jiggle are NOT measured from this track unless a body_params column directly supports them; nothing estimated.

## Lesson
- CLOSE-CROP posing only (torso up, camera very close). NOT full-body, NOT a walk, NOT a face reference (face 141/1262, mostly out of frame), NOT a poke reference.
- No retarget claimed: these CSVs are not a playable clip. MediaPipe only — no ARKit/Rokoko claims.
