# Coverage audit — what our existing library already covers

Method: read the REPORT.md and the `*_face_blendshapes.csv` of each named
video, and computed channel maxima directly from the CSVs (30 fps,
per-frame values 0–1). No coverage is claimed from frame checks alone
where a channel exists; where a channel is dead (cheekPuff, noseSneer,
cheekSquint = 0.0 everywhere), visibility in frames is recorded as
visible-but-untracked, never as coverage.

## Named face videos — measured maxima (peak value @ frame)

| Video | Frames | pucker | funnel | jawOpen | browInner | browDown | blink L | lookUp L | smile L | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 143 | 457 | 0.98@442 | 0.76@44 | 0.87@367 | 0.99@389 | 0.01 | 0.80@143 | 0.11@315 | 0.95@174 | Best all-round face clip. Pucker, jaw, brow, funnel, smile all strong. Tongue visible, NOT in CSV. Body below shoulders cropped — pose hips/knees are guesses. |
| 168 | 431 | 0.98@35 | 0.17@296 | 0.91@332 | 0.93@159 | 0.42/0.54 | 0.84@166 | 0.84@179 | 0.89@376 | Reference for eye roll + sustained open-mouth section from ~f257 (tongue out, eyes rolled — tongue visible only). Best browDown source. |
| 170 | 411 | 0.96@270 | 0.60@368 | 0.77@327 | 0.60@93 | 0.03 | 0.86@362 | 0.38@250 | 0.69@245 | Laugh clip. Eye-roll channel under-reads the visible full roll — frame checks still needed. |
| 147 | 173 | 0.77@108 | 0.58@108 | 0.05@136 | 0.91@150 | 0.01 | 0.68@166 | 0.36@124 | 0.87@108 | Textbook held pout: pucker sustained, brow raised, jaw CLOSED. Tongue visible, NOT in CSV. |
| 156 | 724 | 0.95@700 | 0.79@703 | 0.73@12 | 1.00@387 | 0.16 | 0.90@274 | 0.08@73 | 0.96@172 | Longest face track (724f). Pucker/funnel/smile/brow all strong. |
| 157 | 451 | 0.96@44 | 0.68@280 | 0.38@442 | 0.99@384 | 0.57@442 | 0.55@395 | 0.03 | 0.92@443 | Mask clip — lower face covered, lips through mask opening. Only strong frown source (0.85/0.83 @f442). Talking throughout. |
| 158 | 298 | 0.97@276 | 0.43@77 | 0.82@73 | 0.51@273 | 0.18 | 0.48@180 | 0.05 | 0.97@21 | Tongue-out flat @f0, tongue curled @f149, pout @f297 — all visible, NONE in CSV. Best lip-press moments (0.41 @f0). |
| 162 | 485 | 0.96@149 | 0.74@252 | 0.76@384 | 0.95@267 | 0.01 | 0.73@304 | 0.06 | 0.98@94 | Eyes closed + mouth open + tongue out @f323 — detector drops at the tongue peak; key that frame by hand if used. Best eyeWide (0.72 right @f285). |
| 149 | 231 | 0.22@148 | 0.16@230 | 0.60@204 | 0.91@8 | 0.00 | 0.17@128 | 0.16 | 0.89@230 | Talking/smile clip. Blink channel nearly flat (0.17 max) — do NOT use 149 for blink timing. |
| 151 | 160 | 0.94@130 | 0.01@58 | 0.05@58 | 0.78@32 | 0.03 | 0.34@19 | 0.62@70 | 0.22@7 | Mirror posing + pout + hip sway. ONLY strong lip-suck/roll source: rollLower 0.87 @f116, press 0.73 @f23. Pose + hands 160/160. |
| 152 | 210 | face 4/210 | — | — | — | — | — | — | — | Back-to-camera gym clip. Face NOT covered (4 stray frames are not a face layer). Body: hip sway/bounce f70–209, pose 207/210. |

## Per-entry best existing coverage (else OWED)

- Cheek suck (F1): OWED. Visible hollow in sucking frames of 143/158
  is not measured by any channel.
- Cheek puff (F2): OWED. cheekPuff = 0.0 in every video checked.
- Lip pucker (F3): 143 (0.98), 168 (0.98), 156 (0.95), 162 (0.96).
- Lip funnel (F4): 156 (0.79), 143 (0.76), 162 (0.74).
- Lip suck (F5): 151 (roll 0.87, press 0.73) — only source.
- Jaw drop / stretch (F6/F7): 168 (0.91), 143 (0.87), 158 (0.82).
- Tongue out (F8): VISIBLE in 168 (~f257–431), 143, 147, 158, 162
  (@f323) — tracked data: NONE. Authored layer only.
- Tongue bulge (F9): OWED as a segment. 158 @f149 (tongue curled
  inside mouth) is the closest visible moment; no measurement.
- Lip bite (F10): OWED as an isolated segment (151 press/roll is the
  nearest channel data, not a bite).
- Eye roll up (F11): 168 (0.84 + sustained section), 170 (visible full
  roll, channel 0.38 — under-read).
- Blink/squeeze (F12): 156 (0.90), 168 (0.84), 143 (0.80); squint 168
  (0.81), 158 (0.78).
- Eye wide (F13): 162 (0.72 right) — only strong peak.
- Brow raise (F14): 156 (1.00), 143/157/162 (0.99), 147 held (0.91).
- Brow lower (F15): 168 (0.42/0.54), 157 (0.57/0.42) — only sources.
- Nose wrinkle (F16): OWED. noseSneer = 0.0 everywhere.
- Cheek raise (F17): OWED. cheekSquint = 0.0 everywhere.
- Lips part (F18): any face video at low jawOpen; 147's closed-pout
  (jawOpen max 0.05) is the closed end of the scale.
- Smile/grin (F19): 158 (0.97), 156 (0.96), 143 (0.95).
- Frown (F20): 157 (0.85/0.83 @f442) — only strong source.
- Ahegao combo (C1): 168 ~f257+ is the reference (eyeLookUp + jawOpen
  tracked, tongue visible-but-untracked, brow state to verify per
  frame — browDown peaks 0.42/0.54 in this video, so "brow relaxed"
  must be checked frame by frame, not assumed).
- Pout (C2): 147 (whole clip), 151 late frames, 143 end frames.
- Grin/laugh (C3): 170, 143, 156.
- Gaze-up (C4): 168, 151 (@f70 lookUp 0.62).
- Dazed/half-lidded (C5): OWED as a held segment (squint/blink
  channels move, but no held half-lid segment is isolated).
- Head bob/nod (B1): 143 (head tilt side to side), 149/157 (talking
  head motion). Clean isolated rhythmic cycle: OWED.
- Head tilt back (B2): OWED (no verified segment).
- Arching (B3): 135 (arching ROM clip, 131–142 batch); 152
  bent-over-to-standing sequence.
- Hip sway/grind (B4): 152 (f70–209), 151, 333, 153, 161.
- Kneeling (B5): 169, 142 (body-only; face 0).
- Hand placement (B6): 151 (160/160), 158 (hand at hair), 162 (early
  frames). Face-close-up hand gaps are framing, not failures.

## Backfill full-face pool (30 videos, full-frame 478-mesh + 52 blendshapes)

These were backfilled 2026-11-04 for videos 1–142. Measured maxima
(pucker / jawOpen / browInner / blinkL / lookUpL / smileL):

- Strongest all-rounders: **022** (0.98 / 0.82 / 0.99 / 0.92 / 0.98 /
  0.99 — best eyeLookUp in the pool), **050** (1.00 / 0.86 / 0.97 /
  0.88 / 0.73 / 0.98), **125** (1.00 / 0.87 / 0.99 / 0.86 / 0.80 / 0.72),
  **018** (0.93 / 0.77 / 0.97 / 0.80 / 0.45 / 0.94, 1,831 frames).
- Pucker 1.00 club: 039, 043, 050, 062, 125.
- EyeLookUp 0.98 club: 022, 056, 092.
- Blink 0.90+: 022 (0.92), 053 (0.90), 056 (0.93), 092 (0.91),
  100 (0.93), 117 (0.90).
- Full list: 003, 009, 014, 018, 022, 039, 043, 050, 053, 055, 056, 062,
  065, 066, 069, 073, 074, 075, 083, 087, 091, 092, 100, 105, 108, 110,
  117, 122, 125, 127. Per-video CSVs live in
  `~/workspace/backfill-work/fullface/videoNNN/`; full maxima table
  was computed from those CSVs for this audit.
- Pool-wide dead channels (same as named videos): cheekPuff 0.0 in
  28/30 (0.01 blips in 022, 050), noseSneer 0.0 in 29/30 (0.03 blip in
  056), cheekSquint 0.0 throughout. The pool does NOT rescue F1, F2,
  F16, F17.
- Pool-wide gap: the 17 PARTIAL-face and 35 NO-face videos from the
  backfill add body/pose coverage but no face coverage; their reports
  are in `~/workspace/backfill-work/reports/`.

## What is still OWED after this audit (coverage view)

1. Any cheek action (suck, puff, raise) — no channel data anywhere.
2. Nose wrinkle — no channel data anywhere.
3. Tongue in any form — visible in at least 5 videos, measured in 0.
4. Lip bite, head tilt back, held half-lid, clean rhythmic head bob
   — no isolated segment in any checked report.
5. Kneeling + face pairing, arching + face pairing — body and face
   exist separately, never together in one clip in this audit.
