# ROUND 7 — Bore material-isolation diagnostic REPORT
Date: 2026-11-20 ~23:30–00:00 EST. Method: my own Blender script (diag_bore_r7.py),
fresh import of the shipped r6 GLB (sha 83133230…), open pose rebuilt from
rim_dense.json (same math as the r6 proofs), r6 framing (0.45 m, dz 0.02,
lens 50, Key 2.5 / Fill 1.2 / Rim 1.5 suns, grey world). 10 renders, all
landed with verified bytes (EPERM flicker forced a size+PNG-magic re-render
check; Workbench aborted on EGL — matid/flat were redone as Cycles
emission overrides, no GL needed).

## Verdict — three named causes (no guessing, each seen in isolation)

### 1. FLAT TAN PANEL ABOVE THE HOLE = PerianalZone (mat 20) band faces
- Matid: the panel is GREEN = zone. Solo_ring shows the same panel as a
  large flat quad standing above the hole.
- Numbers (GLB direct read): zone faces mean 3.14 mm², median 1.73 mm²,
  MAX 55.96 mm² (top 12 faces 11–56 mm²). Ring/tube faces mean 0.33 mm².
  The biggest zone faces are ~170× the ring faces. A single face spans
  the whole designed 7 mm band width.
- Cause: r6 selected the zone by Torso-3 face-centre (within 7 mm of the
  centreline) — the Torso-3 cleft up the fold is COARSE, so whole big
  quads were grabbed. The band is wider/flatter than designed.
- Albedo is NOT the problem: wrapped UV sampling from the GLB gives zone
  albedo light skin (232, 180, 148). (The white zone in diag_flat.png is
  MY diagnostic artifact — IMG_MAP missed the zone's texture link through
  its COLOR_0 MixRGB chain — not a model defect. Verified by direct
  sampling, not by the flat pass.)
- Light-invariant: identical under Key-only, Rim-only and control → NOT
  a lighting artifact. It is GEOMETRY.

### 2. BLACK HEXAGONAL VOID + PALE GREY LOWER WALL = RectalTubeInterior (mat 18)
- Solo_tube: pink outer rim (fine) + black hexagonal hole + pale grey
  lower inner wall. The tube's own texture (img 20) IS dark brown in the
  upper interior and pale grey below — the M5 radial falloff baked in.
- The tube's normal map is the CAP GRADIENT image (mat 18 normal =
  texture 37 = img 21 RectalInteriorGradient, 256×256). A colour gradient
  used as a tangent-space normal map gives near-uniform fake normals →
  flat shading. (Pre-existing DAZ-import pattern — several materials use
  non-normal images as normals — but for OUR built tube it is wrong.)
- specularFactor 0, specularColor [0,0,0] — ZERO specular. The bore has
  no wet sheen at all. The upper wall gets no light; SSS 0.45 (r6, Cycles
  blend only — see §4) never reached the proof renders.
- The hexagonal outline = the rim silhouette from the 4-bone sphincter
  pull + the ragged torso hole edge behind it (cause 3).

### 3. RAGGED HOLE EDGE + PALE BACKFACE PATCHES = Torso-3 (mat 0) hole boundary + GP_Torso_Back-1 (mat 17)
- Solo_torso: the body's orifice hole is a DARK RAGGED ZIGZAG; pale
  light-grey patches left/right of the hole are the torso's inner
  backfaces seen through it.
- Matid: cyan (GP_Torso_Back-1, the cleft-floor patch) sits left and
  right of the hole at the rim.
- Cause: round-3 cleft subdivision + the hole cut left a jagged boundary
  loop. The ring sits on the surface (0.0004 mm) but the hole edge peeks
  past it at the hexagon's points.

### NOT defects (cleared by isolation)
- Cap (mat 19): solo renders as a smooth soft pink pill — reads as soft
  tissue already. Its flat pink band in the control is the cap seen
  edge-on through the opening. Keep it.
- Tube outer pink rim: fine.
- Zone albedo: light skin (232,180,148) — fine; the problem is its faces.
- Lights: Key-only and Rim-only are indistinguishable from control —
  no lighting fix exists for this defect.

### 4. SSS never shipped (r6 knew this, recorded here plainly)
- build_stage2_r6.py: "SSS/roughness tweaks affect the Cycles proofs
  only (the glTF exporter does not carry SSS); the baked falloff is what
  the web build shows." The r6 proof blend re-imported the GLB, so the
  SSS never reached even the proof renders. The shipped GLB carries only
  PBR + KHR_materials_specular/clearcoat/transmission/ior.
- Consequence for r7: the softness MUST ship in the GLB — geometry +
  textures + the PBR levers three.js honors (clearcoat, specular, IOR,
  transmission/thickness). Cycles-only SSS is decoration, not the fix.
  The r7 gate renders the GLB as-shipped.

## What the fix must do (see DESIGN-V3.md)
1. Rebuild the zone band as a clean even strip (~0.3–1 mm² faces)
   following the traced centreline — same anatomical selection, fixed
   tessellation. 2. Smooth the Torso-3 hole boundary + cleft faces
   (boundary loop locked, stitch preserved). 3. Tube: real mucosal
   texture (Mouth_D_2 + MicroDetail_Main, both already in the GLB) with a
   soft falloff that does not crush to black; real normal map
   (MicroDetail_Main); wet PBR (clearcoat + specular + slight
   transmission). 4. Cap: MicroDetail normal + moist clearcoat (keep its
   gradient). 5. Body-wide: the same three-layer stack on the body
   materials (subtle specular from 0, clearcoat sheen, existing normal
   maps) — skin values, not mucosa values.
