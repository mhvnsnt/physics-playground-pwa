# Kaggle Job 1 FIX — Adri 143 face video: exact browser steps for the parent

Job: Adri video 143 face video, first free-GPU render. Jay approved it
2026-11-05 ~09:48 (tapped option) + expanded to Colab and ~10 other
free GPU sources. Kaggle first — already verified (Google sign-in as
Mars FMMG, 2x Tesla T4, ~17 h weekly quota left at test time).

## What broke, and what this fix is

Browser task 3a198c48 (3h23m, 9 attempts): every run of the original
`render_lowmem_gpu.py` (v1) died exit 137 (SIGKILL) ~60 s after
starting, right after the rig driver warnings, before any frame
rendered. No RENDERED line, no GPU_RENDER_LOG, no device_used ever.
Ruled out: OptiX, denoiser, session age. But a plain single-frame
CUDA render of the same job.blend with the scene's DEFAULT camera
completed in 23.12 s (591,808-byte PNG) — so the blend, the scene and
CUDA all work. Remaining suspects: the script's scene surgery and/or
the close-up camera "C".

**The fix is a new script, not a new job.** v1 was never modified.

## Files

| File (local path) | Upload as | SHA-256 |
|---|---|---|
| `~/workspace/free-gpu-work/render_lowmem_gpu_v2.py` | `render_lowmem_gpu_v2.py` (NEW file — do NOT overwrite v1) | `67b18e9be8d455e08f5bc0390929b46eca914df3759deefcf92beeeb835d6ff0` |
| `~/workspace/free-gpu-work/render_lowmem_gpu.py` | — (v1, already on Kaggle, leave alone) | `e6747905253683957162a4b5a157c2587c3803a33b63a3ebef14b682d59e7800` |

v2 = v1 with the surgery broken into toggleable flags + a `MEM` memory
print after every stage, so even a killed run leaves a trace of WHERE
memory spiked. All v1 arguments are unchanged; defaults reproduce v1
exactly (full surgery, 153 frames every 3rd of 457, 384x384, Cycles
GPU, 24 samples, denoise, 24 fps). It writes the same GPU_RENDER_LOG
JSON plus `"surgery"` and `"camera"` fields.

Leading hypothesis (for awareness, NOT a conclusion — the bisect
proves it): locally the script was seen stuck 13+ min in setup doing
mesh stripping + image downscale. Prime suspect is `img.scale()`:
scaling forces each packed image into a float pixel buffer (a
4096x4096 RGBA float image is ~256 MB). Second suspect is the
object-removal loop (each removal forces a depsgraph rebuild that
re-evaluates the rig's drivers).

## Steps (browser task, Jay's sign-in via secure flow — never a password in chat)

### 0. Reuse the existing notebook
- Notebook: https://www.kaggle.com/code/marsfmmg/notebookb1fc29c2b6/edit
  — Private, GPU T4 x2, Internet ON. Sign in as Mars FMMG.
- **FIRST: delete diagnostic cells 3f, 3g, 3h, 3i** (still in the
  notebook from the failed run). Do NOT commit with them in.
- Session is off and /kaggle/working was wiped. The Private dataset
  "adri143 job files private" still holds all 28 files (26 blend
  parts + 2 scripts).

### 1. Restore the working files
- Re-run cells 1–3 in order: GPU check (nvidia-smi must show T4),
  Blender 5.2.0 install (~27 s), reassembly cell (26 parts →
  job.blend; verify size 263,610,451 and SHA-256
  `e1ca3c6fa5f542dd5979bc639334b40cb9679e8cc16e40f6dd3fa57e67046f11`).
- Upload `render_lowmem_gpu_v2.py` via the Files panel into
  /kaggle/working/ as a NEW file. Do not overwrite v1.

### 2. Bisect — single-frame tests, INTERACTIVE, in order
Base command (edit the render cell per test; use a fresh outdir + log
per test so each test's evidence survives):

```
/kaggle/working/blender-5.2.0-linux-x64/blender -b /kaggle/working/job.blend \
  --python /kaggle/working/render_lowmem_gpu_v2.py -- \
  --object "Adri Mesh" --outdir /kaggle/working/frames_tN --front=-Y \
  --res 384 --samples 24 --denoise --log /kaggle/working/render_log_tN.json \
  --frames 1 <BISECT FLAGS>
```

| Test | Variant | Flags | If it RENDERS | If it DIES (exit 137, no RENDERED) |
|---|---|---|---|---|
| T1 | (a) no surgery | `--surgery none` | Surgery is the killer → go T2 | Copy the last 10 MEM lines. Camera C or probe is the suspect. The plain default-camera test already lives (23.12 s) → **STOP. Report camera C as the killer with the MEM evidence. Do NOT proceed to the full run, do NOT silently switch cameras** — the framing choice goes to Jay. |
| T2 | (c) surgery minus mesh/light removal | `--surgery full --skip-mesh-removal` | Mesh/light removal implicated → go T4 | Killer is in {img.scale, SUBSURF, world/sun} → go T3 |
| T3 | (e) img.scale isolation | `--surgery full --skip-mesh-removal --skip-img-scale` | **img.scale is the killer, proven.** Winning config = T3's flags. | Killer is SUBSURF / world / GPENCIL. Next: `--surgery full --skip-mesh-removal --skip-img-scale --skip-subsurf --frames 1`. If THAT renders → SUBSURF removal is the killer. If it dies → STOP and report (world/sun or GPENCIL — nearly impossible; needs the parent). |
| T4 | (b) surgery minus SUBSURF removal | `--surgery full --skip-subsurf` | Run only when T2 rendered. If T4 renders → the killer is the mesh-removal + SUBSURF-removal COMBINATION (each alone lives, both together die). Winning config = T4's flags (keeps mesh removal = biggest memory saving). | If T4 dies while T2 lived → mesh/light removal alone is the killer. Winning config = T2's flags. |
| T5 | (d) full surgery (v1 parity) | `--surgery full` | Run ONCE at the end, only if a lighter variant won — confirms v1 itself dies on a single frame (reproduces the original failure). If it unexpectedly RENDERS, report that too (original deaths were session state, not the script). | Expected: dies, as v1 did 9 times. |

A test counts as RENDERED only if the cell prints `RENDERED 1` AND
`f0001.png` exists AND `render_log_tN.json` says
`device_used: "GPU:CUDA"` (or `GPU:OPTIX`). If it says `CPU`, the
test did NOT prove a GPU render — report that honestly.
For every test, copy the last 10 `MEM ...` lines into the report —
they show exactly where memory spiked before a kill.

### 3. Full run — ONLY after a single frame renders with v2
- Set the render cell to the WINNING flags from the bisect, and
  REMOVE `--frames` (full job: every 3rd of 457 = 153 frames),
  outdir `/kaggle/working/frames`, log `/kaggle/working/render_log.json`.
  Same res 384, samples 24, denoise, front -Y.
- **Commit it as an unattended backend run (Version 2)** — Kaggle
  "Save & Run All" as a commit. **Do NOT run the full 153 frames
  interactively**: interactive sessions die in 5–12 min and the full
  render needs ~55–60 min at ~23 s/frame. Wait for the commit to
  finish; do NOT cancel it (Version 1 was canceled after 61.7 s —
  that is how the v1 backend attempt ended).
- If Kaggle asks for phone verification to unlock the GPU, that is
  Kaggle's own step and Jay's to do — pause here and say so plainly.

### 4. Verify + download + cleanup (same gates as job 1)
- `render_log.json` must say `device_used: "GPU:CUDA"` (or
  `GPU:OPTIX`). If it says `CPU`, the render is NOT a GPU render:
  report that honestly, do not claim the speedup.
- Assemble `render.mp4` at 24 fps (~6.4 s, expect 153 frames,
  384x384, H.264) with the assemble cell.
- **Download `render.mp4` + `render_log.json` BEFORE cleanup** to
  this machine, into `~/workspace/video-mocap/video143/animation/adri/`
  as `adri_face_test.mp4` + `adri_face_test_render_log.json`.
- Run the cleanup cell. Verify the deletion line prints and
  `job.blend` is gone from `/kaggle/working/`. Report the deletion.
- Verify on this machine before calling it done: `ffprobe
  adri_face_test.mp4` (153 frames, 384x384, ~6.4 s) and VIEW frames
  f0001 (neutral), f0368 (jaw-open), f0442/f0445 (pucker), f0139
  (glance). Tongue stays still — no tongue channel; never fake it.

## Timing (report real numbers, never a claimed speedup)
- Record: wall time of the full backend run, `total_seconds` +
  `seconds_per_frame` from render_log.json, and the local CPU
  comparison (local single frame never completed in-window; Qhala
  lane runs ~33 s/frame at 480x640 32 samples on local CPU). Report
  the measured ratio only after a real GPU run — do NOT claim 70x
  or any number before that.

## Report back
- Which bisect test won (with the MEM evidence), the full-run wall
  time + seconds_per_frame, device_used, whether the download and
  cleanup succeeded, and any step that needed the user.
- Do not buy anything, do not change any account settings, do not
  upload anything except the granted files.

## If Kaggle queues or fails
- Fall back to Colab with the same v2 script (same flags, /content
  paths). Download BEFORE the Colab session ends; idle ~90 min
  kills it. Next after that is Lightning AI, then Saturn Cloud —
  see GPU-SOURCES.md. Do NOT use Modal (payment method required),
  Paperspace (privacy unverified), SheepIt or farm trials (need
  Jay's per-file OK).

## What is queued after this job (do not start until job 1 is verified)
2. Qhala back view — `kaggle_qhala_back.ipynb`, job.blend =
   v153_qhala.blend (149,908,741 B, SHA-256
   `d69290a17a982d8211e29ba5d4eeb501868bd494adaf55a78d0dbba306703872`),
   frames 1561–1800, 480x640, 32 samples, 30 fps.
3. Kiriko sign check — `kaggle_kiriko_signcheck.ipynb`, job.blend =
   kiriko_face.blend (28,604,725 B, SHA-256
   `e5aef8cbad65cf5b23e4c25d2c06330be4f85178b03671d7b415f1defe737763`),
   4 stills only (frames 1, 368, 443, 140). VIEW the stills before
   anything else: jaw MUST open at 368, lips MUST pucker at 443,
   eyes the right way at 140.
4. Kiriko full 143 — `kaggle_kiriko143.ipynb`, ONLY after the sign
   check passes.
