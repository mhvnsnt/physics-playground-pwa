# Video 173 — RECOVERED via FDown browser job (identity CORRECTION)

- Share: https://www.facebook.com/share/r/1NFhEP7Eud/
- Canonical reel: https://www.facebook.com/reel/1338301478279506/
- Original yt-dlp failure (all three forms — share, canonical reel, m.facebook.com/watch?v=):
  `[facebook] 1338301478279506: Cannot parse data`
- Recovery: FDown.vn public link box only (no login, no private-video tool). Highest direct
  MP4 offered: 720P HD. File: `v173.mp4` — 735,155 B, H.264, 720×1280, 30 fps, 3.203 s,
  92 frames, SHA-256 `25d35c55d2ca369fd310c907702beb0553bc184b5012ba7acdefdddcc59bf842`.

## Identity correction — read first
- This file is **byte-identical** (same SHA-256, same size, same duration) to the file Jay
  uploaded directly in chat and that was filed as a *candidate* for video 44.
- Conclusion: **the upload was video 173, NOT video 44.** Video 44 remains FAILED (see the
  CORRECTION note in `~/workspace/video-mocap/video44/`).
- Because the two files are byte-identical, the mocap tracks measured on the upload ARE
  video 173's tracks. They were re-homed here from the video44 folder: filenames renamed
  `v44_*` → `v173_*`, `track44.py` → `track173.py`, motion-notes renamed likewise.
  Measurement values were NOT changed. Verification: all six CSVs have 93 lines (header +
  92 frames), matching `v173.mp4` (720×1280, 3.203 s at 30 fps); the original REPORT.md
  content is preserved below with the identity wording corrected.
- The original upload in `~/workspace/user/media_library/` was left untouched.

## Content and tracks (from the re-homed REPORT.md — values unchanged)
- Single woman, alone, kneeling/posing on a bed/couch, back and side to camera, looking
  over her shoulder at camera throughout. Bright pink two-piece outfit with matching pink
  leg coverings, long dark braids, large teddy bear beside her, purple wall and white
  window blinds behind her. Short held posing clip, not a walk, dance, stretch, or routine.
- **No poke, press, or dent appears — teaches no dent/press timing, must not be used for
  belly-poke parameters.**
- Pose 33: 92/92. Face mesh 478: 92/92. Face blendshapes 52: 92/92 (verified: **no tongue
  column** in this tracker's output). Eyes/lips: 92/92. Hands 2×21: 0/92 (occluded/out of
  frame in this rear-view pose; framing, not proof of no hands). Silhouette + body params:
  92 rows, mask on 92/92.
- Face: jawOpen median 0.0043 (mouth essentially closed, NOT a wide-jaw clip);
  mouthPucker median 0.0424 (brief, not sustained); mouthSmileLeft median 0.2490 / Right
  0.7126 (3/4 over-shoulder angle artefact, not anatomy); browInnerUp median 0.6526
  (brows held raised); gaze dx median L −0.1767 / R −0.1515 (side glance, over-shoulder
  look); blink crossings (>0.5) L 1, R 1 (tracker-threshold counts, not a verified rate).
- Body (normalised/pixel units only, NOT cm, no 3D depth): pose widths medians, rear-view
  projections — shoulder 0.2024, hip 0.2223. Mask row medians, pixels on a 720 px frame —
  shoulder 273, chest 467.5, waist 551, hip 658 (hip/waist rows may merge couch/teddy
  pixels; medians only, with caution). Circumferences in CSV are π × row width, pixels only.
  Thigh rows: none. Calf rows: none. Thigh gap: **NOT MEASURABLE** (legs folded/kneeling,
  largely below frame; left knee ≥ 0.5 visible 0/92, right knee 55/92). Hip-centre x range
  0.2783–0.4421 (small sway in a held pose, not a walk path). Buttocks visible in rear
  view; lobe separation visible in frame checks, but **no separation measurement claimed**.
  Tissue jiggle: **NOT MEASURED** (variation is pose sway/framing, motion-dominated).
- Lesson (only what is visible): rear-view held-pose / over-shoulder-look reference —
  kneeling pose, small hip sway, head turns, pout-to-smile face change, raised brows, side
  glance. NOT a walk, dance, stretch, or locomotion reference; NOT a frontal-face reference;
  NOT a hand reference; NOT a poke/contact reference. Any clip from it must be labelled
  REAR-VIEW.
- Deliverables in this folder: `v173.mp4`, `track173.py`, `v173_pose.csv`,
  `v173_face_mesh.csv`, `v173_face_blendshapes.csv`, `v173_eyes_lips.csv`,
  `v173_hands.csv`, `v173_body_params.csv`, `video173_motion_notes.json`, frame checks
  in `frames/` (frames 0/30/60/91).
- Limits: no retarget claimed (CSVs are not playable clips); no cm measurements; no
  ARKit/Rokoko claims; nothing pushed.
