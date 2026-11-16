# Video 168 — TRACKED (pinned yt-dlp route, first try)

## Download
- Share: https://www.facebook.com/share/r/1HvF4kkaPX/
- Canonical reel: https://www.facebook.com/reel/1039527053946510/
- Reel ID: 1039527053946510
- Owner (yt-dlp uploader): Ahegao; tags returned: #Ahegao #Girls #Dance #Anime. No separate caption returned, none invented.
- File: v168.mp4 — 3,650,381 B, VP9, 1080×1920, 30 fps, 14.375 s, 431 frames, SHA-256 `f2919c104d9d2ef4c5c26a92a4cd138ec7e47cf69572ceef0aa7d34eeb0d2bd9`
- VP9 reads all 431 frames in OpenCV on this VM, so tracking ran on v168.mp4 directly; no H.264 working copy was needed.
- Duplicate check: share code `1HvF4kkaPX` was NOT in ~/workspace/mocap-library/MASTER-INDEX.json at start (152 videos indexed). Numbering note: folders 153–167 were already claimed by sibling jobs when this job ran, so this video took the next free folder, 168; it is the 153rd entry added to the index. CLAIM.txt in this folder records the claim.

## Content (frame checks 0/107/215/323/430)
Single woman, alone, head-and-shoulders selfie close-up straight to camera indoors
(kitchen/living area: fridge with photos, plants, green sofa behind her). Long wavy
red/copper hair, green top, small pendant necklace, nose piercing. A face-expression
clip, NOT a body clip: she glances side to side and upward, mouth mostly closed
early on with pout moments, then from about frame 257 onward holds her mouth wide
open with her tongue fully out and eyes rolled up/side (frame 323, frame 430 checks),
with smile moments near the end (frames ~370–376). No second person, no dance
routine, no walk, no stretch, no posing routine beyond the selfie framing. The
#Ahegao tag matches the tongue-out expression content; no dance movement appears
in the frame checks.

## Tracks (every frame at 30 fps, 431 rows each)
- Pose, 33 landmarks: 431/431 flagged detected — but below-shoulder landmarks are
  extrapolations on a cropped close-up, not measurements (see honesty rules).
- Face mesh, 478 landmarks: 431/431
- Face blendshapes, 52 categories: 431/431 — verified: NO tongue column in this
  tracker's blendshape output, so tongue motion is not in any CSV even though the
  tongue is clearly visible in the second half.
- Eyes/lips derived table: 431/431
- Hands, 2×21: 0/431 frames with a hand — hands are out of frame in this
  head-and-shoulders selfie (framing, not a tracking failure).
- Silhouette + body parameters: 431 rows; selfie mask on 431/431.

## Face numbers (the usable result)
- jawOpen median 0.0398 / max 0.9088 (frame 332, t 11.067). jawOpen > 0.5 on
  159 frames, mainly frames 257–336 with shorter runs to ~380 — the wide-open
  tongue-out segment, not a single-frame spike.
- mouthPucker median 0.1169 / max 0.9794 (frame 35, t 1.167); pucker > 0.5 on
  86 frames — early pout moments, distinct from the later open-mouth segment.
- mouthSmile medians ~0.002–0.003, maxima L 0.7677 (frame 370) / R 0.8914
  (frame 376) — smiles are late moments, not the clip's main expression.
- browInnerUp median 0.2948 / max 0.9340 (frame 159); browDown medians
  ~0.01–0.03 — brows raised at times, not a frowning clip.
- Eye-open median L 0.2345 / R 0.2566 (narrowed/squinting in the glance
  segments); gaze is a 2D iris estimate, centre-to-side/up (gaze_dy medians
  negative = upward in image coordinates).
- Blink events (blendshape > 0.5 crossings): L 4, R 4 — tracker-threshold
  counts, not a verified blink rate.
- mouthStretch maxima L 0.5237 / R 0.4548; cheekPuff max 0.0011 (effectively
  absent — not a cheek-puff clip).

## Body parameters — honesty rules
- Pose shoulder-width median 0.9008 (max 1.5311) and hip-width median 0.6506
  (normalised) are NOT anatomical widths: the camera is centimetres from the
  face, landmarks extrapolate beyond the frame (values > 1.0 prove it), and
  hips are out of shot — hip visibility ≥ 0.5 on only 7/431 (left) and 5/431
  (right) frames, knees ≥ 0.5 on 0/431. Do not quote these as body measurements.
- Mask shoulder row-width median 1079 px (1080 px frame) is a pixel span of
  the cropped close-up filling the frame, not a shoulder width. Hip/waist/chest
  mask rows exist on only 4/431 frames each (where shoulder and hip landmarks
  both passed the visibility gate); thigh/calf rows: none.
- Hip/waist/thigh/calf widths: NOT MEASURABLE. Thigh gap: NOT MEASURABLE
  (no thigh rows at all). Buttocks: NOT VISIBLE. Tissue jiggle: NOT MEASURED
  (no body tissue in frame; width variation is camera/head movement).
- Circumference columns in the CSV are π × row width, pixels only, never cm.

## Blender/gameplay lesson (only what is visible)
Strong reference for the exaggerated face-expression range, and the best
tongue-out reference in the recent face batch: early closed-mouth glances and
pout (pairs with 147's held closed-mouth pout), then a sustained wide-jaw
tongue-out with eyes rolled up/side (pairs with 143's wide jaw open, but 143's
tongue was also untracked). Together 143 + 147 + 168 cover: wide jaw + pucker,
held closed pout, and sustained tongue-out with eye roll. NOT a body, walk,
pose, stretch, or dance reference. No poke, press, or dent appears — do not use
for belly-poke parameters. Tongue limitation stated plainly: the tongue is
visible for roughly the second half of the clip but has no track channel here,
so a retarget from these tracks alone would leave the tongue still; a tongue
layer would need a tongueOut-capable tracker (e.g. ARKit `tongueOut`) or
hand-authored motion, never faked from these CSVs.

## Deliverables
- v168.mp4, track168.py, track168.log, all six CSVs (v168_pose,
  v168_face_mesh, v168_face_blendshapes, v168_eyes_lips, v168_hands,
  v168_body_params), frame checks in frames/ (check_1–5), REPORT.md,
  video168_motion_notes.json.
- Tracker working combo: LD_LIBRARY_PATH=~/workspace/video-mocap/lib +
  ~/workspace/video-mocap/venv/bin/python (system python has a
  numpy/matplotlib clash; venv without LD_LIBRARY_PATH lacks libEGL).

## Limits
No retarget claimed (tracking CSVs are not playable clips; no bone maps exist
yet for Qhala/Daldri/Pond/Jessy). No cm measurements. No ARKit/Rokoko claims.
Nothing pushed. Does NOT need the FDown browser route.
