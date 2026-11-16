# Pond W1 feet-end ZOOM — remaining frames on Colab (free T4) — handoff

Built 2026-11-08 ~04:50 UTC. Renders ONLY the frames the local CPU render
has not finished yet, in parallel with it. **Do NOT touch, stop, or kill
the local feet-end agent (5f1eff36) or its render — it holds the Blender
lock and is still running.**

## Package

- Notebook: `w1_feetend_colab.ipynb` in this folder (7 cells, verified:
  JSON parses, cells in order, no `/kaggle` paths, all render flags present).
- Pattern reused: `~/workspace/free-gpu-work/v151-colab-v4an/`
  (colab_v151_v4an.ipynb + COLAB-V4AN-HANDOFF.md) — body pass 28 s,
  hair pass 24 s on Colab free T4, account Mars FMMG, Blender 5.2.0.
  Same Blender download URL, same single-GPU fix, same SHA-gate-before-render.
- Kaggle is DEAD (7 session deaths from throttling) — do NOT use it.

## What to grant (browser file grant, in this order)

All three land under `/content` (any folder — the notebook finds them):

1. **Notebook** `w1_feetend_colab.ipynb` (this folder) — upload to Colab,
   runtime = GPU (T4). Sign in as Mars FMMG (same account as the v151 runs).
2. **Blend** `~/workspace/models-do-top15/out/v471-pond-v7smooth.blend`
   — 17,031,739 B, SHA-256
   `c54d409497fe06a96bd66c93378216e5a3417d0396edb87a12d25a50964acd5e`.
   Single 17 MB file — ONE grant, no splitting needed (the v151 32-part
   split was only because that blend was 326 MB).
3. **Render script** `~/workspace/models-do-top15/scripts/render_clip_orbit_zoom.py`
   (18,932 B).
4. **Textures** — all 7 files in
   `~/workspace/pond-boots-work/wh-source/intake/textures/` (5.9 MB total):
   `Tsuyu_skin.png`, `boots_Base_color.png`, `boots_Roughness.png`,
   `penis.png`, `skin_face.png`, `suit_Base_color.png`, `suit_Roughness.png`.
   REQUIRED — the blend references `//textures/` paths (2 hits in the file),
   so the script's relink step needs them, same as the local run's `--tex-dir`.

Do NOT grant the local frames dir or the whole w1-smoothing folder.

## Run steps

1. **BEFORE running anything, re-check the local frames dir** — the local
   agent is still rendering (~1 frame/min), so the remaining set shrinks:
   `ls ~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-zoom/frame_*.png | sort | tail -3`
   Set the notebook's `START` (config cell) to **(highest local frame + 1)**.
   As packaged: local has 1868–2074 (207 frames), so START=2075, END=2103
   (29 frames). If the local agent has already finished all 236, do NOT
   launch Colab at all — there is nothing left to render.
2. Run all cells in order. Cell 4 MUST print `SHA OK` — if it asserts a
   mismatch, STOP and report; do not render.
3. Cell 4 also prints the GPU-script diff — it MUST show exactly 1 line
   changed (`CPU` -> `GPU`). If it asserts, STOP and report.
4. Cell 5 renders. Expected time: v151's single frames took 24–28 s on T4;
   Pond frames are a similar scene at the same 540x960 / 32 samples, so
   29 frames should take roughly 3–15 minutes. The cell prints
   `RENDER_PROGRESS` every 10 frames.
5. Cell 5 ends with a frame count. If any frames are missing, **re-run
   cell 5** — the script skips frames already rendered (resume-safe,
   same as the local runner). **Blender exits rc=0 even when frame saves
   fail — the count is the proof, not rc.**
6. Cell 6 verifies every frame (count, 540x960, size > 100 KB) and zips
   them to `/content/w1-feetend-colab-frames.zip` (+ a preview mp4 of just
   these frames).
7. **Download the zip BEFORE ending the session** (Colab wipes on restart —
   the v151 run lost a finished render twice this way). Confirm the download
   landed before any Colab cleanup.
8. If Colab refuses a free GPU ("cannot currently connect to a GPU due to
   usage limits"), STOP — do not pick a paid runtime (no paid tier without
   Jay). Report the exact message; the local render is the fallback.

## After download — stitching (parent)

1. Unzip into a scratch dir. Verify: count = END-START+1, every file
   `frame_NNNN.png` at 540x960.
2. **Copy ONLY frames whose numbers are still missing locally** into
   `~/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-zoom/`.
   Never overwrite a local frame — if the local agent rendered a number
   in the meantime, the local copy wins (same camera, same script).
3. When the dir holds all 236 frames (1868–2103), encode exactly like the
   roll-fix clip: `ffmpeg -framerate 30 -start_number 1868 -i frame_%04d.png
   -c:v libx264 -pix_fmt yuv420p -crf 18 v471-pond-thrusts-smooth-roll-feetend.mp4`
   into `~/workspace/models-do-top15/out/` — NEVER overwrite
   `v471-pond-thrusts-smooth-roll.mp4`.
4. Watch the full clip end to end before it goes to Jay (supine throughout,
   feet-first framing holds, no snaps/pops/flicker). Known gap: she floats
   (same W1 bake, no floor/bench) — ground fix comes later.

## Exact render command (what cell 5 runs)

```
blender -b /content/v471-pond-v7smooth.blend \
  --python /content/gpu_enable.py \
  --python /content/render_clip_orbit_zoom_gpu.py -- \
  --model pond --out-dir /content/frames-w1-feetend-zoom \
  --start <START> --end 2103 --res 540x960 --samples 32 \
  --tex-dir /content/textures \
  --cam-start 1868 --cam-end 2103 --frame-max-extent --dist-scale 0.667
```

Local command it mirrors (`run_w1feetend_zoom.sh`, chunks of 16):

```
blender -b /home/hatch/workspace/models-do-top15/out/v471-pond-v7smooth.blend \
  --python /home/hatch/workspace/models-do-top15/scripts/render_clip_orbit_zoom.py -- \
  --model pond --out-dir /home/hatch/workspace/pond-boots-work/w1-smoothing/frames-w1-feetend-zoom \
  --start <chunk> --end <chunk> --res 540x960 --samples 32 \
  --tex-dir /home/hatch/workspace/pond-boots-work/wh-source/intake/textures \
  --cam-start 1868 --cam-end 2103 --frame-max-extent --dist-scale 0.667
```

## Settings check — local agent vs script defaults (verified, no mismatch)

Read from the agent's session log + `run_w1feetend_zoom.sh` + the script
itself. The notebook passes every flag the local run uses; the script's
defaults that DIFFER from the local run are all passed explicitly:

- `--res` default `540x960` = local. `--samples` default `32` = local.
- `--dist-scale` default `1.0` — local passes `0.667`. Notebook passes `0.667`.
- `--cam-start/--cam-end` default `None` (camera from the chunk's start
  frame only) — local passes `1868/2103`. Notebook passes `1868/2103`.
  This is the frame-for-frame match item: without it the Colab frames
  would be framed differently from the local ones.
- `--frame-max-extent` default off — local passes it. Notebook passes it.
- `--model pond` — same. `--tex-dir` — same dir, staged at `/content/textures`.
- Local runs chunks of 16 frames per Blender invocation; Colab runs the
  whole remaining range in one invocation — fine, the script is
  chunk-agnostic and the camera is fixed by `--cam-start/--cam-end`.
- **One deliberate deviation, and only one:** the script hardcodes
  `scene.cycles.device = "CPU"` (right on the no-GPU VM). The Colab copy
  flips that single line to `"GPU"`; the notebook diff-checks it (asserts
  exactly 1 line differs) and the local script file is never modified.
  GPU prefs (CUDA, first device only) come from `gpu_enable.py`, run as
  the first `--python` — same single-GPU fix as the v151 Colab runs.

## Count drift (packaging time vs task brief)

- Task brief said: 203 local frames, last `frame_2070.png`, 33 remaining (2071–2103).
- At packaging: **207 local frames, 1868–2074 contiguous, 29 remaining
  (2075–2103)** — the local agent rendered 2071–2074 while this package
  was being built. The notebook defaults to START=2075; re-check before
  launch (step 1 above).
