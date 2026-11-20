# DESIGN — Round 6 Phase 2 (V2 fix): the material-zone method

**Date:** 2026-11-20. **Status:** V2 BUILT 2026-11-20 ~19:31 EST (GLB sha 83133230…), proofs in progress.
**Governs:** the V2 upgrade of APPROVED BASELINE v1 (r5 GLB, opening 1.00 → 19.40 → 34.17 mm — FROZEN, untouched).
**Key lesson (survey PR #283):** perianal darkening is a **separate material zone following the anatomy** (up the middle, up the cleft, and around — never out to two sides), **NOT a painted radial gradient**. No more formulas, no more hand-tooled shapes. Every part of the fix comes from a pulled-in real source, logged honestly.

## 0. What is wrong and what changes

| r5 defect | Cause (proven) | V2 change |
|---|---|---|
| Two dark diagonal wings (the X) | UV-splat disc: 25 mm radial disc in 3D landed as two far-apart cheek patches in UV space (1,713 px wide × 55 px tall, gap in the middle); per-vertex splats render as dashes | Zone = faces selected from the model's OWN cleft geometry; darkening is a per-vertex COLOR_0 mask on those faces, NOT a texture |
| Scale too big (25 mm) | Invented disc radius | Zone is TIGHT: halo ~10–12 mm around the verge + cleft band ~6–8 mm wide, up ~30–40 mm. Extents in `zone_params.json`, owner-gated visually |
| Bore reads as a flat hexagonal hole | Flat shading on tube/cap, no depth cue | Radial darkening + AO inside the tube (M5) + Random Walk SSS on tube (mat 7) + cap (RectalInterior, mat 18) |
| 27 sharp cleft-fold edges (NOT flipped — corrected 2026-11-20 ~19:2x, see §5) | Sharp concave folds where the cheeks nearly touch (edge-direction test: 0/27 same-direction = consistent winding) | NO flip — nothing to fix; softening comes from zone shading + SSS, never from flipping faces |
| Slit-pole dihedral max 66–70° | Tessellation limit at the poles | Only if it serves the soft read — do NOT chase the number. The V2 gate is the LOOK (soft tissue at 0.45 m), not the angle |

## 1. The zone — geometry (anatomical selection, NOT a disc)

Source data: Torso-3 mesh in `round5/stage1/smooth_stage1.blend` ("Adri Mesh"), SPOT (0, 0.1638, 0.9125) from `build_measurements.json`.

1. **Cleft centreline trace (from the model's own geometry):** for y-levels from SPOT.y upward in 1 mm steps, take the Torso-3 vert with the smallest |x| among verts within 30 mm of the spot's (y,z) neighbourhood — the floor of the buttock fold. This is the centreline the darkening follows. It is traced, not invented.
2. **Zone faces:** a Torso-3 face belongs to the zone if its centre is within `halo_r` (10–12 mm) of SPOT **OR** within `band_w` (6–8 mm) of the traced centreline for y in [SPOT.y, SPOT.y + band_len] (band_len ~30–40 mm). Faces must also be on the skin surface (material index 0 — the same filter the r5 diag used: `0 in _vmat`).
3. **Split:** `bmesh` separate — the zone faces become a new mesh object `PerianalZone` (same object transform, same vertex groups/weights, same UVs — separation preserves all three). Torso-3 keeps the rest. The split is a TOPOLOGY operation on real geometry, not a paint operation.
4. **Feather mask (COLOR_0):** per zone vertex, mask = cosine feather from `verge_ratio` (0.70) at the inner edge (verge / centreline) to 1.0 at the zone boundary. The feather is an interpolation profile only — the SHAPE (which verts are in) is anatomical. Mask is stored as the vertex-colour attribute COLOR_0 = (mask, mask, mask, 1.0). Values are in [0.70, 1.0] — no >1 values, no invented colours.
5. **Zone material `PerianalZone`:** Principled BSDF. Base Color = the SAME torso diffuse image (Adri's own albedo, untouched — the image mat 0 already uses) multiplied by COLOR_0 via an Attribute node → MixRGB (Multiply). Random Walk SSS (see §3). Roughness = copied from mat 0's Principled node (measured, same as round 4/5 cap). **No new painted texture exists anywhere in this fix.**

## 2. The ratio — carried, labelled, swappable

- Adri's own base torso diffuse MEASURED (2026-11-20): perianal band vs adjacent cheek ratio ≈ **1.0** — no darkening is baked into the source texture. The shade ratio MUST come from outside.
- No published perianal-vs-buttock melanin-index ratio exists in the reachable literature (Han et al. 2024, PMC10772469, measured 100 points incl. groin/crotch/lower hip — NO perianal point; forensic papers measure inner-thigh L* only).
- **Carried value: verge multiplier 0.70** — the r5 owner-seen depth. The owner objected to r5's placement/scale, NEVER to its depth. Carried and LABELED as such (not a measured real-skin ratio) as a single parameter `verge_ratio` in `zone_params.json`.
- **Replacement queued:** the true ratio comes from the browser-lane pull — Digital Reality Lab free full-body sample (digitalrealitylab.com/sample-model/, commercial-use OK with credit) as primary, 3D Scan Store free bodybuilder scan as backup. Measure perianal vs cheek albedo from the real scan textures, drop the number into `zone_params.json`, rebuild. The build script takes the ratio as a parameter, never an invented constant.

## 3. SSS — Random Walk Skin (Blender Cycles, in-engine)

Blender 4.0.2 is on disk; Random Walk SSS is built into Cycles — no download. The zone, tube, and cap materials use Principled BSDF with:
- Subsurface method: **Random Walk** (the survey's free choice — the one to use).
- Subsurface weight / radius / colour: start from the survey's three-layer recommendation (albedo variation + displacement at 3 scales + cavity/AO + roughness variation + SSS colour), tuned against the proof renders by own eyes. Exact values land in `zone_params.json` with their source (survey §b + Blender defaults), NOT invented.
- MetaHuman is the measurement bar (scanned proportions + layered SSS + dual-lobe specular) — method only, engine not pulled.

## 4. Bore soft-tissue shading (M5 + SSS)

- Radial darkening + AO inside the tube (mat 7, "Mouth-2.002" — the tube's existing material): darken the tube's inner surface with depth (s → 100 mm), so the bore reads as soft darkness, not a flat grey/tan wall + black void.
- Random Walk SSS on tube + cap (RectalInterior, mat 18) — same params as the zone.
- The cap gradient (round 4, colours measured from Mouth_D_2) stays — it is already real-source.
- Slit-pole dihedral: only if the 0.45 m close-up still reads hard AFTER the shading lands. The gate is the look, not the number.

## 5. Flipped triangles (27) — CORRECTED 2026-11-20 ~19:2x EST: THEY ARE NOT FLIPS

**The round-5 "27 flipped cleft triangles" is WRONG — overturned by a definitive edge-direction test on the pristine r5 stage-1 blend.** In a consistently wound mesh the two faces sharing an edge traverse it in OPPOSITE directions; a genuinely flipped face makes them traverse it the SAME direction. Result: **0 of the 27 bad edges are same-direction — ALL 27 are opposite-direction = consistent winding, sharp concave folds** (the cheeks nearly touch, so fold-floor faces are nearly parallel and opposite-facing, up to 180° dihedral, legitimately). `recalc_face_normals` flipping 0 was correct all along. The neighbour-vote flip (13 faces) and island flip (7 faces) in earlier round-6 runs were flipping CORRECT faces — both REMOVED from `build_zone_r6.py`; the zone blend was rebuilt clean (0 flipped). The radial-dot "outward" test is ALSO invalid in a concave fold (1,566 faces near the spot fail it — absurd). **The 27 count is now reported as fold sharpness, not a defect; the visual softening comes from the zone shading + SSS, never from flipping.** The diag on the shipped r6 GLB confirms: cleft >90° edges 27, genuinely inconsistent winding 0.

- ~~`bmesh.ops.recalc_face_normals` on the Torso-3 mesh ONLY~~ — NOT DONE, and must not be done: there is nothing to fix. No face in the cleft is flipped.
- Verify by recounting >90° dihedral edges within 30 mm of SPOT (method in `round5/scripts/diag_surface_r5.py` — it reports edges, not triangles). Target: 0 genuinely inconsistent edges (holds: 0 on the shipped r6 GLB); the 27 sharp-fold edges are expected and reported as fold sharpness.

## 6. Pipeline changes (concrete)

- **New script** `round6/scripts/build_zone_r6.py` — runs inside the stage-2 build (or as a pre-stage-2 step on `smooth_stage1.blend`): cleft trace + zone selection + split + COLOR_0 mask + PerianalZone material + winding CHECK (edge-direction test; no faces flipped — see §5). Writes `zone_params.json` (all parameters, all sources) and `zone_report.json` (face count, vert count, mask range, centreline points).
- **Extend `splice_final_r5.py` → `splice_final_r6.py`:** the zone object is appended as an EXTRA primitive (like ring/tube/cap — the splice already appends primitives). `copy_material` handles the zone material (it already handles baseColorTexture). NOTE: the r5 splice swaps mat 0's baseColorTexture to the gradient PNG — **that step is REMOVED in v6** (the zone replaces it; mat 0 keeps Adri's ORIGINAL diffuse).
- **Extend `verify_final_r5.py` → `verify_final_r6.py`:** primitive indices shift 18/19/20 → 19/20/21 with the added zone primitive; Torso-3 POSITION count changes with the split; untouched-primitive byte-identity still applies to the others. ADD: zone primitive has COLOR_0 accessor; zone material has baseColorTexture = the original torso diffuse; mat 0's baseColorTexture is the ORIGINAL (not the gradient PNG).
- **Reuse unchanged:** `build_stage2_r5.py` (ring/tube/cap — opening frozen), `proof_spread_r5.py`, `build_proof_blend_r5.py`, `web_capture_r5.py`, `gen_fsmp_anus_r5.py` / XPBD harness, `round5/stage1/*` (all inputs present).
- **Risk — COLOR_0 export:** the glTF exporter must carry COLOR_0 + baseColorTexture on the zone primitive (three.js multiplies them at runtime). The node tree uses an Attribute node so the exporter sees the colour; the verify script checks the accessor exists; the web close-up proof CONFIRMS it renders. **Fallback if the exporter drops COLOR_0:** bake the mask to a grayscale texture RASTERIZED from the vertex mask via the existing UVs (shape still anatomical — derived from the vertex selection, not painted) and multiply in the node tree. The fallback is logged if used.

## 7. Proofs (gates — own eyes, every one)

Textures ON, 720p min, 24 fps min. Parent own-eyes gate before anything reaches the owner.
1. **Rest still 1.15 m — THE X MUST BE GONE** (pass/fail). Darkening, if visible, runs as a tight halo + a narrow band straight up the cleft — no diagonal wings.
2. **Open close-up 0.45 m** — soft tissue, not a hexagon; bore reads as soft darkness.
3. **Web close-up 0.55 m** — zone + COLOR_0 render correctly in three.js.
4. **Spread re-shoot** — numbers must match the baseline: 1.00 → 19.40 → 34.17 mm.
5. **XPBD 3/3 PASS** (unchanged harness).

## 8. Landing

PR to mhvnsnt/physics-playground-pwa (stdin-payload helper `round6/payload/api_pr_gh_r6.py` — NEVER temp JSON files), release with GLB + proofs, read back EVERY payload file from main by sha256, SMOOTH-REPORT.md round-6 section (history kept — the BASELINE v1 section stays), `anus` preset only if values change.

## 9. Pull-in status (honest log — see CHECKPOINT.md for the full record)

- Gray's 1918: 5/5 tiles pulled (public domain). Visible Human: NLM + archive.org file hosts BLOCKED from this VM; Eve_Body/Eve_Abdo retry loop running. OmniFaceRig: cloned, licence corrected to FAIR Noncommercial Research, dataset NOT pulled (24.7 GiB + licence). Geneva STLs: paper pulled, STLs are journal-supplementary — browser re-pull. Random Walk Skin: in-engine, no download. 3DSS/3D.SK: browser route (signup/checkout). ArmorPaint: clone failed 43 attempts (EPERM flicker) — NOT on the critical path (Blender is the primary builder); retry later or via release asset. MetaHuman: method-only.
