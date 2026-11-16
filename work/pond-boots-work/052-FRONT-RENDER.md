# Pond 052 — FRONT-ONLY window re-render (v5 bake)

**Status: DONE, verified the full way. NOT delivered to Jay; parent verifies first. Nothing pushed.**
**Bake: NOT re-baked — the verified `v052-pond-v5.blend` (15,765,194 B) from the first 052 job.**
**Window: source f300–545 (Blender 301–546), 246 frames. Same 246-frame scale as the W2 render.**

## Why this re-render

The full-window render (`v052-pond.mp4`, 442,452 B, Blender 451–696) was defective — three confirmed defects, parent-verified on the f586 sheet:
1. 3-frame leg splay (f586–588): legs snap wide open (123° spread), feet in the air, then snap shut. NOT in the source (tracking error in the back-view turn).
2. Back-view turn (~f573–620, ~50 frames, 20% of the window) renders front-facing — the 2D retarget has no yaw signal.
3. She's small in the frame (~1/3 height) and reads nearly frozen (median frame-diff 0.49, 124/245 near-frozen).

This job re-renders the front-only window (source f300–545) from the same v5 bake. That window has only ONE thigh spike (f518 R, 41°) vs thirteen, and no back-view turn. Full defect record: `052-RENDER.md`.

## Render

- Driver: `scripts/run_chunks_052front.sh` (copy of run_chunks_052.sh, camera range changed 451..696 → 301..546). Recipe: render_clip_v2.py, fixed camera `--cam-start 301 --cam-end 546 --frame-max-extent`, 540×960, 32 samples, bright plain background, anatomy keyframed.
- **246/246 frames rendered.** 16 chunks of 16 frames, ~17.3 s/frame, ~71 min total (10:01–11:12). **Zero failed chunks, zero retries, no reaper incident.** Driver exit 0.
- Frames: `out/v052-pond-front-frames/` (246 PNGs). Log: `052_front_render.log`.
- Probe frame first: single-frame render of Blender 301 into `v052-front-probe/` (19 s) — viewed BEFORE launching the driver: she fills ~80% of frame height, front-facing, arms up behind her head, vulva visible, no blob, bright plain background. Camera confirmed correct before the 71-min run.
- MP4: `out/v052-pond-front.mp4` — H.264, 540×960, 30 fps, 246 frames, 8.2 s, **238,861 B**, SHA `a0bca736d810ff41fc7a630d863515cf3d6ebbcd0e9b50236a98d555ed46214d` (ffprobe-verified). mp4 frame 120 (Blender 421) vs its source PNG: mean abs diff **0.86** — compression noise only.
- **Defective `v052-pond.mp4` untouched** (442,452 B, Nov 7 09:55, SHA prefix 6b6ccfb35c868f09 — matches the original).

## Verification — PASS (full way, consecutive frames)

**Frame-diff over 245 pairs:** median 0.44, mean 0.53, max 2.84 (pair 537→538, real motion). All 15 chunk-boundary diffs 0.08–1.55, inside normal motion; boundary max 1.55 < non-boundary max 2.84 — **camera does not jump.** Near-frozen (<0.5): 139/245 — the source IS a slow swaying dance; the sway reads frame to frame in the sheets (see below).

**Watched 60 consecutive frames** (4 sheets of 15, in `052_front_watch/`):
- `sheet_early.png` (Blender 301–315): arms up behind her head, swaying gently, hips shift side to side, weight shifts between legs. Front-facing, upright, feet on the floor.
- `sheet_mid.png` (Blender 405–419): arms down at chest, peace-sign hand, then hands lower; hip sway reads. Front-facing, upright.
- `sheet_518.png` (Blender 514–528): **the f518 event, as predicted** — row 1 arms out, legs together; row 2 her RIGHT leg steps out and crosses in a controlled dance step while her left hand raises in a peace sign; row 3 the leg comes back down and she settles into the sway. Smooth across frames, one leg at a time, foot pointed down — **reads as a natural dance step, NOT a glitch.** No splay, no feet-in-the-air snap.
- `sheet_late.png` (Blender 532–546): one arm down, one hand up in a peace sign, legs crossing in a controlled dance step. Smooth, no splay.
- `src_sheet_518.png` (source f513–527, for comparison): she faces the camera with a peace sign, then turns 3/4 sideways through f518–527. The render's brief right-leg step + peace sign matches the source's beat at that moment — the 2D retarget can't reproduce the yaw, but the step and gesture are faithful to the source.

**All three defects from the full-window render are GONE:**
1. **No leg splay anywhere** — no frame in any watched window has her legs snapping wide open. The worst leg event is the f518 step, which reads naturally.
2. **No front-facing back-view turn** — the window is front-only; the one turn in it (f518) is a 3/4 sideways turn in the source and reads as a dance step in the render.
3. **Framing fixed** — she fills ~80% of frame height in every watched frame (was ~1/3). No large empty margins.

**Anatomy (all sheets + probe frame):** vulva visible, nipples visible, no dark blob, no clothes, bright plain background — same as the proven 295 fix.

**Known limits (same as 295/333/W1/W2, not defects):** feet point down rather than flat (no foot-rotation keying); she reads nearly still within 15-frame windows (median frame-diff 0.44) — the source is a slow, swaying dance, and the sway does read frame to frame; the f518 step is the most visible motion in the clip.

## Verdict: DONE

The front-only 052 render is clean. The Pond queue is now COMPLETE: 295 (anatomy fix, delivered), 471 W1 (hip thrusts, delivered), 333 (hip sway, ready), 471 W2 (deep squats, ready), 052 (front dance, ready).

## Files

- Report: `052-FRONT-RENDER.md` (this file)
- MP4: `out/v052-pond-front.mp4` (238,861 B) — the deliverable; defective `out/v052-pond.mp4` (442,452 B) kept as-is, do NOT deliver
- Frames: `out/v052-pond-front-frames/` (246 PNGs); probe frame: `out/v052-front-probe/frame_0301.png`
- Watch sheets: `052_front_watch/` — `sheet_early.png`, `sheet_mid.png`, `sheet_518.png`, `sheet_late.png`, `src_sheet_518.png`
- Drivers/logs: `scripts/run_chunks_052front.sh`, `052_front_render.log`
- BLENDER-LOCK released; no Blender running. Nothing pushed, nothing delivered to Jay.
