# Video 151 — REPORT

## Source
- Share (verbatim): https://www.facebook.com/share/r/1E9gLuXzMR/
- Canonical reel: https://www.facebook.com/reel/905729965203817
- Owner: Mercedes Demon (yt-dlp title/uploader: "15 reactions | Mercedes Demon on Reels"). No separate caption returned, none invented. On-screen handle in the video itself: @strongdemonbabe.
- Duplicate check: share code `1E9gLuXzMR` was not in the 147-video master index, so this took the next free number, 151. (Sibling jobs were working in folders 148–150 at the time; 151 was free.)

## Download (pinned route, first try, no login/cookie/browser)
- File: v151.mp4 — 1,345,348 B, VP9, 1080×1440, 30 fps, 5.333 s, 160 frames
- SHA-256: `3017f1eff6ad5f6b87b376a12282173ece59e419e3326f74d426d27d390114c5`
- VP9 reads all 160 frames in OpenCV, so tracking ran on v151.mp4 directly; no H.264 working copy was needed.

## Content (frame checks 0 / 53 / 106 / 159)
Single woman, alone, filming herself in a mirror in what looks like a clothing store / dressing room
(dark walls, clothing rack visible in the mirror behind her). She wears a black long-sleeve zip romper,
black sneakers with black socks, a red watch band, long curly dark hair with a black headband.
She holds her phone in one hand up by her face (the phone covers part of the right side of her face
in every check) and poses with her legs apart, shifting her weight, swaying her hips slightly,
swinging her free arm, and making faces at the mirror — including a sustained lip pout late in the clip.
No second person, no dance routine, no walk, no stretch.

## Tracks (every frame at 30 fps, 160 rows each)
- Pose, 33 landmarks: 160/160 flagged detected
- Face mesh, 478 landmarks: 160/160
- Face blendshapes, 52 categories: 160/160 — NO tongue column in this tracker's blendshape output
  (verified: no `tongue*` category), so tongue motion is not in any CSV
- Eyes/lips derived table: 160/160
- Hands, 2×21: 160/160 frames with a hand (150 two-hand, 10 one-hand)
- Silhouette + body parameters: 160 rows, selfie mask on 160/160

## Face numbers (usable result, with one caveat)
- mouthPucker median 0.0238 / max 0.9445 (frame 130); pucker > 0.5 on 29 frames, > 0.2 on 43 —
  a sustained pout late in the clip, not a single-frame spike
- jawOpen median 0.0058 / max 0.0494 — mouth mostly closed; NOT a wide-jaw-open clip
- browInnerUp median 0.2711 / max 0.7846 — brows raised at times
- browDown L/R medians ~0.003–0.005 — not a frowning clip
- Eye-open median L 0.3084 / R 0.2874; gaze 2D iris estimate, centre-to-side, slightly up
  (gaze_dx median L 0.0606 / R 0.0790, gaze_dy median L −0.0529 / R −0.0364)
- Blink events (blendshape > 0.5): 0 left, 0 right — tracker-threshold counts, not a verified blink rate
- mouthSmile L/R medians ~0.0003 — not a smile clip
- CAVEAT: the phone covers part of the right side of her face in every frame check, so right-side
  face values (right eye, right mouth) are less reliable than the left side. Face detection is 160/160,
  but that does not mean the occluded right side is measured cleanly.

## Body parameters (normalised / pixel units only, NOT cm)
- Pose widths (normalised, median): shoulder 0.2465, hip 0.1454. The camera is tilted (the whole frame
  leans) and the subject is angled to the mirror, so these are angled-view widths, NOT frontal
  anatomical widths. Do not quote them as body measurements.
- Silhouette row-width medians (pixels, NOT anatomical widths): shoulder 423, hip 429, waist 499,
  chest 520.5, thigh 436, calf 370. Circumferences are π × row width, pixels only.
- Thigh gap: mask rows carry 0 px on all 160 frames — the thighs touch/overlap in this stance, so no
  gap value is reported beyond that 0. Do not quote a thigh gap from this clip.
- Knees ≥ 0.5 visible: left 160/160, right 160/160; hips ≥ 0.5 visible: 160/160.
- Hip-centre x range 0.4037–0.5152 (median 0.4583) — small side-to-side weight shift, not a walk path.
- Buttocks: visible clothed in this angled/mirror view; no 3D depth claimed, no separation
  measurement from a clothed angled view.
- Jiggle: NOT MEASURED as tissue jiggle. Any width variation here is stance sway and camera tilt,
  motion-dominated — do NOT use as tissue jiggle.

## Blender / gameplay lesson (only what is visible)
- A mirror-posing / idle-stance reference: legs-apart stance, small hip sway and weight shift,
  free-arm swing, phone-in-hand posing, and a sustained lip pout with raised brows and side glances.
- Pairs with face clips 143 (wide jaw + pucker) and 147 (held closed-mouth pout): 151 adds a
  full-body posing context for the same pout family, plus a phone-in-hand arm pose.
- NOT a walk, dance, stretch, or locomotion reference. No poke, press, or dent appears — do not use
  for belly-poke parameters.
- Tongue limitation stated plainly: no tongue track exists for this clip (no tongue channel in the
  tracker output), so a retarget from these tracks alone would leave the tongue still; a tongue layer
  would need a tongueOut-capable tracker or hand-authored motion, never faked from these CSVs.

## Limits carried forward
- No retarget claimed (tracking CSVs are not playable clips; no bone maps exist yet for
  Qhala/Daldri/Pond/Jessy).
- No cm measurements. No ARKit/Rokoko claims. Nothing pushed. Does NOT need the FDown browser route.
- Tracker: track151.py (adapted from track147.py), run with
  `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + the video-mocap venv python.
