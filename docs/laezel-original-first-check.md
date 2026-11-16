# Lae'zel — Original-First Check

Proof model for the original-first pipeline
(see docs/blender-original-first-pipeline.md).

## Original, as measured before

- File: `Lae'zel.blend`, from `Laezel.zip` on the SmutBase page
  "Lae'zel - (Baldur's Gate 3)", creator MuscleWomanEnjoyer,
  licence CC BY-NC-ND 4.0 (page-confirmed 2026-11-02).
- Rig: BG3 Female Rig, 417 bones (prior Blender 5.2 measurement).
- Clip: `BG3 Female Rig.001|Scene`, frames 1-501, excerpt 1-150
  used in demos at 30 fps.

## Local copy difference, stated plainly

- The local zip on this VM contains ONLY `Lae'zel.blend`
  (675,653,991 B). No texture folder, no texture files.
- That local copy therefore cannot prove real textures here.
- Jay's direct download, loaded directly, is the perfect reference.
  If the local copy differs from it, re-load from Jay's perfect
  copy. Do not fake textures onto the local copy, and do not claim
  the download was broken.

## Blender lane run on this VM: NOT run

- Blender is not installed on this VM now, so
  `tools/blender5/original_first_check.py` was NOT executed here.
- The script is wired and documented. Run it on a Blender 5.2
  machine and land the resulting `original_first_check.json`.
  Until then, no new Blender-lane numbers are claimed for Lae'zel.

## Phone copy, measured here (no Blender needed)

Tool: `tools/glb_match_check.py` on `laezel_real.glb`
(4,756,452 B, the body GLB already held locally):

- Animations: `BG3 Female Rig.001|Scene`, 1,251 channels,
  duration 5.0 s — has a clip playing, NOT rest T-pose only.
- Skin: 1 skin, 418 skin joints.
- Meshes: 2, nodes: 421, materials: 7, triangles: 49,058
  (under 50,000, phone candidate by triangles).
- Images: 0, textures: 0.

Verdict, honestly split:

- Rig/clip: MATCH — skin and a playing clip are present.
- Texture: NOT textured — 0 images in this phone copy, matching
  the local zip having no texture files. Label: clay/procedural
  only, never "textured", until a perfect original is re-loaded
  and re-exported with embedded textures.

## Served phone viewer

- Lab: `originalviewer`, title "Original Viewer", last in the
  Lab picker (after Lae'zel Biomechanics).
- Reach it: open the Physique Lab build, pick a model first
  (Lae'zel is device-only), then pick Original Viewer.
- It auto-plays the loaded clip on LoopRepeat, fits the camera
  to the model, checks lights, and never claims the pointer, so
  tap/drag rotate-orbit and pinch zoom keep working.
- VM test (stubbed PhysicsLab + UI): registered, onPointerDown
  false, clip auto-played, state Playing, exit clean — PASS.
  Phone live test and live-browser test are still NOT done.

## Still not verified

- Blender lane run, phone live test, live-browser poke,
  Jay per-character profile confirmation, real textures
  (blocked on the local copy, see above), Pages live URL
  (see docs/deployable-build-laezel.md for the Pages step).
