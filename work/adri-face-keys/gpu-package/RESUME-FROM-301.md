# Adri face-keys — resume from frame 301 (written 2026-11-11 ~19:35 CST)

## Where things stand
- Run ended incomplete 2026-11-11 07:00–09:11 CST. Colab T4 died after ~2h16m,
  then refused a free GPU. Frames 1–300 are safe + verified on local disk
  (`~/workspace/adri-face-keys/frames/`, 300 PNGs, CRC clean).
  Frames 301–405 rendered but never downloaded — lost. 1,488 frames owed.
- Checkpoint: `~/workspace/adri-face-keys/checkpoint-progress.json`
  (frames_downloaded 300, last_verified_downloaded_frame 300).

## What is fixed already (this run)
- `gpu-package/render_adri_face_keys_gpu.py` now takes an optional 5th arg
  `start_frame` (default 1 — a fresh run is unchanged). Pass `301` and it
  keyframes all 146 keys as before but renders only frames 301–1788;
  Blender writes files by frame number, so `frame_0301.png` lands in the
  right slot. `render_log.json` now records `start_frame`.
- Verified 2026-11-11: `py_compile` OK, `validate_package.py` PASSED
  (notebooks OK, GPU scripts OK, split OK, manifest OK — MANIFEST.json
  size + SHA updated for the edited script). The diff guard passed:
  key-cycle / camera / light logic untouched.

## Resume notebook — ready, no cell edits needed
`gpu-package/colab_adri_face_keys_resume301.ipynb` (built 2026-11-13 ~03:00 UTC from the
fresh-run notebook): cell 4 already passes `301` and asserts 1,488 new frames with
`start_frame == 301`; cell 5 already checks frames 1–300 are uploaded before it encodes
the full 1,788. Upload this notebook instead of hand-editing the fresh-run one.
Verified: valid nbformat 4, 7 cells, render/encode/intro checks pass. MANIFEST.json
re-generated after adding it (see `validate_package.py --write-manifest`).

## What still needs doing at launch (notebook cells, not done here)
The fresh-run notebook still assumes a fresh 1–1788 run. Use the resume notebook above
instead — do NOT run the fresh notebook's cell 4 as-is. If you ever hand-edit instead:
1. Cell 4 (render): change the Blender command to end
   `... -- mutedrivers cycles 12 32 301`.
2. Cell 4 asserts: change `frames_rendered == 1788` to `== 1488` and
   `len(frames) == 1788` to `== 1488` (only frames 301–1788 render on
   the GPU machine). The "RENDER COMPLETE" print should say 1488 new.
3. Cell 5 (encode): the 300 local frames are NOT on the GPU machine.
   Before encoding, upload `frames/frame_0001.png` … `frame_0300.png`
   from local disk into the session's `frames/` folder, THEN run the
   encode cell (its 1788-frame assert is correct only once the 300
   are back in place). Alternative: download frames 301–1788 and
   encode the mp4 locally with `encode_adri_face_keys_gpu.py`.
4. Download in batches as they land (checkpoint rule): the 301–405
   loss happened because frames sat on the runtime disk. Download
   every ~300 frames and verify the count before continuing.

## Routes (Jay's call — asked 2026-11-11 15:17 UTC, unanswered; asked again Thu 2026-11-12, unanswered)
- Colab again: Thu 2026-11-12 was the Colab day; if it refuses a free GPU again, STOP, no paid tier.
- Wait for Kaggle, quota resets Fri–Sat Nov 13–14, 2026 (Nov 10 probe: reset in 4 days; exact day uncertain — say Fri–Sat, never a single day).
- Modal needs Jay's card tap first — not set up.

## Kaggle resume notebook — READY 2026-11-15 ~12:05 EST
- `gpu-package/kaggle_adri_face_keys_resume301.ipynb` (7 cells, built
  from `build_kaggle_resume301.py`, NOT by copying the Colab resume
  notebook — that file's read did not pass a safety check on
  2026-11-15, so the Kaggle version was built another way from
  `build_notebooks.py`'s shapes + this doc's resume rules).
- Checked the same way `validate_package.py` checks notebooks:
  nbformat 4, md + 6 code, unique ids, code compiles, names defined
  before use, blend SHA/size, 1788 total / 1488 new / start 301,
  workdir `/kaggle/working/adrijob`, no `/home/hatch`, no Colab or
  Lightning paths. Package manifest regenerated; `validate_package.py`
  PASSED after adding it.
- Kaggle quota re-checked 2026-11-15 ~09:54 EST: 18h 51m of 30h left
  (also written in the notebook's intro — re-check Quotas at launch).
  Launch: GPU accelerator (T4) + Internet ON, upload the 9 parts +
  scripts + keys.json, run cells in order, do NOT upload frames 1–300
  before the render cell, download new frames in batches ~300.
