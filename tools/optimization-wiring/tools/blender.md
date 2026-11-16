# Blender 5.2.0 LTS

- What it does: all model work, rigging, motion, and proof renders (Cycles).
- Licence/cost: free, open-source (GPL). No purchase.
- Measured on this VM: `Blender 5.2.0 LTS`, folder `~/workspace/blender/` = 1.9 GB.
- Bottleneck it had: headless Cycles aborted at start after a VM restart
  (exit 134, `libEGL.so.1` missing) and OOM-killed parallel jobs.
- Wiring in this pass: `scripts/render_chunk.py` (Cycles CPU, grease-pencil
  objects hidden in memory only, denoising on, bounded 25-min chunks,
  resume-safe by frame-existence check) + `scripts/blender_queue.sh`
  (flock lock, one Blender at a time, 60-min wait then abort, never
  parallel). Caller must put a `libEGL.so.1` symlink (to the system
  `libEGL_mesa`) on LD_LIBRARY_PATH — the system HAS libEGL_mesa.so.0
  but no libEGL.so.1 file.
- Run: `blender_queue.sh <lock> <log> blender -b <blend> --python
  render_chunk.py -- --outdir <dir> --frames 1,4,7 --samples 32`
- Before/after: before = one long render, killed by restart/OOM, all frames
  lost; after = chunked resume, each chunk verified before the next starts.
  (Full-render timing not re-measured here — the queue and chunk scripts
  are tested; a timed render is the next measurement, on GPU when Jay
  approves a private-file upload.)
