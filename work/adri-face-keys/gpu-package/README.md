# Adri — all 146 face keys — GPU render package

Built 2026-11-08 ~23:30. The local box has no GPU and the render failed
7 times there (EGL_BAD_MATCH, SIGKILLs), so per Jay's order — model
videos go to GPU, mocaps stay on CPU — the render moves to a GPU.
**Package only: nothing here has run on a GPU yet.** Launch it the
moment a GPU opens (Colab free quota resets Mon Nov 9; Lightning AI is
in outage as of 2026-11-08 ~17:25).

## What this renders

Adri cycling through ALL 146 face keys, face close-up, textured, hair
on, key name burned on per segment. 1,788 frames @ 24 fps (74.5 s),
480x640, 32 samples, Cycles on GPU, mutedrivers route (341 drivers
muted — proven on the local box). The render script gates itself: it
aborts before rendering if the first key does not evaluate to 1.0 at
its peak frame.

## Contents

| File | What it is |
|---|---|
| `colab_adri_face_keys.ipynb` | Colab notebook (free T4), 7 cells |
| `colab_adri_face_keys_resume301.ipynb` | Colab resume notebook (frames 301–1788 only), 7 cells — see RESUME-FROM-301.md |
| `kaggle_adri_face_keys_resume301.ipynb` | Kaggle resume notebook (frames 301–1788 only), 7 cells — built 2026-11-15 from `build_kaggle_resume301.py`, workdir `/kaggle/working/adrijob`; see RESUME-FROM-301.md |
| `lightning_adri_face_keys.ipynb` | Lightning AI notebook (T4/L4), 7 cells |
| `render_adri_face_keys_gpu.py` | GPU-adapted render script (Cycles GPU) |
| `encode_adri_face_keys_gpu.py` | GPU-adapted encode script (labelled mp4) |
| `keys.json` | The 146 ordered keys + 10 groups (identical to the source) |
| `adri_face_keys.blend.parta` … `.parti` | The blend, split in 9 parts (~40 MB each) |
| `split_blend.py` | The split script (reproducible; verifies by streaming SHA) |
| `split_manifest.json` | Part sizes + SHAs, source SHA/size |
| `build_notebooks.py` | The notebook builder (both notebooks are generated) |
| `validate_package.py` | The package validator (run it after any edit) |
| `MANIFEST.json` | Size + SHA of every file in this package |
| `free_h264_copies.py` + `h264_cleanup_log.json` | Disk cleanup used while building (see below) |

Source blend: `adri_face_keys.blend`, 355,696,902 B,
SHA-256 `1ce202fb85b3290ec6e163b2590ca182fdcb4a39bc9ddf37a1635a61cfcbedda`.
The 9 parts stream-hash back to exactly that SHA (verified by
`split_blend.py` and again by `validate_package.py`).

## Launch — Colab (free T4)

1. Open Colab, sign in as Mars FMMG, new notebook, runtime = **GPU (T4)**.
   If Colab refuses a free GPU ("cannot currently connect to a GPU due to
   usage limits"), **STOP — do not pick a paid runtime.** Report the exact
   message and wait for the quota to reset.
2. Upload `colab_adri_face_keys.ipynb` (or paste its cells).
3. Upload into the session: the 9 blend parts + `render_adri_face_keys_gpu.py`
   + `encode_adri_face_keys_gpu.py` + `keys.json`. Browser grants cap at
   ~80 MB a batch — grant **2 parts per batch (5 batches)**.
4. Run all cells in order. Cell 3 MUST print `ALL UPLOADS VERIFIED` —
   if it asserts a SHA/size mismatch, STOP and report; do not render.
5. Cell 4 renders 1,788 frames (Cycles GPU). Watch its output for
   **`GATE PASSED`** — the script aborts before rendering if the gate
   fails. The cell asserts 1,788 frames in `render_log.json` at the end.
6. Cell 5 encodes `adri_face_keys.mp4` (labelled) and ffprobes it.
7. **Download FIRST:** `adri_face_keys.mp4` + `timings.json` +
   `render_log.json`. Confirm the download landed. Then run cell 6
   (cleanup) — it deletes the private model copy from the GPU machine.
8. WATCH the mp4 end to end before it goes to Jay. Report: route used,
   real render time, frame count (must be 1,788), ffprobe output.

## Launch — Lightning AI Studios

Same steps, with `lightning_adri_face_keys.ipynb` and a Studio with a
**T4 (16 GB) or L4 (24 GB) GPU** (account `fmmgmars`, org Orion
Enterprises, workspace `platform.lightning.ai/orion-enterprises/my-studios`).
Workdir is `/teamspace/studios/this_studio/adrijob` (Colab uses
`/content/adrijob`). **Studios restart every 4 hours** — download the
mp4 + timings.json + render_log.json as soon as cell 5 finishes; do not
leave the Studio idle. If the Studio restarts mid-render, the frames on
disk are lost; re-run cell 4 from the start. If Studio creation is still
disabled (outage), do not work around it — wait.

## What to check first

1. **The gate** — cell 4's output must contain `GATE PASSED — first key
   evaluates to 1.0 at its peak frame`. If the gate fails, STOP: the
   drive route does not work on that machine; do not render.
2. **The first frames** — `frame_0001.png` (neutral lead-in) and
   `frame_0029.png` (first key at peak: brows group, first key). The
   face must be close-up, textured, hair on, clothes off, bright plain
   background. If frame 29 shows no visible change vs frame 1, STOP.
3. **The count** — cell 4 asserts 1,788 frames; cell 5 asserts 1,788
   PNGs before encoding. A short count means the render died mid-run.

## What changed vs the local script (and only this)

`render_adri_face_keys_gpu.py` differs from the fixed local
`render_adri_face_keys.py` in exactly three ways (verified by diff in
`validate_package.py`): env-var paths (`ADRI_WORKDIR`/`ADRI_BLEND`)
instead of `/home/hatch` paths; engine default `cycles` instead of
`eevee`; Cycles renders on the GPU (device `"GPU"` + first CUDA device
only) instead of hard-coded `"CPU"`. The key-cycle logic, gate, camera,
lights, and timings are untouched. `encode_adri_face_keys_gpu.py`
differs only in env-var paths and a font lookup (DejaVu → Liberation →
`fc-list` fallback, fails loudly if no font); the drawtext label logic
is untouched.

Two deliberate choices, copied from the proven packages (not invented):
- **Single-GPU fix** (from the Kimiko v151 Colab package): only the
  FIRST CUDA device is enabled. The tail GPU script enables all
  devices — the v151 run died exit 137 that way on Kaggle.
- **Cleanup is a real code cell.** The tail notebook's cleanup was a
  markdown cell containing `!rm` lines, so it could never run. Here
  cell 6 is code and actually deletes the model copy.

## What is NOT validated (needs a real GPU)

`validate_package.py` checks structure only. It does NOT prove:
- Blender finds a CUDA device on Colab T4 / Lightning L4
  (`nvidia-smi` + device enumeration in cell 1 is the first live check).
- The render completes (1,788 frames) or the gate passes on the GPU.
- ffmpeg + a usable font exist on the GPU image (the encode script
  fails loudly if no font is found).
- Render time per frame / total time — no estimate is claimed here.
- The mp4 downloads correctly (confirm the download before cleanup).

## Build notes

- The disk quota bit mid-build (EDQUOT, 47 GB "free" per df) while
  writing part d. Freed 539.4 MB by deleting 68 verified-regenerable
  `*_h264.mp4` working transcodes (kept source `vNNN.mp4` present in
  the same folder, same duration ±0.1 s and resolution — ffmpeg can
  remake them; 10 kept where the source was missing or differed).
  Log: `h264_cleanup_log.json`. No source data, CSVs, or originals
  were touched. The split then completed and verified.
- The split verifier streams the hash instead of writing a 356 MB
  reassembled copy to /tmp (tmpfs is 512 MB and cannot hold it).
- After ANY edit to a file in this package, re-run:
  `python3 validate_package.py --write-manifest && python3 validate_package.py`
  (the manifest must match the files on disk).
