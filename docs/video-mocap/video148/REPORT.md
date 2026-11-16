# Video 148 — RECOVERED via FDown, fully tracked

## File (verified, not re-downloaded)
- Share: https://www.facebook.com/share/r/19KRsqipcc/
- Canonical reel: https://www.facebook.com/reel/2343893973067769
- Owner/caption: unknown, none invented. FDown gave duration/quality label only.
- File: `v148.mp4` — 2,050,390 B, H.264, 576×1024, 30 fps, 11.168 s, 335 frames,
  SHA-256 `a9e55ac5` (full hash in motion-notes JSON; parent brief prefix).
- **Resolution discrepancy, stated plainly:** FDown labelled this download "720P HD",
  but the actual file pixels are 576×1024. Do NOT claim 720p for this file.
  No H.264 working copy was needed — the FDown file is already H.264.
- Recovery route: FDown.vn public link box via live browser (parent agent),
  share link, no login, no private-video tool. Original yt-dlp failure preserved
  in RECOVERED.md.

## Content (frame checks 1/85/169/253/335)
Single woman indoors (door and colourful curtain behind her), light blue
sleeveless top, white floral pants, locs with a patterned headscarf. A posing
clip, not a walk, dance, or stretch routine:
- Frontal, hands at the waistband, small pout.
- Turns to a side/back view, smiling over her shoulder at camera.
- Back to frontal close-up, both middle fingers raised, held pout.
- Closes frontal and relaxed, hand moving at waist level.
Clothed throughout. No second person. No poke, press, or dent appears — this
video teaches no dent/press timing and must not be used for belly-poke
parameters.

## Tracks (every frame at 30 fps, 335 rows each)
- Pose, 33 landmarks: 335/335
- Face mesh, 478 landmarks: 306/335 (gaps are side/back turns, not filled in)
- Face blendshapes, 52 categories: 306/335
- Eyes/lips derived table: 306/335
- Hands, 2×21: 154/335 frames with a hand (85 two-hand, 69 one-hand)
- Silhouette + body parameters: 335 rows
- Tracker: track148.py (adapted from the proven track149.py), MediaPipe Tasks
  API, working combo `LD_LIBRARY_PATH=~/workspace/video-mocap/lib` + video-mocap
  venv python. **No tongue column in this tracker's blendshape output**
  (verified: no `tongue*` category), so tongue motion is not in any CSV.

## Face numbers (the usable result, face-detected frames only)
- browInnerUp median 0.8818 / max 0.9916 — brows held raised through most of
  the clip
- jawOpen median 0.0619 / max 0.5732 — mostly closed-mouth posing, one wider
  moment, NOT a held wide-jaw clip like 143
- mouthPucker median 0.0456 / max 0.9979 — pucker is brief, not sustained
  (unlike 147's held pout)
- mouthSmile L median 0.0023 / max 0.8351, R median 0.0014 / max 0.7268 — smiles
  are moments (the over-shoulder turn), not the baseline
- Eye-open median L 0.2520 / R 0.2244; gaze (2D iris estimate) moves
  centre-to-side (gaze_dx L range −0.1874 to 0.4863)
- Blink events (blendshape > 0.5 crossings): L 4, R 3 — tracker-threshold
  counts, not a verified blink rate

## Body parameters — honesty rules
- Pose widths are normalised, NOT cm, and foreshortened by the side/back turn:
  shoulder-width median 0.2886 (range 0.0041–0.7988), hip-width median
  0.1844 (range 0.0008–0.4472). Wide ranges are turning/framing, not anatomy.
- Silhouette mask row medians (pixels, NOT anatomical widths; 576 px frame):
  shoulder 277 px, hip 363 px, waist 360.5 px, chest 360.5 px. Some rows hit
  the full 575–576 px frame width where the subject fills the frame — medians
  only, with caution.
- Upright proxy (both hips visible ≥ 0.5 and shoulders above hips): 326/335.
- Torso-lean median −172.6° is a **formula artefact of the atan2
  shoulder-minus-hip computation on upright frames — NOT INTERPRETABLE**,
  and must not be quoted as a lean (same artefact as video 146).
- Thigh rows exist on only 19/335 frames (knees mostly below frame or
  occluded in the side view: left knee visible ≥ 0.5 on 170/335, right knee
  only 27/335). Thigh gap: **NOT MEASURABLE** as a reliable frontal gap —
  the 19 mask rows give median 0 px, max 44 px, and must not be quoted as a
  thigh gap.
- Calf rows: none (calves below frame / occluded).
- Buttocks: visible clothed in the side/back view (frame 169); no 3D depth
  claimed, no separation measurement from a clothed rear/side view.
- Jiggle proxies only: pose shoulder-width SD 0.239, hip-width SD 0.1443 —
  **motion/turn-dominated, do NOT use as tissue jiggle**; tissue displacement
  NOT MEASURED.
- Hip centre travel: x 0.4848–0.8111, y 0.6700–1.0004 (normalised) — the turn
  across the frame, not a walk path.

## Blender / gameplay lesson (only what is visible)
A standing posing/turn reference: frontal idle with hands at the waistband,
a turn to a side/back pose with a smile over the shoulder, and a frontal
close-up with raised-hand gestures and a held pout. Useful as a
pose-transition + face-expression layer (raised brows, brief pucker, moment
smiles, side glances). NOT a walk, dance, stretch, or locomotion reference;
NOT a poke/contact reference. Any clip from it must be labelled
single-subject posing, and its face layer covers 306/335 frames.

## Limits
- No retarget claimed (tracking CSVs are not playable clips; no bone maps
  exist yet for Qhala/Daldri/Pond/Jessy).
- No cm measurements. No ARKit/Rokoko claims. Nothing pushed.
- Original FAILED record preserved in RECOVERED.md.
