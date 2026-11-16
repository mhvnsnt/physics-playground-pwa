# Blender-first redo — Pond test case + pipeline fix (COMPLETE, still + motion side-by-side PASS)

Jay, 2026-11-03 ~18:08, about the Pond fixed motion video: "That's not fixed,
it doesn't look nothing like the blender version, why are you not getting used
blender to help you, the blender version comes through way cleaner than that,
and same for all the other models."

## What Jay got right, and what the evidence actually shows

Jay is right that the proof video looked flat/grainy and nothing like a clean
Blender render. The cause, measured here, is NOT mainly the GLB export.
For Pond, the GLB export is faithful — the side-by-side below proves it.
The real causes are, in order:

1. **Low-quality proof renders.** The prior Pond motion proof used Cycles
   8 samples, NO denoising, 480x480, and textures downscaled to 1024px.
   That is what looks flat/grainy, not the model.
2. **The source file itself is incomplete.** There is NO native Pond .blend
   on disk. The cleanest Blender source IS the shipped GLB imported into
   Blender. That file has only 5 images, and eyes / hair / goggles / belt
   materials have NO image at all — in the original GLB, not just after
   export. Nothing an exporter can do will conjure those textures.
3. **Foreign meshes.** Mesh0000_004 (penis wedge, crotch) and Mesh0000_003
   (boots-textured piece, centroid at hip height z ~0.76, weights only on
   Hips/Legs/UpLegs, NO foot/toe weights) are both crotch pieces, not feet.
   Restoring 003 gives a dark crotch blob with bare feet — proven in v2.
4. **No boot geometry exists in this file.** Feet are bare in every honest
   render. Boots cannot be "restored" from this file; they need either the
   Western Heart source file that actually has foot boots (not found in
   the TRIPPEDD repo as reachable here — code search: Tsuyu 0 hits) or new
   boot geometry built for her feet (new work, not a restoration, needs
   Jay's go-ahead).

## Pond Blender-first reference (this job, NOT landed)

Source: `pond_fixed_v2_work.blend` (UV-fixed, wedge gone) with Mesh0000_003
removed and orphans purged. Working copy only; originals untouched.

- Reference still: [renders/blender_ref/pass1.png](sandbox://workspace/blender-first-work/renders/blender_ref/pass1.png)
  Cycles CPU, 720x720, 128 samples, denoising ON, NO image downscale,
  bright world (0.92 grey, strength 1.0), Key 300 / Fill 150 / Rim 100 area
  lights + Sun 2.0, plain background. Images at full size: skin_face 1024,
  suit_Base_color 2048, Tsuyu_skin 2048. WH_Skeleton 52 bones, names intact.
- GLB exported from that same file with explicit settings (below):
  [pond_blenderfirst.glb](sandbox://workspace/blender-first-work/pond_blenderfirst.glb)
  15,702,008 bytes — same size as v1, as expected: same mesh set, plus the
  v2 orphan purge. 7 meshes, 3 images, 1 skin, 0 animations.
- GLB re-import still: [renders/glb_check/pass1.png](sandbox://workspace/blender-first-work/renders/glb_check/pass1.png)
  Same Cycles settings, same camera/lights, rendered from the GLB.
- **Side-by-side result: PASS.** Mean absolute pixel difference 0.0025,
  max 14 (out of 255), only 4 of 518,400 pixels differ by more than 10.
  By eye the two stills are identical. The GLB keeps the Blender look.
- Material -> image mapping, Blender file vs GLB — identical:
  suit -> suit_Base_color, Material -> Tsuyu_skin, skin_face -> skin_face,
  eyes / hair / googles_mask / outfit -> NO image (flat colour) in BOTH.
  UVs: 0 loops outside 0-1 on every mesh in both.
- Motion: Blender-side and GLB-side 31-frame authored walks rendered at
  480x480, 32 samples, denoising ON, same bonemap (Hips/Spine1/Head/
  LeftArm/RightArm/LeftUpLeg/RightUpLeg, leg/arm axis x).
  Blender video: [pond_blenderfirst_motion.mp4](sandbox://workspace/blender-first-work/pond_blenderfirst_motion.mp4)
  (3.1 s, 72,067 B). GLB video: [pond_blenderfirst_glb_motion.mp4](sandbox://workspace/blender-first-work/pond_blenderfirst_glb_motion.mp4)
  (3.1 s, 71,771 B).
  **Motion side-by-side: PASS.** Frame 1 / mid-walk / frame 31,
  Blender vs GLB: mean abs diff 0.0038, 3 pixels differ by more than 10.
  Loop closes exactly on BOTH sides (frame 1 vs frame 31 diff 0.0).
  Legs swing, arms swing opposite, no wedge, no crotch blob, bare feet
  honestly shown on both.

What this file is: wedge-free, crotch-blob-free, UV-fixed, rig intact,
textures exactly as the source has them — with BARE FEET, honestly.
It is NOT "boots-fixed", and it is NOT landed to repo/live site, per the
task gate (and per the boots blocker above).

## Export settings that preserve textures (use these for all future exports)

Blender 5.2 glTF exporter, explicit — do not rely on defaults silently:
- `export_format='GLB'`, `export_materials='EXPORT'`
- `export_image_format='AUTO'` (keeps PNG/JPEG as authored; do NOT force
  a format that strips alpha or recompresses blindly)
- `export_texcoords=True`, `export_normals=True`, `export_tangents=False`
- `export_apply=False` (applying transforms can break rigged exports;
  keep the armature hierarchy as authored)
- `export_animations=False` for static phone files, `True` + force sampling
  only for animated ones; `export_yup=True`
- NO Draco, NO meshopt on phone files unless the viewer is proven to
  load that decoder (meshopt decoder lib was missing on first Pond import;
  workaround: `LD_LIBRARY_PATH=<blender>/lib`).
- **The exporter only ships images referenced by a material node.**
  A material with no TEX_IMAGE node exports flat, however good the
  Blender viewport looks. Before export, audit every material:
  if it should be textured, it must have an image node linked to
  Principled Base Color. Unreferenced images are dropped — that is
  "lost textures" in most phone GLBs, not a renderer difference.
- Proof renders must be Cycles, denoising ON, >=32 samples for motion,
  >=128 for stills, NO texture downscale for reference stills.
  Workbench flat-colour renders and 8-sample no-denoise motion are
  NOT proof and must never be sent as the look of a model.

## Per-model loss list (staged GLBs, GLB JSON audit — images actually in the file)

- **Textured, export kept them:** Adri 20 images / 15 textured mats;
  Kiriko 14 / 24; Jessy 7 / 5; Rahkasa 7 / 4; Wolf womens + werewolf 8 / 8;
  HTST v2 10 / 7; OWTBP 14 / 8.
- **Proven export loss — needs re-export from the Blender source:**
  Lae'zel female: 0 images, 0/7 mats textured in the phone GLB, while
  the source blend is textured — this one IS the phone GLB being clay.
  Qhala complete: 10 images, but eye pictures and glow-trim pictures
  from the 14-image original are missing (phone eyes are flat colours,
  glow is trim-only) — partial loss, re-export with eye nodes linked.
- **0 images, source status not proven from the GLB alone — audit the
  Blender source before claiming export loss:** GoldenThumbs, Studio
  Female, Build-A-Bod (authored clips; their working copies may
  themselves be untextured), YeahGal / YeahBoy (16-17 flat mats),
  Spooki (1 image present but 0 mats textured — image unmapped),
  Astra (1 image, 1/9 mats textured).
- **Props:** Speculum, Fusta, candycorn, Town square lot have 0 images —
  expected for simple props, not a texture-loss finding on their own.
- **Missing, no GLB to audit:** Conduit, Melanie Hazelton, Kasumi,
  Chun-li Summer, AnalHook (at inventory time; AnalHook has since been
  landed separately), 13 Toybox toys, 10 environments — these need
  Blender-first export from their originals, with the settings above,
  and a material->image audit before landing.

## Still blocked (do not paper over)

1. Pond boots: no foot boot geometry in any Pond file on disk. Needs
   Jay's decision: supply the Western Heart source with real foot boots,
   authorise building new boots, or accept the clean bare-feet interim
   file above as the landable version.
2. Pond eyes / hair / goggles / belt textures: no such images exist in
   the shipped file. Flat colours in the correct shapes are the honest
   render until a source with those textures is supplied.
3. Nothing in this job is landed to repo or live site. The staged
   Blender-first GLB is ready for Jay to look at; landing needs the
   boots decision first.
