# Kaggle Job — Kimiko v151 back view (v3an anus-rebuild blend): exact browser steps for the parent

Job: Kimiko v151 fix, BACK hips-focus view, frames 1–160 (5.33 s),
540x960, Cycles GPU, 32 samples, denoise, 30 fps → v151-kiriko-v2-back.mp4.
Why Kaggle now: Colab's free GPU quota is BLOCKED on this account
tonight ("You cannot currently connect to a GPU due to usage limits").
Kaggle is next — Jay approved Kaggle first (2026-11-05). The local CPU
fallback render is still running (Blender pid 4119) — do NOT touch it;
kill it only after the Kaggle video is downloaded and watched.

The blend is the v3an ANUS REBUILD (Jay's correction 2026-11-05 ~23:07
— the old spread morphs were hand-tooled and wrong): real opening cut
(22 faces deleted), anal canal tube + rectal ampulla (4.0 cm canal),
IAS + EAS sphincter rings driven by `anus_relax` keyed from the
tracked hip sway (peak frame 63), pelvic bone-frame empties
(sacrum/coccyx/ischia/pubic symphysis). Old spread RETIRED (7 keys
zeroed). Measured: tube rim 7.4 mm rest → 23.0 mm peak (f63) → 6.0 mm
end; skin opening 11.0 → 24.6 mm peak; all 6 Surface Deforms bound
True. Full notes: `~/workspace/kimiko-v151-fix/ANATOMY-RESEARCH.md`
and `BUILD-REPORT.md`. Spot frame viewed (medium video framing):
`~/workspace/kimiko-v151-fix/v3an_medium_spots/frame_0063.png`.

## Files to upload (all in ~/workspace/free-gpu-work/ — NO single blend)

The browser task CANNOT accept the 161 MB blend as a single granted
file, so the blend goes up as the 16×10 MB part files that already
exist in `v151-colab/`. The notebook's cell 2 reassembles them into
`job.blend` and verifies the SHA before anything renders.

| File (local path) | Upload as | Size | SHA-256 (verify after upload) |
|---|---|---|---|
| `~/workspace/free-gpu-work/v151-colab/v151-kiriko-v3an.blend.part-00` … `part-15` (16 files) | same names, into `/kaggle/working/` | 10,485,760 B each (part-15: 4,391,077 B); reassembled 161,677,477 B | reassembled SHA-256 `a4f959681a872eef7f3df8ae9860e20ae8a16db3b98adb9f0a0fd55948d9e84d` (verified on this machine by `cat part-* \| sha256sum`) |
| `~/workspace/free-gpu-work/render_lowmem_gpu_v2_back.py` | `render_lowmem_gpu_v2_back.py` | 10,937 B | `a065bd32d2e27c4c1ff06909c993bf5b71e233817e5fc118048f4a34e22784ca` |
| `~/workspace/free-gpu-work/assemble_video.py` | `assemble_video.py` | 1,365 B | `b62242b144dc01448f2b4037b05df17e7cc57c08b7900bcd2b0e222a08b205bf` |
| `~/workspace/free-gpu-work/kaggle_v151_back.ipynb` | the notebook itself | 12,475 B | — (check name only) |

Notebook validated 2026-11-06: JSON parses (nbformat 4), reassembly
cell 2 in place (parts glob + SHA stop), frame list still exactly
1–160, render script `python3 -m py_compile` clean. The render
script is the PROVEN v2 back script (same one written for the v2jsc
blend) — do NOT edit it; if it needs a change, report back instead.

## Steps (browser task, Jay's sign-in via secure flow — never a password in chat)

1. Sign in to Kaggle with Google as **Mars FMMG** (the verified
   account). If Kaggle asks for phone verification to unlock the GPU,
   that is Kaggle's own step and Jay's to do — pause here and say so
   plainly if it appears.
2. New Notebook → Settings → Accelerator **GPU T4**, Internet **ON**
   (the Blender download needs internet), visibility **Private**.
   Double-check Private before uploading anything.
3. Upload the notebook file `kaggle_v151_back.ipynb` (or paste its
   cells into a new notebook — same thing). Upload the 16 blend part
   files `v151-kiriko-v3an.blend.part-00` … `part-15`,
   `render_lowmem_gpu_v2_back.py`, `assemble_video.py` via the Files
   panel into `/kaggle/working/`. Do NOT upload the single 161 MB
   blend — the browser cannot grant it as one file. Do NOT upload the
   `v151-colab/v2jsc-old/` parts (old blend). Cell 2 of the notebook
   reassembles the parts into `job.blend` (`cat` in order) and
   verifies size 161,677,477 + SHA-256 `a4f95968…` before anything
   renders.
4. Run cells top to bottom, in order. Do not skip cell 1.
   - Cell 1 must show an NVIDIA GPU in `nvidia-smi` (expect Tesla
     T4). If it shows no GPU, STOP — do not run the render as a GPU
     job.
   - Cell 2 reassembles the 16 part files into `job.blend` and
     prints `REASSEMBLY OK — job.blend verified`. It must show 16
     parts found. If it shows `STOP — REASSEMBLY SHA OR SIZE
     MISMATCH` (or fewer than 16 parts), STOP — re-upload the
     parts, do not render.
   - Cell 3 installs Blender 5.2.0 (~2–4 min first run).
   - Cell 4 must show `job.blend` present with size 161,677,477 and
     `SIZE+SHA MATCH`. If it shows NOT FOUND or MISMATCH, stop and
     re-upload. It also prints `MESH_OBJECTS:` (must contain
     `Kiriko Mesh`) and `FRAME_RANGE:` (must be `1 160`). If
     `Kiriko Mesh` is absent, STOP and report the object list.
   - Cell 5 is the SMOKE TEST: renders frame 63 only (the anatomy
     peak). `device_used` MUST read `GPU:CUDA` (or `GPU:OPTIX`). If
     it reads `CPU`, the render is NOT a GPU render: report that
     honestly, do not claim the speedup. STOP AFTER CELL 5 and VIEW
     `frames/f0063.png`: the cleft must be open with the canal ring
     visible and the skin textured. If it renders closed, broken, or
     magenta/untextured, STOP and report — do not run the full
     160 frames. (Magenta skin = the blend's textures are external
     and missing on Kaggle; the fix needs the textures dir — see
     "If the smoke frame is magenta" below — and the render script
     has no relink step, so report back rather than editing it.)
   - Cell 6 renders frames 1–160 (explicit list), back hips-focus
     camera, `--surgery none`, 540x960, 32 samples, denoise. Watch
     `RENDERED f#### SECONDS x.x` lines. At the end it prints
     `GPU_RENDER_LOG` — `device_used` MUST read `GPU:CUDA` (or
     `GPU:OPTIX`). Expect ~70 min at the Adri 143 GPU rate.
   - Cell 7 assembles `v151-kiriko-v2-back.mp4` at 30 fps and prints
     ffprobe output. Expect 160 frames, 540x960, 30 fps, ~5.33 s,
     H.264.
   - Cell 8 is CLEANUP — run ONLY after downloading.
5. Download `v151-kiriko-v2-back.mp4` + `render_log.json` +
   `render_log_smoke.json` from `/kaggle/working/` to this machine,
   into `~/workspace/kimiko-v151-fix/` as `v151-kiriko-v2-back.mp4`
   (+ `v151_render_log.json` + `v151_render_log_smoke.json`). Do NOT
   overwrite the local fallback frames in `v2_final_frames/`.
   Confirm the download landed on this machine BEFORE any cleanup.
6. Run cell 8 (cleanup). Verify the deletion line prints and
   `job.blend` is gone from `/kaggle/working/`. Report the deletion.
7. Verify on this machine before calling it done:
   `ffprobe v151-kiriko-v2-back.mp4` (160 frames, 540x960, 30 fps,
   ~5.33 s). The parent WATCHES the whole mp4 before it goes to Jay
   (WATCH-BEFORE-SEND rule) — never send a clip on ffprobe alone.

## After the video is in hand (parent only)

Kill the local fallback render (Blender pid 4119,
`~/workspace/kimiko-v151-fix/run_chunks_back.sh`):
`pkill -f run_chunks_back.sh` then kill the Blender pid BY NUMBER
(do NOT pkill by blend name — it matches your own shell). Then
release BLENDER-LOCK by removing the `anus-rebuild.probe` marker +
the lock dir if empty. Do NOT kill the Pond waiter (pid 14778) —
the Pond coordinator owns it.

## Timing (report real numbers, never a claimed speedup)

- Record: wall time of cell 6, `total_seconds` +
  `seconds_per_frame` from render_log.json, and the local CPU
  comparison (local fallback runs ~150 s/frame at 540x960 32 samples
  on 4 cores). Report the measured ratio only after a real GPU run
  — do NOT claim 70x or any number before that.

## If Kaggle queues or fails

- Fall back to Colab with the v151-colab package (same blend, same
  render script — see `~/workspace/free-gpu-work/v151-colab/COLAB-HANDOFF.md`
  for the exact Colab steps), but ONLY after Colab's GPU quota
  resets — it is blocked tonight. Download BEFORE the Colab session
  ends; idle ~90 min kills it.
- If both are out, next is Lightning AI (needs Jay's phone verify in
  the browser). See GPU-SOURCES.md — do NOT use Modal (payment
  method required), Paperspace (privacy unverified), SheepIt or farm
  trials (need Jay's per-file OK).

## If the smoke frame is magenta (textures external)

- The blend is believed self-contained (161 MB ≈ original 28.5 MB
  blend + packed textures + embedded cloth caches; the rebuild agent's
  Colab package shipped blend-only), but this was NOT proven by a
  GPU run — the smoke test is the proof. If f63 shows magenta or
  untextured skin, STOP: the blend references external textures.
  The textures live at
  `~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures`
  (79 files, 169 MB). Uploading them needs a relink step the proven
  render script does not have — report back with the smoke frame
  attached; do NOT silently edit the script.

## Known honest limits (carry into the report to Jay)

- Spread is AUTHORED (Jay's direction) via `anus_relax` driven by
  the tracked sway rhythm; the 23 mm peak is the HIFU medical
  reference, not Kimiko's own anatomy.
- The skin opening is driven by post-cloth Lattices on `anus_relax`
  (cloth eats live tissue expansion), not by the cloth sim itself.
- Medium video framing: the extreme close-up angle has flat grey
  backface triangles at the frame edges; the medium framing does
  NOT show them.
- No phone prop; fingers open (not keyed). Known v2 limits.
