# Qhala lane — PAUSED (Jay's order, 2026-11-05 18:34 CST)

Qhala is PARKED — save her for later. Order now: Adri first, then
Kiriko, then Qhala. No new Qhala work until Jay says so.

## State at pause (2026-11-06 01:13:41 UTC)

- **Clip 1 (video 153) — ALL FRAMES RENDERED, not yet encoded.**
  Last finished chunk: **1801–1917** (chunk 10 of 10), done
  01:13:41 UTC rc=0, driver exited rc=0 with ALL_CHUNKS_DONE.
  The running Blender (PID 6744) was NOT killed — it finished the
  chunk on its own.
- **Frames on disk: 1917 / 1917, zero gaps** (frames 1–1917, verified
  by number after the driver exited).
  Directory: `~/workspace/models-do-top15/qhala-lane/v153_frames/`
  (480×640 PNG, Cycles 32 samples, denoised, bright plain background).
- **MP4 NOT encoded** — encoding is new Qhala work and was explicitly
  not done at pause time. No video file exists yet for clip 153.
- **Retarget v2 blend:** `~/workspace/models-do-top15/qhala-lane/v153_qhala.blend`
  (1917/1917 frames keyed; edge-gate fix for floating feet applied,
  test stills 1/300/858/1400/1917 all passed — see STATUS-QHALA.md).
- **Blender lock: RELEASED** — `~/workspace/BLENDER-LOCK` removed
  (claim files + rmdir) and verified gone 01:13:51 UTC. No Blender
  running. The slot is free for Adri / Kiriko.

## Exact resume steps (when Jay un-parks Qhala)

1. Claim the lock (`mkdir ~/workspace/BLENDER-LOCK` + owner files)
   when the slot is free — one Blender at a time, as always.
2. Encode clip 153 to mp4 from the rendered frames (native 480×640,
   30 fps — do NOT upscale):
   `ffmpeg -framerate 30 -i v153_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 v153.mp4`
   in `~/workspace/models-do-top15/qhala-lane/`.
3. VIEW the whole video before claiming the clip; check full-body
   framing (feet + headroom), natural dance/posing, pout moment at
   frame 858, no T-pose, feet planted (edge-gate fix).
4. Update `STATUS-QHALA.md` (clip 1 done: exact path, frame range,
   what was checked) and deliver clip 1 to the coordinator.
5. Then, in order, retarget + render the remaining picks with the
   same scripts (`retarget_qhala.py`, `render_seq_qhala.py`,
   `render_153_chunks.sh` pattern; `csv_prefix` "v" for 331/367
   folders using vpose.csv naming):
   052 (2154f, dance), 331 (321f, walk/turn), 160 (254f, talking +
   sway), 367 (578f, face-strong). Reserves if a pick blocks:
   372, 256, 161.
6. Staged only, nothing landed, nothing pushed.
