# Tools wiring — Physique Lab

Plain simple language. Private, adults-only, consensual Physique Lab.
Nothing here was pushed to GitHub by this job — the parent pushes.
Every tool below says what was REALLY tested here and what was NOT.
If a step says "not verified", it is not done. Do not present it as done.

## The pipeline, in order

```
rig -> bake -> export -> shrink -> phone test -> Unreal
 1. Rig      Blender: Rigify / MHX rig, jiggle chains marked
 2. Bake     Animation baked to the rig (Mixamo clip, mocap, or keys)
 3. Export   Blender glTF export -> .glb (the phone + web format)
 4. Shrink   gltfpack -cc -kn, then glTF-Transform inspect + validate
 5. Phone    Load the shrunk .glb on a real phone, tap / orbit / poke
 6. Unreal   Import the same rig into Unreal 5.8, IK Retargeter, jiggle
```

## What this VM actually is (checked 2026-11-02)

| Check | Result on this VM |
|---|---|
| Node | v24.22.1 — works, all Node tests ran here |
| Python | 3.12.3 — works, Blender scripts self-tested here (not Blender-run) |
| Blender | NOT FOUND (`blender` command not found) — every Blender step below is untested in Blender |
| Unreal Editor | NOT PRESENT — every Unreal step below is a template + steps, not an Editor run |
| GPU | None on this VM; 4 CPUs, 7.7 GB RAM — heavy renders / phone tests were not done here |
| ffmpeg | 8.1.2 — smoke test passed (1-second test video encoded, 5.2 KB) |
| gltfpack binary | 1.3, already in this folder — tested, see below |
| npm network | Worked for test installs into /tmp (glTF-Transform, validator, Rapier, MediaPipe) |

Note on a confusing detail: the goldenthumbs phone GLB says its generator is
"Khronos glTF Blender I/O v5.2.39". That proves Blender 5.2's exporter made
that file somewhere else, earlier. It does NOT prove Blender 5.2 is on this
VM. It is not.

## Per-tool wiring

### 1. Unreal Engine 5.8 — NOT TESTED HERE, template only
- What it is: the game engine the full game is built in. Lyra is its starter game.
- Version/compat: target 5.8 (the skeleton `.uproject` in `../lyra/unreal-skeleton/`
  has `"EngineAssociation": "5.8"` and parses as JSON — checked here). No Editor
  on this Linux VM, so no project was opened, built, or packaged here.
- Tested use here: JSON check of that skeleton only. It already lists the
  SmartObjects, GameplayStateTree, GameplayBehaviors and IK Rig related plugins
  as enabled — that is a checklist, not a built project.
- Wires in at: step 6 (Unreal). Needs a Windows machine or cloud Editor with
  Epic access, then: fresh Lyra 5.8 from the launcher -> add the Physique Lab
  Game Features one at a time -> import characters -> IK Retargeter (tool 10).
- Gap, plainly: everything Unreal in this file is still to do in the Editor.

### 2. Blender 5.2 — NOT ON THIS VM, scripts ready only
- What it is: the free 3D program where characters are rigged, posed and exported.
- Version/compat: 5.2 is the target. NOT verified on this VM (no Blender here).
- Tested use here: `blender/*.py` files pass `python3 -m py_compile` and their
  `--selftest` modes (pure table/check logic, no `bpy`). They were NOT run in Blender.
- Wires in at: steps 1-3 (rig -> bake -> export).
- Gap, plainly: install Blender 5.2, open each script in its Scripting workspace,
  run it, and only then call it tested.

### 3. Rigify (Blender add-on) — NOT VERIFIED HERE
- What it is: Blender's built-in human rig builder — you place a simple
  meta-rig, press Generate, and get a full animation rig with deformation bones.
- Version/compat: Rigify ships with Blender, but "Rigify ships and works in
  Blender 5.2" was NOT verified here because Blender is not on this VM.
- Tested use here: none in Blender. The jiggle-chain table in
  `blender/rigify-jiggle-setup.py` is ready to run against a Rigify rig.
- Wires in at: step 1 (rig). Skin the mesh to the DEF- bones, then export.
- Gap, plainly: confirm Rigify in Blender 5.2's Add-ons list before relying on it.

### 4. Wiggle 2 (Blender jiggle add-on) — NOT VERIFIED HERE
- What it is: a Blender add-on that makes bones jiggle with spring physics
  (the Blender-side version of the phone spring in `prototype-spring-jiggle.js`).
- Version/compat: Wiggle 2's Blender 5.2 compatibility was NOT verified here.
  The earlier repo listing shows a `wiggle2-rewrite` folder and a
  `wiggle_2_ultimate.py` file inside blend-physics-playground — that file was
  NOT copied here (check its licence first; this job ships a clean replacement
  shape instead, see `blender/rigify-jiggle-setup.py`).
- Tested use here: none in Blender. The script reports `wiggle2_detected`
  instead of faking physics when the add-on is missing.
- Wires in at: steps 1-2 (jiggle chains on the rig, baked or live in Blender).
- Gap, plainly: install/enable Wiggle 2 for Blender 5.2, read its 5.2 panel,
  then fill in the property-setting block in the script and re-test.

### 5. Diffeomorphic + MHX — NOT VERIFIED HERE
- What it is: Diffeomorphic imports DAZ characters into Blender and can
  convert their rig to MHX or Rigify. MHX is the older MakeHuman-style rig
  naming (thigh.L, shin.L, upper_arm.L...).
- Version/compat: no Diffeomorphic build was installed or run here, and no
  "stable Blender 5.2 build" was confirmed. No DAZ character was imported here.
- Tested use here: `blender/mhx-rig-check.py --selftest` passes — the MHX
  name table covers all 21 core bones (100%) against a full MHX bone list,
  and correctly reports a 2-bone list as under 20% covered. That tests the
  TABLE, not the add-on.
- Wires in at: step 1 (rig) for DAZ-sourced characters, then the same
  export -> shrink -> phone path as everything else.
- Gap, plainly: confirm the MHX table against the Diffeomorphic version you
  actually install, inside Blender 5.2, before trusting a retarget built on it.

### 6. glTF-Transform — TESTED, works here
- What it is: the command-line toolkit for glTF/GLB files — inspect, optimise,
  validate, convert textures.
- Version/compat: CLI 4.5.1, installed from npm into /tmp for this test
  (not bundled in this folder — install it with `npm install -g @gltf-transform/cli`
  on a machine that will run the pipeline).
- Tested use here (real, on a real phone GLB):
  - `gltf-transform inspect ../phone-glbs/goldenthumbs_phone.glb` — 1 scene,
    1 mesh (CharacterMesh), 1,306 vertices, 2,436 triangles, 1 skin,
    0 materials, 0 textures, generator Khronos glTF Blender I/O v5.2.39.
  - `gltf-transform validate` on the same file — "No errors found",
    1 warning (NODE_SKINNED_MESH_NON_ROOT at /nodes/706 — a skinned mesh
    that is not a root node), 1 info (unused TEXCOORD_0).
- Wires in at: step 4 (shrink/check). Run inspect + validate after every
  shrink, and keep the warning list — fix root-node warnings in Blender
  before shipping, don't just ignore them.

### 7. Khronos glTF Validator — TESTED (library form)
- What it is: the official Khronos checker for glTF 2.0 files.
- Version/compat: npm package `gltf-validator` 2.0.0-dev.3.10 — a JavaScript
  LIBRARY, not a command-line program. There is no `gltf-validator` binary
  in that package. Use it from code, or use `gltf-transform validate` (tool 6)
  from the command line — both use the same Khronos checks.
- Tested use here: `validateBytes()` on goldenthumbs_phone.glb returned
  0 errors, 1 warning, 1 info — matching the glTF-Transform result above.
- Wires in at: step 4 (shrink/check), as a gate: errors = do not ship.
- Gap: the shrunk Meshopt file reports an info note that EXT_meshopt_compression
  "cannot be validated" by the validator — that is expected, not a failure.
  The file still needs a real load test (step 5) after shrinking.

### 8. gltfpack / meshoptimizer — TESTED, works here
- What it is: the fast optimiser for GLB files — Meshopt compression,
  quantisation, mesh merging, optional simplification.
- Version/compat: gltfpack 1.3 binary, already in this folder (`gltfpack` +
  `gltfpack-ubuntu.zip`). No install needed for this step.
- Tested use here (real, via `shrink-glbs.js`):
  - goldenthumbs_phone.glb: 711,760 -> 171,920 bytes with `-cc -kn`
    (75.8% smaller). Re-validated after shrinking: no errors.
  - scarlett_phone.glb: 739,108 -> 737,892 bytes (0.2% smaller) — because
    that file was ALREADY gltfpack-compressed (its generator string says
    gltfpack 1.3). Lesson: do not re-compress an already-compressed file
    and expect a win; shrink once, at export time.
  - scarlett needs a Meshopt decoder in the loader (it requires
    EXT_meshopt_compression + KHR_mesh_quantization). If the phone loader
    does not set MeshoptDecoder, that file will not load — test it, don't assume.
- Wires in at: step 4 (shrink). Command shape:
  `gltfpack -i in.glb -o out.glb -cc -kn` (add `-si 0.5` only when you
  deliberately want half the triangles, and check the look after).

### 9. Mixamo — MAP TESTED, no download done here
- What it is: Adobe's free auto-rigger + animation clip library for humanoids.
  Clips are reported royalty-free for games (verify the licence page at
  download time — this job did not download anything from Mixamo).
- Version/compat: web service, needs an Adobe ID to download. No sign-in,
  no download, and no clip was fetched in this job.
- Tested use here: the bone map, not the service. `retarget-maps.json`
  (taken from Physique Lab's own `physique-lab-universal-skeleton.json`)
  has 21 Mixamo bones and 21 Manny bones with identical core-bone keys —
  the test in `yarn-smart-mediapipe.test.js` proves that coverage.
  Extra chains (tail, ears, hair, breast, butt, thigh, belly) have NO
  Mixamo equivalent — they are jiggle-driven, never retargeted.
- Wires in at: step 2 (bake). Humanoids only; Mixamo does not accept GLB
  uploads (FBX/OBJ/ZIP), and it does not rig animals or tailed creatures
  itself — those need a hand rig in Blender first.
- Gap, plainly: pick clips by hand, read each clip's licence at download,
  and run the IK Retargeter (tool 10) for every clip set.

### 10. Unreal IK Rig + Retargeter — TEMPLATE ONLY, Editor step still to do
- What it is: Unreal's way to play one skeleton's animations on another
  skeleton — one IK Rig per skeleton (chains + retarget pose), one IK
  Retargeter linking them, then batch-retarget the clips.
- Version/compat: Unreal Editor 5.8 only. Not available on this VM.
- Tested use here: `unreal/ik-retarget-map.json` is valid JSON and its
  chains are built from the Manny bone names in `retarget-maps.json`
  (Root: pelvis; Spine: spine_01, spine_03; Head: neck_01, head;
  Arm_L/R: clavicle, upperarm, lowerarm, hand; Leg_L/R: thigh, calf,
  foot, ball). The JSON parses; no IK Rig asset was created here because
  IK Rig assets can only be created in the Editor.
- Wires in at: step 6 (Unreal). Steps in the Editor: create IK Rig for the
  Mixamo skeleton, create IK Rig for Manny, set the retarget pose by eye
  so both poses match, create the IK Retargeter, batch-retarget.
- Gap, plainly: the whole Editor pass is still to do.

### 11. Rapier JS — TESTED, passes here
- What it is: a fast physics engine (rigid bodies, colliders, joints) that
  runs in the browser/phone lab as WebAssembly.
- Version/compat: `@dimforge/rapier3d-compat` 0.21.0, installed from npm
  into /tmp for this test.
- Tested use here (real): `rapier-drop-standalone.mjs` — a ball dropped
  from y=5 fell within 60 steps (y=0.4419) and rested at y=0.4999 after
  360 steps (ball radius 0.5 on a ground plane — exactly where it should
  rest, finite, no tunnelling). Output: "RAPIER DROP TEST PASS".
  The `node:test` version (`rapier-drop.test.js`) skips itself when the
  package is not installed, so it never fakes a pass.
- Wires in at: step 5 (phone test) for throw / toss / knock-over / ragdoll
  feel, and as the phone-side solver the Blender jiggle numbers feed into.
- Note: Rapier is rigid-body physics. Softbody/cloth feel still needs the
  spring layer (prototype-spring-jiggle.js) on top of it, tuned by feel.

### 12. MediaPipe Pose / Face — IMPORT TESTED, camera NOT tested
- What it is: Google's on-device body + face tracking for the browser
  (PoseLandmarker: 33 body points; FaceLandmarker: face points).
- Version/compat: `@mediapipe/tasks-vision` 1.2.0, installed from npm into
  /tmp. Import works here and exposes PoseLandmarker, FaceLandmarker,
  HandLandmarker, HolisticLandmarker and FilesetResolver.
- Tested use here: import + `mediapipe-pose-map.js` unit tests (33 landmarks
  map to bones, low-visibility points drop out, wrong landmark count throws).
  NOT tested: downloading the model file, loading WASM, a webcam, or a
  phone camera — there is no camera on this VM and no live browser in this job.
- Wires in at: capture step (before rig) — film a movement, map landmarks
  to bones with `mediapipe-pose-map.js`, then validate with
  `prototype-mocap-validate.js` before retargeting. Face points drive
  expressions, not body bones.
- Gap, plainly: run the VIDEO-mode loop in a real browser on a real phone
  (throttled, about 30 fps) and check it keeps up before building on it.

### 13. Yarn Spinner — PATTERN RUNNER TESTED, official package NOT installed
- What it is: a dialogue system — writers write nodes with lines, choices,
  variables and commands; the game runs them.
- Version/compat: the official Yarn Spinner needs Unity 2022.3+ (or its
  Godot/Unreal versions). None of those is installed here, and no official
  package was installed in this job.
- Tested use here: `yarn-runner.js` + tests — an original, small runner for
  the same shapes (title nodes, `Speaker: line`, `-> choice`,
  `<<set $var to value>>`, `<<jump Node>>`, `<<if $var>>` gates). Test:
  line -> choices -> set $met -> jump -> end, variable remembered.
- Wires in at: life-sim / town dialogue (step 6 content, phone-testable now
  in the lab). Scripts written in this shape can move to real Yarn Spinner
  later without rewriting the words.
- Gap, plainly: full Yarn (markup, functions, smart variables, line IDs for
  translation) is NOT in this runner — that is the Unreal/Unity step.

### 14. Smart Objects (+ StateTree / Mass, Unreal side) — PATTERN TESTED
- What it is: Unreal's system for "things in the world characters can use"
  — a chair has sit slots, a stage has perform slots; AI finds, claims,
  uses, then releases a slot. StateTree drives the decisions; Mass handles
  crowds of characters.
- Version/compat: Unreal Editor only (the skeleton `.uproject` already lists
  SmartObjects, GameplayStateTree and GameplayBehaviors as enabled — again,
  a checklist, not a built project).
- Tested use here: `smart-objects.js` + tests — nearest free slot wins,
  a claimed slot is hidden from others, only the owner can release it,
  tag filtering works. Same rules as Unreal, in phone-lab code.
- Wires in at: step 6 (town/life-sim) in Unreal; step 5 (phone lab) now,
  so town logic can be tried before the Editor exists.
- Gap, plainly: the Unreal SmartObjectComponent + StateTree task pass
  (Find -> Claim -> Use) is still to do in the Editor.

### 15. Aura AI — NOT TESTED HERE, help-only role
- What it is: an AI helper for Unreal/Unity work (per earlier notes: the AI
  agent for Unreal/Unity at tryaura.dev, with a Unity app that bridges into
  the Editor). Jay has an account and authorised Google sign-in for it.
- Version/compat: not verified in this job — no live browser, no sign-in,
  no Aura session was opened here, and no Aura output is claimed.
- Tested use here: none.
- Where it helps (when a parent/root runs it with a signed-in browser):
  drafting Blueprint/C++ scaffolding, explaining an IK Retargeter setup,
  and checking a generated asset against the pipeline above. It does NOT
  replace the Editor steps — every Aura output still needs a human check
  in the Editor and a phone test.
- Gap, plainly: do not claim any Aura result until a signed-in Aura run
  actually produces one.

### 16. ffmpeg — TESTED (smoke test)
- What it is: the video/audio command-line tool (also used by the video
  viewer work: cutting, re-encoding, thumbnails).
- Version/compat: ffmpeg 8.1.2 on this VM.
- Tested use here: encoded a 1-second 128x128 test video to H.264
  (5.2 KB output). No real user video was processed in this job.
- Wires in at: video-viewer / mocap-reference step (prepare reference clips
  before capture), and the TRIPPEDD render -> post step (tool: prototype-pipeline.js).

### 17. Gap-fillers worth adding next (not wired yet — say so)
- AccuRIG (Reallusion, free desktop auto-rigger): strong hands, rigs to its
  own skeleton, so it still needs the IK Retargeter pass like Mixamo.
  Not installed or tested here. Pick it when hands matter more than clips.
- Blender Retarget extension (Blender 5.0+): reported presets for Mixamo,
  Unreal and other rigs for retargeting inside Blender. Not tested here
  (no Blender on this VM). This is the Blender-side alternative to doing
  every retarget in Unreal.
- VRM 1.0 humanoid: the VRM bone map is already in `retarget-maps.json`
  (same 21 core bones). No VRM file was imported here. VRM is a format +
  avatar standard, not a game — use its humanoid map for capture/retarget,
  not as a source of other people's avatars.
- three.js loader note (not a tool to install): the phone loader MUST set
  MeshoptDecoder for `-cc` files and KTX2Loader for `-tc` files, or those
  files will fail to load even though they validate. This was not
  live-tested on a phone in this job.

## What is still honestly missing (whole list)

1. Blender 5.2 install + Rigify / Wiggle 2 / Diffeomorphic checks, in Blender.
2. Unreal Editor 5.8: project open, IK Rig + Retargeter assets, Smart Object
   + StateTree pass, packaging.
3. Phone tests: load shrunk GLBs on a real phone, tap/orbit/poke, MediaPipe
   camera loop, Rapier feel at 60 fps.
4. Mixamo: hand-picked clips, licence read at download, retarget per clip set.
5. Aura AI: a real signed-in run, with its output checked — nothing claimed yet.
