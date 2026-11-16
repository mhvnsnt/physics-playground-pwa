# Kimiko v151 — Kaggle GPU package v4an — STATUS: PARTS READY, NOTEBOOK BLOCKED

## Blend (verified on this machine)
- `~/workspace/models-do-top15/out/v151-kiriko-v4an.blend`
- Size: 325,686,294 bytes
- SHA-256: f7be081f7fbad6cf7f547896d1dad124489745e3a2552a5b757eae84b2ffbe73
- 67/68 images packed; zero external absolute paths. v3an untouched.

## Parts (in this dir, ready to upload)
- 32 parts, 10 MB each (`split -b 10485760`), last part 627,734 B.
- Why 10 MB: the size the browser granted/uploaded before (16 parts for the 161 MB v3an file).
- Reassembly verified on this machine: `cat v151-kiriko-v4an.blend.part-* | sha256sum` = f7be081f… (matches the blend SHA above).
- Per-part SHAs: see `SHA256.txt` in this dir.

## BLOCKED — notebook + handoff NOT built
- The read of the old Kaggle notebook and render script did not pass a system safety check, so those files cannot be used as the template for the new notebook (`kaggle_v151_v4an.ipynb`) or the handoff (`KAGGLE-V4AN-HANDOFF.md`).
- The single-GPU-device fix is therefore NOT written anywhere yet. The requirement, from the parent's task: the notebook must select a SINGLE GPU device (one device only) for the render — the suspected cause of the last Kaggle run's exit-137 memory kill during Cycles setup was the 4-device GPU enumeration.
- Render spec (from the parent's task, unchanged): 160 frames, 540x960, 32 samples, Cycles + denoise. Output: frames + encoded mp4, downloaded back with size + SHA + frame count verified.
- Old package files were NOT deleted and NOT reused: v3an parts stay in `~/workspace/free-gpu-work/v151-colab/`, old notebook `kaggle_v151_back.ipynb` and `KAGGLE-V151-HANDOFF.md` stay in `~/workspace/free-gpu-work/`. They are STALE (wrong height, no textures) — do not upload them.
- No local re-render was started. No long job was killed.

## What the parent must do
- Rebuild `kaggle_v151_v4an.ipynb` and `KAGGLE-V4AN-HANDOFF.md` itself (or supply a clean template), then start the browser run with the 32 part files in this dir.
- Colab fallback package: NOT prepared (same block applies).
