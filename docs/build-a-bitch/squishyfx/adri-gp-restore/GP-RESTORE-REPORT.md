# Adri GP-Triangle Restore (Skin) + Re-shoot — Lane Report

**Owner order:** 2026-11-17 ~18:15 EST (REVERT of PR #252).
**The correction:** the removal took her CROTCH/VAGINA away. The lane's claim
("skin geometry exists under the patches, removal leaves skin, not a hole")
was wrong in substance: the Torso-3 underneath is flat, featureless skin
with no vulva anatomy — the GP pieces (GoldenPalace genital patches) CARRY
the crotch anatomy. The re-shoot proved it: the crotch read as a flat pale
blank. This lane puts the pieces back, re-textured with skin.

## What the GP pieces are (measured, workhorse Adri GLB sha256 fda4424e…)

| Prim | Verts | BBox (GLB m) | Read |
|---|---|---|---|
| 16 GP_Torso-1 | 2,267 | x ±0.061, y 0.870–0.983, z −0.073..+0.106 | FRONT groin — vulva anatomy |
| 17 GP_Torso_Back-1 | 374 | x ±0.016, y 0.860–0.938, z −0.139..−0.015 | BACK cleft |

Both materials sampled image "GoldenPalace_Translucency" as baseColorTexture
(texCoord 1) — a translucency map used as a color map; that is the
white-front read. (The wide brown triangle in the glute frames is NOT the
back piece — per the organ lane's parent-gated diagnostic it is the Torso-3
cleft surface in the BLACK UNMAPPED VOID of the torso texture atlas.)

## The re-texture (measured, not guessed)

- GP TEXCOORD_1 in translucency: prim 16 mean RGB (209.5, 209.5, 209.5),
  prim 17 (228, 228, 228) — white. Confirmed the complaint.
- GP TEXCOORD_0 in torso diffuse samples DARKER skin (169.5, 113.0, 96.2) —
  NOT used; it would read as a dark patch.
- **Remap used:** each GP vert's TEXCOORD_1 := K8-skin-validated nearest
  Torso-3 vert's TEXCOORD_0 — the surrounding torso skin texture, exactly
  as ordered. Samples: prim 16 (228.1, 174.9, 152.2), prim 17
  (231.3, 174.6, 153.4), 0% near-black, 0 verts without a skin UV.
- GP materials 16/17 re-wired to the Torso-3 texture set: baseColor → tex 2
  (Blue Torso Diffuse), normal → tex 1 (Blue Torso Bump), specularColor →
  tex 0 (Noise), roughnessFactor → 0.604 (Torso-3 value). texCoord stays 1.
- Sampler bug found and fixed en route: glTF v=0 is the TOP image row
  (not the OpenGL flip) — the first measurement sampled black everywhere
  until corrected; the corrected run is the one quoted above.
- GoldenPalace images stay in the file unused (conservative, no index
  remap) — residual.

## The restored model

Python surgery on a COPY (served GLB never modified in place):
`build_restore_glb.py`. JSON round-trip (values preserved) + binary chunk
copied verbatim except the two UV regions patched in place. Self-verified
in-script: JSON diff ONLY materials 16/17 + accessors 115/122 min/max;
binary diff 18,072 B, ONLY the two UV regions; 18 prims, 731 nodes.

- `adri-gp-restored.glb` — 14,509,496 B, sha256
  `e62185a34fb58de55e910ab2c838faf29ca1786e3926334bba9a8523487fe0f3`
  (deterministic rebuild — same hash twice).
- `adri-gp-restored.blend` — the ORIGINAL B1 Adri blend with the restored
  mesh swapped in (vertex order max diff 2.56e-6 m — float32 noise).
  22,852 verts, 18 mats, Armature+SQFX modifiers, 732 vertex groups
  (belly 1099, breasts_L 655, breasts_R 588, glutes 421, thighs 2186 —
  FULL original counts), all 8 sqfx_* attributes restored by vertex index;
  binding check 200/200 exact.
- Texture check (raw GLB import, 3 stills, before the full re-shoot):
  front crotch close-up — NO white triangle, NO flat blank; vulva anatomy
  back in skin tones continuous with belly/thighs. Rear — buttocks clean
  skin, cleft closed, no white piece.

## Re-shoot (Blender 5.2.4, P3 harness v2, same framing as the removal proofs)

Render route (settled): `xvfb-run -a env
LD_LIBRARY_PATH=…/blender-4.0.2-linux-x64/lib/mesa blender-5.2.4 -b` —
bare -b fails on libEGL.so.1; the 4.0.2 tree's lib/mesa provides it.

- **Full + zone:** 96f + 96f @24fps, 1280×720, Workbench TEXTURE,
  three-point SUN, mid-grey world. PEAK **30.21 mm @f22**, settle f49 —
  EXACTLY the original control number (30.21 @f22, f49). Sim fully alive.
  Video `sqfx-adri-proof-gp-restored-20261117.mp4`: 192f / 8.0 s @24fps,
  1280×720, 105,596 B, sha256
  `0c3497c8495860d94c1d9c4c7f915088943751a3bea7ca9ed4e330d3df13bcde`.
- **Rear:** 96f @24fps, rear cam (-1.05, 2.74, 0.86), dist 2.94.
  Video `adri-gp-restored-rear-20261117.mp4`: 96f / 4.0 s @24fps,
  1280×720, 19,972 B, sha256
  `b9eb9112c91c7f5c1c10693e646a09cfb9f2c5fec2c151616526ff0a232c06f9`.

## Own-eyes gate (lane — parent gates before the owner sees it)

Watched the whole videos as dense frame sequences (16-frame filmstrips,
both videos) + crotch close-up crops at f01 (rest) and f22 (peak). **PASS.**

- **Front crotch:** anatomy present in skin in rest AND peak frames — NO
  white triangle, NO flat blank; tone continuous with belly/thighs (the
  removal's pale flat patch is gone). Honest note: at full-figure scale
  the vulva fold reads small/subtle; the GLB-import close-up still shows
  it clearly.
- **Rear:** back piece present as skin, buttocks clean, cleft closed, no
  white piece, no brown triangle, no pink spot in this clip.
- **Sim:** full figure head-to-feet every frame, textures on, face
  readable; chest zone dent at peak, settles clean. Adri bald = model state.

## Residuals

- GoldenPalace translucency/wetmap/specularity images retained unused in
  the restored GLB (conservative, no index remap).
- **Web GLB NOT restored** (still in the removed state from PR #252):
  the harness Adri.glb is a separate optimized export (webp textures);
  the same surgery must be re-run against its own geometry + a browser
  lane must prove it. The web glute-slap re-shoot is still BLOCKED on
  browser availability (same 3 named failures as the removal lane:
  chrome exits 13, playwright download fails, CDN gateway rejects).
- The anus work is NOT this lane's: the organ lane builds the anus as a
  real visible orifice at the approved spot (owner 17:53 EST — current
  spot is perfect, the 11.7 mm move is cancelled). This lane touched
  only the GP pieces.
