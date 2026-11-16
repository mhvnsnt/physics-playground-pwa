# Adri video 143 face-test video — STATUS, NOT a finished video (2026-11-04)

**No mp4 exists yet. Do not present this file as the video, and do not claim
`adri_face_test.mp4` is done.** This note records the attempt, the fix found,
and the blocker, so the next run does not repeat the failure.

## What was attempted (this job)

- Source: `adri_face.blend` (252 MB, frames 1–457 applied, mapped 51/51),
  timeline `../face_timeline.json` (457 frames, 30 fps, 15.2333 s).
- Plan: every 3rd scene frame (153 frames, 384 px, Cycles CPU, 24 samples,
  denoise, bright white world + sun) via `../render_lowmem.py`, assembled at
  24 fps to `adri_face_test.mp4`, one Blender job at a time.

## First failure — EGL abort (diagnosed, fixed)

- The queued render (script `render_video.sh`, log `render_video.log`) aborted
  before any frame with exit 134:
  `Couldn't open libEGL.so.1: libEGL.so.1: cannot open shared object file`.
  This is the post-restart system libEGL wipe: the system has
  `libEGL_mesa.so.0` but no `libEGL.so.1` symlink.
- Fix applied and proven to get past the abort: a local symlink
  `~/workspace/video-mocap/lib/egl/libEGL.so.1 -> /lib/x86_64-linux-gnu/libEGL_mesa.so.0`,
  run with `LD_LIBRARY_PATH=~/workspace/video-mocap/lib/egl`.
  With it, Blender loads the blend and enters the render script with NO EGL
  abort. (No GREASEPENCIL objects exist in this blend — that earlier trigger
  does not apply here; the blend's meshes are `Adri Mesh`, clothing, hair,
  `Eyelashes`, etc., armatures `Adri Rig`, `Hair 1 Rig`, `Hair 2 Rig`.)
- The EGL fix must be used by every future render run on this VM until the
  system libEGL is restored. The symlink lives in `video-mocap/lib/egl/`.

## Second blocker — memory thrash, render not completable in this window

- Test frame 368 (jaw-open) with the EGL fix ran 13+ minutes wall clock with
  only ~28 s CPU time and never printed HEAD_POS — i.e. it never reached the
  render loop. It was stuck in script setup (mesh stripping + downscaling
  packed images >1024) while the VM had ~400 MB free RAM, load ~25–38, and a
  competing sibling Blender job running (Qhala proof drive, ~700–900 MB).
- The test was killed cleanly (no frames produced, nothing half-written).
  `egl_test/` is empty. `render_video.sh`'s earlier ffmpeg step correctly
  produced nothing (no frames to assemble) — that is not a separate failure.
- Conclusion: a 153-frame video cannot be rendered on this VM in the current
  loaded state at any honest pace. Do NOT re-run the full render until either:
  (a) a real quiet window (no competing Blender job, >2 GB free RAM), with the
  EGL symlink in LD_LIBRARY_PATH, rendering in small resume-safe batches via
  `render_video.sh` (it renders only missing every-3rd frames); or
  (b) the free-GPU route — Kaggle (verified free tier, T4) — which needs Jay's
  separate OK before any private blend is uploaded (per the standing rule:
  no private files uploaded on the test; a real job needs his OK first).

## Still true, unchanged

- Stills verified: `test2/f0001.png` (neutral), `test2/f0368.png` (jaw-open).
- Tongue: NO tongue channel in the timeline — any future video will have a
  still tongue. State that on the video note; never fake tongue motion.
- Sampling plan for the video, when rendered: every 3rd scene frame
  (1, 4, …, 457 = 153 frames), assembled at 24 fps (~6.4 s). Verify frames
  1 (neutral), 139 (glance region), 368 (jaw-open), 442/445 (pucker region,
  sustained 430–456) before claiming it done.
- Kiriko and Qhala videos remain owed after Adri (Kiriko test stills + sign
  check first, then Qhala test stills, then their videos). Not rendered here.

## Correction / live attempt (added same night)

- A sibling v2 render job (`render_video_v2.sh`, script
  `../render_lowmem_egl.py`) is already running and waiting for competing
  Blenders to clear (log `render_video_v2.log`, check 43/60 at last look).
  It uses `LD_LIBRARY_PATH=video-mocap/lib` — and that directory already
  contains a real `libEGL.so.1` (72 KB, dated Nov 3), i.e. the EGL fix did not
  need my new symlink; my first queued run failed because `render_video.sh`
  set no LD_LIBRARY_PATH at all. My symlink in `video-mocap/lib/egl/` is a
  backup, not the primary fix.
- My stalled test frame was killed partly to unblock that v2 wait. Do NOT
  start a third render while v2 is live — one Blender at a time. If v2
  delivers `adri_face_test.mp4`, verify it (ffprobe + jaw/pucker/glance
  frames) and replace this status file with the real video note
  (`adri_face_test_NOTE.md`); if v2 also fails, its log is the next evidence.
