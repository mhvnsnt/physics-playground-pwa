# FACE-ON-BODY V2.2 — NECK-JOIN REBUILD (the collar-disc defect, removed)

Base of record in: `megami-angel-graft-v21.glb` (65,676,016 B, md5
`56aa1d9af153880c91626de986573d99`, sha256 `95d73b8b…dc6`).
**New base of record out: `megami-angel-graft-v22.glb` — 65,676,016 B, md5
`3616981d049db76b813dbbc3688ee4d6`, sha256
`97fad633e82054e379becd60423590ec2b0bb59fd93d60871d7e894ebfc1481f`**,
release-stored on the PP draft release `megami-facebody-20261110` (asset
`megami-angel-graft-v22.glb`; the release digest returned by GitHub equals the
local sha256 above — pull-back identity verified at upload).

Owner-caught 2026-11-10 ~20:40 CST from the v21 rig-overlay front: the grafted
head's neck ended at the weld in a flared ring that sat on the body's narrower
neck column like a shelf / collar-disc. This rebuild removes it by the owner's
own prescribed method, measured step by step.

## 1. What the defect actually was (my measurements, independently matching the carryover lane's)

Instrument: triangle–plane mesh sections, world-bind, stage defaults
AngelFace=1 + AngelBody=1 (`v22-measure-join.json`).

- **The disc.** The graft head's bottom ring at the weld plane (y = 1412 mm)
  is a flat wide ellipse **106.54 × 42.56 mm** (x × z). The body's own neck
  section at the same plane (v5 combined) is a deep round section
  **114.70 × 78.68 mm**. The ring was **~36 mm too shallow front-to-back** —
  that flat disc is the collar. It was NOT radially oversize at the plane:
  matched-angle, the head ring is wider than the body in only 15/37 bins,
  max +2.86 mm.
- **The flare above.** For ~25 mm above the plane the grafted head's neck is
  far wider than v5's neck at the same heights (width_x, graft vs v5):
  127.1 vs 100.8 @+5 · 128.4 vs 89.6 @+10 · 119.1 vs 80.6 @+15 · 88.0 vs 69.4
  @+25 mm. The GNM neck flares laterally/backward while its front recedes
  (front r_max 31.1–32.9 @+10 vs v5's 36.3–36.6).
- **Attribution: graft-introduced, head-side.** The v21 body contour at the
  plane equals v5's torso within 0.33 mm r_mean; v5's own surface crosses the
  plane smoothly. The body side contributed ~nothing.
- **Below the plane** (body side only — the head ends at the weld): v5
  combined at y=1402 (−10 mm) is 150.08 × 83.41 mm and at y=1392 (−20 mm)
  241.61 × 92.60 mm — that width is the body's own trapezius slope, not part
  of the defect.
- **Shelf extent.** The neck flare zone proper runs +2…+25 mm above the
  plane (side r_max excess +13…+27 mm); the raw section mean |Δr| stays
  > 3 mm from the plane to ≥1472 mm, but above ~1440 mm both sections carry
  jaw/skull mass, so that upper reading is definitional, not shelf.

## 2. The owner's method, executed — with the conversion stated

**Pixel calibration** (v21 proof front camera: 720×1280, fov 55, dist 0.62,
target (0, 1.47, 0.02); the camera the owner annotated): at the join depth
(0.628 m) the scale is **0.5108 mm/px**, so the owner's **"+25 px" = 12.77 mm**
(profile camera: 0.4481 mm/px → 11.20 mm; tight join-close camera: 0.2758
mm/px → 6.89 mm).

**Step 1 — move the cut up.** Owner window: 1412 + 12.77 ± 6 = [1418.8,
1430.8] mm. My agreement grid (head vs v5-combined, mean |Δr| over 72 angular
bins, 2.5 mm steps) reads 6.86 @1417.0 → 9.60 @1419.5 → 11.50 @1424.5 → peak
11.78 @1429.5 → 8.32 @1449.5 → 5.18 @1472.0: **no plane in the window agrees
on its own** — exactly the carryover handoff's point, confirmed by my own
grid. **Final anatomical cut: y = 1425.00 mm** (the owner's +25 px target,
1424.77, rounded to the mm; 2.77 mm above the Neck joint at 1422.23). Below
1425 the head-side neck is re-profiled extension — the head owns the neck
down to the body ring, wearing the body's own profile. The file's weld stays
at y = 1412 on the body's existing ring (owner step 3: the stay-side ring
does not move).

**Step 2 — raise the neck extension (the handoff-mandated extension of the
owner's method).** The head-side neck is **re-profiled to v5's own neck
cross-section profile** over the zone from below the weld up through the
flare, the same measured profile-driven conform class the pipeline already
uses (band conform), with v5's own neck as the target:

- Targets: v5-combined 72-bin angular radius profiles about the Neck-bone
  axis, heights 1387→1472 mm in 2.5 mm steps (spot values reproduce the
  carryover table exactly: 114.7×78.7 @1412, 89.6×72.9 @1422, 69.4×71.9 @1437).
- Applied to the seated construction's skin verts in [1395, 1462] mm with a
  smoothstep weight (ramp-in below the plane — the seat map drops the head's
  back sheet into that band and those verts must arrive at the weld already
  wearing the body profile — full weight 1412–1437, smooth falloff to zero at
  1462 so jaw/face are untouched). Radial about the axis, angle preserved, y
  unchanged: nothing translates. Mean move 9.66 mm, p95 31.59, max 39.78 over
  2,670 verts.
- Construction heights are mapped to body heights through the exact inverse
  of the v21 seat map (pivot O = Head bone (0.05, 1480.23, −2.45) mm) so each
  construction vert takes the profile of the body height it will occupy.
- The pipeline's band conform is extended over the flare zone (BAND 0.026 →
  0.050 m; CUT unchanged at 1.412).

**Step 3 — weld on the body's ring, as before.** Ring weld onto the body's
existing ring curve; stage-1 ring gap 0.000 mm by construction.

## 3. Stage-1 gate (construction, before stages 2/3)

Neck-loop sections (section points within 68 mm of the Neck axis, angularly
contiguous run) vs the v5 targets: +5 mm **100.6 × 75.8** (target 100.8 ×
76.5) · +10 **89.9 × 72.7** (89.6 × 72.9) · +15 **81.5 × 70.9** (80.6 × 71.2) ·
+25 **69.8 × 71.0** (69.4 × 71.9) — all within 1 mm. At the plane (pre-weld):
111.7 × **78.1** — the 42.56 disc is gone before the weld even runs. Band
conform: 2,201 verts, all snapped, mean move 2.34 mm (v21: 5.02). Weld: 232
boundary verts, **max radial move 1.96 mm** (v21: 35.77 mm — the weld barely
has to pull now, because the head arrives already wearing the body's shape).

## 4. Verification of the final file (`v22-verify.json`)

- **Skeleton — untouched.** 487 nodes, **470 joints**; node names, joint
  lists, **IBM bytes** and node TRS all identical vs v21 (which is
  byte-identical to v5's skeleton).
- **v21 proportion fix — intact.** Crown **1602.12 mm** (= v5 exact), IOD
  **42.36 mm** (= v5), eyeball↔eye-bone **1.74 (L) / 1.63 (R) mm** — all
  identical to v21. (The chin-underside instrument reads 1434.74 vs v21's
  1437.74 only because the rebuilt deep neck now enters that instrument's
  z-window; the chin point itself is unchanged — crown/IOD/eyeballs exact.)
- **File surface == stage-1 target.** Prim-7 world-bind verts vs the stage-1
  surface: **12,608 / 12,608 within 0.0001 mm** (max err 0.0001 mm).
- **Texture chain — byte-identical.** All **34 images** sha256-identical vs
  v21. The tattoos did not move (geometry-only change at the neck).
- **Lashes v8 invariance — exact.** Distance-to-head-surface field delta,
  v22 vs v21: **max 0.0000 mm** over 5,316 lash verts.
- **Ring gap in the file frame.** Matched-angle radial max **4.51 mm**
  (v21: 16.72). Head-to-body NN max 13.35 / mean 2.80 mm (v21: 13.25 / 2.89 —
  the NN tail is the irregular body ring loop's own sampling, unchanged
  family). Head ring: 846 verts, **111.15 × 78.55 mm** (v21: 489 verts,
  106.54 × 42.56; v5 target 114.70 × 78.68).

## 5. Post-build sections (file frame, loop instrument)

| height | v22 head (x × z) | v21 head | v5 combined (target) |
|---|---|---|---|
| +0 (1412) | 110.9 × 78.4 | 102.2 × 42.5 | 114.7 × 78.7 |
| +2 | 111.8 × 78.2 | 104.2 × 42.8 | 108.4 × 78.1 |
| +5 | 109.3 × 77.7 | 110.7 × 49.9 | 100.8 × 76.5 |
| +10 | 103.3 × 76.1 | 110.9 × 53.2 | 89.6 × 72.9 |
| +15 | 96.0 × 74.1 | 119.1 × 83.7 | 80.6 × 71.2 |
| +25 | 78.5 × 72.6 | 88.0 × 84.2 | 69.4 × 71.9 |

**Depth (z) — the owner's defect — is on target everywhere** (≤1.2 mm off
above +2; 0.3 mm at the plane). **Named residual:** the file-frame width_x
still runs +8…+15 mm wide in the +5…+25 zone even though the construction
gate passed at ≤1 mm there — the excess enters between stage 1 and the file
(the file's head prim additionally carries the descending back-of-head sheet
through those heights, and the extended band conform redistributes within
its 30 mm snap guard). It reads in the renders as a slightly fuller upper
neck, not a shelf: there is no step, no ledge and no horizontal line at the
join in any proof frame. Reported, not hidden; a future pass can tighten the
file-frame x-profile if the owner wants it chased.

## 6. Tone at the join (measured, no fix invented)

V2 instrument (|y − 1412| < 4 mm band, per-prim UV texel mean; body side =
v5 image 21, the Parvati torso texture): body band **(106.0, 72.4, 58.0)**.
Head band: v22 **(87.8, 60.3, 46.2)**, |Δ| **24.8**; v21 **(102.2, 70.4,
53.6)**, |Δ| 6.2; v2 reference 9.4 (`v22-tone.json`).

The v22 band mean drops for a structural reason, not a new tone error: the
rebuilt deep ring's band contains 970 verts (v21: 611), and the deepest ring
verts carry the bake's neck-underside UV assignment (the pipeline assigns
(0.5, 0.98) — the bake's dark underside zone — to underside verts); the deep
ring legitimately has more underside. Per-height, the picture reverses: at
1420–1428 mm the v22 neck reads **(127.2, 88.4, 68.5)** vs v21's (108.3,
74.9, 57.4) — the re-profiled upper neck is *lighter* than v21's at the same
heights, and the pre-existing head-lighter-than-body step (the standing
Δ≈9.4 family) is unchanged in kind. No tone fix was invented or applied;
the numbers are reported as measured.

## 7. Driven spot-checks (`v22-driven.json`, same harness as v21)

- Jaw +25° mouth band: max **29.41 mm** (v21: 29.59 — the 0.18 mm delta is
  the re-profiled neck band touching the mouth-band window's lower edge).
- Morph 'open height 4': **42.28 mm — exact** vs v21.
- Eyelid bones 18°: **4.02 mm — exact** vs v21.
- Neck bend 20° / turn 25° (ring behaviour): posed ring gaps equal or
  *smaller* than v21 (bend posed mean 24.77 vs 31.05; turn 24.79 vs 31.48),
  and bind→posed does not grow — **no seam tearing**.

## 8. Proof (all unclothed, join uncovered)

In this folder: `v22-joinclose-{front,q34,profile}.png` (tight
chin-to-upper-chest, target (0, 1.44, 0.01), dist 0.34),
`v22-sbs-{front,q34,profile}.png` (v21 left / v22 right, identical cameras),
`v22-{front,q34,profile}.png` (v21 set's framing), `v22-body.png`,
`v22-rigoverlay-{front,profile}.png`.

Own-eyes read, stated plainly: in v21's profile close the head block ends in
a jutting triangular **beak** at the back, hanging over a visible gap above
the body's neck — background shows between head and body. In v22 the neck
column runs continuously into the body from every angle; the front close
shows the neck tapering into the trapezius with no shelf line. What remains
visible: the pale tone transition under the jaw (the pre-existing head/body
tone step), a thin dark sliver at the very bottom ring edge in profile (the
bake's underside texel zone on the deepest ring verts — same family as
v2/v21), and small dark scratch marks on the back of the neck (present in
the v21 seat band too). The head is bald by design (proof standard); the
pale-iris read is unchanged (the eye pass is still owed, separate lane).

## 9. Rebuild recipe (exact)

v21 pipeline verbatim (v2 `build_graft.py` / `transfer.py` / `assemble.py` +
the v21 seat step and seated lip-plump offsets), with three changes:
(1) the re-profile pass of §2 applied to the seated construction;
(2) BAND 0.026 → 0.050; (3) `render_map.npz` regenerated against the new
stage-1 between stages 2 and 3 (v21 could reuse v2's map; v22's band
geometry changed — the regenerated map reports 2,984 inexact render rows vs
v21's 1,786, an instrument artifact of per-island vertex duplication: in the
re-profiled band the nearest stage-1 *row* can be a different island's copy
of the same surface point, nearest-vertex distance in band mean 1.05 mm;
the §4 surface check is the arbiter and it is exact). Lashes re-mapped
through the seat map and appended as in v21. Toolchain: lane scripts in
`~/workspace/_graft-neck-fix-20261110/scripts/` (measure_join.py,
make_targets.py, neckfix_stage1.py, neckfix_shim.py, run_stages23_v22.py,
verify_v22.py, driven_v22.py, render_v22.py, overlay_v22.py); stage-1/stage-2
npz and target profiles in the lane workdir.
