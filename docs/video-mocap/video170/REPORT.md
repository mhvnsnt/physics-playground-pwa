# Video 170 — REPORT

- Share: https://www.facebook.com/share/r/1F5m4TyaGt/
- Canonical reel: https://www.facebook.com/reel/28752000871123725
- Owner (yt-dlp uploader): Elisa Fonseca
- Caption (yt-dlp title): "E essa aqui" plus laughing emojis and #viralvideo. No separate caption returned; none invented.
- Download: pinned route, first try, no login/cookie/browser. `python3 -m yt_dlp` on the share link, which redirected to the canonical reel.
- File: v170.mp4 — 3,842,127 B, AV1, 1440×2560, 29.97 fps, 13.722 s, 411 frames, SHA-256 34f711445853413b819f148f09872502e5637cd91f33571b0ec4083973cabd23, plus H.264 working copy v170-h264.mp4 (required — OpenCV reads 0 frames from the AV1 original here; tracking ran on the H.264 copy).
- Tracker: track170.py (adapted from the proven track150.py template), MediaPipe Tasks API, every frame at 29.97 fps, working combo LD_LIBRARY_PATH=~/workspace/video-mocap/lib + video-mocap venv python.

## Content (frame checks 0/137/274/410)

Single woman indoors (kitchen with wooden cabinets and a glass door behind her), dark hair, white top, thin necklace, nose piercing. The clip starts with her entering from the side of the frame, then moves into an extreme head-and-shoulders face close-up straight to camera: eyes rolled fully up (whites showing), mouth opened very wide, laughing/talking with exaggerated expressions, puckered lips at times. A face-expression clip, not a body clip. No second person, no dance, stretch, walk, or pose routine.

## Tracks (411 frames, every frame at 29.97 fps)

- Pose, 33 landmarks: 407/411 flagged detected — but below-shoulder landmarks are extrapolations on a cropped close-up, not measurements (hip visibility >= 0.5 on only 12/411 left, 11/411 right; knees >= 0.5 on 0/411 left, 6/411 right).
- Face mesh, 478 landmarks: 403/411 (gaps are the entry frames before the face fills the frame; nothing filled in).
- Face blendshapes, 52 categories: 403/411 — verified: NO tongue column in this tracker's blendshape output, so tongue motion is not in any CSV.
- Eyes/lips derived table: 403/411
- Hands, 2×21: 0/411 — hands are out of frame in this face close-up (framing, not a tracking failure).
- Silhouette + body parameters: 411 rows; selfie mask on 411/411.

## Face numbers (the usable result, face-detected frames)

- mouthPucker median 0.2399 / max 0.9608 — pucker reaches near-maximum in moments.
- jawOpen median 0.0447 / max 0.7744 — mostly closed-mouth posing with wide-open moments.
- browInnerUp median 0.1310 / max 0.5992 — brows raised moderately at times.
- mouthSmileLeft median 0.0095 / max 0.6814; mouthSmileRight median 0.0158 / max 0.6858 — smiles are moments, not sustained.
- eyeBlink medians L 0.3524 / R 0.2166 are HIGH because the eyes are rolled up for long stretches (blink blendshape reads high when the lids cover the iris) — do NOT read these as a blink rate; the story is eye-roll, not blinking.
- Gaze is a 2D iris estimate, centre-to-up (rolled-up eyes visible in frame checks).

## Body parameters — honesty rules

- Pose shoulder-width median 1.0851 and hip-width median 0.8725 normalised EXCEED 1.0 in places — proof these are close-up extrapolation artefacts, NOT anatomical widths. Do not quote them as body measurements.
- Mask shoulder row-width median 1439 px (1440 px frame) is a pixel span of the cropped close-up, not a shoulder width. Hip/waist/chest mask rows exist on only 4/11/11 frames — no median from those is reported as a measurement.
- Hip/waist/thigh/calf widths: NOT MEASURABLE. Thigh gap: NOT MEASURABLE. Buttocks: NOT VISIBLE. Tissue jiggle: NOT MEASURED (no body tissue in frame; width variation is head/camera movement).

## Blender/gameplay lesson (only what is visible)

Strong reference for the exaggerated face-expression range — extreme eye roll (eyes fully up), wide jaw open, near-maximum pucker, laughing/talking mouth movement. Pairs with 143 (wide jaw + pucker) and 168 (sustained tongue-out with eye roll): 170 adds the rolled-eyes + laughing wide-mouth combination. NOT a body, walk, pose, stretch, or dance reference. No poke, press, or dent appears — do not use for belly-poke parameters. Tongue limitation stated plainly: no tongue track exists for this clip, so a retarget from these tracks alone would leave the tongue still; a tongue layer would need a tongueOut-capable tracker or hand-authored motion, never faked from these CSVs.

## Limits

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
