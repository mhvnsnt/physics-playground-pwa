# Video 171 — overlays (JOB 1, private only, nothing pushed)

Method: adapted from `make_overlay.py` (same pose joints/links, green lines/red dots).
Face mesh = cyan dots (478 landmarks where face detected). Stills are the exact
same drawn frames as the videos — stills are never presented as motion.
Script: `~/workspace/video-mocap/make_overlays_job1.py`. Videos are MPEG-4
(mp4v, same codec as the pre-existing part-2 overlay); ffprobe-verified below.

## Part 2 — MALE — dance/gesture (frames 310–467, source v171.mp4, 720×1174, 30 fps)
- Video (PRE-EXISTING, NOT remade): `v171_part2_male_overlay.mp4` —
  4,155,156 B, 158 frames, 5.267 s, 720×1174, mpeg4, 30 fps.
- New picture set (in `overlays/`):
  - `v171_overlay_f0320.png` (642,917 B) — smile moment: mouthSmile L 0.7456 / R 0.7830
    are the part-2 maxima at frames 316/320; frame 320 is pose- + face-detected.
  - `v171_overlay_f0336.png` (584,411 B) — jaw-open moment: jawOpen 0.6197, the
    part-2 maximum, frame 336; pose- + face-detected.
  - `v171_overlay_f0400.png` (547,515 B) — head turn: nose x 0.106, the part-2
    minimum (head turned to frame-left); pose-detected, NO face frame here
    (face frames in part 2 are only 309–341 and 449–460).
  - `v171_overlay_f0454.png` (599,230 B) — gesture peak: left wrist y 0.3848,
    the highest left-wrist raise in part 2; pose-detected.
- Track counts, part 2 (frames 310–467, 158 frames): pose 157 detected
  (continuous 310–314, 316–467; frame 315 undetected), face mesh 45 detected
  (309–341 and 449–460 — note 309 is just before the part-2 start), hands 97.
- Limits: face exists only on those 45 frames, so most part-2 frames have pose
  only. No tongue channel exists in this tracker — the tongue is never drawn.

## Part 1 — FEMALE — REAR CLOSE-UP (frames 0–305, source v171.mp4, 720×1174, 30 fps)
- Video (NEW): `overlays/v171_part1_female_overlay.mp4` — 5,237,027 B,
  306 frames, 10.200 s, 720×1174, mpeg4, 30 fps. Label bar reads
  "VIDEO 171 - PART 1 - FEMALE - REAR CLOSE-UP". This is a DIFFERENT person
  from part 2; the two parts must never be blended.
- Picture set (in `overlays/`):
  - `v171_overlay_f0118.png` (526,745 B) — early pose burst 116–120; only
    shoulders/hips reach visibility ≥0.5 here, so the skeleton is sparse.
  - `v171_overlay_f0205.png` (435,739 B) — mid burst 199–211; head/shoulder/hip
    cluster in frame.
  - `v171_overlay_f0211.png` (358,332 B) — same burst, 19 joints ≥0.5 in frame.
  - `v171_overlay_f0300.png` (700,357 B) — late burst 297–305; 21 joints ≥0.5,
    the fullest part-1 skeleton in the set.
  - Frame 185 was examined and DROPPED from the set: its pose row is flagged
    detected but its ≥0.5 joints sit outside the picture (e.g. nose y −0.318,
    shoulders y −0.18/−0.56), so no skeleton can honestly be drawn on it.
- Track counts, part 1 (frames 0–305, 306 frames): pose 72 detected, in short
  bursts (58–59, 116–120, 145–147, 156–157, 170–173, 179–195, 199–211, 215–216,
  218–224, 283–284, 286–288, 290–292, 297–305); face mesh 0; hands 35.
- Limits, stated plainly: tracks are FRAGMENTED — pose only in short bursts,
  NO face frames in this part (back to camera throughout), and several pose
  rows are extrapolations whose joints fall outside the frame. Part-1 widths
  are rear-close-up projections, not body measurements. No tongue channel.
