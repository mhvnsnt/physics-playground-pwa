# Video 147 — REPORT

- Share: https://www.facebook.com/share/r/19x3bYwC3Q/
- Canonical reel: https://www.facebook.com/reel/931879729441817
- Owner (yt-dlp title/uploader): Girls black sweet
- Title field returned: "56K views · 878 reactions | 🖤😘 #fyp #reels #viral✨ | Girls black sweet" — no separate caption returned, none invented.
- Download: pinned route, first try, no login/cookie/browser. Share link → canonical reel → `python3 -m yt_dlp` + ffmpeg.
- File: v147.mp4 — 1,194,954 B, AV1, 720×1280, 30 fps, 5.805 s, 173 frames, SHA-256 `9d84c00da806b4c7714ffe1fd9bb6ce483dadfc111f9018bf964510a4f7b32a1`.
- Working copy: v147-h264.mp4 (H.264, required — OpenCV reads 0 frames from the AV1 original here). Tracking ran on the H.264 copy.
- Tracker: track147.py (adapted from track146.py), MediaPipe Tasks API, `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap venv python. Every frame at source 30 fps.

## Content (frame checks 0 / 60 / 120 / 172)

Single woman, outdoors (trees, grass, houses behind her), head-and-shoulders selfie close-up straight to camera, black top, long dark hair with a brown studded headband. A face-expression clip, not a body clip: a held exaggerated lip pout / duck-face with her tongue visible and out, eyes glancing side to side and upward, brows raised. No second person, no dance, no stretch, no walk.

## Tracks (173 frames)

- Pose, 33 landmarks: 173/173 flagged detected — BUT see honesty note below; below-shoulder landmarks are extrapolations on a cropped close-up, not measurements.
- Face mesh, 478 landmarks: 173/173
- Face blendshapes, 52 categories: 173/173 — NO tongue column in this tracker's blendshape output (checked: no `tongue*` category), so tongue motion is not in any CSV even though the tongue is visible in the video.
- Eyes/lips derived table: 173/173
- Hands, 2×21: 16/173 frames with a hand (all 1 hand, 0 two-hand frames) — hands are almost entirely out of frame; this is framing, not a tracking failure.
- Silhouette + body parameters: 173 rows; selfie mask detected on 173/173.

## Face numbers (the usable result)

- mouthPucker median 0.2308 / max 0.7651 — the pout is the story.
- browInnerUp median 0.5736 / max 0.9071 — brows held raised.
- jawOpen median 0.0167 / max 0.0539 — mouth is mostly closed in the pout, NOT a wide-jaw-open clip (unlike video 143).
- Eye-open median L 0.1588 / R 0.1476 (narrowed/squinting eyes, consistent with the glancing expressions).
- Gaze: 2D iris estimate, centre-to-side/up; gaze_dx median L −0.0539 / R 0.0309.
- Blink events (blendshape > 0.5): L 9, R 5 — counts from the tracker, not a verified blink rate; left/right counts differ because the two eyes' blendshape curves cross the threshold differently.
- mouthSmile median 0.0952 — not a smile clip.

## Body parameters — honesty rules

- Pose shoulder-width median 0.8578 and hip-width median 0.6192 (normalised) are NOT anatomical widths: the camera is centimetres from the face, the shoulders fill the frame, and the hips are out of shot, so these are close-up framing artefacts / extrapolations. DO NOT quote them as body measurements.
- Mask shoulder row-width median 719 px is a pixel span of the cropped close-up, NOT a shoulder width.
- Hip/waist/thigh/calf widths: NOT MEASURABLE (below-shoulder body out of frame).
- Thigh gap: NOT MEASURABLE.
- Buttocks: NOT VISIBLE.
- Jiggle: NOT MEASURED (no body tissue in frame; any width variation is camera/head movement, not tissue jiggle).

## Blender / gameplay lesson (only what is visible)

- Strong reference for the exaggerated pout end of the face-expression range: sustained lip pucker with tongue visible/out, raised brows, side/upward eye glances, narrowed eyes. Pairs naturally with video 143 (wide jaw open + pucker) — 147 adds the held closed-mouth pout that 143 does not.
- NOT a body, walk, pose, stretch, or dance reference. NOT a poke/contact reference: no poke, press, or dent appears — do not use for belly-poke parameters.
- Tongue limitation: the tongue is visible in the video but has no track channel here, so a retarget from these tracks alone would leave the tongue still. A tongue layer would need a tongueOut-capable tracker (e.g. ARKit `tongueOut`) or hand-authored tongue motion — never faked from these CSVs.
- No retarget claimed. Tracking CSVs are not playable clips; no bone map exists yet for Qhala/Daldri/Pond/Jessy.
- No cm measurements anywhere. No ARKit/Rokoko claims. All figures are 2D MediaPipe estimates.
