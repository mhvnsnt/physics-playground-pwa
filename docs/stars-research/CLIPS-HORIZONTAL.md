# Stars v2 horizontal — tracked clips (finish pass, 2026-11-05)

Staged only. Nothing landed. Adults only. System-level technical
language only (timing, posture, rhythm, hold/release, proxies).
No porn video links in this file. No clip is attributed to a named
performer — sources are described by kind only ("XVideos public
free video page"). No cm, no mass from pixels, no tongue column
invented. Not-visible is recorded, never invented; occlusion is
never filled. Lead-subject-only for group framings; partner timing
is a separate track, never averaged.

Tracker (all clips): MediaPipe Tasks — pose 33, face mesh 478 +
52 blendshapes, eyes/lips derived table, hands 2x21, selfie mask +
body parameters, every 2nd frame (15 fps sampling) of a 20 s
segment cut from the full video. Venv python +
`LD_LIBRARY_PATH=~/workspace/video-mocap/lib`. All sources already
H.264 — no AV1 working copy was needed for any clip in this pass.
Segments were chosen from viewed check frames (9 evenly spaced
frames per full video); the segment start and its reason are
recorded per clip. Scene cuts inside a segment are from ffmpeg
`gt(scene,0.35)` on the segment file.

Status key: TRACKED = 6 CSVs + overlay + REPORT on disk for the
stated 20 s segment. The rest of each full video is NOT tracked.

## 433 — fisting — TRACKED

- Category: fisting (horizontal §2; vaginal/anal, hand-led).
  Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video433/v433.mp4` (full source,
  637 s) — tracked segment 300.0–320.0 s only (`v433_seg.mp4`,
  854x480, 30 fps) + `v433_*.csv` (6 tracks, 300 rows each).
  Overlay: `overlays/v433_overlay.mp4` + still f0150.
  REPORT: `video433/REPORT.md`, notes `video433_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 44/300; face mesh
  0/300; blendshapes 0/300; eyes/lips 0/300; hands 0/300; body
  params 300 rows, mask detected 300/300. Scene cuts in segment: none.
- Rhythm / timing: close crop, rear view. Pose holds only 15% of
  rows — the hand that IS the act is out of the hand tracker's
  framing for the whole segment (hands 0/300), and the face is 0
  throughout. What the track proves is negative and honest: a
  close-crop rear segment does not yield a hand-phase track. The
  stretch-and-hold timing transfers from the gaping lane only as
  an envelope, not as measured hand data here.
- Face peaks: none (0 detected face frames).
- Jiggle proxy: NOT COMPUTABLE — hip_cy n=4, sh_cy n=0 (too few
  in-frame landmark values; extrapolated landmarks dropped, never
  proxied). Hip landmark visibility median 0.416 — hip landmarks
  are EXTRAPOLATED in this crop; no hip/body track is claimed.
- Limits: this segment does NOT prove the fisting lane's core
  channel (finger/wrist articulation through the ramp). A clip
  with the hand visible for the full ramp is still owed for the
  lane. The same file is byte-identical to the v2 407 source (see
  index-update); the two lanes use different segments of it.

## 434 — deepthroat / face-fucking — TRACKED

- Category: deepthroat / face-fucking (horizontal §3). Source kind:
  XVideos public free video page.
- Files: `~/workspace/video-mocap/video434/v434.mp4` (full source,
  1037 s) — tracked segment 200.0–220.0 s only (`v434_seg.mp4`,
  854x480, 25 fps) + `v434_*.csv` (6 tracks, 250 rows each).
  Overlay: `overlays/v434_overlay.mp4` + stills f0002, f0068,
  f0087, f0115, f0123, f0125. REPORT: `video434/REPORT.md`, notes
  `video434_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose 250/250; face mesh
  140/250; blendshapes 140/250; eyes/lips 140/250; hands 31/250
  (30 one-hand, 1 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: face-led segment. The jaw-open plateau +
  gag-response timing the lane needs is readable in the face
  channels (see peaks); pose is a held framing (hip visibility
  median 0.014 — hips EXTRAPOLATED in this crop, no hip/body
  track claimed). Partner rhythm is a separate timing track,
  never averaged; it is not in this CSV.
- Face peaks: browInnerUp 0.981 @f115; mouthPucker 0.974 @f123;
  eyeLookUpRight 0.831 @f122; eyeBlinkLeft 0.809 @f2; eyeBlinkRight
  0.418 @f1; eyeLookUpLeft 0.390 @f122; mouthFunnel 0.382 @f17;
  mouthSmileLeft 0.313 @f87. JawOpen max 0.246 @f68 (median 0.003)
  — the jaw plateau in this segment is low; a held 2+ s jaw-open
  plateau clip is still owed for the lane's proof standard.
- Jiggle proxy (2D mask widths only): shoulder width IQR 23.17%
  of median (n=249). Hip/shoulder-centre series NOT COMPUTABLE
  (close crop).
- Limits: tongue visible is never tracked (no tongue column).
  CheekPuff reads ~0.0004 — the cheek channel is dead, as
  everywhere.

## 435 — creampie — TRACKED

- Category: creampie (horizontal §4; finish-timing lane — the
  hold + slow decay AFTER the peak). Source kind: XVideos public
  free video page.
- Files: `~/workspace/video-mocap/video435/v435.mp4` (full source,
  384 s) — tracked segment 340.0–360.0 s only (`v435_seg.mp4`,
  640x360, 25 fps) + `v435_*.csv` (6 tracks, 250 rows each).
  Overlay: `overlays/v435_overlay.mp4` + still f0125.
  REPORT: `video435/REPORT.md`, notes `video435_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose 250/250; face mesh
  0/250; blendshapes 0/250; eyes/lips 0/250; hands 45/250 (27
  one-hand, 18 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: pose-led segment with no face layer. Hip-centre
  travel is the readable rhythm up to the peak; the hold (travel
  near zero) and slow-decay tail are the lane's signal, and the
  segment covers a bedroom scene with both subjects + face visible
  in the source check frames — but the face track reads 0
  throughout the segment, so the decay tail has NO face layer
  here. The lane's proof standard (continuous take through peak,
  2+ s hold, slow withdrawal, face visible for the decay) is NOT
  met by this segment: the hold/decay timing is present as pose,
  the face layer is absent.
- Face peaks: none (0 detected face frames).
- Jiggle proxy (2D mask widths only): hip width IQR 14.42%,
  shoulder 25.58%, waist 21.69%, chest 23.26% of median.
- Limits: face 0/250 — do not present a face peak for this clip.
  A face-visible continuous-take clip is still owed for the lane.

## 436 — bukkake — TRACKED

- Category: bukkake (horizontal §5; group-finish framing, event
  sequence). Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video436/v436.mp4` (full source,
  444 s) — tracked segment 210.0–230.0 s only (`v436_seg.mp4`,
  1280x720, 30 fps) + `v436_*.csv` (6 tracks, 300 rows each).
  Overlay: `overlays/v436_overlay.mp4` + still f0150.
  REPORT: `video436/REPORT.md`, notes `video436_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 225/300; face mesh
  0/300; blendshapes 0/300; eyes/lips 0/300; hands 39/300 (39
  one-hand, 0 two-hand); body params 300 rows, mask detected
  229/300. Scene cuts in segment: none.
- Rhythm / timing: group scene, lead subject woman kneeling
  centre-frame; lead-subject-only track. Pose holds 75% of rows;
  the mask is missing in 71 rows (lead occluded at times in the
  group framing — gaps are framing, never filled). Hip/shoulder/
  knee landmarks are in-frame (visibility medians 0.99/0.99/
  0.77/0.81), so the held-posture read is honest where it exists.
  Finish events are hand-keyed timing marks on a separate track,
  never merged into the body CSV.
- Face peaks: none (0 detected face frames). The lane's proof
  standard (face-forward, 3+ finish events with visible face
  response between events) is NOT met by this segment — the
  receiving face is not in the track.
- Jiggle proxy (2D mask widths only): hip width IQR 74.2%, waist
  107.9%, chest 57.2% of median — wide swings as subjects move
  through the group framing; proxy only, never tissue.
- Limits: face 0/300. A face-forward multi-event clip is still
  owed for the lane.

## 437 — rimming / anilingus — TRACKED

- Category: rimming / anilingus (horizontal §6; head-oscillation
  rhythm lane). Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video437/v437.mp4` (full source,
  945 s) — tracked segment 370.0–390.0 s only (`v437_seg.mp4`,
  854x480, 25 fps) + `v437_*.csv` (6 tracks, 250 rows each).
  Overlay: `overlays/v437_overlay.mp4` (corrected re-render, full
  20 s @ 12.5 fps) + stills f0042, f0094, f0100, f0125, f0166,
  f0172, f0200, f0216, f0220. REPORT: `video437/REPORT.md`, notes
  `video437_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose **240/250**
  (re-tracked lead-only, see below); face mesh 199/250;
  blendshapes 199/250; eyes/lips 199/250; hands 217/250
  (143 one-hand, 74 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: group clip (threesome framing); lead subject =
  receiving woman centre-frame. Strongest face PEAKS of this
  pass's horizontal set (eyeLookUp 0.990) AND a strong hand track
  (87%) — the giving subject's head-timing oscillation and the
  receiving subject's hip/spine posture are both readable in the
  segment. Segment is a single continuous take per the cut check.
- RE-TRACK 2026-11-05: the original 1-pose run SWAPPED to the male
  subject for segment frames 194–232 (pose nose on his head while
  the face mesh stayed on her) — the 242/250 count hid it.
  Re-tracked with num_poses=2 + face-anchor lead selection
  (`track437_fix.py`): swap window clean, face-vs-pose agreement
  on all rows, no pose jumps. Remaining limits: pose undetected
  f178–194 (camera-zoom dropout) + f306 (swap guard); scrunched
  body f164–172 (hips misplaced near shoulders — do NOT retarget);
  hands unattributed. Face-led / pose-led-with-gaps source, NOT a
  clean full-body retarget. Original CSVs kept as `*.csv.pre-fix`.
- Face peaks: eyeLookUpRight 0.990 @f96; eyeBlinkRight 0.989
  @f105; eyeLookUpLeft 0.988 @f94; eyeBlinkLeft 0.939 @f94;
  mouthSmileLeft 0.884 @f100; mouthPucker 0.872 @f100. Peaks
  cluster f94–105 — a sustained face-response window mid-segment.
  (Face CSV byte-identical after the re-track, so peaks stand.)
- Jiggle proxy (2D mask widths only, recomputed from the
  re-tracked pose): hip width IQR 16.74%, shoulder 11.57%,
  waist 15.68%, chest 15.40% of median — the steadiest widths
  in this pass's group clips.
- Limits: tongue visible is never tracked. The giving subject's
  head oscillation is a timing track, not a second pose track.

## 438 — pegging — TRACKED

- Category: pegging (horizontal §7; female-active rhythm,
  lead-subject-swapped). Source kind: XVideos public free video
  page.
- Files: `~/workspace/video-mocap/video438/v438.mp4` (full source,
  1081 s) — tracked segment 540.0–560.0 s only (`v438_seg.mp4`,
  854x480, 25 fps) + `v438_*.csv` (6 tracks, 250 rows each).
  Overlay: `overlays/v438_overlay.mp4` + still f0125.
  REPORT: `video438/REPORT.md`, notes `video438_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose 250/250; face mesh
  0/250; blendshapes 0/250; eyes/lips 0/250; hands 160/250 (159
  one-hand, 1 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: single couple, bedroom; lead subject = woman
  in the dominant position. Pose holds 100% of rows — the
  female-active hip-centre rhythm is the track, and the mask
  widths are near-static (hip IQR 0.35%, shoulder 0.85%, waist
  0.35%, chest 0.47% of median), i.e. a steady held framing with
  the rhythm carried by the hip-centre series (IQR 4.48%), not by
  width swings. The receiving subject's posture response is a
  separate track, OWED unless a per-person cut exists.
- Face peaks: none (0 detected face frames). The face layer for
  this lane comes from a separate frontal clip, labelled as a
  separate source — not borrowed here.
- Limits: face 0/250. Side-view proof angle is met; the face
  layer is still owed.

## 439 — prostate play — TRACKED

- Category: prostate play (horizontal §8; quietest rhythm lane —
  slow, small-amplitude response timing). Source kind: XVideos
  public free video page.
- Files: `~/workspace/video-mocap/video439/v439.mp4` (full source,
  30 s — the whole video is one continuous scene) — tracked
  segment 5.0–25.0 s only (`v439_seg.mp4`, 854x480, 30 fps) +
  `v439_*.csv` (6 tracks, 300 rows each). Overlay:
  `overlays/v439_overlay.mp4` + stills f0001, f0003, f0004, f0005,
  f0006, f0150. REPORT: `video439/REPORT.md`, notes
  `video439_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 298/300; face mesh
  8/300; blendshapes 8/300; eyes/lips 8/300; hands 185/300 (152
  one-hand, 33 two-hand); body params 300 rows, mask detected
  300/300. Scene cuts in segment: [1] — a cut flagged at segment
  frame 1 (segment-start boundary); the rest is one take.
- Rhythm / timing: one couple, seated; lead subject = woman
  operator (hands). Hand phase is the readable channel (62% of
  rows) — slow, steady, small-amplitude, as the lane defines it.
  The breathing proxy (S6) is unbuilt and OWED; no breathing rate
  is quoted from this CSV.
- Face peaks (8 detected frames only, segment frames 1–7):
  jawOpen 0.959 @f4; eyeBlinkRight 0.849 @f7; eyeLookUpRight 0.842
  @f6; mouthPucker 0.689 @f6; eyeLookUpLeft 0.686 @f6. The face is
  visible only at the very start of the segment — do not present
  these as a sustained face track.
- Jiggle proxy (2D mask widths only): hip width IQR 42.34%,
  shoulder 59.05%, waist 30.06%, chest 34.44% of median.
- Limits: face 8/300. A 20+ s continuous face-visible slow-build
  clip is still owed for the lane's proof standard.

## 440 — sounding — TRACKED

- Category: sounding (horizontal §9; hand-steadiness + face lane).
  Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video440/v440.mp4` (full source,
  341 s) — tracked segment 200.0–220.0 s only (`v440_seg.mp4`,
  640x360, 30 fps) + `v440_*.csv` (6 tracks, 300 rows each).
  Overlay: `overlays/v440_overlay.mp4` + still f0150.
  REPORT: `video440/REPORT.md`, notes `video440_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 87/300; face mesh
  0/300; blendshapes 0/300; eyes/lips 0/300; hands 300/300 (96
  one-hand, 204 two-hand); body params 300 rows, mask detected
  300/300. Scene cuts in segment: none.
- Rhythm / timing: hands-led segment — hands hold 100% of rows
  (204 two-hand rows), pose only 29%. That IS the lane's shape:
  hand steadiness is the core channel, body pose contributes
  almost nothing and is reported as such, not padded. The
  insertion is a slow depth ramp with the hand steady; the
  receiving subject's face response is the main signal the lane
  wants — and it is absent here (face 0/300).
- Face peaks: none (0 detected face frames).
- Jiggle proxy (2D mask widths only, pose-led rows only, n=83–87):
  waist IQR 41.05%, chest 42.69%, hip 14.01%, shoulder 18.37%.
- Limits: face 0/300 — a hand + face together clip is still owed
  for the lane's proof standard (close framing on hand + face
  together).

## 441 — bondage / restraint — TRACKED

- Category: bondage / restraint (horizontal §10; held-posture
  lane). Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video441/v441.mp4` (full source,
  1210 s) — tracked segment 600.0–620.0 s only (`v441_seg.mp4`,
  640x360, 29.97 fps) + `v441_*.csv` (6 tracks, 300 rows each).
  Overlay: `overlays/v441_overlay.mp4` + stills f0008, f0013,
  f0021, f0031, f0054, f0150. REPORT: `video441/REPORT.md`, notes
  `video441_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 294/300; face mesh
  66/300; blendshapes 66/300; eyes/lips 66/300; hands 275/300 (198
  one-hand, 77 two-hand); body params 300 rows, mask detected
  300/300. Scene cuts in segment: [1] — a cut flagged at segment
  frame 1 (segment-start boundary); the rest is one take.
- Rhythm / timing: one woman rope-bound (wrists), one man, studio
  armchair; wide framing with restraint + face visible. The held
  posture is the deliverable: pose holds 98% of rows, and the
  mask-width IQRs are wide (shoulder 77.16%, hip 49.0%, waist
  49.44%, chest 50.56%) — the widths swing with micro-shifts
  inside the hold and with framing, reported as a proxy, not as
  posture change. Knee visibility medians are low (0.23/0.18) —
  knees are occluded in this seated framing; joint angles below
  the hip are not claimed from this segment.
- Face peaks (66 detected frames): mouthPucker 0.995 @f21;
  eyeBlinkLeft 0.905 @f31; eyeBlinkRight 0.831 @f2; eyeLookUpRight
  0.809 @f36; eyeLookUpLeft 0.808 @f43; mouthSmileLeft 0.628 @f8.
- Limits: system level only — no force, no implement detail
  beyond the category name, no how-to. Standing and reclined held
  postures are still owed (this segment is seated only).

## 442 — impact play / spanking — TRACKED

- Category: impact play — spanking (horizontal §11; event-sequence
  lane, system level only). Source kind: XVideos public free video
  page.
- Files: `~/workspace/video-mocap/video442/v442.mp4` (full source,
  636 s) — tracked segment 565.0–585.0 s only (`v442_seg.mp4`,
  854x480, 30 fps) + `v442_*.csv` (6 tracks, 285 rows each).
  Overlay: `overlays/v442_overlay.mp4` + still f0142.
  REPORT: `video442/REPORT.md`, notes `video442_motion_notes.json`.
- Coverage (15 fps sampling, 285 rows): pose 283/285; face mesh
  0/285; blendshapes 0/285; eyes/lips 0/285; hands 246/285 (207
  one-hand, 39 two-hand); body params 285 rows, mask detected
  285/285. Scene cuts in segment: none.
- Rhythm / timing: wide static bedroom framing; woman prone
  bound, man with implements; strike wind-up/contact visible.
  The event sequence is the lane: strike events are hand-keyed
  timing marks on a separate timing track (frame → event), never
  merged into the body CSV. Pose holds 99% of rows, so the
  per-event hip-centre shift + decay is readable as a pose
  series. Tempo across events is the deliverable, not any single
  event.
- Face peaks: none (0 detected face frames). The per-event face
  spike + decay tail the lane wants is not in this segment.
- Jiggle proxy (2D mask widths only): waist IQR 91.21%, chest
  84.71%, shoulder 80.09%, hip 68.94% of median — wide swings
  from strike/response motion + framing; proxy only.
- Limits: 285 rows, not 300 — the tracker read 569 of 600 raw
  segment frames; the last ~1 s (15 sampled rows) is missing at
  the segment tail. Face 0/285. System level only — no force, no
  implement detail beyond the category name, no how-to. A clip
  with the receiving face visible for per-event response is still
  owed.

## 443 — feet / foot worship — TRACKED

- Category: feet / foot worship (horizontal §13). Source kind:
  XVideos public free video page.
- Files: `~/workspace/video-mocap/video443/v443.mp4` (full source,
  623 s) — tracked segment 120.0–140.0 s only (`v443_seg.mp4`,
  640x360, 25 fps) + `v443_*.csv` (6 tracks, 250 rows each).
  Overlay: `overlays/v443_overlay.mp4` + stills f0026, f0029,
  f0054, f0080, f0094, f0125. REPORT: `video443/REPORT.md`, notes
  `video443_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose 250/250; face mesh
  132/250; blendshapes 132/250; eyes/lips 132/250; hands 193/250
  (156 one-hand, 37 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: foot kiss/worship moment, one couple, bed.
  Foot/ankle articulation is the tracked element — and the pose
  tracker's foot landmarks are the least robust in the set, so
  drops are reported where they occur, never filled. Hands around
  the foot hold 77% of rows. Face holds 53% of rows (the subject
  whose foot it is, where visible).
- Face peaks: mouthPucker 0.996 @f94; eyeLookUpLeft 0.947 @f32;
  browDownLeft 0.907 @f37; browDownRight 0.899 @f37; eyeBlinkLeft
  0.862 @f80.
- Jiggle proxy (2D mask widths only): shoulder width IQR 41.89%
  of median. Hip/shoulder-centre series NOT COMPUTABLE (hip_cy
  n=15, sh_cy n=0 — close crop, extrapolated landmarks dropped).
- Limits: later frames of the full video shift to other acts, so
  the segment was kept tight on the foot moment. Soles, arches,
  and toes sub-variants are not separated by this segment — each
  sub-variant clip is still owed on its own framing.

## 444 — lactation — TRACKED

- Category: lactation (horizontal §14; body-state lane, jiggle-led).
  Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video444/v444.mp4` (full source,
  1666 s) — tracked segment 160.0–180.0 s only (`v444_seg.mp4`,
  854x480, 29.97 fps) + `v444_*.csv` (6 tracks, 300 rows each).
  Overlay: `overlays/v444_overlay.mp4` + stills f0008, f0052,
  f0065, f0067, f0106, f0150. REPORT: `video444/REPORT.md`, notes
  `video444_motion_notes.json`.
- Coverage (15 fps sampling, 300 rows): pose 257/300; face mesh
  108/300; blendshapes 108/300; eyes/lips 108/300; hands 236/300
  (179 one-hand, 57 two-hand); body params 300 rows, mask detected
  300/300. Scene cuts in segment: none.
- Rhythm / timing: lactation setup (breast pump + bottle) at the
  segment opening; later frames shift to other acts, so the
  segment is kept on the pumping opening. Pumping framing = hand
  phase + rhythm, with the object-timing track per the acts
  catalog. Chest-forward framing; the jiggle proxy is the core
  channel for this lane and it reads wide (see below) — sustained
  timing, no peak event to segment on, as the lane defines it.
- Face peaks (108 detected frames): mouthSmileLeft 0.940 @f67;
  mouthSmileRight 0.930 @f77; eyeBlinkLeft 0.436 @f106;
  eyeLookUpRight 0.330 @f12; eyeBlinkRight 0.279 @f106;
  eyeLookUpLeft 0.183 @f11. No jaw/brow peak above 0.44 — the
  face layer here is a smile layer at low intensity.
- Jiggle proxy (2D mask widths only): hip-centre IQR 87.74% of
  median (n=252), chest width 47.18%, hip width 46.65%, waist
  41.07%, shoulder 17.21%. No fluid channel exists and none is
  claimed.
- Limits: paired chest-focused framing (not solo) is still owed;
  the segment covers the pumping setup only.

## 445 — pregnant — TRACKED

- Category: pregnant (horizontal §15; body-state lane, posture-led).
  Source kind: XVideos public free video page.
- Files: `~/workspace/video-mocap/video445/v445.mp4` (full source,
  611 s, vertical 360x640, 25 fps) — tracked segment 300.0–320.0 s
  only (`v445_seg.mp4`, 360x640, 25 fps) + `v445_*.csv` (6 tracks,
  250 rows each). Segment chosen in this pass from the 9-frame
  contact sheet: bedroom cowgirl, face visible at check frames 4–5
  (305–367 s); outdoor opening and later reclined/rear frames
  excluded. Overlay: `overlays/v445_overlay.mp4` + stills f0001,
  f0003, f0025, f0040, f0057, f0125. REPORT: `video445/REPORT.md`,
  notes `video445_motion_notes.json`.
- Coverage (15 fps sampling, 250 rows): pose 250/250; face mesh
  60/250; blendshapes 60/250; eyes/lips 60/250; hands 60/250 (57
  one-hand, 3 two-hand); body params 250 rows, mask detected
  250/250. Scene cuts in segment: none.
- Rhythm / timing: belly-forward posture, full body visible in a
  vertical frame. Pose holds 100% of rows — hip-centre travel
  (forward-shifted), spine curve, and weight-shift cycle are
  readable as a pose series. Face holds 24% of rows; hands hold
  24% (mostly one-hand). The walk cycle the lane wants is NOT in
  this segment (seated/bed framing) — posing only.
- Face peaks (60 detected frames): mouthPucker 0.925 @f3;
  browDownLeft 0.831 @f50; browDownRight 0.734 @f33; eyeBlinkLeft
  0.666 @f57; eyeBlinkRight 0.626 @f17; eyeLookUpLeft 0.587 @f2.
- Jiggle proxy (2D mask widths only): chest width IQR 59.52%,
  shoulder 30.17%, waist 14.87%, hip 13.70%, hip-centre 6.76% of
  median.
- Limits: vertical phone framing (360x640) — the pose track reads
  it, but the frame is narrow; a full-body walk clip (the lane's
  proof standard) is still owed.

## Categories with NO tracked clip in this pass

These horizontal categories still have zero tracked clips; each
stays OWED exactly as the horizontal doc states it. No segment was
tracked for them because no clip for them was on disk in the
433–445 range:

- Muscle women (§16) — full-body flex or walk clip owed.
- Femdom (§17) — dominant subject fully visible clip owed
  (Anri Okita is the verified name, still OWED as a clip).
- Cuckolding (§18) — watcher fully visible clip owed.
- Voyeur (§19) — true voyeur framing clip owed.
- Public / outdoor (§20) — setting-visible cycle clip owed.
- Cosplay (§21) — costume-visible cycle clip owed (Maria Nagai
  is the verified name, still OWED as a clip).
- JOI (§22) — speaking, face-forward, 3+ cues clip owed.
- Erotic ASMR (§23) — face-forward whisper/soft 20+ s clip owed.
- Facesitting / ass worship (§24) — posture + face clip owed.
- Strap-on, non-pegging framing (§25) — one clip per sub-variant
  (solo, lesbian, paired) owed.
- Tease & denial / edging (§26) — 2+ build-and-stop cycles,
  face-visible clip owed.
- Wet & messy / food play (§27) — hand + face clip owed.
- Latex / leather gear (§28) — full-body cycle clip owed.
- POV framing (§29) — one clip per sub-variant (posing, solo,
  paired) owed.
- BBW / PAWG build lane (§30) — one clip per sub-variant owed
  (Moriah Mills, Ebony Mystique, Skyy Black, Luna Lark are the
  verified names, still OWED as clips).
- Threesome / FFM group framing (§31) — all-three-visible clip
  owed (Mandi May is the verified framing name, still OWED).
- MILF / mature thick (§32) — full-body slow-tempo clip owed.
- Breath play (§12) — CATEGORY ONLY. No how-to, no technique
  instructions, no positions, no durations as instructions, no
  clip kind defined, no performer. Nothing is owed for it beyond
  the category name, and no clip was tracked for it.

## What this pass changes in the horizontal doc

- 13 of 31 categories now have a TRACKED 20 s segment each:
  fisting (433), deepthroat (434), creampie (435), bukkake (436),
  rimming (437), pegging (438), prostate play (439), sounding
  (440), bondage (441), impact play (442), feet (443), lactation
  (444), pregnant (445). The horizontal doc's status line ("0
  clips tracked, every lane OWED") no longer holds for these 13 —
  each entry above records what its segment actually proves and
  what it does NOT prove. Six of the 13 (433, 435, 436, 438, 440,
  442) have face 0/rows in their segments — their lanes' face
  layers are still owed, and the entries say so.
- The other 18 categories (listed above) are unchanged: zero
  tracked, OWED.
- No performer was verified by any clip in this pass. The clips
  are random tube clips filed by category only — no clip is
  attributed to a named performer, and no verified-performer slot
  (Ellen Betsy / Claudia Adams for fisting, Candela X for
  deepthroat, Anri Okita for femdom, Maria Nagai for cosplay,
  Mandi May for threesome/POV framing, Moriah Mills / Ebony
  Mystique / Skyy Black / Luna Lark for BBW/PAWG) is closed by
  these segments.
