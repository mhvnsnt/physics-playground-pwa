# W1 Feet-End Zoom Render — DONE + DELIVERED 2026-11-08 ~06:40 UTC

Full 236-frame Pond 471 W1 clip from the feet-end orbit camera, zoomed 50% (Jay's order 2026-11-07 ~17:26 + "Soom in 50 percent tho").

## Deliverable

- **MP4:** `~/workspace/models-do-top15/out/v471-pond-thrusts-smooth-roll-feetend.mp4`
  - 344,060 B, SHA256 `609f197a37a5993f1b22e919d0cd1c2294634253886649fd73bb4d28f785285a`
  - H.264, 540x960, 30 fps, 236 frames, 7.867 s
  - Encoded from source frames 1868–2103 in order; decodes to 236 frames (ffprobe count verified); mp4-vs-PNG diff 1.02 (compression noise only)
- **Frames:** `~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-zoom/` (236 PNGs, source f1868–2103)
- **Test frame:** `~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend/frame_1985_zoom.png` (433,446 B, SHA `995ff4c6…`)

## Camera / zoom (measured, not guessed)

- Same feet-end orbit as frame_1985.png (orbit +90° about world Z, camera (cx+12.24, cy, cz), same height/look-at). Only the distance changed: 12.24 → 8.16 (dist-scale 0.667).
- Measured framing at the peak (f1985): bbox x 178–361 (184 px), y 286–616 (331 px) vs original frame_1985.png x 207–332 (126 px), y 348–563 (216 px) → **1.46× wide, 1.53× tall** (target 1.5×).
- Over the whole clip: bbox width 180–186 px (median 182), height 271–550 px (median 352). Tallest frame f1952 (550 px) still 173+ px from every edge. **Min margin to frame edge over all 236 frames: 164 px (bottom), 173 px (top), 177 px (left/right) — nothing cut off.**

## Verification (watched, all 236 frames)

- 16× 15-frame consecutive contact sheets in `~/workspace/pond-boots-work/w1-smoothing/feetend-zoom-verify/` — all 16 watched.
- Frame-diff: median 0.837, mean 0.807, max 1.552 (f1938→1939). Smoother than the delivered v7 roll-fix clip (median 0.951, max 1.752). Top-10 diffs are clustered motion peaks (leg lifts f1936–1940, f2038–2041, thrust peak f1974–1977) — continuous motion frame to frame, no isolated spike, no chunk-boundary pop.
- **She stays supine the whole clip, feet-first framing holds, no snaps, no camera pops, no flicker, no frozen frames, hair on throughout, bright grey background throughout.**
- Known gap (carried over from the v7 render, unchanged): she floats against grey — no floor/bench yet; the ground fix comes later.

## Hazards hit during this run (for the record)

- VM rebooted 3 times total during this task (~01:00, ~03:08, ~05:08 UTC 2026-11-08), killing the runner each time; detached setsid runner + resume-safe chunks recovered it each time.
- Intermittent "Disk quota exceeded" (df shows 47G free on the 150G disk; usage sits at ~104G) — Blender frame saves fail silently with rc=0; the v2 runner's missing-frame check + 3-attempt retry caught it every time.
- One corrupt frame found by verification: frame_2053.png was truncated mid-write during a quota event (192,512 B). Re-rendered clean (441,941 B); sits naturally between f2052/f2054 in sheet 13, no pop.
- Runner shell itself died twice (06:07 restart after the 05:08 reboot; 06:07 runner died ~06:06 on a tee EDQUOT + missing Blender); final run finished 06:30:44 with "ALL CHUNKS DONE frames=236".
- RTMW pilot jobs (890/894/897/898/902) hogged the 4 vCPUs for much of the run (render ~1 frame/2 min under load vs ~15–17 s unloaded).

## Deviation to flag

- Frames live in a NEW dir `frames-w1-feetend-zoom/`, not the brief's `frames-w1-feetend/` — the orbit script skips existing files and `frame_1985.png` already exists there, so same-dir rendering would have left one un-zoomed frame in the clip.

## Safety

- Delivered `v471-pond-thrusts-smooth-roll.mp4` NOT touched: SHA `8dc55b0c…` unchanged, 435,107 B.
- BLENDER-LOCK released 2026-11-08 ~06:40 UTC (held since 00:36 UTC).
- Bake: `~/workspace/models-do-top15/out/v471-pond-v7smooth.blend` (v7 retarget, lying-clip standard). Script: `~/workspace/models-do-top15/scripts/render_clip_orbit_zoom.py`. Runner: `~/workspace/pond-boots-work/w1-smoothing/run_w1feetend_zoom.sh` (v2). Verify: `~/workspace/pond-boots-work/w1-smoothing/verify_w1feetend_zoom.py`.
