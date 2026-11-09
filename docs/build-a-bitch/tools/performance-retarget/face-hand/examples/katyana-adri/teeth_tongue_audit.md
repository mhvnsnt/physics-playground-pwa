# TEETH + TONGUE GEOMETRY AUDIT — Adri rig (for Adri performance v2 redo)

- Date: 2026-11-09 · Read-only audit (no model modified). Method: direct GLB binary parse (JSON + BIN chunks), skin-weight extraction, head-local transform via the `head` joint's bind world matrix, per-primitive material/texture sampling, vertex-distribution plots.
- Units: metres in tables as stored; mm in prose. Head-local axes: X = left(−)/right(+), Y = up, Z = back(−)/front(+), origin at the `head` joint, bind (rest) pose.

## Files audited — BOTH

| File | Bytes | Verts | Tris | Skin joints |
|---|---|---|---|---|
| Working `www/Adri_small.glb` | 14,509,328 | 22,852 | 40,674 | 727 |
| Shipping `examples/adri/Adri.glb` (local repo copy at `~/workspace/_adri-anim-20261109/repo/examples/adri/Adri.glb`) | 4,199,500 | 22,852 | 40,674 | 727 |

Shipping size confirmed against GitHub: `gh api repos/mhvnsnt/physics-playground-pwa/contents/examples/adri/Adri.glb --jq .size` → **4,199,500**, exactly the local copy's byte size. **Every per-bone vertex count and bounding box below is identical (to 4 dp) in both files** — the shipping file is the same geometry/weights with textures recompressed (WebP 1024² vs PNG/JPEG 2048²). Numbers below are therefore valid for both.

**Structural correction to the brief:** Adri is one *mesh* but **18 primitives, one per material zone** (Genesis-style material segmentation), all sharing the one 727-joint skin. This matters: teeth and tongue live in dedicated material primitives —

- Primitive 3, material **`Teeth-2.002`**: 1,454 verts = **720 upperTeeth + 734 lowerTeeth, every vert hard-weighted 1.0** to its teeth bone (weight sums exactly 720.0 / 734.0; zero bleed to any other bone).
- Primitive 7, material **`Mouth-2.002`**: 1,061 verts = gums/inner mouth (344 upperTeeth-w≥0.5, 314 lowerTeeth-w≥0.5, 72 lowerJaw-w≥0.5) **plus the entire tongue** (all tongue-weighted verts are in this primitive).
- Primitive 2, material `Lips-2`: 204 verts.

## 1. Skin-weight counts and bounding boxes (head-local, metres)

| Bone | w ≥ 0.5 | w ≥ 0.25 | BBox min (x,y,z) | BBox max (x,y,z) | Size (x×y×z) | Centroid |
|---|---|---|---|---|---|---|
| upperTeeth | **1,064** | 1,072 | (−0.0303, −0.0147, 0.0549) | (0.0304, 0.0075, 0.1131) | 0.0607 × 0.0222 × 0.0582 | (0.0001, −0.0046, 0.0892) |
| lowerTeeth | **1,048** | 1,065 | (−0.0311, −0.0279, 0.0476) | (0.0312, −0.0023, 0.1099) | 0.0623 × 0.0256 × 0.0623 | (0.0001, −0.0138, 0.0880) |
| tongue01 | 35 | 45 | (−0.0199, −0.0276, 0.0502) | (0.0202, −0.0055, 0.0730) | 0.0401 × 0.0221 × 0.0228 | (0.0001, −0.0155, 0.0621) |
| tongue02 | 36 | 56 | (−0.0192, −0.0262, 0.0745) | (0.0196, −0.0045, 0.0862) | 0.0388 × 0.0217 × 0.0116 | (0.0002, −0.0147, 0.0811) |
| tongue03 | 26 | 46 | (−0.0169, −0.0213, 0.0883) | (0.0173, −0.0070, 0.0997) | 0.0342 × 0.0143 × 0.0113 | (0.0002, −0.0139, 0.0929) |
| tongue04 | 21 | 38 | (−0.0118, −0.0162, 0.1018) | (0.0121, −0.0106, 0.1079) | 0.0240 × 0.0056 × 0.0061 | (0.0002, −0.0134, 0.1043) |
| **tongue all (union)** | 118* | **136** | (−0.0199, −0.0279, 0.0452) | (0.0202, −0.0045, 0.1079) | 0.0401 × 0.0234 × 0.0628 | — |
| lipUpperMiddle | 57 | 83 | (−0.0116, −0.0125, 0.1148) | (0.0121, 0.0071, 0.1282) | 0.0237 × 0.0196 × 0.0134 | (0.0003, −0.0013, 0.1240) |
| lipLowerMiddle | 45 | 80 | (−0.0105, −0.0304, 0.1140) | (0.0109, −0.0126, 0.1244) | 0.0214 × 0.0179 × 0.0103 | (0.0002, −0.0232, 0.1195) |
| ALL lip bones (10) | 214 | 389 | (−0.0311, −0.0304, 0.1009) | (0.0315, 0.0071, 0.1282) | 0.0626 × 0.0375 × 0.0274 | (0.0002, −0.0121, 0.1168) |

\* union at ≥0.5 = 35+36+26+21 = 118 (disjoint, hard-segmented rings).

Teeth-prim-only subsets (the actual crowns, excl. Mouth-prim gum verts): upper 720 verts, bbox z 0.0557–0.1131, y −0.0147–0.0042 (18.9 mm tall band); lower 734 verts, bbox z 0.0535–0.1099, y −0.0230–−0.0023 (20.7 mm tall band).

Bone origins (head-local): upperTeeth (0.0003, 0.0005, 0.0804) · lowerTeeth (0.0002, −0.0110, 0.0785) · tongue01 (0.0001, −0.0233, 0.0601) · tongue02 (0.0002, −0.0148, 0.0701) · tongue03 (0.0002, −0.0125, 0.0826) · tongue04 (0.0003, −0.0121, 0.0949) · lipUpperMiddle (0.0003, −0.0022, 0.1177).

**Position vs lips (rest):** frontmost teeth verts reach z = 0.1131 (upper) / 0.1099 (lower); lip front surface reaches z = 0.1282. **Teeth sit 15.1 mm (upper) / 18.3 mm (lower) behind the lip front surface**, inside the cavity — confirmed in the side-profile plot. Vertically the rows straddle the lip band: upper crowns y −14.7…+4.2 mm vs upper-lip-middle y −12.5…+7.1 mm; lower crowns y −23.0…−2.3 mm vs lower-lip-middle y −30.4…−12.6 mm. At rest the mouth is closed over them (upper crown bottom edge ≈ −14.7 mm, lower crown top edge ≈ −2.3 mm — the rows overlap vertically by ~12 mm in projection because the upper row hangs in front of the lower row along the arch, normal closed-bite overbite arrangement).

## 2. Tooth-row geometry — REAL individual teeth, not a blob

Plots (vertex scatters, head-local mm):
- `audit_plots/teeth_top_front.png` — all teeth-weighted verts, top + front
- `audit_plots/teethprim_top_front.png` — Teeth-material primitive only, top + front
- `audit_plots/mouth_side_profile.png` — teeth + tongue + lip middles, side
- `audit_plots/tongue_side_top.png` — tongue, side + top

Evidence:
- **Top view is a clean U-shaped dental arch** (two nested arches, upper slightly outside/front of lower), arch width 59–62 mm, depth 54–58 mm. Not a filled blob — the interior of the U is empty except a sparse regular grid of Mouth-prim verts (palate/floor, see below).
- **The Teeth/Mouth base-colour texture is a per-tooth UV atlas**: ~32 separate tooth-shaped UV islands (molars with cusp crosses at the corners, premolar pairs, tall incisor pairs in the middle rows) on a pink gum background — one island per individual tooth. Geometry follows the same segmentation: front-arch vertex density along X is strongly clustered (24-bin histogram of upper-front verts alternates 27–34-vert clusters with 2–8-vert gaps = inter-tooth gaps).
- Triangles fully inside the ≥0.5 regions: upper 1,694, lower 1,668 — a fully meshed surface, not a point shell.
- Caveat: the *free edge* is smooth at coarse scale — upper crown bottom edge across 14 X-bins ranges only −8.3…−14.7 mm (6.4 mm total, driven by the corners rising; std 2.0 mm), i.e. tooth separation reads from the individual tooth bodies/UV islands and shading, not from a deeply scalloped edge silhouette. Front segments: 316 upper-front verts (z > 0.095) span x −22.8…+23.1 mm, y −14.7…+0.9 mm.
- The extra ~344/314 teeth-weighted verts in the Mouth primitive are the **gums and inner-mouth walls** around the crowns (they extend the upper region to z 0.0549 and add the palate grid visible inside the arch).

**Verdict: teeth geometry PRESENT and genuinely modelled as individual tooth rows along an arch (Genesis-style dentition), not a smooth blob/gum strip.**

## 3. Materials / textures — teeth WILL read as teeth (ivory, not bright white)

- Adri_small: **18 materials, 20 images, 36 textures**. Shipping: 18 materials, 20 images, 20 textures (WebP). **No `COLOR_0` vertex colours in any primitive** — all colour distinction is texture-driven.
- Dedicated materials exist: `Teeth-2.002` (roughness 0.5) and `Mouth-2.002` (roughness 0.5). In Adri_small both share the **same base-colour image** (texture sources both → image 7, 2048² PNG): the mouth atlas shown by the thumbnail — pink gums/mouth interior with ivory tooth islands.
- Sampling (UVs are UDIM-offset: teeth UV u ∈ 4.03–4.97, sampled at fractional part against the Teeth material's own texture):
  - Teeth verts: mean RGB **(191, 152, 143)**, median (193, 167, 149).
  - Teeth faces (area-weighted barycentric sample, 4,000 pts): mean **(192, 154, 144)**, p10 (183, 118, 120) = gum pink, p90 (201, 181, 167) = tooth ivory.
  - Brightest tooth-island pixels: **(204, 183, 172)**. Whole-image maximum luminance is only 204.7 — **the texture contains no pure/bright white anywhere** (0.0% of pixels pass an all-channels > 200 near-white test).
  - References: gum/mouth background ≈ (153, 95, 97)–(175, 115, 116); Lips material mean (180, 115, 106); Face skin mean (203, 160, 140).
- Read: tooth crowns are **ivory/cream (R−B ≈ 32) vs saturated pink gums (R−B ≈ 60–80) and darker pink-red lips** — hue/saturation contrast is clear, brightness contrast is modest (ivory lum ≈ 186 vs gum ≈ 130 vs skin ≈ 168). Opened teeth will read as teeth by shape + pink-vs-ivory contrast, but they will **not** pop bright-white; under dim/flat lighting they could wash toward skin tone. If the v2 redo needs high-visibility teeth, that is a texture/material tweak (whiten the tooth islands), not a geometry problem.

**Verdict: teeth READABLE as teeth — dedicated Teeth material + per-tooth ivory islands on pink gum; reason for the one caveat: the atlas's lightest value is (204, 183, 172), i.e. ivory, never white.**

## 4. Tongue dimensions (rest, head-local)

- **Length:** vertex extent z 0.0452 → 0.1079 = **62.8 mm** along the mouth axis (PCA main-axis length 63.1 mm, PC1 ≈ +Z). Bone chain tongue01→tongue04 origins: segments 13.0 + 12.7 + 12.3 = **38.0 mm**; farthest tongue vert is **49.0 mm** from the tongue01 origin; tip verts extend **13.0 mm** past the tongue04 origin (z 0.0949 → 0.1079).
- **Shape:** top view is a recognisable tongue blade — rounded tip at front (z ≈ 108 mm, just 5 mm behind the lower-teeth front and ~20 mm behind the lip front), widening body, ring-segment cross-sections visible in side view (one loop per bone segment). Sparse but real: 136 verts at w ≥ 0.25.
- **Cross-section by segment (bbox of each bone's ≥0.5 region, width × height):**
  - tongue01 (base): **40.1 × 22.1 mm** (depth extent 22.8 mm)
  - tongue02: 38.8 × 21.7 mm
  - tongue03: 34.2 × 14.3 mm
  - tongue04 (tip): **24.0 × 5.6 mm** (30.6 × 10.6 mm at ≥0.25)
  - Front-third thickness from the side scatter: ≈ 11 mm.
- **Collision reference (lip gap):** mouth/lip overall width 62.6 mm (all-lips bbox); upper- vs lower-lip-middle centroids are **21.9 mm apart vertically** at rest (−0.0013 vs −0.0232); lip front at z = 0.1282 vs tongue tip at z = 0.1079 → tip sits 20.3 mm behind the lip surface at rest. The tongue tip cross-section (≈24–31 mm wide × ≈6–11 mm thick) is well inside the 62.6 mm mouth width; protrusion clearance is governed by jaw opening vs the tip's ~11 mm front thickness, not by width.

**Verdict: tongue geometry PRESENT and correctly proportioned — 62.8 mm long, 40.1 mm wide at base tapering to a 24.0 × 5.6 mm tip, 4-bone chain with 38.0 mm of bone span + 13.0 mm tip overhang. Low vertex count (118 at w ≥ 0.5) means deformation will be coarse/faceted on close-ups.**

## 5. Verdict summary

| Item | Verdict | Exact reason |
|---|---|---|
| Teeth geometry | **PRESENT — real individual tooth rows** | 1,454-vert dedicated Teeth primitive, hard-weighted 720 upper / 734 lower; U-arch distribution; ~32 per-tooth UV islands; 1,694/1,668 in-region triangles |
| Teeth readability | **READABLE (ivory, not white)** | Dedicated `Teeth-2.002` material; crowns sample (192, 154, 144)–(204, 183, 172) ivory vs (153, 95, 97) pink gum; no bright-white pixel exists in the atlas (max lum 204.7) |
| Teeth placement | **Inside cavity, behind lips** | Front teeth z = 0.1131 vs lip front z = 0.1282 → 15.1 mm behind lip surface at rest |
| Tongue geometry | **PRESENT — real blade, coarse mesh** | 62.8 mm length, 40.1 mm base width, ring-segment structure, 4-bone chain; only 118 verts at w ≥ 0.5 |
| Shipping = working | **YES, geometrically identical** | Same 22,852 verts / 40,674 tris; every count & bbox matches to 4 dp; only texture compression differs (WebP 1024² vs 2048²) |

Plots: `audit_plots/teeth_top_front.png`, `audit_plots/teethprim_top_front.png`, `audit_plots/mouth_side_profile.png`, `audit_plots/tongue_side_top.png` (all in `~/workspace/_adri-performance-v2-20261109/audit_plots/`).
