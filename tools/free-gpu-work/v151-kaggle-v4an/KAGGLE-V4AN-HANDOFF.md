# KAGGLE v151 v4an — HANDOFF (fresh build, 2026-11-06 ~03:25)

## What this is
Render the Kimiko v151 back-view video (160 frames, 540×960, 32 samples, Cycles + denoise) on Kaggle's free T4 GPU, from the NEW packed blend v4an. The old Kaggle/Colab packages are STALE (v3an: wrong anus height + textures missing) — do not use them.

## The blend (verified on this machine)
- File: `v151-kiriko-v4an.blend` — 325,686,294 bytes
- SHA-256: `f7be081f7fbad6cf7f547896d1dad124489745e3a2552a5b757eae84b2ffbe73`
- 67/68 images packed (all real textures embedded); zero external absolute paths. v3an untouched.

## The parts (in this same folder)
- 32 files: `v151-kiriko-v4an.blend.part-00` … `part-31`, 10,485,760 B each except part-31 (627,734 B).
- Per-part SHAs: `SHA256.txt` in this folder.
- Reassembly verified on this machine: `cat v151-kiriko-v4an.blend.part-* | sha256sum` = `f7be081f…` (exact match).

## The notebook
- `kaggle_v151_v4an.ipynb` in this folder — built fresh for this run (the old notebook was NOT reused).
- Cells in order: 1) `nvidia-smi` 2) download Blender 5.2.0 3) reassemble parts + SHA assert (STOPS on mismatch) 4) write `render_v151.py` 5) render 6) encode mp4 + SHA.

## The single-GPU fix (the last run's killer)
The last Kaggle run died exit 137 (out of memory) during Cycles setup. Suspected cause: all 4 enumerated GPU devices enabled. `render_v151.py` disables ALL devices, then enables ONLY the first CUDA device, and asserts one was found. If the render still dies exit 137, STOP and report the exact error — do not retry the same render blindly.

## Browser run steps
1. Sign in to Kaggle (saved login). Create a NEW notebook, accelerator = GPU (T4).
2. Upload `kaggle_v151_v4an.ipynb` (or paste its cells) AND all 32 part files into the notebook session (any folder under /kaggle/working or /kaggle/input — the notebook finds and copies them).
3. Run all cells in order. The SHA cell MUST print `SHA OK` — if it asserts a mismatch, STOP and report.
4. The render cell takes a while (160 frames on T4). Wait for it to finish; `ls frames | wc -l` must print 160.
5. Download back to this machine: `v151-kiriko-v4an.mp4` + at least frames 1, 63, 160 (f63 is the peak frame) for spot-checking.
6. Report: mp4 path + size in bytes + SHA-256, frame count, and any error text if a cell failed.

## Render spec (unchanged)
160 frames, 540×960, 32 samples, Cycles + denoise, PNG frames, 30 fps mp4 (libx264, yuv420p, crf 18).

## Do NOT
- Do not start a local re-render on this VM (GPU run first; local is the fallback only).
- Do not render if the SHA check fails.
- Do not kill/restart the render without reporting first.
