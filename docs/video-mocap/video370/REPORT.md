# Video 370 — REPORT (draft, contact-sheet review pending)

## Source
- Share (verbatim): https://www.facebook.com/share/r/14yohSiZr3u/
- Canonical reel: https://www.facebook.com/reel/2244926882737722/

## Download (pinned route)
- File: `v370.mp4` — 2512347 B, h264, 720x1280, 30.0 fps, 9.967 s, SHA-256 `c4b08fef752e367f58b527a7cfb4f53a1db02773c68c6db3bbe37973cbffe70a`.
- Tracking source: `v370.mp4` (original is H.264, tracked directly)
- Tracker: isolated venv (numpy 1.26.4) — system python3 numpy 2.5.4 breaks mediapipe via system matplotlib; system python left untouched.

## Tracks (every frame, 299 rows read, 299 nominal)
- Pose, 33 landmarks: **201/299**
- Face mesh, 478 landmarks: **4/299**
- Face blendshapes, 52 categories: **4/299** — no tongue category in this tracker output, so any visible tongue is NOT in any CSV.
- Eyes/lips derived table: **4/299**
- Hands, 2x21: **130/299** (42 one-hand, 88 two-hand frames)
- Silhouette + body parameters: **299 rows**, selfie mask detected 294 frames.

## Scene cuts (ffmpeg, gt(scene,0.35))
- Cut frames: [1, 2, 3, 4, 5, 6]
- Segments under the segment rule (every cut its own motion; male/female/group split; short openings and non-person cutaways kept and labelled) are assigned after contact-sheet review — not guessed here.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0)
- mouthPucker: max 0.4807 @ frame 0, median 0.0166
- mouthFunnel: max 0.003 @ frame 0, median 0.0017
- jawOpen: max 0.0006 @ frame 0, median 0.0003
- browInnerUp: max 0.2245 @ frame 2, median 0.0541
- browDownLeft: max 0.117 @ frame 1, median 0.1081
- browDownRight: max 0.0857 @ frame 1, median 0.0519
- eyeBlinkLeft: max 0.578 @ frame 2, median 0.2815
- eyeBlinkRight: max 0.3619 @ frame 3, median 0.2591
- eyeLookUpLeft: max 0.0681 @ frame 2, median 0.0411
- eyeLookUpRight: max 0.0225 @ frame 2, median 0.0081
- mouthSmileLeft: max 0.0455 @ frame 3, median 0.0254
- mouthSmileRight: max 0.0578 @ frame 3, median 0.0166
- mouthFrownLeft: max 0.0005 @ frame 3, median 0.0002
- mouthFrownRight: max 0.0016 @ frame 3, median 0.0007
- cheekPuff: max 0.0 @ frame 0, median 0.0
- noseSneerLeft: max 0.0 @ frame 0, median 0.0
- noseSneerRight: max 0.0 @ frame 0, median 0.0

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR / std, normalised units, never cm):
- hip_width_mask_norm: n=188, median 0.4222, IQR 0.0847 (20.06% of median), std 0.1408
- shoulder_width_mask_norm: n=201, median 0.4361, IQR 0.1597 (36.62% of median), std 0.1649
- waist_width_mask_norm: n=188, median 0.3708, IQR 0.1347 (36.33% of median), std 0.1408
- chest_width_mask_norm: n=188, median 0.4944, IQR 0.1208 (24.43% of median), std 0.1514

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims. No tongue column invented. Nothing pushed, nothing landed, no live file touched.
- Content: FEMALE-led multi-shot montage: (a) mirror selfie, green leggings, phone in hand; (b) food containers — NON-PERSON cutaway, kept and labelled; (c) second person, back view, placing sticky notes on a wall; (d) shadow walk outdoors.
- Segments: Shot boundaries NOT frame-exact: ffmpeg scene detector (gt 0.35) flagged only opening frames 1-6, but check frames at 0/74/149/223/295 show at least 4 distinct shots. Do NOT claim one continuous take. Frame-exact shot split is owed. Face 4/299: face layer is the mirror-selfie shot only.

## Content (contact-sheet review)
- FEMALE-led multi-shot montage: (a) mirror selfie, green leggings, phone in hand; (b) food containers — NON-PERSON cutaway, kept and labelled; (c) second person, back view, placing sticky notes on a wall; (d) shadow walk outdoors.
- Segments: Shot boundaries NOT frame-exact: ffmpeg scene detector (gt 0.35) flagged only opening frames 1-6, but check frames at 0/74/149/223/295 show at least 4 distinct shots. Do NOT claim one continuous take. Frame-exact shot split is owed. Face 4/299: face layer is the mirror-selfie shot only.

## Shot split — frame-exact (2026-11-05, supersedes the "owed" note above)

- Method: PySceneDetect 0.7.2 ContentDetector threshold 27.0, min_scene_len 15, verified by before/after frame pairs for all 9 cuts (saved in `frames/shot_check/`) and by frame-difference spikes. Full method, rejected candidates, and caveat: see `SHOTS.md`. The old ffmpeg `gt(scene,0.35)` result (frames 1–6) is superseded and was not used.
- Cuts (first frame of new shot): 36, 64, 82, 108, 134, 157, 180, 230, 260.
- Shots (inclusive, 0-indexed, sum 299 frames):
  - 1: 0–35, FEMALE, mirror selfie, front, phone in hand — Pose 36, Face 0, Hands 36 frames
  - 2: 36–63, FEMALE, mirror selfie, second take, same room/outfit — Pose 28, Face 0, Hands 27 frames
  - 3: 64–81, FEMALE, mirror selfie, third take, same room/outfit — Pose 18, Face 0, Hands 17 frames
  - 4: 82–107, FEMALE, outdoor street walk, back view, walking away — Pose 26, Face 0, Hands 0
  - 5: 108–133, NON-PERSON, food containers, meal-prep bento — cutaway, kept and labelled — Pose 0, Face 0, Hands 0
  - 6: 134–156, NON-PERSON, food containers, meal containers, different framing — cutaway, kept and labelled — Pose 4 (frames 153–156 only), Face 0, Hands 0
  - 7: 157–179, NON-PERSON, food containers, fruit containers — cutaway, kept and labelled — Pose 5 (frames 157–159, 162, 170), Face 4 (frames 171–174), Hands 0
  - 8: 180–229, FEMALE, back view, placing sticky notes on a wall — Pose 44, Face 0, Hands 50 frames
  - 9: 230–259, FEMALE (hand only, close-up), hand holding a drink bottle outdoors — Pose 1 (frame 258 only), Face 0, Hands 0
  - 10: 260–298, FEMALE (shadow + partial legs), shadow walk outdoors; pose rows track the shadow figure, not a directly imaged full body — Pose 39, Face 0, Hands 0
- Per-shot totals check: pose 201, face 4, hands 130 — matching the whole-video totals above.
- CORRECTION: the face-numbers table above lists blendshape maxima at "frames 0–3" — those were detected-frame indices, not video frames. The 4 face-detected video frames are 171–174, inside shot 7 (fruit containers). The earlier sentence "face layer is the mirror-selfie shot only" is WRONG and is superseded by this section. No CSV was changed; the face CSV `detected` flags already said 171–174.
- Segment rule applied: every cut is its own motion; the three NON-PERSON food shots are kept and labelled, never deleted; no shot was merged across a verified cut.
- Nothing pushed, nothing landed, no live file touched by this split. Existing CSVs untouched.
