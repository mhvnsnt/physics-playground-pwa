# Glute study (2026-11-08)

Single-subject glute/hip/tissue study from a 6.3 s in-place turning-waddle clip:
MediaPipe pose tracking -> spring-model parameter bands for SquishyFX/XPBD glute
tuning (STAR high-fat band + roster default), plus the roll-differential test case
to add next to `jiggle.test.ts`. Staged by disk-to-repo sweep S1 (2026-11-19) from
the dead `_glute-study-20261108` workdir — the study was complete but never landed.

## Files

- `STUDY.md` — the full study (methods, numbers, recommendations, honest limits).
- `proof-chart.png` — visual proof chart; `contact.png` — contact sheet.
- `landmarks.json` — raw pose tracks; `series.npz` / `series2.npz` — derived series.
- `track.py` / `analyze.py` / `analyze2.py` / `chart.py` — the re-runnable pipeline.

## Not in this PR (disk-only, stated plainly)

- Source `reel.mp4` (2,409,537 B, sha256
  `a6be577bf31f98944df39cf1bed4ffef092194ec2106cf2d8e0fed1f2e1e96c9`) — on release
  `glute-study-20261108` (video bytes not in git, per the archive rule).
- `frames/` (188 PNGs, 271 MB) — render intermediates, re-derivable from the reel
  + `track.py`; kept on disk in the workdir, not staged.
- `pose_landmarker.task` (30,664,242 B) — the stock MediaPipe Pose Landmarker
  model, re-downloadable from MediaPipe; kept on disk, not staged.

## Headline numbers (from STUDY.md)

- Glutes, fat >= 0.85: stiffness 1.3-1.8, damping 0.30-0.38, amplitude clamp >= 0.11 m,
  gravity 1.3-1.5. Roster default (fat ~0.65): clamp 0.085 -> 0.095-0.10 m.
- Damping floor: never drop glute damping below 0.28.
- Limits: single subject, single clip, in-place turning waddle (not overground gait);
  metric scale rests on the 0.55 m torso assumption (+/-10%); surface/tissue
  deformation NOT measured.
