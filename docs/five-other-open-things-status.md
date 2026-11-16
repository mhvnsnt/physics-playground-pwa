# Five Other Free/Open Things — Status, 2026-11-02

In addition to top 3 (Unreal+Lyra, Blender, Physique Lab PWA) and extra 3
(Mixamo, Yarn Spinner, MediaPipe/VRM), which are separate running jobs and
are NOT duplicated here. Nothing in this file was pushed to GitHub by this
job. No paid/closed code, assets, animations, textures, or game files were
copied. Status words: DONE = the standalone piece ran and passed;
PARTIAL = code ran, but a stated step (real model, phone, browser, editor)
is still owed; BLOCKED = a step that only Jay / a sign-in / a download can
clear.

## 1. Godot 4 + Vital.sandbox pattern — PARTIAL
- Engine verified here: Godot 4.5 stable, `4.5.stable.official.876b29033`
  (official Linux binary downloaded from godotengine, 66 MB zip, extracted
  130 MB, version printed, then the binary was deleted from the workspace
  — it is NOT in the landing list, re-download it to rerun).
- Own-build GDScript, syntax-checked with Godot `--headless --check-only`:
  the real scripts pass with no error, and an intentionally broken copy
  fails with a parse error, proving the check actually parses.
  - `five-other/godot/project.godot` — Godot 4.5 project shape.
  - `five-other/godot/main.tscn` — scene with a placeholder capsule only.
  - `five-other/godot/character_controller.gd` — CharacterBody3D walk/run/
    jump/gravity, camera-relative input, jiggle spring (stiffness 60,
    damping 1.4, same defaults as the PWA jiggle lab — prototype spring,
    NOT a solver match to the PWA Verlet rope).
  - `five-other/godot/bone_map.gd` — 21 canonical jobs (VRM / Mixamo /
    Manny-Quinn names → one job); extra chains hand-mapped per type.
- Vital.sandbox pattern studied from its public README only:
  ov-studio/Vital.sandbox, GPL-3.0, Godot 4.5, C++17 + Lua, client/server
  split, full physics surface, Lua resource lifecycle. No Vital code, Lua,
  or asset copied. Vital is NOT adult out of the box — only its pattern
  (resource lifecycle, physics surface, client/server split) transfers.
- NOT DONE: Godot editor run with a real model, Android export,
  Vital GDExtension build, solver-match test against the PWA rope.

## 2. Khronos glTF ecosystem — PARTIAL
- Validator gate run with the official Khronos gltf-validator
  (npm `gltf-validator@2.0.0-dev.3.10`, Apache-2.0) via `gltf/validate.js`:
  - Source: `real-model-demo/astra.glb` (Astra, local file only) —
    26,905,712 bytes, 21 meshes, 29 primitives, 1121 nodes, 1 skin,
    0 animations, 1 embedded image.
  - Result: **0 errors, 21 warnings** (all UNUSED_OBJECT on TEXCOORD_0/1),
    56 infos. Gate: PASS with warnings, not a silent pass.
- Meshopt compression run with glTF-Transform 4.5.1
  (`gltf-transform optimize --compress meshopt --texture-compress webp`):
  - `gltf/astra-meshopt.glb`: **26.91 MB → 5.09 MB** (5,092,392 bytes).
  - Validator on the compressed file: **0 errors, 0 warnings**.
  - Extensions used: EXT_meshopt_compression, KHR_mesh_quantization
    (both required) + clearcoat/emissive/specular/ior.
  - Caveats, stated plainly: the optimize step also simplified/welded
    geometry (meshes 21→20, skins 1→20 after flatten/split, nodes
    1121→1120), so the compressed file is NOT a byte-identical model —
    it is a phone candidate, not a replacement original. The repo already
    vendors MeshoptDecoder, so EXT_meshopt_compression is the intended
    decode path, but a rendered Three.js/PWA load of this file was NOT
    verified here (no browser binary on this VM).
- Draco route FAILED in Blender 5.2: `export_draco_mesh_compression_enable`
  errors with `OSError: libdraco.so.9: cannot open shared object file`.
  Draco is therefore NOT the working route here — Meshopt is.
  Blender mesh tri count from the .blend (for reference): 51,707 mesh
  polygons counted by the export script (all meshes, not the 86,900-tri
  full-file figure from the earlier Blender inspect, which counted
  evaluated geometry differently — do not mix the two numbers).
- NOT DONE: rendered PWA load test, phone FPS test, bare-base/licence/
  moving-test review of the compressed file, Draco library fix.

## 3. Rapier + XPBD solver contract — DONE (standalone; PWA integration owed)
- `rapier/rapier-xpbd.js`: solver contract, no Rapier binary needed here.
  Jiggle (Verlet rope): stiffness 60, damping 1.4, gravity -9.8,
  categories breast, butt, thigh, belly, hair, tail, skirt.
  Softbody (XPBD proxy cage): stiffness 12, damping 0.12, pressure 0.8,
  low-poly proxy cage with volume target. Rapier in the PWA is for
  rigid/ragdoll bodies; this module is the Verlet/XPBD form the labs
  already ship, extracted so a new model plugs in by supplying a chain
  or a cage — no per-model code.
- `rapier/rapier-xpbd.test.js` — `node rapier-xpbd.test.js`:
  - PASS jiggle impulse produced motion, maxTipX=0.843
  - PASS jiggle settles within 600 steps, settledAtStep=67 (1.12s)
  - PASS no perpetual oscillation >5s after settle
  - PASS softbody volume preserved within 25%, loss=0.000
  - PASS softbody no NaN
  - ALL TESTS PASSED
- NOT DONE: wiring this module into the served PWA labs, Rapier-binary
  integration test, plug-in test on a real model file.

## 4. ffmpeg + yt-dlp + MediaPipe video pipeline — PARTIAL
- ffmpeg 8.1.2 (already on this VM, verified).
  - Synthetic local video only: `video/synthetic-60fps.mp4`, ffmpeg
    lavfi testsrc2, 320x240, **60fps, 2.000s, 120 frames** (ffprobe
    verified: width 320, height 240, r_frame_rate 60/1, nb_frames 120).
  - Frames extracted in order with ffmpeg (120 PNGs, then deleted after
    the run — regenerable with the documented ffmpeg command).
- MediaPipe: mediapipe 1.2.0 installed in a workspace venv (deleted after
  the run — reinstall to rerun), pose model
  `video/pose_landmarker_lite.task` (5.6 MB, Google storage, kept in
  workspace). Note: mediapipe 1.2.0 has no `mp.solutions` — the new
  Tasks API (`PoseLandmarker`, IMAGE mode) was used. A system library
  was missing first (`libGLESv2.so.2`); installing `libgles2` fixed it.
- `video/pose_pipeline.py` ran end-to-end, in order, and exported
  `video/physics-notes.json` in schema `physique-lab.physics-notes/1`:
  120 frames, time_s = frame/60, per-frame motion signal (mean absolute
  frame difference, max 1.827, first frame 0.0), landmark lists.
  - **Pose detection: 0 of 120 synthetic frames** (expected — testsrc2
    has no person) and **0 on all 11 local Astra render stills**, at
    confidence 0.3 and 0.5. A real-person pose detection is therefore
    NOT verified — it needs a real video/photo from Jay, not a render
    or a test pattern. The pipeline code, ordering, timestamps, and
    motion signal ARE verified; pose points on a person are NOT.
- yt-dlp 2026.10.26 (verified `--version`). Metadata-only check, no
  download: `yt-dlp --skip-download --dump-single-json` on a public
  direct mp4 test file returned an id/ext record. No gated
  Facebook/TikTok/YouTube download was attempted or claimed, and no
  real user video was used.
- NOT DONE: pose detection on a real person frame, watcher/downloader
  code for a user-sent link, IndexedDB save of notes, phone test.

## 5. Save/load + test harness — DONE (standalone; browser implementation owed)
- `save-test/save-schema.js`: schema `physique-lab.save/1`, roster
  entries (id, model, position [x,y,z], pose, needs 0–100, activity,
  relationships, profile stiffness/damping), IndexedDB in browser /
  localStorage fallback contract, with the same JSON shape in Node via
  an in-memory store for testing.
  - `save-schema.test.js`: PASS save/load round-trip, 2 characters,
    active=kiriko; PASS invalid roster rejected (hunger 150).
- `save-test/visual-tests.js`: 5 visual tests on a procedural chain
  (tolerances: frequency ±20%, amplitude ±25%, settling ±30%;
  hard fails: NaN, >5s oscillation, clipping, volume loss):
  - PASS 1 pendulum free-decay settles to ±5%, peak=0.843, settleStep=68 (1.13s)
  - PASS 1 no NaN
  - PASS 2 bounce impact recovers, no floor clip, minTipY=-1.153
  - PASS 3 stretch recovers to rest ±10%, len=0.808, rest=0.8
  - PASS 4 contact proxy: no NaN/explosion in 2s — NOTE: true collision
    response is NOT in this solver; test 4 is proxy-only.
  - PASS 5 multi-frequency both settle, short=67, long=70; longer chain
    settles later (lower frequency)
  - ALL VISUAL TESTS PASSED
  - These prove the SOLVER, not a real model — a real-model run is owed.
- NOT DONE: browser IndexedDB implementation (same schema), served-lab
  wiring, real-model visual tests, phone test.

## Landing list (for the parent agent, NOT pushed here)
Local/docs only, no served lab overwrite, no sw.js bump in this job:
- `five-other/godot/project.godot` → `local/five-other/godot/project.godot`
- `five-other/godot/main.tscn` → `local/five-other/godot/main.tscn`
- `five-other/godot/character_controller.gd` → `local/five-other/godot/character_controller.gd`
- `five-other/godot/bone_map.gd` → `local/five-other/godot/bone_map.gd`
- `five-other/godot/README.md` → `local/five-other/godot/README.md`
- `five-other/gltf/validate.js` → `local/five-other/gltf/validate.js`
- `five-other/rapier/rapier-xpbd.js` → `local/five-other/rapier/rapier-xpbd.js`
- `five-other/rapier/rapier-xpbd.test.js` → `local/five-other/rapier/rapier-xpbd.test.js`
- `five-other/video/pose_pipeline.py` → `local/five-other/video/pose_pipeline.py`
- `five-other/video/physics-notes.json` → `local/five-other/video/physics-notes.json`
- `five-other/save-test/save-schema.js` → `local/five-other/save-test/save-schema.js`
- `five-other/save-test/save-schema.test.js` → `local/five-other/save-test/save-schema.test.js`
- `five-other/save-test/visual-tests.js` → `local/five-other/save-test/visual-tests.js`
- `five-other-open-things-status.md` → `docs/five-other-open-things-status.md`
NOT landed, workspace-only tooling/model files: Godot binary (deleted,
re-downloadable), MediaPipe venv (deleted, reinstallable),
`gltf/node_modules` (validator + glTF-Transform tooling),
`gltf/astra-meshopt.glb` (model file — do not land until a rendered
load + bare-base/licence review is done),
`video/pose_landmarker_lite.task` + `video/synthetic-60fps.mp4`
(rerun tooling, not repo content).

## Blockers (only Jay / a download / a real test can clear these)
1. Real-model runs for Godot, Rapier integration, and visual tests —
   needs a real model file + Jay preview confirmation.
2. Rendered PWA load + phone FPS test for the Meshopt Astra file.
3. Real-person video/photo for MediaPipe pose detection.
4. Browser IndexedDB implementation of the save schema.
5. Draco in Blender 5.2 needs libdraco.so.9 — Meshopt is the working
   route until that library is installed; do not claim Draco works.
