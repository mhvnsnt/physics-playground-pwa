# DESIGN — Round 7 (V3): bore soft tissue + body-wide soft-tissue system
Date: 2026-11-20. Status: DIAGNOSTIC DONE, fix in build.
Governs: V3 upgrade of APPROVED BASELINE v1 (r5 opening 1.00 → 19.40 → 34.17 mm —
FROZEN, untouched) on top of the r6 V2 zone. The opening, the spot
(0, 0.1638, 0.9125), the V2 PerianalZone method and the 0.70 carried ratio
all stay. The 27 fold edges stay unflipped (sharp concave folds, not a defect).

## 0. What the diagnostic proved (DIAG-REPORT.md, own eyes + numbers)
| Symptom in the 0.45 m close-up | Named cause (material + faces) |
|---|---|
| Flat tan panel above the hole | PerianalZone (mat 20): band faces up to 56 mm² (~170× the ring's 0.33 mm²) — coarse Torso-3 faces grabbed by face-centre selection. Geometry, not albedo (zone albedo is light skin 232,180,148) and not lighting (identical under Key-only / Rim-only / control). |
| Black hexagonal void + pale grey lower wall | RectalTubeInterior (mat 18): its own texture IS dark brown above / pale grey below (M5 falloff baked in); its normal map is the cap GRADIENT image (wrong — flat fake normals); specularFactor 0 (no wet sheen); upper wall gets no light; SSS never shipped (see §5). Hexagon = 4-bone pull + ragged torso hole edge. |
| Ragged hole edge + pale backface patches | Torso-3 (mat 0) hole boundary (round-3 subdivision legacy, jagged zigzag) + GP_Torso_Back-1 (mat 17) cleft floor peeking at the rim. |
| NOT defects | Cap (mat 19) — soft pill already. Tube outer pink rim — fine. Zone albedo — fine. |

## 1. The fix, piece by piece (all shippable in the GLB — geometry + textures + PBR)
### A. Zone band rebuild (the panel) — REVISED after the footprint analysis
- The zone's FOOTPRINT is the r6 selection, kept exactly (the owner
  approved it — the X is gone): disc = Torso-3 surface within 11 mm (3D)
  of SPOT + band = within BAND_W of the centreline for y in
  [SPOT.y, SPOT.y + 35 mm]. CORRECTION: the code selects
  dist_to_polyline ≤ BAND_W = 7 mm, i.e. the band is ±7 mm (14 mm wide),
  not "7 mm wide" as first written — the shipped r6 geometry is the
  truth and the rebuild keeps it.
- Rebuild as a fresh even grid ON the (intact) torso surface, BVH-projected:
  disc = 102 angles × ρ 4..14 mm from the AXIS (1 mm steps), kept where
  the snapped point is ≤ 11 mm (3D) from SPOT; band = (s, w) grid,
  s = 10..35 mm along the centreline, w = −7..+7 mm (1 mm steps),
  overlapping the disc's outer edge by ~1 mm, pushed +0.0004 mm along
  the surface normal (the ring's proven offset — no z-fight).
  Target face size ~0.3–1 mm² (vs r6's 3.14 mm² mean, 56 mm² max).
  The disc's inner edge (ρ=4 mm) sits ON the ring (4.4–18.1 mm from
  SPOT) — no gap; the zone never covers the bore interior.
- Carry over per-vertex: armature weights (nearest-vert copy from the
  original mesh), UVs (nearest-vert copy), COLOR_0 mask (same cosine
  profile 0.70 at verge/centreline → 1.0 at edge).
- Material: keep PerianalZone PBR (spec 0, IOR 1.45, torso diffuse) — the
  fix is geometry. No new texture.

### B. Cleft smoothing (the ragged edge) — REVISED after the boundary analysis
- Subdivide Torso-3 faces within 30 mm of SPOT with area > 2 mm² (1→4)
  + Laplacian relax (surface-constrained, 2 iterations, lambda 0.5).
- LOCK the boundary loop verts (within 0.5 mm of the dense rim) — the
  0.0 mm rim stitch must hold, and the frozen opening numbers
  (1.00 → 19.40 → 34.17) are measured from the rim verts. The zigzag
  IN the loop is NOT moved in this round.
- WHY the hexagon outline is NOT a mesh defect to chase here: the
  outline at full open is the 4-bone sphincter drive's shape (radial pull
  at Top/Bottom/Left/Right) — a rounded diamond, not a circle. Adding
  diagonal bones would change the rig/FSMP/XPBD and risk the frozen
  opening, so it is OUT of this round. The gate is the SOFT READ
  (interior + surround), not circularity — real anatomy at full stretch
  is not a perfect circle either. The smoothing softens the spiky fan
  AROUND the rim; the dense new halo covers the rim's surroundings.

### C. Tube interior (the void + flat wall) — real mucosa, wet PBR
- NEW near-tube texture from REAL sources already in the GLB: Mouth_D_2
  (img 7 — Adri's own mouth interior, the cap gradient's source) for the
  mucosa colour + MicroDetail_Main (img 8 — the legs' micro-normal) as
  the normal map. Built with PIL (my code) from those two images: mucosa
  colour on the near tube (first ~25 mm) with a SOFT depth falloff that
  fades to the existing deep gradient WITHOUT crushing to black.
- PBR (ships in the GLB, three.js honors all of it): clearcoat 0.6 /
  clearcoatRoughness 0.25 (wet mucosa), specularFactor 0.5, IOR 1.4,
  transmission 0.15 + thickness 0.002 (translucency — the shippable
  SSS-adjacent effect). Roughness 0.35.
- Cycles proof renders additionally get Random Walk SSS (weight 0.45,
  radius (0.001, 0.0006, 0.0003)) set up in the proof blend ONLY — the
  gate renders the GLB as-shipped; the SSS is a render enhancement, never
  the fix.

### D. Cap (keep + moisten)
- Keep the gradient base (it already reads soft). Add MicroDetail_Main
  normal + clearcoat 0.4 (moist). No geometry change.

### E. Body-wide rollout (the same system, skin values)
- Same three-layer stack on Torso-3 / Face-2 / Legs-2 / Arms-3 / Ears-2 /
  GP_Torso-1 / GP_Torso_Back-1: their EXISTING diffuse + normal maps
  stay; specularFactor 0 → 0.3 (the whole body currently has ZERO
  specular — part of the flat plastic read body-wide); clearcoat 0.08
  (skin sheen, subtle — NOT mucosa wetness); IOR 1.4.
- SPECULAR MAPPING (measured 2026-11-21 — Blender 4.0.2's glTF exporter
  writes glTF specularFactor = 2x the Principled "Specular IOR Level":
  level 0.3 -> 0.6, level 0.5 -> 1.0 which is the glTF default and is
  OMITTED, level 0.0 -> 0.0). To hit a target glTF factor, set the
  Blender level to HALF: body 0.3 -> level 0.15, mucosa 0.5 -> level 0.25.
  A level of 0.5 does NOT give factor 0.5 — it gives the default (no
  extension) and, as a side effect, the IOR extension is also dropped
  (the exporter only writes IOR when a specular/transmission extension
  is present). The v1 build shipped factor 0.6 on the body and default
  (1.0) on the tube/cap/mucosa — corrected in the rebuild.
- Lips-2 / Mouth-2.002 (mucosa): clearcoat 0.5, specular 0.5 — same wet
  treatment as the tube. Eyes/teeth/nails untouched (their materials are
  already specialized).
- The specular-color TEXTURE links (Noise, and the GP mats' Noise) are
  REMOVED before raising the factor — a Noise-modulated specular at
  factor >0 is speckled highlights. The GoldenPalace images
  (Specularity/Translucency/WetMap) are UNREFERENCED by any material in
  the r6 GLB (dead data) — their absence in r7 is a cleanup, not a loss.
- No new sources, no new textures for the body — everything is already in
  the GLB. This is wiring up what's already there, not a rebuild.

## 2. What is NOT used (honest log)
- OmniFaceRig: dataset + paper, not a runnable tool; 24.7 GiB dataset not
  pulled; sample zip unextractable under the runtime execution-risk
  notice; licence FAIR Noncommercial Research. The usable takeaway is its
  published METHOD (SDF-constrained inner geometry, arXiv 2606.08043) —
  the tube already IS modelled inner geometry, so the method validates
  M1 rather than adding a step. NOT verified complete+working from this
  box; reported as such, never claimed as wired up.
- BodyParts3D M2 (rectum FMA14544 + sphincter FMA21930 STLs, pulled +
  verified, PROFILE.md): the real rectum is a curved ampulla-bulged canal
  (132 mm, ~15 mm dia at the anal end → ~40–48 mm at the ampulla). Our
  tube (100 mm, 10–12.5 mm radii) is the same order — the bore defect is
  SHADING, not profile. M2 is banked for the tract phase (rectum →
  sigmoid extension), NOT re-profiled in this round.
- M3 SDF complement (frapx glsl-sdf-volume): designed for the WEB viewer
  — bake the tube's SDF with my own BVH sampler into a 3D texture for
  three.js. Prototype AFTER the Cycles fix lands; it is not the Cycles
  fix and it does not gate V3.
- ArmorPaint: 0 B pull in r6 (43 failed attempts, EPERM flicker); not on
  the critical path — Blender is the builder, PIL is the texture tool.
  Retry later or via release asset.

## 3. Build path (my own code, Blender 4.0.2, r6 GLB in → r7 GLB out)
- build_fix_r7.py: import r6 GLB → (A) zone rebuild → (B) cleft smooth →
  (C/D) tube+cap materials → (E) body-wide materials → export r7 GLB.
- Verify (verify_fix_r7.py): 22 primitives present (or merged prim 0+18
  reported explicitly); joint names + count 731; opening preserved via the
  spread diagnostic (1.00 → 19.40 → 34.17); rim stitch ≤0.001 mm;
  untouched prims geometrically identical (max position delta reported,
  not byte identity — the exporter re-encodes); GP clearance unchanged.
- Proofs: rest 1.15 m (X stays gone) / open 0.45 m (soft tissue — THE
  gate) / spread 48f (numbers exact) / web 0.55 m (headless Chrome, one
  real attempt; then GH Actions workflow if SIGTRAP holds) / XPBD 3/3.

## 4. SSS note (recorded so nobody re-learns it)
- glTF has no SSS. The r6 SSS lived in the build blend and never reached
  the proof renders (the proof blend re-imports the GLB) and never
  shipped. The r7 softness ships as geometry + textures + clearcoat /
  specular / IOR / transmission — all honored by three.js
  MeshPhysicalMaterial via GLTFLoader, and all visible in the Cycles
  proof renders of the as-shipped GLB.

## 5. Sources + licences
| Item | Source | Licence |
|---|---|---|
| Mouth_D_2 / MicroDetail_Main | Adri's own model (already in the GLB, imgs 7/8) | Ours (model source) |
| BodyParts3D rectum/sphincter | Moerman clone of BodyParts3D/Anatomography | CC BY-SA 2.1 JP / CC BY 4.0 (data) |
| Gray's 42nd Fig 65.44 / SciELO perineum | r6 reference pack (already in repo) | © Elsevier research ref / CC BY |
| OmniFaceRig method | SIGGRAPH Asia 2026 paper, arXiv 2606.08043 | FAIR Noncommercial Research (method cited, code not run) |
| Blender Cycles Random Walk SSS | Blender 4.0.2 built-in | GPL (engine) — proof renders only |
