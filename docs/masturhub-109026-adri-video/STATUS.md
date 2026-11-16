# Phase 3 status — Adri does MasturHub 109026 (full length, Toybox prop)

## Tasks 1+2: DONE and verified (2026-11-05)
- `object_track.csv`: 2466/2781 frames visible (88.7%); segment C 2379/2626.
- `object_track_summary.json`: 20 stroke bursts; deepest hold f1946
  (tip–mouth 6.6 px, pucker 0.9567); fastest burst f1137–1150
  (median axial 32.6 px/frame); withdraw f2738–2780.
- Overlay `overlays/m109026_object_overlay.mp4` (2,781f, 1280×720,
  92.79 s, 97.9 MB, ffprobe-verified) + stills f725/f1145/f1946/f2740.
  Two stills viewed: box hugs the object, red TIP at the mouth end.
- `PROP-DRIVE.md`: prop = **DoggyDong_phone.glb** (measured 0.257 m,
  diam ~0.080 m, L/D 3.21); full drive mapping + face-width calibration
  (median cucumber length = 1.03 face-widths).
- `REPORT.md` owed item updated to DONE.

## Phase 3: driver built, test blend saved, RENDER BLOCKED
- Driver: `drive_adri_109026.py` (face from real CSVs via the proven
  face-tongue keys/bones; prop from `object_track.csv`: tip anchor +
  angle + foreshortening tilt; occlusion gaps hold last pose).
- Test blend: `adri_109026_test.blend` (263,659,155 B) — drive step
  verified: 0 missing keys, drivers removed, prop imported
  (tip_local y 0.167 / base y −0.087), frames 155–178 keyframed.
- **Blocker (environment, not the blend):** Blender 5.2 Cycles
  segfaults at render start with the pinned local libEGL stub
  (`~/workspace/video-mocap/lib/libEGL.so.1`, 72 KB) — EGL_BAD_PARAMETER
  ×4, then crash. The SAME crash hits the known-good
  `adri_face_proof.blend`, so the render path regressed since the proof
  renders (system has no libEGL at all: `/lib/x86_64-linux-gnu/libEGL*`
  absent, the `lib/egl` symlink dangles — libEGL_mesa.so.0 not installed).
- Workarounds tried:
  - Chromium's real libEGL (`/opt/meta-chromium/libEGL.so`, copied to
    `libegl/libEGL.so.1`): no crash, but the render stalls (~0.7% CPU
    after 6+ min, 2 s CPU time) while VM load averages ~30 from sibling
    Blender jobs — killed.
  - `xvfb-run` + Chromium EGL: nothing rendered in 100 s.
- **Next steps (need a call):** (a) retry when the VM is quiet
  (one Blender at a time); (b) Kaggle free GPU per the standing
  free-GPU-first rule — needs Jay's OK to upload the private blend
  (already an open decision); (c) `apt install libegl1` for a real
  Mesa EGL (system change). Even unblocked, the full run is 2,626
  frames at ≥32 samples Cycles on a CPU-only VM — many hours, chunked
  by frame existence, resumed after restarts.
- PX_M calibration (0.00065 m/px) is analytic and UNVERIFIED — the first
  rendered test frames must be viewed and the prop's mouth placement
  checked before the full run.
