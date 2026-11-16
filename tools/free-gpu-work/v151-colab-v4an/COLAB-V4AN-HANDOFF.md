# Kimiko v151 — Colab GPU render handoff (fast path) — v4an

Built 2026-11-07 ~09:22 CST, after Jay ordered "Try colab instead" (Kaggle
died 7 times). Adapted from the fresh Kaggle v4an notebook — same blend,
same render, same single-GPU fix, paths changed `/kaggle/working` → `/content`.

## DO NOT use the old Colab package

`~/workspace/free-gpu-work/v151-colab/` is **v3an: wrong anus height +
textures missing**. Its 16 parts and `COLAB-HANDOFF.md` are STALE — do not
upload them. The Kaggle v4an handoff says the same.

## What to upload

- Notebook: `colab_v151_v4an.ipynb` in this folder (7 cells, verified:
  no `/kaggle` paths left, SHA string present).
- Blend parts: the 32 verified files in
  `~/workspace/free-gpu-work/v151-kaggle-v4an/`
  (`v151-kiriko-v4an.blend.part-00` … `part-31`, 10 MB each except
  part-31 at 627,734 B). Same files as the Kaggle run — no second copy.
- Blend: `v151-kiriko-v4an.blend`, 325,686,294 B, SHA-256
  `f7be081f7fbad6cf7f547896d1dad124489745e3a2552a5b757eae84b2ffbe73`
  (67/68 images packed; zero external absolute paths).
- Per-part SHAs: `SHA256.txt` in the `v151-kaggle-v4an` folder.

## Browser run steps (Jay takes over the browser)

1. Open Colab, sign in, new notebook, runtime = GPU (T4). Upload
   `colab_v151_v4an.ipynb` (or paste its cells).
2. Upload all 32 part files into the session (they land under `/content`).
3. Run all cells in order. Cell 3 MUST print `SHA OK` — if it asserts a
   mismatch, STOP and report; do not render.
4. Cell 4 writes the render script with the single-GPU fix: only the
   first CUDA device is enabled (the last Kaggle run died exit 137 with
   all devices enumerated). Cell 5 renders 160 frames, 540x960,
   32 samples, Cycles + denoise.
5. If the session is flaky, chunk it: run cell 5 in pieces by editing
   `frame_start` / `frame_end` in the render script (1–40, 41–80,
   81–120, 121–160) and download frames as each chunk lands — Kaggle
   lost a finished render twice by dying before download.
6. Download back to this machine: `v151-kiriko-v4an.mp4` + frames 1, 63,
   160 (f63 is the anatomy peak). Confirm the download landed BEFORE
   any Colab cleanup.
7. WATCH the mp4 before it goes to Jay. Then kill the local fallback
   render if it is still running (see the old v3an handoff — do NOT kill
   a long job without Jay's call; the never-stop-long-jobs rule stands).

## If Colab refuses a free GPU

Colab refused the free T4 on 2026-11-06 ~06:35 UTC with "You cannot
currently connect to a GPU due to usage limits in Colab" — that was
~33 hours before this handoff, so the quota may have reset, but it is
NOT verified. If it refuses again: STOP, do not pick a paid runtime
(no paid tier without Jay), report the exact message. Remaining routes
then are: wait for the quota to reset, or the local render fallback.

## Render spec (unchanged)

160 frames, 540x960, 32 samples, Cycles + denoise, PNG frames, 30 fps
mp4 (libx264, yuv420p, crf 18). Expected: 160 frames, 30 fps, 5.33 s.
