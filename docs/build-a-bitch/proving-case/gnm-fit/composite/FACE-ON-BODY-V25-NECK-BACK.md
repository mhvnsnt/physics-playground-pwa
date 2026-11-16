# Face-on-body V2.5: neck-back fix (extend the back of the neck up, restore the full tattoo)

Owner order 2026-11-16 02:33 EST, on the v23 back-of-neck close-up: "Fix that and the
attis got cut maybe u can extend the back of the neck up where it was cut to bring the
full tattoo and fixed neck back but just in the back and in the sides in the back."
Base: **v24** (PR #186, bun-fixed; GLB `megami-angel-graft-v24.glb`, 90,454,208 B,
md5 `6bcaff140e58d967989527eb365b840f`). This is v25 — the v24 GLB + the neck-back
patch only. Front untouched, bun untouched, face untouched, tattoo ink unchanged
(visibility restored, never redrawn).

## What was wrong (v24, parent own-eyes + measured)
1. Horizontal groove/crease across the back of the neck at the 1412 weld, running onto
   both sides.
2. Step/ledge at the base of the neck where it meets the trapezius.
3. Back tattoos CUT OFF at the top — the upper-tier neck feathers (behind the ears
   down to the nape) were completely gone (bare skin), and the middle-tier feather
   tops were sliced flat at the 1412 weld.
4. Dark crack-like slivers low on the right neck (pre-existing bake marks — secondary).

## Diagnosis (measured, before building)
- The tattoo IS cut by the geometry cut: v5 torso back ink tops at y=1492.9 mm
  (centroid) / TRUE top 1501.2 mm; v24 torso back ink tops at 1409.5 mm.
  **~92 mm of tattooed neck surface missing** (1412→1501). Extension zone is exactly
  the back half (phi −180..0); front half needs nothing.
- The crease is a seam sitting on v5's own anatomy step: back-ray r(y) drops ~3 mm
  per 5 mm height at 1410–1420 (v5's steep neck-to-trapezius taper) + tone step +
  normal break. v5's own render shows NO groove at 1412. Moving the seam to ~1505
  puts it on smoother upper neck AND leaves the taper zone rendered by ONE
  continuous v5 surface. Crease cause removed, not painted over.
- v5 torso back surface reaches y=1604 — source surface for the whole extension
  EXISTS in v5. No reconstruction needed.
- Compatibility: v24 body == v5 torso below the weld EXACTLY (200 sampled verts
  match to 0.0 mm); skeleton untouched (extension reuses v5 skinning); crown
  1602.12 / IOD 42.36 untouched (head above the weld unchanged).
- The v5 torso's FRONT-neck UVs are background/garbage (in v5 that region hides
  behind the head) — so the extension is restricted to the back half only, and
  the head is NEVER trimmed at the sides (its edge stays at 1412, v23's edge).
  Trimming the head at the sides opened a black hole in the neck side (v25d/e,
  rejected by own-eyes gate).

## Method (owner's, executed as given)
Extend the back + back-sides of the neck UP to the v5 original line:
- Weld line (ink top + 4 mm margin, per sector): 1412 across the front half; rises
  through the back half to **1505 at centre-back**; 1495 at −60..−45; 1493 at
  −30..0; 1485 at −150..−135; 1476 at −180..−150; 1421 at −120..−90.
  `weld_y(phi) = 1412 + 93*((1−sin(phi))/2)^0.25`.
- Extension = v5 torso triangles clipped to y≥1412, y≤weld(phi), phi in the back
  half; head trimmed below a trim line that is 1412 at the sides/front and
  weld_y only in the back sector [−150,−30] (smooth window).
- Ease: extension's top ~20 mm eases radially to the head's radius at the weld
  (max ease 5.17 mm, within the v23 shave's proven range); ink is 4 mm below the
  weld, so the tattoo is untouched by the ease.
- Welded zipper strip along the visible seam (union of both boundaries' vertex
  phis — no T-junction gaps); strip head-side attributes from the HEAD mesh,
  UVs from the extension boundary (body texture space).
- Tone blend NOT needed: new-seam tone |Δ| R 5.8 (head band vs body band) — the
  blend made it worse (R 35.9) and was discarded.

## Numbers before / after
| measure | v24 (before) | v25 (after) | v5 (ground truth) |
|---|---|---|---|
| back ink centroid max (mm) | 1409.5 | **1492.9** | 1492.9 |
| back ink TRUE top, vertex (mm) | ~1412 (cut) | **1501.2** | 1501.2 |
| back ink tris total | 148 | **152** | 150 (+2 from re-triangulation) |
| old 1412 crease | visible groove | **gone** | n/a |
| centre-back seam step at new weld | — | **+0.1 mm** (body 33.89 @1500 vs head 34.00 @1505) | — |
| stitch gap (max / mean) | — | **1.27 / 0.25 mm** | — |
| skeleton (nodes / joints / IBM) | 487 / 470 | **identical, zero-diff** | — |
| crown (mm) | 1602.12 | **1602.12 exact** | 1602.12 |
| head/body POSITION prefix vs v24 | — | **byte-identical** | — |
| tone at new seam \|Δ\| R | — | **5.8** (no blend needed) | — |

## Driven battery (driven_v25.json, v25f vs v24)
- Jaw open 25°: max 29.41 mm IDENTICAL; morph open-height-4: 42.28 mm IDENTICAL;
  eyelid close 18°: 4.02 mm IDENTICAL.
- Neck bend fwd 20° / turn 25° at the 1412 ring: bind max 6.745 → posed 6.723 /
  6.827 mm (mean 1.13) — no growth under pose.
- NEW-WELD back seam (y~1505, phi −150..−30): bind max 11.558 → posed max
  11.558 mm (IDENTICAL, both poses), mean 1.751 mm — seam does NOT open under
  neck bend/turn. (v24 has no extension there: n/a.)

## Own-eyes gate (v25f renders, bare, same harness as v23)
- BACK: PASS — upper feathers FULL/tall/proper shape; middle-tier connected; old
  1412 crease gone; neck one smooth column like v5; q34-back reads well.
- PROFILES: PASS — neck side solid, continuous column, no hole, no flap.
- FRONT: PASS — untouched, XIV + ankh crisp, front weld invisible, face intact.
- Iteration history (kept in lane workdir, not landed): v25a failed (head covered
  the extension below ~1490, feather strip + side slits); v25b fixed the back but
  kept the side slits; v25c fixed the strip skinning/UVs but the side fragments
  persisted; v25d restricted the extension to the back half but opened a black
  hole in the neck side (head trimmed at the sides); v25e windowed the trim but
  the `above` term (−80 mm) still trimmed the head at the sides; v25f (LANDED)
  sets the head trim line to 1412 at the sides — hole gone, seam flush.

## Named residuals (honest)
- Shoulder/trapezius pale faceted fragments with white streaks in the profile
  close-ups: IDENTICAL in v23f (proven by same-region zoom comparison) — a
  pre-existing base-model artifact, NOT a v25 regression, out of scope.
- Feather behind the ear reads as a smaller fragment in profile (the head covers
  the side, v23 behaviour) — honest tradeoff of keeping the head at the sides.
- Dark crack-like slivers low on the right neck (pre-existing bake marks) — still
  present; out of scope, not painted over.
- Vertical pale spine strip down the centre back: present in v5 too (texture seam).
- Eyes are still pale placeholders — the eye pass is a separate owed item.

## Files
- GLB: `megami-angel-graft-v25.glb` (62,221,612 B, md5
  `3df087588bdc0e0700bae6381638dd98`), stored on draft release
  `megami-facebody-20261110`, pull-back verified. Base v24 GLB md5
  `6bcaff140e58d967989527eb365b840f`.
- Proof: `v25-*.png` (12 bare shots), `v25-sbs-*.png` (9 v24-vs-v25
  side-by-sides), `v25-diagnosis.json`, `v25-driven.json`, `v25-verify.json`.
- Lane workdir: `~/workspace/_neck-back-fix-v25-20261116/` (CHECKPOINT.md,
  DIAGNOSIS.md, build_patch.py, verify_cand.py, driven_v25.py, proof/).
