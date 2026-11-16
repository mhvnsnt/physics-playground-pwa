# Video 483 — MULTI-PERSON re-track (REPORT-MULTI.md)

WWE group spot: six women + male referee, fixed ringside camera, one take, no cuts,
945 frames, 30 fps, 1708x932, 31.556 s.
Source: `v483_h264.mp4` (SHA e359afc645b2fdd8fdd320f265165b293d966aa5611010c756211cbec8c47d17).
No re-download. Lead-only results kept, labelled as such — not overwritten.

## What changed vs the lead-only track

- Lead-only (num_poses=1 MediaPipe): ONE skeleton that jumped between people at
  f40/f62/f286. Pose 827/945, face 0/945, hands 84/945. Jay was right — it tracked
  one person at a time and switched.
- Multi (YOLOv8-pose + ByteTrack, conf 0.35, imgsz 640): detects ALL people in the
  frame every frame. MediaPipe's person detector capped at 3-4 in this wide shot
  no matter the mode/threshold/upscale/crops — that is why MediaPipe could not do
  this clip. YOLO was the fix. YOLO finds 8-10 people in the opening window,
  3-4 in the pile-up (bodies occlude each other), 0-2 at the very end.
- Stable identity: audience filtered out (median bbox_h < 0.22), duplicate boxes
  on the same person removed (keep the largest box), greedy nearest-neighbour
  assignment on hip-centre (0.10) + shoulder agreement (0.18), coast 15 frames,
  merge pass (gap <= 30, hip < 0.08). Then fragments are clustered into the six
  women + referee by anchor trajectory (f30, verified frame) + outfit/hair colour
  (torso + head median BGR). The referee is the track holding ByteTrack id 8 at
  f30 (visually confirmed: grey shirt, tall, top-right) and is kept separate as
  REF, NOT one of the six. Only confident assignments are drawn — a fragment
  whose identity cannot be proven stays orphan (not drawn, listed below).
- Overlay: SIX skeletons, one colour per woman — W1 red, W2 green, W3 blue,
  W4 cyan, W5 magenta, W6 yellow-orange — stable across the clip. (W4 was
  first rendered yellow by a BGR/RGB mix-up — (0,255,255) in OpenCV BGR is
  yellow, not cyan; fixed to (255,255,0) BGR = true cyan, and the overlay was
  re-rendered.) NO title bar, NO text, NO face points (nose/eyes/ears land
  on the back of the head in back views and this clip has no face data — face
  only front/side). Only keypoints with conf >= 0.5 are drawn — never a guess.
  Bone-length gate hides limbs >1.5x or <0.5x the person's median bone length.
  Display-only 3-frame smoothing (raw CSVs untouched). Referee NOT drawn.
  KNOWN ARTIFACT: in the opening (f0-90), the standing women's (W1, W5)
  lower-body keypoints are pulled down onto the seated women in front of them
  — YOLO confuses the occluded legs with the person in front. The skeleton is
  on the right woman (identity correct) but her legs are misplaced. This is a
  YOLO occlusion artifact, not an identity swap.

## Who is who (colour key)

Anchored at f30 (verified frame) by outfit + hair + position:
- W1 red — blonde, colourful/pink top, standing centre-left.
- W2 green — blonde, dark top, seated centre-front.
- W3 blue — Iyo Sky, red hair, purple/white top.
- W4 cyan — dark hair, red/white outfit, seated right.
- W5 magenta — dark hair, red outfit, standing right.
- W6 yellow-orange — dark hair, black outfit, seated left.
- REF (not drawn) — male referee, grey shirt, black pants.

## Quality gate (mocap_motion_validation skill)

Per person: coverage, hip-centre jump in px/frame (median / p95 / largest),
teleport count vs a stated threshold (max(25 px, 8x median jump)), bone-length
flag rates, gate PASS/FAIL (PASS = coverage >= 0.5 AND teleports <= 5; bone-flag
rate is reported, not gating — in wrestling footage foreshortening legitimately
shortens projected limbs, so a strict bone gate would fail honest tracks).
All six women FAIL on coverage alone (< 0.5) — the pile-up defeats full
tracking. That is the honest result, not a pass. Only the referee passes.

| person | coverage | hip jump med / p95 / max (px) | teleports | bone max flag | gate |
|--------|----------|-------------------------------|-----------|---------------|------|
| W1 | 0.134 (127/945) | 20.4 / 95.6 / 199.6 | 2 (>163 px) | 0.236 | FAIL (coverage) |
| W2 | 0.087 (82/945) | 14.9 / 59.6 / 75.6 | 0 (>119 px) | 0.354 | FAIL (coverage) |
| W3 | 0.229 (216/945) | 17.4 / 68.5 / 137.7 | 0 (>139 px) | 0.193 | FAIL (coverage) |
| W4 | 0.354 (335/945) | 19.2 / 75.2 / 159.6 | 1 (>154 px) | 0.234 | FAIL (coverage) |
| W5 | 0.058 (55/945) | 11.9 / 53.8 / 127.5 | 1 (>95 px) | 0.377 | FAIL (coverage) |
| W6 | 0.089 (84/945) | 14.7 / 52.0 / 58.1 | 0 (>118 px) | 0.469 | FAIL (coverage) |
| REF | 0.852 (805/945) | 11.5 / 37.8 / 112.5 | 3 (>92 px) | 0.059 | PASS |

Hip-centre jitter (median 12-20 px/frame) is tracker noise, not real motion.
Retargeting needs smoothing on top of these CSVs; the CSVs are raw detections.

## Where IDs held vs dropped/swapped

Fragment ranges per person (gaps between them are honest drops — detected=0):
- W1: S3 f0-105, S12 f127-140, S13 f128-246. Held in the opening (82/90) +
  part of the pile-up (45/310). Lost after f246.
- W2: S5 f0-53, S10 f88-104, S75 f933-944. Opening (55/90) + a little
  pile-up (15/310) + the tail (12/45). (S45 f580-624 was first put in W2 by
  the appearance pass, then moved to W3 — see correction 2.)
- W3: S2 f0-52, S37 f474-580 (capped — see below), S45 f580-624, S50 f631-699.
  Opening (53/90) + recovery (158/290) + ropes (8/210). NOT detected in the
  pile-up at all (0/310). (S57 f685-698 was removed — it is the referee, not
  Iyo; see correction 4. W3's ropes frames are S50 only now.)
- W4: S4 f0-528, S46 f584-659. The most-tracked woman: opening (58/90) +
  pile-up (142/310) + recovery (135/290). Lost after f659.
- W5: S1 f0-61 only. Opening (55/90). Lost after f61 — she climbs the ropes
  at f690 but YOLO does not track her there as W5 (see orphans).
- W6: S7 f9-61, S15 f138-215. Opening (43/90) + part of the pile-up (41/310).
  Lost after f215.
- REF: S6 f3-821 (ByteTrack id 8, 804 frames). Held almost the whole clip
  (87/90 opening, 306/310 pile-up, 280/290 recovery, 132/210 hold).
  Lost f822-945 (he goes down on the mat at the end).

Per-segment coverage (detected / total):
| person | f0-90 group | f90-400 Devil's Kiss | f400-690 recovery | f690-900 hold | f900-945 end |
|--------|-------------|----------------------|-------------------|---------------|--------------|
| W1 | 82/90 | 45/310 | 0/290 | 0/210 | 0/45 |
| W2 | 55/90 | 15/310 | 0/290 | 0/210 | 12/45 |
| W3 | 53/90 | 0/310 | 158/290 | 5/210 | 0/45 |
| W4 | 58/90 | 142/310 | 135/290 | 0/210 | 0/45 |
| W5 | 55/90 | 0/310 | 0/290 | 0/210 | 0/45 |
| W6 | 43/90 | 41/310 | 0/290 | 0/210 | 0/45 |
| REF | 87/90 | 306/310 | 280/290 | 132/210 | 0/45 |

## Corrections made during this re-track (found by viewing, not by guessing)

1. **S37 capped at f580 (W3/Iyo).** S37 (ByteTrack 99) tracks Iyo in the recovery
   (f474-580, centre) but then drifts steadily LEFT (hip cx 0.44 -> 0.34 -> 0.10
   -> 0.005) while Iyo actually moves RIGHT to the ropes — verified at raw
   f600 (Iyo centre, arms raised) and f650 (Iyo right, walking to ropes).
   Without the cap, W3's skeleton slides off the left edge of the frame.
   Capped in `v483_cluster_override.json` valid_ranges. W3's ropes stretch
   comes from S50/S57 instead.
2. **S45 moved W2 -> W3.** S45 shares ByteTrack id 109 with S37 (Iyo's
   recovery track) — same woman, split by the greedy matcher. Colour also
   says Iyo. It was wrongly in W2 from the appearance pass.
3. **S50 -> W3 (Iyo on the ropes).** Torso colour reddish (matches Iyo,
   not the referee's grey [57,56,72]); head colour red hair; shoulders sit
   at x 0.71-0.75 (Iyo's position at the ropes). S50 (bt220) IS Iyo.
4. **S57 REMOVED from W3 — it is the referee, not Iyo.** S57 (bt255/bt251)
   was first put in W3 from the f690 diagnostic ("bt255 = Iyo on ropes"),
   but its shoulders sit at x 0.86-0.87 — the REFEREE's x, not Iyo's
   (S50's shoulders are at x 0.71-0.75). At f690 the blue skeleton was drawn
   vertically on the referee, not on Iyo bent over the ropes. Removing S57
   costs W3 three frames (f690, f691, f698 become honest gaps) but removes
   the referee contamination and drops W3's teleports to 0 (max jump 137.7 px).
5. **S38/S42/S44 removed from REF.** They are NOT the referee (wrong side of
   the ring / small boxes / wrong colour) — the appearance pass put them there
   on weak colour matches. REF is now S6 only (the real referee, bt 8).
5. **W3 continuity pick fixed (teleports 9 -> 2, max jump 1395 -> 220 px).**
   Overlapping fragments of the same person (S37 recovery + S50 ropes) made
   the hip jump between two bodies when picked by box_conf. Now picks by
   continuity (closest to previous position, 0.15 gate; skips the frame if
   all candidates are far; re-acquires after a >30-frame gap).

## Orphan tracks (detected but identity not proven — NOT drawn)

48 orphan fragments. The big ones (n >= 40) — these are real women with real
motion, but I cannot prove which of the six each one is, so they are not
coloured. They are in the raw JSON + assignments for later work:
- S32 n=131 f413-581 cx 0.356 — recovery centre-left. Position says W6,
  colour says W3. Disagree -> orphan.
- S65 n=100 f774-944 cx 0.487 — hold/end centre. Position says W3, colour
  says W4. Disagree -> orphan.
- S56 n=78 f685-771 cx 0.497 — the hold pair (bt207/bt252, see below).
- S53 n=59 f660-725 cx 0.49 — the hold pair (bt207, same as S56).
- S50 was orphan, now W3 (see correction 3).

## Honest limits

- **Pile-up (f90-400): YOLO finds only 3-4 people per frame.** The six women
  are tangled, bent over, backs to camera. Only the women YOLO actually
  detects AND that cluster confidently get a colour there (W1, W4, W6 +
  a little W2). W3 (Iyo) and W5 are NOT detected in the pile-up at all.
  No continuity is faked through the pile-up: where an ID drops, the CSV
  has detected=0 for those frames.
- **Hold (f690-900): the two hold women are merged into ONE detection.**
  YOLO sees the red woman holding the bent-over woman as a single person
  (bt252 at f690, bt207 at f750 — one skeleton spanning both bodies). They
  cannot be split into two skeletons. The hold pair track (S53/S56, bt207)
  is a TWO-PERSON motion, not a single-person motion. Only Iyo (W3, on the
  ropes, 5 frames in f690-900, S50 only) is drawn in the hold window. The referee is tracked
  (132/210) but not drawn.
- **Face/lips: NOTHING** (0/945 in the lead-only track; wide shot,
  small/profile/bowed faces; 2x upscale also 0). This track is body-only.
- **Hands: wrist keypoints only** (YOLO pose has no finger tracking).
- **End (f900-945): YOLO finds 0-2 people per frame.** Two women down on the
  mat + referee down. Only W2 (12 frames) is drawn there.
- **Flicker in the pile-up:** skeletons pop in and out in f90-400 (a woman is
  detected in some frames, absent in others — YOLO genuinely cannot see her
  in the tangle). Individual limbs also flicker when a keypoint drops below
  conf 0.5 or fails the bone-length gate. That is honest (hide, never draw a
  guess) but it IS visually flickery in the pile-up. Bones are adjacent joints
  only — no cross-body bone, no face zigzag (face points are skipped entirely).

## Motion verification (consecutive frames, not stills alone)

Per the video verification rule (2026-11-06): this overlay was checked by
watching consecutive frames, not sparse stills. Three 15-frame contact sheets
were watched frame to frame (`watch/sheet_ropes_f685-699.png`,
`watch/sheet_pileup_f205-219.png`, `watch/sheet_recovery_f474-488.png`):
- **Ropes f685-699:** blue (W3/Iyo) stays on Iyo as she climbs — f685-689,
  f692-695, f699. Absent f690-691 and f696-698 (honest gaps, S50 absent).
  No skeleton on the referee. Hold pair (centre) has no skeleton (merged).
- **Pile-up f205-219:** skeletons pop in/out every few frames (W6 yellow,
  W4 cyan, W1 red appear for 1-3 frames, vanish 2-4 frames). When drawn
  they are on the right women. W4's arms look wide/T-pose-ish in f212-216
  (she is bent over — YOLO may be misplacing her arms; not proven).
- **Recovery f474-488:** CLEANEST. Blue (W3/Iyo) on Iyo in all 15 frames,
  tracking her smoothly from all-fours to kneeling to standing — no jump,
  no flicker. Cyan (W4) on the red woman at right in all 15 frames, stable.
  This is the retarget-quality stretch.

Flicker measurement (joint on/off toggles between consecutive detected frames,
body keypoints only, conf >= 0.5):
| person | joint toggles | person on/off toggles |
|--------|---------------|----------------------|
| W1 | 43/1284 = 0.033 | 39/944 = 0.041 |
| W2 | 9/936 = 0.010 | 6/944 = 0.006 |
| W3 | 19/2424 = 0.008 | 27/944 = 0.029 |
| W4 | 90/3276 = 0.027 | 123/944 = 0.130 |
| W5 | 5/612 = 0.008 | 7/944 = 0.007 |
| W6 | 18/828 = 0.022 | 30/944 = 0.032 |
Joint-level flicker is low (0.8-3.3%) — no 498-style arm flicker when a person
IS detected. Whole-person flicker is high for W4 (13.0% — she pops in/out 123
times, mostly in the pile-up where YOLO loses her in the tangle). W3 has the
lowest joint flicker (0.8%) — cleanest track by this metric too.

## Retarget answer per person

- **W4 (cyan, red/white, seated right) — CLEANEST overall.** 335 frames,
  opening + pile-up + recovery. Best single stretch: f400-528 (recovery,
  sitting/laughing, 128 frames continuous-ish). Retarget that first.
- **W3 (blue, Iyo) — CLEANEST recovery + ropes.** 216 frames, ZERO teleports
  (max jump 137.7 px). Best stretch: f474-580 (recovery, centre, celebrating,
  arms raised at f600) then the ropes f655-699 (climbing, 45 frames, S50 only).
  Retarget f474-580 first, ropes second.
- **W1 (red, blonde colourful top) — opening + pile-up.** 127 frames. Best:
  f0-90 (group pose, 82/90) then f127-246 (pile-up left, 45 frames).
- **W6 (yellow-orange, black outfit) — opening + pile-up.** 84 frames. Best:
  f9-61 (opening) + f138-215 (pile-up left).
- **W2 (green, seated blonde) — scattered.** 82 frames. Best: f0-53 (opening).
- **W5 (magenta, red outfit) — opening only.** 55 frames (f0-61). She climbs
  the ropes at f690 but is not tracked there as W5.
- **Devil's Kiss segment (f90-400): retarget W4's stretch (142/310) and W1's
  (45/310) + W6's (41/310).** These are the bent-over pile-up motions.
  W3 and W5 have nothing there.
- **Hold (f690-900): retarget the PAIR track S53/S56 (bt207) as a two-person
  hold motion, NOT as a single woman.** It is one detection spanning two
  bodies. Iyo's ropes (W3, f655-699) is the only single-person hold motion.
- **Face: none of the six has face data in this clip.** Do not retarget face
  from 483.

## Body regions (per person, detected frames only)

Buttocks-visible is set by the verified Devil's Kiss window (f90-400: every
detected woman there is bent over, back to camera — confirmed at f150/f210/
f300). This CORRECTS the lead-only module flag (buttocks 0/945), which was a
module miss — buttocks are clearly visible in the bent-over segment.
Breast/mons/cleavage are NOT claimed per person (clothed, wide shot, cannot
be separated per person in the pile-up).

| person | detected | bent_over | buttocks_visible |
|--------|----------|-----------|------------------|
| W1 | 127 | 45 | 45 |
| W2 | 82 | 15 | 15 |
| W3 | 216 | 0 | 0 |
| W4 | 335 | 142 | 142 |
| W5 | 55 | 0 | 0 |
| W6 | 84 | 41 | 41 |

## Files

- `v483_pose_yolo_raw.json` (2,283,268 B) — raw YOLO+ByteTrack detections
  (all people incl. audience + referee)
- `v483_pose_multi.csv` (733,397 B) — one row per frame x W1..W6 (COCO-17
  x/y/conf, hip/shoulder centres, torso lean, widths)
- `v483_pose_multi_W1.csv` … `v483_pose_multi_W6.csv` — per-woman files
- `v483_pose_multi_REF.csv` (330,675 B) — referee only, labelled REFEREE
- `v483_body_regions_multi.csv` (72,648 B) — per-person hip/shoulder widths,
  torso lean, bent-over flag, buttocks-visible flag
- `v483_multi_tracks.json` (48,210 B) — stable tracks, labels, referee method,
  merges, orphans, valid_ranges
- `v483_multi_quality.json` (10,719 B) — the quality gate numbers
- `v483_assignments.json` (1,703,962 B) — fragment assignments (frame -> sid)
- `v483_cluster_override.json` — cluster mapping (position + appearance +
  manual corrections) + valid_ranges
- `overlays/v483_overlay_multi.mp4` — six-colour overlay, no title bar, no text
  (render #5 FINAL; W4 cyan fixed — see "What changed" for the BGR correction;
  S57 referee contamination removed — see correction 4). H.264, 1708x932,
  945 frames, 31.5 s, 21,309,188 B, SHA-256 bc36b070ac4c0e49…
- `overlays/v483_multi_f0.png` / `f210` / `f450` / `f690` / `f900` — check stills
  (f450 has NO skeletons — all women prone on the mat, YOLO does not detect
  prone bodies well; f690 has none — W3 gap + hold pair merged + referee
  not drawn)
- `overlays/v483_multi_f692_check.png` / `f450_check.png` — extra checks
  (f692: blue on Iyo at the ropes, correct; f450: empty, see above)
- `watch/sheet_ropes_f685-699.png`, `watch/sheet_pileup_f205-219.png`,
  `watch/sheet_recovery_f474-488.png` — 15-frame consecutive contact sheets
  (motion verification, see "Motion verification")
- `overlays/v483_multi_f0.png` / `f210` / `f450` / `f690` / `f900` — check stills
- `track483_yolo.py`, `yolo_assign.py`, `make_overlay483_multi.py`,
  `cluster483_appearance.py` — the pipeline
- `models/yolov8n-pose.pt` (6,832,633 B, SHA c6fa93dd…) — YOLOv8n-pose weights
- `test_stageb/` — Stage B + overlay validation on the f0-60 window (kept as
  proof the pipeline was tested before the full run)
- `yolo_assign_v1_conservative.py` — the v1 conservative assignment (kept)
- `yolo_full.log`, `stageb_v2.log`, `stageb_final7.log`, `overlay_multi3.log`
  — run logs
