# Astra — PARTIALLY FIXED from original (staged, NOT landed) — textures BLOCKED

- Original: `browser_downloads/sess-3768164200/browser-download-20261102T220554.597209273Z-5-foxxo7d_astra_gndIjvl.blend`
  (13,839,497 B). Working copy `astra_work.blend` (byte copy, original untouched);
  idle working file `astra_idle.blend` (working copy + AUTHORED idle action, original
  actions kept via fake-user so they survive save).
- Old phone GLB: `real-model-demo-v2/astra_animated.glb`, 29,632,116 B, 21 meshes,
  1 image ('Image'), skins Armature_Astra 1099 only, animations incl. foreign
  `TOBI_u_1_2_WHtimed` (1 s, not in the original).
- Fixed GLB: `astra_fixed.glb`, 30,316,956 B,
  SHA-256 d18f015a6b620e9c56271692f5234829ff64ff0f4a05c06c8d395b6a1260b479.
  Verified by GLB JSON parse: 23 meshes, 11 materials, 1 image (see texture block),
  skins Armature_Astra 1099 + Carbine S0 15 + metarig 299 = 1413 total (exact),
  animations 4 (see below), body morph targets 241 (242 shapekeys minus Basis),
  Hood/Vest 1 target each. Primitives with JOINTS 31/32 — the 1 without is the
  GN carbine magazine static mesh, which has no armature modifier in the original
  (original-faithful rigid, like Spooki's bone-parented eyes).

## What was restored (verified)
- Meshes (all named pieces from the original, by node name): Astra (body),
  Astra_Arm, Astra_Bracelet, Astra_Earrings, Astra_Equipment, Astra_Eyelashes1/2,
  Astra_Eyes, Astra_EyeShadow, Astra_EyesReflect, Astra_FaceThings, Astra_Glove,
  Astra_Hair, Astra_HairThings, Astra_HandThing, Astra_Hood, Astra_MouthParts,
  Astra_Pants, Astra_Shirt, Astra_Shoes, Astra_Vest, plus GN_Carbine_Magazine_S0_Staticmesh.mo
  and GN_Carbine_S0_Skelmesh.mo (both in the original blend; the GN carbine overlaps
  the CS carbine in the proof stills with no visible doubling).
- Rigs: all three original armatures as skins (1099 + 15 + 299). Note: metarig
  deforms no mesh in the original (all character meshes skin to Armature_Astra;
  only the GN carbine skins to Carbine S0), yet the plain unhide-all export carries
  metarig as a 299-joint skin anyway — the secondary-rig requirement is met by the
  export, no skin was invented by hand.
- Actions: exactly the 3 original actions, preserved via NLA strips in the working
  copy only (orphan actions export as 0 animations otherwise — the first export
  test proved this): Armature_Astra (single frame 22), Armature_Astra.001 (single
  frame 52), PoseLib (frames 1–5). Foreign TOBI clip DROPPED (not in the original).
- Morph targets: body 241 (matches the old staged GLB's 241), Hood/Vest 1 each.
  Export must use export_apply=False: with apply=True the Mask/Subsurf stack drops
  body shapekeys to 0 targets (proven by the first export test).

## TEXTURES — BLOCKED (the one fault not fixed; do not call Astra fully fixed)
- The original .blend references 45 images via `//textures/` relative paths
  (Astra_Torso/Face/Legs/Arms diffuse, bump, normal, specular, SSS sets; Gens maps;
  TP_Rift/Carbine .tga sets; OOTXAHDR05.hdr env; Render Result), but NONE of the
  files exist on disk: no `textures/` folder beside the original .blend, and no
  Astra texture file was found anywhere in the workspace. All 45 image datablocks
  are size (0,0), packed=False. The exporter logs "Image … has no size and cannot
  be exported" for every texture, so the fixed GLB still has exactly 1 image
  ('Image') and the body materials Torso-4/Face-3/Legs-3/Arms-3/Genitalia-1 remain
  untextured — the same clay state as the old GLB, honestly, not a new loss.
- Proof stills show this plainly: face/arms/legs/carbine render MAGENTA (Blender's
  missing-texture colour) and outfit pieces render black (their group-node materials
  output black with missing .tga inputs). No texture was faked, substituted, or
  generated to hide this.
- Next step (parent/browser job, NOT this job): recover the Astra texture set —
  the SmutBase project/download for `foxxo7d_astra` (URL not in any record here;
  never guessed) — and place the `textures/` files beside a copy of the original
  .blend, then re-run `export_astra_final.py` from that copy. The export, rig,
  mesh, action, and idle work below does not need redoing once textures arrive.

## Proof
- Proof stills (Cycles, denoising ON, 128 samples, bright plain background,
  720×720, 50 mm lens): [proof/astra_front.png](proof/astra_front.png) (front) and
  [proof/astra_34.png](proof/astra_34.png) (3/4). Full body framed head-to-shoes.
  Framing lessons recorded for other models: (1) an original compositor node tree
  can replace the whole render with black — proof.py now disables compositing and
  sequencer; (2) Astra's original camera is a 125 mm telephoto — proof.py now sets
  50 mm and excludes WGT widget meshes from bounds.
  Earlier proof attempts (black frames) are superseded and were deleted.
- Motion: AUTHORED idle, NOT an original clip. [astra_motion.mp4](astra_motion.mp4),
  28,975 B, SHA-256 271a34d0aec20b48e477494a161eb6dca8bacdcd5d95f520e37d3ee3bb7233ad,
  31 frames at 24 fps, 720×720, duration 1.291667 s (ffprobe nb_frames=31).
  Loop verified: idle_frames/i_0031 vs i_0001 mean abs diff 0.0/255, max 1 level
  (denoising noise only). Motion is real: peak/trough frames (i_0008/i_0023) change
  7.17%/7.28% of pixels vs frame 1. Idle action AUTHORED_idle_astra (31-frame loop):
  root location-z bob ±0.028 (scaled from Spooki's 0.25 for Astra's ~2.24-unit height
  vs Spooki's ~20), torso/chest quaternion pitch sway 0.02/0.015 rad, shoulder.L/R
  Euler sway ±0.04 rad opposite. Control bones are QUATERNION except shoulders (YXZ
  Euler) — keyed accordingly. The idle is the 4th animation in the fixed GLB.
- PoseLib is NOT motion: rendering its frames 1–5 produced pixel-identical frames
  (0.0% changed) — pose markers, not bone motion. The would-be motion clip was
  deleted, not shipped; PoseLib is preserved in the GLB as an original action only.

## Life
- AUTHORED_idle_astra (31-frame loop, in the fixed GLB) — short idle motion, labelled
  AUTHORED, arms moving (shoulder sway), not T-posed. Full life set (walk, etc.)
  still NEEDS-RETARGET (no original walk; the two single-frame actions and PoseLib
  are poses, not a walk).

## Data/bio patch (staged only)
- See [data-patch.json](data-patch.json). Proposed dest: `examples/astra/Astra.glb`
  (replaces the 29,632,116 B landed file) — ONLY after the texture block is resolved
  and the re-export is re-verified; do not land the magenta/black file as "fixed".
