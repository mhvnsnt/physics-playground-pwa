# Video 169 — REPORT

- Share: https://www.facebook.com/share/r/1CFAHgsMgr/
- Canonical reel: https://www.facebook.com/reel/1756870512278251
- Owner (yt-dlp uploader): Tahilah Carroll Carroll
- Caption (yt-dlp title, summarised): "Strong Fit Curvy" — a coaching post about hip, groin, back and pelvis mobility and strength, and moving with confidence. No separate caption beyond the title was returned; none invented.
- Download: pinned route, first try, no login/cookie/browser. `python3 -m yt_dlp` on the share link, which redirected to the canonical reel.
- File: v169.mp4 — 2,758,362 B, AV1, 1152×2048, 30 fps, 15.068 s, 452 frames, SHA-256 279b4c6268307c339666424e7edbc93dcc98cd50b028b1f4fbd12c6269de11, plus H.264 working copy v169-h264.mp4 (required — OpenCV reads 0 frames from the AV1 original here; tracking ran on the H.264 copy).
- Tracker: track169.py (adapted from the proven track150.py template), MediaPipe Tasks API, every frame at 30 fps, working combo LD_LIBRARY_PATH=~/workspace/video-mocap/lib + video-mocap venv python.

## Content (frame checks 0/150/300/451)

Single woman in a gym (red beams, mirrors, punching bags behind her), dark long-sleeve top, light blue shorts, black socks, hair up with a pink headband, kneeling on a dark mat. A hip-mobility / kneeling stretch clip, not a walk or dance: she kneels with hips back toward her heels, arms extended forward on the mat, head down or glancing to the side, shifting in the kneeling stretch. On-screen text in the video is a coaching message about looking fit vs being physically prepared, listing mobile hips, flexible hip flexors, inner-thigh strength, pelvic control and freedom of movement. No second person in the foreground (other gym users appear only in mirror reflections); the tracker is single-subject, lead subject only.

## Tracks (452 frames, every frame at 30 fps)

- Pose, 33 landmarks: 452/452
- Face mesh, 478 landmarks: 0/452
- Face blendshapes, 52 categories: 0/452 — verified: NO tongue column in this tracker's blendshape output in any case, so tongue motion is not in any CSV.
- Eyes/lips derived table: 0/452
- Hands, 2×21: 182/452 frames with a hand (181 one-hand, 1 two-hand — hands on the mat, mostly one hand in frame at a time).
- Silhouette + body parameters: 452 rows; selfie mask on 452/452.

Why face is 0/452 — a real result, not a tracker failure: the subject is small in a wide gym shot and her face is turned away or down for most of the clip (side profile in check 1, head down in check 3), so MediaPipe's face landmarker finds no face. No face values were invented or filled in. Any face layer for this clip must come from another source.

## Body parameters — honesty rules (normalised/pixel units only, NOT cm)

- Pose widths are small because the subject is small in a wide frame: shoulder-width median 0.0437, hip-width median 0.0156 normalised — these are frame-relative projections, NOT anatomical widths.
- Mask row-width medians (pixels, 1152 px frame, NOT anatomical widths): shoulder 253, hip 563, waist 420.5, chest 355, thigh 542.5 (266 rows), calf 494 (266 rows). Circumference columns in the CSV are pi x row width, pixels only.
- Thigh gap: mask thigh rows exist on 266/452 frames with a median gap value of 112 px — but this is a POSE-DRIVEN value (knees spread in the kneeling frog-style stretch), NOT a standing anatomical thigh gap. Do not quote 112 px as a body measurement.
- Knees visible >= 0.5: left 452/452, right 267/452; hips and shoulders visible >= 0.5 on 452/452.
- Buttocks: visible clothed in this kneeling/side view; no 3D depth claimed, no separation measurement from a clothed view.
- Tissue jiggle: NOT MEASURED (variation here is whole-body stretch movement, not tissue displacement).

## Blender/gameplay lesson (only what is visible)

A kneeling hip-mobility stretch reference — hips back toward heels, arms extended forward on a mat, head down / side glances, small shifts in the stretch. Useful for a kneeling stretch / hip-opening idle layer and for hip-centre travel in a floor stretch. NOT a walk, dance, or locomotion reference, and NOT a face reference (face 0/452). No poke, press, or dent appears — do not use for belly-poke parameters.

## Limits

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
