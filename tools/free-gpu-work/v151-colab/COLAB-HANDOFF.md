# Kimiko v151 — Colab GPU render handoff (fast path) — v3an rebuild

## What is ready
The anus is REBUILT from real anatomy (Jay's correction 2026-11-05 ~23:07 — the old
spread morphs were hand-tooled and wrong). New blend:

- `~/workspace/models-do-top15/out/v151-kiriko-v3an.blend` (161,677,477 B)
- SHA256: `a4f959681a872eef7f3df8ae9860e20ae8a16db3b98adb9f0a0fd55948d9e84d`
- Cloth caches baked/embedded — the single .blend is self-contained.
- What changed vs the old v2jsc blend: real opening cut (22 faces deleted — the mesh
  was CLOSED before, the old "gape" was a dent); anal canal tube + rectal ampulla
  (4.0 cm canal, mucosa material, faces inward); IAS + EAS sphincter rings as real
  muscle geometry with REST/OPEN keys, driven by `anus_relax` keyed from the tracked
  hip sway (peak frame 63); pelvic bone-frame empties from her own mesh
  (sacrum/coccyx/ischia/pubic symphysis). Old spread mechanism RETIRED
  (7 keys zeroed, action renamed RETIRED_v151_SPREAD).
- Measured: tube rim 7.4 mm rest → 23.0 mm peak (f63) → 6.0 mm end; skin opening
  11.0 → 24.6 mm peak; all 6 Surface Deforms bound True. Peak frame is f63 (not
  f80 — the old spread peak). Full notes: `~/workspace/kimiko-v151-fix/ANATOMY-RESEARCH.md`
  and `BUILD-REPORT.md`. Spot frames viewed: `v3an_medium_spots/frame_0063.png`
  (peak, video framing) and `v3an_spot_frames/spot_f063_canal.png` (canal close-up —
  the close-up angle has flat grey backface triangles at the frame edges; the
  medium video framing does NOT show them).
- Honest limit: the skin opening is driven by post-cloth Lattices on the
  `anus_relax` signal (cloth eats live tissue expansion), not by the cloth sim
  itself. The 23 mm peak is the HIFU medical reference, not Kimiko's own anatomy.

## Package (this dir)
- `v151-kiriko-v3an.blend.part-00` … `part-15` — the blend split into
  10 MB parts (reassembly verified 2026-11-06: `cat part-* | sha256sum`
  = `a4f95968…`, matches the blend SHA above).
- `SHA256.txt` — SHA256 of the whole blend + every part.
- `v2jsc-old/` — the previous v2jsc blend's 16 parts (kept, do NOT upload).
- `../render_lowmem_gpu_v2_back.py` — Colab render script (back hips-focus
  camera, 540x960, all frames, `--surgery none`).

## Colab steps (browser task)
1. Upload the 16 v3an part files + `render_lowmem_gpu_v2_back.py` to the
   Colab session (or a Drive folder the notebook reads). Do NOT upload the
   v2jsc-old parts.
2. Reassemble + verify:
   `cat v151-kiriko-v3an.blend.part-* > v151-kiriko-v3an.blend`
   `sha256sum v151-kiriko-v3an.blend`
   (must equal `a4f959681a872eef7f3df8ae9860e20ae8a16db3b98adb9f0a0fd55948d9e84d`)
3. Smoke test — 1 frame first (frame 63, the anatomy peak):
   `blender -b v151-kiriko-v3an.blend --python render_lowmem_gpu_v2_back.py -- --object "Kiriko Mesh" --outdir frames --frames 63 --surgery none --resx 540 --resy 960 --samples 32 --denoise --log render_log.json`
   View `frames/f0063.png` before the full run — the cleft must be open with
   the canal ring visible; if it renders closed or broken, STOP and report.
4. Full run (frames 1–160, ~70 min on GPU at the Adri 143 rate):
   same command with `--frames 1,2,3,...,160` (or omit --frames —
   the script defaults to every scene frame, 1–160).
   Chunk it if the session is flaky (e.g. 1–40, 41–80, 81–120, 121–160).
5. Download the frames, then encode (30 fps, 540x960):
   `ffmpeg -framerate 30 -i frames/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 v151-kiriko-v2-back.mp4`
   `ffprobe v151-kiriko-v2-back.mp4` (expect 160 frames, 30 fps, 5.33 s).
   Confirm the download landed on this machine BEFORE any Colab cleanup.
6. WATCH the mp4 before it goes to Jay. Then kill the local fallback
   render (below) if it is still running.

## Local fallback render (running)
A chunked local render of the same v3an blend/view is running in the
background (Blender pid 4119, `~/workspace/kimiko-v151-fix/run_chunks_back.sh`).
Frames land in `~/workspace/kimiko-v151-fix/v2_final_frames/` (frame_%04d.png),
log at `~/workspace/kimiko-v151-fix/v151-render.log`.
ETA ~6–7 h at ~150 s/frame (4 cores). It resumes by frame existence.
Kill it when the Colab video is in hand:
`pkill -f run_chunks_back.sh` then kill the Blender pid by number
(do NOT pkill by blend name — it matches your own shell). Then release
BLENDER-LOCK by removing the `anus-rebuild.probe` marker + the lock dir
if empty. Do NOT kill the Pond waiter (pid 14778) — the Pond coordinator
owns it.
