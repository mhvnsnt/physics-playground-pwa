# Pond 471 W2 (deep squats) — rendered with retarget v5 (DONE)

**Date:** 2026-11-07 ~08:43 UTC (render 07:42–08:42). Coordinator: W2 render job.
**Status: PASS — 246/246 frames rendered, mp4 verified the full way.**
**NOT delivered to Jay, NOT pushed. Parent verifies first.**

**Note — this report SUPERSEDES the earlier STOP report (2026-11-07 ~01:19, coordinator
43532b36):** the v4 attempt STOPPED and did NOT render — the v4 bake tipped her −66°
(Root rot Y median −57.1°), so she read as diagonal/floating, not squatting. The v5
fix (lying-vs-standing discriminator, `retarget_top15_v5.py`) fixed it; this is the
v5 full render. The old report's root-cause analysis (v3/v4 put ALL torso lean into
the Root tip) still stands as the diagnosis; the fix is in
`471-W2-V5-FIX-CHECK.md`.

## Files
- Bake (already verified, NOT re-baked): `~/workspace/models-do-top15/out/v471-pond-v5.blend`
  (14,937,724 B, 3615/3615 frames, action `RETARGETED_TOP15_v471_pond_v5`)
- Frames: `~/workspace/models-do-top15/out/v471-pond-w2-v5-frames/` (246 PNGs,
  frame_2344–2589)
- MP4: `~/workspace/models-do-top15/out/v471-pond-squats.mp4` — H.264, 540×960,
  30 fps, 246 frames, 8.2 s, 476,204 B, SHA `8bd2d24280e2c85e…`
- Render log: `~/workspace/pond-boots-work/render_471_W2_v5.log`
- Check sheets: `~/workspace/pond-boots-work/w2_check_v5/` (sheet_early f2344–2358,
  sheet_mid f2466–2480, sheet_late f2575–2589)
- Chunk driver (new): `~/workspace/models-do-top15/scripts/run_chunks_471w2.sh`
  (copy of run_chunks_333.sh with cam 2344..2589)

## Render (render_clip_v2.py, top-15 nude recipe)
- Fixed camera `--cam-start 2344 --cam-end 2589 --frame-max-extent`, 540×960,
  32 samples, bright plain background, anatomy keyframed (expose + spread,
  set_prop_keyed). Blender f2344–2589 — starts at the FIRST DETECTED frame
  (source f2343), NOT f2342: the source f2342 is undetected, so the bake holds
  the previous segment's values at f2343 (legs splayed, feet dangling) and
  f2343 was NOT rendered.
- 16 chunks of 16 frames (2344–2359 … 2584–2589), ~14.3 s/frame, ~60 min total.
  **246/246 frames, zero failed chunks, zero retries.**
- Incident: the first driver session was killed ~07:53 (session record vanished,
  no Blender left running, log stuck mid-chunk 2376–2391 at 46 frames) — runtime
  restart/reaper, same pattern as the 295/471 W1 runs. Relaunched; the driver
  resumed by frame existence (chunk 2376–2391 needed only its 2 missing frames,
  32 s) and finished cleanly. Driver exit 0.
- Encode: ffmpeg libx264 crf 20, ffprobe-verified (246 frames, 540×960, 30 fps,
  8.2 s). Encode check: mp4 frame 120 (Blender f2464) matches its source PNG
  to 0.84 mean abs diff (compression noise only).

## Verification — full way (consecutive frames, not stills)
- **Frame-diff over 245 consecutive pairs:** median 0.83, mean 0.91, max 2.96
  (pair 2389→2390, real motion). Chunk boundaries: 2359→2360: 1.53,
  2375→2376: 0.44, 2391→2392: 2.35, 2407→2408: 0.62, 2423→2424: 0.38,
  2439→2440: 0.87, 2455→2456: 1.16, 2471→2472: 0.31, 2487→2488: 0.30,
  2503→2504: 0.67, 2519→2520: 0.59, 2535→2536: 0.92, 2551→2552: 1.00,
  2567→2568: 1.87, 2583→2584: 1.47 — all inside normal motion, largest diffs
  at NON-boundary frames. **Camera does NOT jump.**
- **44 near-frozen pairs (<0.5):** spread across the whole clip (2344–2588),
  not clustered at chunk boundaries — squat turning points (bottom/top of each
  squat where she momentarily holds) plus the slow controlled motion of a
  squat. NOT a defect: the motion is slow by nature (median diff 0.83 vs
  333's 1.24), and every near-frozen pair sits between moving pairs.
- **Watched 45 consecutive frames** (3 sheets: f2344–2358, f2466–2480,
  f2575–2589):
  - **She SQUATS.** Early: rises out of the deep squat (knees straightening,
    torso coming up, pelvis rising) — clean start, NO hold artifact at f2344.
    Mid: deep squat, knees deeply bent, torso leaning forward ~57°, feet down.
    Late: descends back into the deep squat. The squat cycle (pelvis drops and
    rises) reads across all three windows. NOT diagonal, NOT floating like the
    v4 render.
  - She fits the frame with margin in every frame.
  - **Anatomy: vulva visible at the crotch, NO dark blob, NO clothes, bright
    plain background.** Same as the proven 295 fix.
  - Face visible, dark green hair, bare skin feet (boots hidden per the nude
    recipe — same as the delivered 295/333 renders).
- **Known limits (same as 295/333/W1, minor — NOT v5 defects):** feet point
  down rather than flat (retarget doesn't key foot rotations) — the pose still
  reads clearly. Hands not clasped (right-arm low-visibility, same as v4).
  She floats slightly above the floor plane (feet Z 0.78–0.88) because no step
  platform is modeled in the render — in the source she stands on a platform.

## Queue
- 471 W2 is DONE. Next in the Pond queue: **052 bake + render with v5**
  (not started in this job).
- Untouched: delivered v2 295 mp4, delivered v3 471 W1 mp4, delivered v4 333
  mp4, all v2/v3/v4/v5 bakes, v4/v5 retarget scripts, source CSVs.
- Blender lock: released (no Blender running).
