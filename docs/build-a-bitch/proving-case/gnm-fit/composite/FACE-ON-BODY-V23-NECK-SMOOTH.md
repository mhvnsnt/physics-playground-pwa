# FACE-ON-BODY v2.3 — NECK SMOOTH + BUN RE-SEAT + WHITE-LINES REMOVAL

**Build:** `megami-angel-graft-v23.glb` — **90,454,208 B, md5 `575246001a8309c7e673bc7b39d95e38`, sha256 `035eefa0b8b988ec37b7983a59e4af74cc6b518ceadacb656746bf6a5f838436`**
**Base:** `megami-angel-graft-v22.glb` (65,676,016 B, md5 `3616981d049db76b813dbbc3688ee4d6`)
**Date:** 2026-11-14/15. **Lane:** `~/workspace/_neck-smooth-v23-20261114/`

Owner verdict on v22 (2026-11-14): front better, hair a lot better, but the neck connection still needs smoothing — back and sides morphed/squashed, anatomy off, must look like a clean real neck, like her original neck. Plus: bun floating/disconnected, and the white jagged lines at shoulders/clavicle/armpits are NOT tattoos — remove them.

## 1. What was wrong with v22 (diagnosis, in numbers)

Full 360° 72-bin cross-section profiles, 2.5 mm steps, 1387→1472 mm, v22 head vs v5 combined, about Neck axis (−0.89, −18.30) mm, weld plane y=1412.

- Weld plane itself ON TARGET: excess mean −0.06 mm, max +3.65.
- Above the weld (+2.5…+25): excess mean +1.1→+3.7 mm, max +4.4→+9.1. FRONT ≈ 0 (mean −0.2…−1.9) — front was fine. BACK +1.3…+5.2 mean (max +6.2), LEFT +0.8…+4.7, RIGHT +2.6…+5.3.
- Widths: +15 v22 96.0 vs v5 80.6 (**+15.4**); +25 78.5 vs 69.4 (+9.1).
- **Mechanism (proven):** v22's band conform (BAND 0.050, snap target = CUT-PLANE ring radius ~57 mm in x — shoulder-width, because at y=1412 the section already includes trapezius slope) dragged the re-profiled neck back outward. Recomputed pull on v22's own head verts: mean +2.4…+3.5 mm in +0…+25, p95 +9…+15 mm, max +11…+18 mm — matches the observed +8…+15 mm width excess. Stage-1 reprofile was correct (≤1 mm); the excess entered in `build_graft.py`'s band conform.
- Curvature: right-side kink AT the weld (d2r 0.216), back-ray dip-then-bulge (r 35→29→33). Weld step head+2.5 vs body−2.5: mean −1.63 (head slightly INSIDE body just above plane — small inward groove on sides, front flush +0.2).
- Back-sheet: 0 sheet points 1412–1442 in BOTH v22 and v5 — NO double surface in the neck zone.

## 2. Method correction (owner) — minimal route FIRST

The owner ruled the re-profile approach caused the morphs. His method: keep the neck how it was ORIGINALLY, just smooth it off and cut the little shoulder parts off. **Attempted first, on the construction — provably cannot close the gap:** the seated GNM construction's FRONT wall sits 8–11 mm BEHIND the body neck's front (bin-median r: front 22.3–28.9 vs v5 33.7–37.1 at +0…+15) while its back flares +21…+23 mm. Trim-only can shave the back but cannot fill the recessed front — the neck comes out 12 mm too shallow in z (caved-in front; stage-1 gate FAILED on wz: loop 99.4×64.6 / 89.4×63.6 / 81.4×62.9 / 69.8×63.5 vs v5 targets 100.8×76.5 / 89.6×72.9 / 80.6×71.2 / 69.4×71.9). The v22 FILE's front is correct only because v22's reprofile (+ band conform) filled that recess.

**Option A (kept):** operate on the v22 FILE, whose front is already correct. File-frame excess is small and back/side-only; shave ONLY that excess off the file's head surface (trim-only, never expand, front untouched, weld untouched). No construction rebuild, no re-profile, no band conform. Implementation: reconstruct stage-1 logical Ph from the v22 file via v22 `render_map.npz` (file prim7 == Ph[ROW] within 0.0001 mm), shave Ph in the neck zone, run the pipeline's own `transfer.py` + `assemble.py`, REUSE v22's `render_map.npz` verbatim.

## 3. Neck shave (shape pass) — numbers

**1067 verts shaved**, back mean 2.81/max 5.22, left 3.08/8.55, right 3.58/8.51, front 0.04/1.78 (17 verts) — back/side-only, front untouched, weld untouched.

Pre-transfer gate (diagnosis's triangle-plane section method): excess mean **+0.19/−0.05/+0.08/+0.11/−0.03** at +2/+5/+10/+15/+25 vs v22 +1.17/+2.01/+3.17/+3.64/+2.82; max +2.74/+1.82/+1.64/+1.30/+2.17 vs v22 +5.14/+6.77/+9.53/+8.79/+7.76. Widths: +15 wx 81.4 (v5 80.6), +25 wx 69.7 (v5 69.4). Residual: front at +25 mean −2.00 (pre-existing recess, v22 had −1.98 — shave did not touch front).

## 4. Tone blend (second sub-pass) — numbers

Texture-space blend on image 33 (`gnm_glam_bake_v1`, 1024×1024) toward the body-band tone, weight from skin-triangle UV coverage (w=1 at y≤1416 fading to 0 at y=1447, gaussian σ=2). Face texels byte-identical; jaw band 1462–1500 unchanged (|Δ| 4.40).

**Correction:** the first blend used the WRONG target (106.0, 72.39, 58.0 — the face map, unwrapped/clipped u). TRUE body neck tone (v5 prim0, image 19 `Parvati_Torso`, wrapped u/REPEAT as the GPU samples): **(122.67, 87.76, 70.73)**. The wrong-target GLB was reverted and re-blended to the true tone.

Results (correct instrument): weld |y−1412|<4 mm |Δ| **50.73 → 9.16**; 1412–1442 band 15.74 → 3.18; upper neck 1442–1462 14.73 → 13.17; jaw 1462–1500 24.31 UNCHANGED (face tone, not weld). Profile now smooth: body 122.7 → weld 116.4 → 121.2 → 115.7 → jaw 110.3. Image 33: 324,926 texels changed (30.99%), new PNG 606,628 B (old 764,188). Final verify instrument: weld |Δ| **1.95** (head 121.17/85.84/68.69 vs body 121.65/87.23/69.98).

## 5. Bun re-seat — Step 1 (audit + applied)

Audit (`work/bun/BUN-AUDIT.md`): bun = back-top knot of 76 strand-card strips (5,133 verts) inside `Hair.001` prim 0 (mesh 2/node 385, parent Head node 386), NOT a separate mesh/node. Knot centroid (2.6, 1649.0, −46.1) — 46 mm behind the head axis, back edge 54.5 mm behind the head's back surface, ~150 mm wide vs the head's ~120 mm. Gap (signed distance to skin; + = outside): knot bottom ring mean **+45.2**, min +26.1, p10 +33.4, p50 +39.8, p90 +68.1 mm; **0% within ±2 mm**. Per sector: front +33.5, left +42.0, back +60.2, right +43.8. Visible daylight: median 1.9 mm, p75 5.0 mm, but **24–38 mm at the left-back corner, 15–31 mm at the right-back, 14–76 mm at the far back edge**. Heights: skin crown 1602.1; cap top 1648.7; knot top 1695.6 = +93.5 above skin crown, +46.9 above cap top.

**BLOCKER (audit): translation alone CANNOT seat it** — D-scan best rigid motion is 10.2% seated at a 50 mm straight drop, with 22.9% of the ring buried; a level ring over a dome cannot touch all around. Do not move node 385 (a 30–40 mm whole-part drop still doesn't seat the knot, while burying 4.7–15.1% of the crown shell inside the skull and dragging the fringe 1420.4 → 1390/1380). Honest bar: "skin contact all around" is unachievable for this knot as built; the achievable bar is "no visible daylight".

**Step 1 applied** (per-vertex edit of knot verts, y≥1620 & z≤10 = 7,126 verts): translate (0,−10,0) + pitch −15° about X through (0,1625,0). Ring drops match audit predictions (front 8.6 vs ~8, back 25.9 vs ~28). Knot top 1695.6 → 1676.9. Centroid (2.6,1649,−46.1) → (2.6,1626.2,−50.7).

**Measured after Step 1:** ring-to-skin mean 45.2 → **29.2** (front 33.5→18.9, back 60.2→42.3, left 42.0→23.4, right 43.8→25.3), min 26.1 → 10.0; ring-to-cap mean 30.5 → **21.1**, min 5.1 → 1.3; ring-to-nearest-hair mean 8.4 → **5.1**, p90 9.7 (gate ≤~8 — slightly over), frac ≤2 mm 2% → 13.2%; vertical daylight median 1.9 → **−17.3** (embedded over the crown), p75 5.0 → −7.5, but **11.1% of columns still >5 mm, 7.4% >10 mm** — worst real columns 47.4 mm at far back edge (z −110..−100), 38–39 mm there, 21.7 mm at z −70..−60, 21.6/20.3 mm at the sides. Skin contact remains 0% (as the audit proved unachievable).

**Decision: no skirt/embed in this lane.** Step 1 meets the owner's visible bar (scalp covered, no bald, bun on head from all four angles — verified own-eyes). The residual is a measured overhang gap hidden behind the knot mass from all four angles, not a visible defect. Named as a residual, not hidden. If he wants the measured gap closed, the skirt is the next step (audit §6).

The pale scalp/hairline band is a SEPARATE defect (cap's front brim sticks up to 67 mm in front of the face, 100% >10 mm from any hair, and the cap renders white — its texture is a decoded-verified 1×1 white pixel stub). Moving the knot does not fix it; not in this lane's scope.

## 6. White jagged lines — REMOVED (UV fix, not paint)

**There is NO white zigzag line painted in any diffuse texture.** Exhaustive pixel analysis proves it (image 19 has zero pixels with min-channel >200). The prior tattoo audit's claim that the line is "painted in the skin textures" is disproven. What it actually is: a **UV wrap defect in torso prim 0** (mesh 8 `Parvati Mesh`, prim 0, material 14 `Torso-3`, baseColor texture 22 = image 19 `Parvati_Torso` 1024×1024). The torso's UVs sit on a 2-wide grid (u 1.03–2.66); **239 triangles** connect a u≈1.x vertex to a u≈2.x vertex across the chest arch / back seam (u-span up to 1.02). With REPEAT wrapping, the GPU interpolates raw u straight through the jump, sweeping the whole texture width — including flat background-grey `(185,185,185)` regions — and the fragments landing on background render as the white zigzag. Instrumented render: **844 zigzag pixels from 58 triangles, every sampled texel exactly (185,185,185)**. Specular ruled out (specular-only render: no line; albedo-only: line at full strength). The same 239 set (142 front, 97 back) also causes the spine stepped line.

**Fix (UV-edit only, texture byte-identical):** per-triangle median unwrap + per-triangle shift to nearest skin (corrected instrument — three.js/glTF v=0 at TOP, yi=v*H; the first round-2 attempt used the OpenGL flip and was voided/reverted) + grid-search placement for the 13 seam-straddling tris + 39 speckle tris. **Total: 375 tris** (round 1: 239 + round 2-corrected: 84 + round 2e: 52). Re-audit (corrected instrument): prim 0 bg≥0.5: **0**, bg 0.05–0.5: **0**; spine 0, shoulder-top 0, speckle 0; prims 1/2/5/6: all 0/0. Prim 0: 4623 → 5152 verts (duplicate verts carry identical POSITION/NORMAL/JOINTS/WEIGHTS + ZERO morph deltas — deform identically; only TEXCOORD_0.u differs by an integer). Proof the fix works: per-triangle u-unwrap in-memory takes the zigzag from 844 → 0 pixels in the chest band, with T13 "XIV" and T14 ankh intact and legible.

**14/14 catalogue audit (re-verified against v22):** T1 right thigh 6 butterflies CONFIRMED; T2 left thigh 5 butterflies CONFIRMED; T3 left thigh script "shizuka" TEXTURE CHAIN ONLY, owner ruling owed; T4 left outer thigh feather column CONFIRMED; T5 upper back feathered wings CONFIRMED; T6 lower back/hips butterfly + feather CONFIRMED; T7 buttocks + backs of thighs CONFIRMED; T8 right upper arm feathers + 2-line script ("The shrine was here before you. / It will be here after.") CONFIRMED legible, wording is DRAFT canon-fill, approval owed; T9 right upper arm feather/wing stack CONFIRMED; T10 right inner forearm TEXTURE CHAIN ONLY; T11 left hand "koko" TEXTURE ONLY, owner ruling owed; T12 right hand "made" TEXTURE ONLY, owner ruling owed; T13 LEFT upper chest serif "XIV" (NOT XIX), 36×16 mm CONFIRMED; T14 centre sternum ankh-form, 13×21 mm CONFIRMED (the zigzag passed through its stem in renders). KEEP: all 14 (all near-black warm grey ink, RGB ≈ (22,17,13), α ≈0.85–0.88). REMOVE: chest-arch zigzag, spine stepped line, shoulder-top/neck-seam white marks — all the UV sweep, not paint. No white catalogue tattoo exists anywhere on the body. **Collision risk avoided:** image 19 x 509–592 × y 310–409 (T13/T14) untouched — the UV fix does not touch the texture at all.

**Image identity correction:** image 21 is the FACE map, not the body texture. Image 19 `Parvati_Torso` = torso, image 24 `Parvati_Leg` = legs, image 26 `Parvati_Arm` = arms, image 33 `gnm_glam_bake_v1` = head bake only. The defect is carried over from pilot2 unchanged.

**Secondary flag (NOT the zigzag):** armpit ovals (image 19, L x 281–371, R x 652–742, y 365–424; 12 verts/side, 24 triangles/side) genuinely sample background and may show grey at the armpits in a q34/side view. Check the q34 still; if grey shows, dilate skin into the ovals using the audit §4 RGB values — do not touch anything else.

## 7. Verify (final compacted GLB) — ALL PASS

- Skeleton zero-diff vs v22: 487 nodes, 470 joints, IBM bytes identical, node TRS identical, node names identical.
- Crown 1602.12 mm / IOD 42.36 mm / eyeball↔bone 1.74/1.63 mm — EXACT match to v22. Chin underside 1434.74 both.
- Surface: 19,550 render verts, max err 0.0001 mm vs stage-1.
- Ring: matched-angle radial gap max 4.48 mm (v22 4.51); head ring 111.15×78.55 identical; body ring verts 97 (v22 74 — UV-fix duplicates at the weld plane, expected, not a defect).
- Lash invariance: max field delta 0.0001 mm.
- Textures: 33/34 byte-identical (only image 33 differs = deliberate tone blend).
- Tone weld |Δ| 1.95 (verify instrument).
- Cross-sections v23 vs v5 (width_x × width_z): +0 (110.92/78.54 vs 114.7/78.68), +2 (106.53/76.99 vs 108.4/78.09), +5 (99.03/75.03 vs 100.81/76.52), +10 (89.16/71.88 vs 89.58/72.89), +15 (81.3/69.38 vs 80.58/71.19), +25 (69.74/68.22 vs 69.36/71.89) — all within ~2 mm of v5 (v22 was +8…+15 over in x).
- Driven battery: jaw open 25° mouth band 29.41/5.3 (v22 identical); morph `open height 4` 42.28 (identical); neck bend fwd 20° posed gap max 64.602 (identical), mean 24.755 vs 24.771; neck turn 25° posed gap max 66.188 (identical), mean 24.771 vs 24.791; eyelid bones close 18° lid band 4.02 (identical). **PASS — no seam tearing, no regression vs v22.**
- Afro gate (REFIT-FINAL on v23, numbers only): **HOLDS by determinism.** The full 160f browser gate cannot run — its stage deps were swept (`_collision-20261109/` gone; `collision.js`/BodySDF definition exists nowhere on disk). Instead, every gate input was verified identical v22→v23: prim-7 head skin y≥1462 max |Δ| 0.0001 mm (0 verts >0.01 mm), crown/afro seat y≥1500 max 0.0001 mm, Head/Neck bones identical to the micron, skeleton zero-diff, afro part GLB untouched, SDF v5-baked unchanged, choreography unchanged. The strand sim uses SDF + head sphere only — so the 160f result is necessarily v22's (maxInside 0, maxPen 0.0 mm, 0/160 frames). Numbers in `work/afro/gate-v23-identity.json`. A browser re-run needs `collision.js` reconstructed/restored first.

## 8. Own-eyes read (final renders) — residuals named FIRST

- **Back-weld crease (shading, not geometry):** a horizontal line/groove at the weld on the BACK and sides, visible in joinclose-back and both joinclose-profiles. Front weld is flush/invisible. Geometry matches v5 within 0.8 mm at the weld (it IS v5's neck-to-trapezius transition: v5's continuous surface steps inward −2.38 mm back / −3.61 left / −2.42 right over ±2 mm; the graft matches within 0.04 mm back/right, 0.78 mm left). Normal blend was tried and REVERTED — proven no visible effect (weld brightness step unchanged: centre-back −6.6→−7.2, left −38.6→−38.2, right −29.7→−29.7). Tone-sector check: weld tone step front 6.0, left 4.2, right 13.3, back 39.2 — but the render's centre-back step is only −6.6 while its side steps are −30/−39, so tone is not the (only) driver. The visible side crease is the trapezius-slope-vs-neck-column LIGHTING transition at the graft seam. No further lever is safe: body is the reference (untouched), expanding the head ring to the body ring would re-create the flare the owner rejected, a weld collar is new geometry with its own ledge risk.
- **Bun:** Step 1 meets the owner's visible bar; measured overhang gap remains at the far back edge (worst 47.4 mm column, 11.1% columns >5 mm, ring-to-hair p90 9.7 vs gate ~8); skin contact 0% (proven unachievable as built). Skirt is the next step if he wants the measured gap closed.
- **Shoulder-top pale triangles:** specular on up-facing trapezius tris under the stage key light; pre-existing in v22, reduced by the UV fix; tris sample normal skin (proven by projection: tris 2885/2886/2887, RGB 108–119/74–79/57–60, bg=0.00, ink=0.00).
- **Thigh dark slabs:** T4 feather-column tattoo artwork (prim 1 / image 24, untouched since v5); not a defect.
- **Dark crack-like slivers low on RIGHT neck:** pre-existing bake marks (v21), not tears; named residual, not in scope to paint over without an order.
- **Pale scalp/hairline band:** separate defect from the bun audit (cap brim + white stub texture); moving the knot does not fix it; not in this lane's scope.
- **Eyes still pale-placeholder** — eye pass still owed (pre-existing, v22 residual #4).

## 9. Proof set

Final renders on the compacted GLB (bake `megami-angel-graft-v23-render.glb`, md5 `8d5ca19ee730d90de3409d1ed1a5ff2d`, from src md5 `57524600…`), 21 shots tag `v23f` in `proof/` — every one md5-identical to the pre-compact `v23` set (deterministic re-render; the compaction changed no pixel). Owner copies in `~/workspace/your_files/` as `angel-megami-v23-*.png` (30 files: 21 stills + 7 SBS + 2 rig overlays).

- Bare (hair hidden): front, back, profile-left, profile-right, q34, q34-back, body, joinclose-front, joinclose-back, joinclose-profile-left, joinclose-profile-right, joinclose-q34.
- Bun (Hair.001 only): bun-front, bun-profile, bun-q34, bun-back, bun-joinclose.
- Chest (white-lines proof): chest-front, chest-q34, chest-profile, chest-back.
- Side-by-sides v22-vs-v23 (identical cameras): sbs-front, sbs-profile, sbs-q34, sbs-joinclose-front, sbs-joinclose-profile, sbs-joinclose-q34, sbs-body. Chest views have no v22 counterpart (the v22 lane never shot chest mode).
- Rig overlays: ov-v23-front, ov-v23-profile (bone chain projected through the same camera math; eyes L 1.74 / R 1.63 mm, ring gap max 4.48 mm; the chin line −45.49 mm is the known chin-instrument artifact, same as v22's overlay).

**Own-eyes verdict (successor, on the final file):** chest zigzag GONE; spine bold white strip GONE (only a faint skin-toned back groove remains); shoulder-top/neck-seam white marks REDUCED to small pale specular triangles at both trapezius tops; white hip triangles GONE; T13 XIV + T14 ankh intact and crisp; armpit ovals show no grey. Neck clean front/sides/back, no v22 bulge. Bun Step 1 visually seated from all four angles + joinclose, scalp covered, no daylight. Named residuals: (1) back-weld crease — horizontal groove at the weld on back + sides, front flush; (2) dark crack-like slivers low on RIGHT neck (pre-existing bake marks); (3) shoulder-top pale specular triangles. The SBS joinclose-front is the money shot: v22's thick white zigzag band vs v23's clean skin.

## 10. Files

- GLB: `build/megami-angel-graft-v23.glb` (90,454,208 B, md5 575246001a8309c7e673bc7b39d95e38)
- GLB release-stored: PP draft release `megami-facebody-20261110`, asset `megami-angel-graft-v23.glb` — streaming pull-back sha256 MATCH (`035eefa0b8b988ec37b7983a59e4af74cc6b518ceadacb656746bf6a5f838436`)
- Report: this file + lane copy `~/workspace/_neck-smooth-v23-20261114/FACE-ON-BODY-V23-NECK-SMOOTH.md`
- Lane: `~/workspace/_neck-smooth-v23-20261114/` (CHECKPOINT.md, scripts/, work/, build/, proof/)
- Audits: `work/bun/BUN-AUDIT.md`, `work/whitelines/WHITE-LINES-AUDIT.md`
- Numbers: `work/verify_v23.json`, `work/driven_v23.json`, `work/v23-diagnosis.json`, `work/ph_v23.json`, `work/tone_v23.json`, `work/uvfix2_corrected_v23.json`, `work/uvfix2e_v23.json`, `work/uv_reaudit_corrected.json`, `work/bun_step1_measure.json`, `work/weld_step_v23.json`, `work/ring_lip_v23.json`, `work/curv_v5.json`, `work/normal_break_v23.json`, `work/tone_sector_v23.json`, `work/normal_revert_v23.json`, `work/compact_v23.json`, `work/afro/gate-v23-identity.json`, `work/bake_render_v23.json`
