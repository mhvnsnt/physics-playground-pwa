# Pond W1 — Glute Cloth Sim: VERIFICATION REPORT (FAIL — geometry blocks it)

**Date:** 2026-11-11 ~03:45–04:15 CST (agent df0e62d2)
**Base blend:** `models-do-top15/out/v471-pond-v10-repivot.blend` (32,495,221 B, SHA-256 `c59fe7494cf0cde0af68905abe53fc328dc479dd1046b60f8cc82a75b728a5b5`)
**Active action:** `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot`
**Verdict: FAIL — the cloth sim cannot squash the glutes against the step top in this clip, because the glutes never come within 326 mm of the step. No cloth was built, no objects were saved into the blend, the base blend is untouched (SHA verified `c59fe749…` after the probe).**

## 1. The premise was wrong — the corrected measurement

The brief (and the re-pivot report §6) said the glutes come "within 29 mm of the step top". That is **not a 3D distance**. It was a Z-only comparison: step top 0.640 minus a glute Z value of 0.611. Two errors in it:

1. **The 0.611 was not the glute region's max Z.** It is the **max of the per-frame MINIMUM Z** (the highest the region's *lowest* point ever reaches). My per-frame data reproduces the re-pivot's numbers almost exactly for that statistic — min 0.219, median 0.440, max 0.616 vs their 0.220 / 0.433 / 0.611 (within 5 mm). The true all-verts range of the same 1,629-vert region is **0.219–1.005 m, median-of-medians 0.587**. The top of the buttock region (rest Z 2.37–2.40, near the waist) reaches Z 1.005 at f1902 when the torso sits up at the thrust peak.
2. **A Z comparison is not contact.** The glutes are horizontally past the step's end — they never sit above the step at all (0 frames inside the step XY footprint). Even the re-pivot's own Z numbers could never prove contact without the horizontal check.

Also note the brief's cited step-top Z 0.9199 is the old wrong value; the correct step top is **Z = 0.640**, confirmed from the Step_W1 mesh bbox (world X [−3.153, −2.553], Y [−0.25, 0.25], Z [0.079, 0.640]). Floor Z = −0.2009.

## 2. The true geometry (measured two independent ways)

Glute region: rest box Z 1.8–2.4, Y < −0.15, |X| < 0.4 — **n = 1,629 verts** (exact match to the re-pivot report's count). Measured on an eval duplicate with the 3 glTF Mask modifiers removed (20,911 verts, indices match the original mesh data), `pose_position` forced to POSE, Wiggle disabled for deterministic evaluation, all 236 frames f1868–2103, active action `…_sharefix_smooth_repivot`.

| Quantity | Value |
|---|---|
| **Min 3D distance, any glute vert → Step_W1 mesh** | **0.3261 m at f1955** |
| Median min-distance across frames | 0.4979 m |
| Max min-distance across frames | 0.5730 m |
| Frames with d_min < 0.05 m / < 0.03 m | **0 / 0** |
| Frames with any glute vert inside the step XY footprint | **0** |
| Glute Z range (all verts, all frames) | 0.219–1.005 m |
| Lowest glute point → floor clearance | min 0.420 m (never touches the floor either) |
| Horizontal gap, glute nearest X → step far end (X −2.553) | 0.29–0.55 m |
| Step top Z / floor Z | 0.640 / −0.2009 |

**Closest approach, f1955:** glute verts at world (−2.257, ±0.31, 0.762) vs the step's top end corner (−2.553, ±0.25, 0.640) — the glutes are **up and past the step's end**, diagonally 326 mm away. The step ends ~0.3 m before the buttocks begin; the shoulders rest on the step, the pelvis bridges in the air between the step and the floor. That is what a hip thrust is: the butt is airborne by design at every point of the cycle.

**Method cross-check:** the BVH distance (0.3261 m at f1955) and an independent analytic world-bbox clamp distance (0.3261 m at f1955, identical to 4 decimals; f1902 0.4637, f2057 0.3507) agree exactly. A first probe run had a coordinate-frame bug in the BVH query (BVHTree.FromObject is step-LOCAL space; querying it with world points inflated the distance to 1.65 m) — caught by the nearest-point check (the returned point lay outside the step bbox), fixed by transforming query points into step-local space, and re-run. The 0.326 m figure is the corrected, double-verified value.

## 3. Other surfaces checked

- **Floor:** lowest glute point 0.420 m above it at best — no contact.
- **Self-contact, glute ↔ thigh:** min 13–56 mm, bulk median 140–250 mm. The 13 mm minima (f2005, f2103) sit at the shared boundary between the two vertex selections (the glute fold), not on a real contact surface — the bulk of the glute region is 14–25 cm from the thighs. No real self-squash surface exists either.
- **Step end face:** the closest surface point is the step's top end corner (see §2) — 326 mm away.

## 4. What was NOT built (per the brief's fail rule)

No cloth sim, no Collision changes (step and floor already carry Collision modifiers), no Surface Deform, no sim-mesh duplicate, no new blend file. Building any of those would have been a sag-only or unbound cloth presented as contact — the brief explicitly forbids it, and a cloth 326 mm from its collision surface can only sag. The known dead ends (Surface Deform bind >8 min, `ptcache.bake` failing in `-b`, Mask re-indexing to 5,730 verts) were never reached because the geometry fails before any of them matter.

## 5. Gates re-measurement — the rest of the motion is unchanged

No build was made and the base blend is untouched (SHA `c59fe749…` verified before and after), so the motion is by construction identical to the re-pivot verification. Its numbers stand as the current state (from `POND-REPIVOT-VERIFICATION-2026-11-11.md` + `verify_repivot_base_report.json`):

- Pelvic gates PASS, identical: rest labia 0.2615 mm / anus 0.3901 mm; f1868 0.1121 / 0.2222 mm (bar ≤0.5 mm); true jiggle 2.499 mm on all four WIG bones (bar 1–4 mm); presets open 20.22 mm / penetration 92.48 mm.
- Elbow PASS preserved: L interior median 119.1° vs source 119.6°, 0 frames >30° off, 0 frames <90°.
- Life layers PASS except the two standing flags: sit-up bottoms reduced (26.4–30.8° vs 39.9–41.8° in the life report — Root tip absorbs chord rotation; the re-render judges it) and ThighBulge_L/R = 1.000 constant at all sampled frames (leg-IK thigh rotation saturates the ROTATION_DIFF driver; thighs look full/thick, Pond's normal shape, no ballooning in the re-render).
- Shoulders pinned to the step (err 0.0000 vs source-mapped trajectory); feet on the floor (planted soles 0.003–0.023 m above floor Z −0.2009).
- GluteBulge_L 0.0–0.788 / R 0.0–0.736, alternating — the driver-based glute mass change already present in the clip.

## 6. What it would actually need

1. **A contact clip, not W1.** Glute squash against a surface needs a clip where the glutes actually meet one: a floor glute bridge where the butt rests on the mat at the bottom, a seated clip, or a clip where she lies/sits on a surface. In W1 the glutes are airborne at every frame — no surface exists for the cloth to squash against, and no collision distance should be inflated to fake it (that would be a 326 mm fake).
2. **Correct the record.** The re-pivot report §6 "within 29 mm of the step top" claim and the summary/MEMORY.md lines that repeat it are wrong (see §1 for the mechanism). The life program's glute-squash item should be re-scoped to a contact clip; W1 keeps its driver-based GluteBulge mass change, which the re-render already shows working.
3. **No re-render is owed for this item.** The delivered video (`v471-pond-w1-life-repivot.mp4`, SHA `0003ca67…`) was rendered from the untouched repivot blend; this probe changed nothing in it. Do not touch the 06:30 delivery.

## 7. Files

- Probe script: `pond-boots-work/w1-smoothing/repivot/glute_probe.py` (236-frame BVH distance, per-frame JSON)
- Probe data: `pond-boots-work/w1-smoothing/repivot/glute_probe_report.json` (per-frame d_min, Z range, footprint, X-gap)
- Confirmation script + data: `pond-boots-work/w1-smoothing/repivot/glute_confirm.py`, `glute_confirm_report.json` (analytic bbox cross-check, mis-index reproduction, glute↔thigh self-contact, highest/lowest vert identification)
- Logs: `glute_probe.log`, `glute_probe2.log` (corrected BVH run), `glute_confirm.log`
- Blender lock: taken ~03:43, released FREE after the probe; no live Blender process left running.
