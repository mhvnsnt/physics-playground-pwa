# Megami afro refit (2026-11-10)

Megami's angel afro, refit so the hair mass no longer penetrates the body: remeshed
welded dome + banked mass reshape, floored in the bake frame, proven by a 160-frame
gate and proof renders. Staged by disk-to-repo sweep S1 (2026-11-19) from the dead
`_afro-refit-20261110` workdir; the v4 render was left incomplete, not restarted.

## What is here

- `v2/` — v2 proof, COMPLETE: after.mp4 (160f @20fps, 640x960, verified), before.mp4,
  measures-after.json + summary, measures/ (gate/weld/floor/lag/settled), side-by-side
  (7 PNGs), closeups (hairline x3), shoulder (f128/f133/f138).
- `v3/` — v3 proof, COMPLETE: after.mp4 (160f), before.mp4 (= v2 after.mp4, same bytes),
  measures-after.json (merged 160f) + summary, measures/measures-v3-merged.json,
  side-by-side (f044/f133), shoulder (f128/f133/f138).
- `v4/` — v4 GATE PASSED (see V4-STATUS.md): gate-v4.json + gate-v4.jsonl, 160/160
  frames, worst inside = 0 verts, worst maxPen = 0.0 mm, tri-interior worst 1.5 mm
  @f104 (bar 2 mm). The v4 RENDER is INCOMPLETE — 60/160 frames, first_unshot=4 —
  and is owed; see V4-STATUS.md for the exact resume recipe.
- `scripts/` — the full pipeline (weld, floor, bake oracle, gate/render drivers,
  measures drivers, sbs/closeup tooling).
- `baked-v4/` — v4 collision oracle (megami-body.sdf.bin + json + collision config).
- `proof-stage/` — the v2/v3/v4 render stages (HTML).
- `CHECKPOINT.md` — the lane's full log.
- Build of record: `work/megami-hair-angel-afro-REFIT-FINAL.glb`, 81,362,832 B,
  sha256 `b671d07e6f4b88a5459c1c9e2db54d12ab26ba4c9d7aa0afad726c0829279789` —
  on release `megami-afro-refit-20261110` (pull-back verified), NOT in git
  (model file — repo rule).

## Headline numbers

- FINAL GLB: mass r_max 214.5 -> 161.6 mm, x half-width 212.1 -> 157.5 mm,
  crown h 259.4 -> 221.3 mm. Dome weld: 149 collapses, 3,815 -> 3,666 verts.
- v4 gate: 0 inside verts at ANY frame (bar <=50), 0.0 mm maxPen (bar <=2 mm),
  0/160 frames with penetration, tri worst 1.5 mm @f104.
- v2 proof: after.mp4 sha256 `4b527ca8d0a87ee56ea69984c35ad0d196412349a7431f266ee66f41c7c61b8b`
  (4,006,207 B); v3 after.mp4 sha256 `34c5f362a75356d866a367aff53b7f0b034f5d9b4ece32487dcad7c4fd368e21`
  (4,050,041 B).
- v2 proof frames (160 PNGs per version, ~112 MB each) stay on disk in the workdir
  (render intermediates, re-derivable from the GLB + scripts); only the assembled
  mp4s + measures + stills are in this PR.
- Known residuals (in the v2 README): hairline placement is a measured gate result,
  not photographable on this hairstyle (fringe covers forehead+eyes); v4's 60 banked
  frames f004-f059 are WRONG-CAMERA (default camera, head out of frame) and must be
  overwritten by the QS re-shoot — only f000-f003 are good QS-epoch frames.
