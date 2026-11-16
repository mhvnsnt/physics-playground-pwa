# Pond Full-Body Life Layers — Verification Report

**Date:** 2026-11-11 ~04:45 UTC
**Blend:** `models-do-top15/out/v471-pond-v10-life.blend`
(21,057,450 B, SHA-256 `f03d707471f4fa61c615dcca91762dd5cefa2f240d00e5575e78e753e653e03b`)
**Base:** `v471-pond-v10-pelvic-followup.blend` (SHA `7397dae9…`, untouched — verified before and after)
**Verification JSON:** `pond-boots-work/w1-smoothing/verify_life_report.json`
**Verification script:** `/tmp/verify_life.py` (read-only, does not save)

## Headline

The life layers are built and the pelvic fixes are **intact — the pelvic gates re-measure IDENTICAL to the followup** (rest 0.2615/0.3901 mm, f1868 0.1154/0.2161 mm, jiggle 2.499 mm). The v7 action is intact (371 fcurves). Breathing/heartbeat, breast/hair jiggle, face keys, muscle drivers, and the sit-up all measure as built. **Two items found and fixed during verification** (breathing/heartbeat strips were at influence 0.0 = OFF; the Wiggle sim bake was constant rest rotations = 0.0 mm jiggle, replaced with a driver-based jiggle). **Three scope items are still owed:** the elbow (still bends backwards), the floor/bench contact (she still floats), and the glute cloth sim (attempted, blocked — see below). **Nothing here is proven until the combined re-render is watched in motion** — the re-render is a separate step, not done here.

## Pelvic gates — RE-MEASURED AFTER LAYERING: PASS (identical to followup)

| Check | Life blend | Followup | Bar | Verdict |
|---|---|---|---|---|
| Closed-at-rest, labia | 0.2615 mm | 0.2615 mm | ≤0.5 | PASS |
| Closed-at-rest, anus | 0.3901 mm | 0.3901 mm | ≤0.5 | PASS |
| f1868, labia | 0.1154 mm | 0.1154 mm | ≤0.5 | PASS |
| f1868, anus | 0.2161 mm | 0.2161 mm | ≤0.5 | PASS |
| Pelvic jiggle (4 WIG _02 bones) | 2.499 mm each | 2.499 mm | 1–4 | PASS |
| Preset open (PussyOpen=1), labia | 20.22 mm | 20.22 mm | — | PASS (option only) |
| Preset penetration (AnusGape=1), anus | 92.48 mm | 92.48 mm | — | PASS (option only) |
| v7 action fcurves | 371 | 371 | 371 | PASS |

The life layers did not move the pelvic numbers at all — the closed keys, the open/dilated preset, the 2.499 mm jiggle, and the WiggleBake NLA strip are all intact.

## What landed (per item)

### Breathing + heartbeat — BUILT, then FIXED (was OFF)
- NLA strips `LifeBreath` + `LifeHeartbeat` (COMBINE) are present with the pelvic build's one life system (breathe 14/min, heartbeat 72/min; spine rot 0.01/0.005 rad; chest scale in the strip).
- **Found during verification: both strips were at influence 0.00** — the life build muted them during §7 keying (to avoid double-baking the breathing into the base action) and never restored them, so breathing/heartbeat contributed NOTHING. **Fixed: both set to influence 1.00 and saved.** No drivers on the strip influence, so 1.00 sticks.
- Honest caveat: the breathing amplitude (0.12) and spine rotations are **TUNED, not measured** (same as the prepped build). The watch judges whether the breathing reads right.

### Breasts gravity + jiggle — PASS (driver-based, after the Wiggle sim FAILED)
- The life build's Wiggle 2 RTX bake (`WiggleAction_FullBody`, 13 chains) was **verified and found to be constant rest rotations** — the capture loop read the original pose bones, which the sim does not update, so it baked the rest pose as constants (0.0 mm sim jiggle). The build's "live check" (tips move 498–666 mm) only proved the parent moves, not that the sim runs.
- **Fix applied:** the bad strip + action were removed, the 13 breast/hair bones' stored pose was reset to rest, and a **driver-based jiggle** was built (same proven pattern as the pelvic 2.499 mm jiggle): θ(t) = −θ_max × env × cos(2π(t−1902)/51.7), thrust period 51.7 f, envelope ramps at the clip edges.
- **Measured (true method — strip ON vs. a rest strip, NOT vs. mute):** Breast4.L **2.492 mm**, Breast4.R **2.510 mm** (bar 1–4); backhair_2 **3.000 mm**, sidehair_L **2.999 mm**, sidehair_R **2.999 mm** (bar 1–5). All PASS.
- Two measurement traps found and documented: (1) muting the strip is NOT a valid baseline — an undriven bone evaluates to identity rotation, not rest, which reads as a false 124–284 mm "difference"; (2) equal rotation on all three breast-chain bones mostly cancels (their local X axes point different ways) — the working fix rotates the chain ROOT (Breast.L/R) only, θ = 0.0226 rad, with the chain bones holding rest.
- The breast/hair jiggle lives in NLA track `JiggleBake_BreastHair` (action `JiggleAction_BreastHair`, 44 fcurves, REPLACE, influence 1.00). The live Wiggle sim is frozen (`wiggle_freeze=True`) and no longer drives these bones.

### Face expressions — PASS (rebuilt on the correct verts)
- 4 keys rebuilt on 1,200 lip verts (Z 3.378–3.619, mouth height; face forward is −Y, corrected from the prepped +Y pucker direction):
  - MouthPucker: 1,200 moved verts, Z 3.378–3.619, max disp 4.472 mm
  - MouthPress: 1,200 moved verts, Z 3.378–3.619, max disp 2.000 mm
  - MouthShrugLower: 708 moved verts, Z 3.378–3.496, max disp 3.000 mm
  - MouthShrugUpper: 492 moved verts, Z 3.500–3.619, max disp 3.000 mm
- Shape-key count is now 85 (75 in the followup + 4 face + 6 muscle). Blink is driver-driven (53 keys present, checked, not rebuilt).

### Muscle + full-body life — PASS (with one honest saturation)
- ROTATION_DIFF (joint-angle) drivers on all 6 bulge keys (the `TRANSFORM` type was renamed `TRANSFORMS` in Blender 5.2 — fixed):
  - BicepBulge_R: 0.34–1.0, varies with the elbow ✓
  - BicepBulge_L: **1.0 constant** — honest: the L elbow is always bent >76° (the bake's L over-bend), so the driver saturates. Not a driver fault; it is the elbow defect showing up here.
  - ThighBulge_L: 0.619–1.0, ThighBulge_R: 0.611–1.0, both vary ✓
  - GluteBulge_L: 0.0–1.0, GluteBulge_R: 0.0–1.0, **alternating out of phase** (L 1.0 at f2050 when R is 0.0; R 1.0 at f1895 when L is 0.059) — matches the single-leg thrust ✓

### Sit-up — PASS (at the right phase)
- Torso angle (pelvis midpoint → spine.005): **tops 18.7° / 21.8°** (reclined, v7 baseline), **bottoms 39.9° / 41.8°** (sat up) — a +21–23° sit-up at the thrust bottoms, matching the +25° correction in `situp_correction_w1.json` (bottoms 1870/1925/1976/2027/2078, tops 1895/1945/1998/2046).
- Note: the verification script's first labels called f1895/f1998 "bottoms" — those are actually the correction file's TOPS. The underlying data is correct; the labels were swapped, not the correction.

### Floor / bench — PLACED but contact NOT achieved (still owed)
- Floor_W1 (Z −0.2009) and Step_W1 (top Z 0.9199, centred under the shoulders at X ≈ −2.85) exist with Collision modifiers. The step-top value matches independent probes exactly.
- But the body still floats: the back bobs ±0.4 m and no single floor/step level gives contact through the clip (the pelvis/hip-Z inversion — feet rise at bottoms, drop at tops). A full contact fix needs a re-bake with sign-checked hip-Z, which is a separate job, not this one.

### Hands + fingers — in the bake, no separate life layer
- The v7 action keys 120 finger fcurves (30 finger bones) — the fingers ARE in the base bake and move with the retarget. No separate finger-life layer was added by the life build. The fingers move with the motion, they do not have their own added life.

### Stomach / belly jiggle — NOT BUILT (still owed)
- No belly vertex group exists on any mesh (`tsuyu`, `suit`, or any other), so the belly cloth sim had no group to work with and was skipped. The breathing strip's chest scale gives a subtle torso swell, but there is no dedicated stomach jiggle layer.

## Still owed (honest list)

1. **Elbow pole fix — FAIL, still owed.** The L elbow still bends backwards: it points +Z (up through the chest) at most frames (elbow 439–480 mm above the shoulder–wrist line at f1895/f1920) and FLIPS to −Z mid-clip (−159 mm at f1998). L bend 43.7–77.0° (over-bent vs. source ~10° tops / ~36° bottoms). The R elbow is on the correct side (−Z, −35 to −300 mm) but varies widely (83.8–162.5°). The v10 pole twist (74° L / 63° R) did not fix the direction. This needs a real pole/IK fix, not another twist value.
2. **Floor/bench contact — still owed.** She still floats against grey. Needs the hip-Z re-bake (sign-checked) before any contact layer can work.
3. **Glute cloth sim (mass deformation to the floor) — ATTEMPTED, BLOCKED, not landed.** See below.
4. **Belly/stomach jiggle — not built** (no belly vertex group; needs a group defined first).
5. **Combined re-render + watch — not done.** This step deliberately did not render. Nothing is proven until the re-render is watched in motion.

## Glute cloth sim — attempt log (blocked)

Attempted after the jiggle fix, before final verification. Three blockers, in order:
1. **Surface Deform bind too slow:** the bind on the full body (20,911 verts) ran >8 minutes at 99.7% CPU without completing and was killed. Likely cause: the target sim mesh's Cloth modifier forced a sim run from frame 1 (the cache frame range was not set before the bind).
2. **`ptcache.bake` fails in background mode:** `Operator bpy.ops.ptcache.bake.poll() failed, context is incorrect` — the bake operator needs a viewport context that `-b` mode does not provide.
3. **Mask-modifier duplication mismatch:** the body carries 3 glTF Mask modifiers (they remove 2,184 verts; evaluated mesh 18,727 verts vs. mesh data 20,911). A duplicated sim mesh with the Mask modifiers copied evaluates to **5,730 verts** instead of 18,727, so vertex-index comparison and Surface Deform binding cannot be trusted without more work on the modifier copy (mode/threshold/vertex-group handling).
4. **Prerequisite missing (the real blocker):** even if the mechanics worked, the glutes float above the floor/step (back min Z bobs ±0.4 m, no reliable contact), so the cloth would only sag under gravity — it could not squash against a surface. The contact deformation needs the hip-Z re-bake first.

No cloth, Surface Deform, or sim mesh was saved into the blend (the attempt ran read-only / was killed before saving). The blend contains no half-built cloth objects.

## Files

- Blend: `models-do-top15/out/v471-pond-v10-life.blend` (21,057,450 B, SHA `f03d7074…`)
- Backups: `.bak` (pre-face/muscle-fix), `.bak2` (pre-Wiggle-fix), `.bak3` (pre-cloth-attempt, = working jiggle state)
- Verification JSON: `pond-boots-work/w1-smoothing/verify_life_report.json`
- Base (untouched): `models-do-top15/out/v471-pond-v10-pelvic-followup.blend` (SHA `7397dae9…`)
- Scripts (in /tmp, not in the repo): `fix_wiggle_jiggle.py`, `fix_breast_root.py`, `measure_jiggle_true.py`, `verify_life.py`, `fix_life_influence.py`, `cloth_setup.py`, `cloth_test.py`, `cloth_diag2.py`, `cloth_diag3.py`

## Blender 5.2 notes (for the next agent)

- `pose_position` must be forced to `"POSE"` before reading pose data — the followup blend ships with `pose_position == REST`, and a script that forgets this measures the standing rest pose (this bit the verification twice: torso 86.2° and constant muscle values on the first pass).
- Driver variable type `TRANSFORM` was renamed `TRANSFORMS` in 5.2.
- `ActionStrips.new()` needs `type=` as a keyword; a channelbag is created with `strip.channelbags.new(slot)`, not `strip.channelbag(slot)` (which returns None when absent).
- An undriven pose bone evaluates to identity rotation, NOT its rest rotation — muting a strip is never a valid "rigid" baseline for a jiggle measurement; use a rest strip instead.
- The Wiggle sim modifies the EVALUATED pose, not the original pose-bone properties — a capture loop that reads `arm.pose.bones` will bake constants. Read via `evaluated_get(dg)`.
- `ptcache.bake` does not work in `-b` background mode (context error); advance frames to fill the cloth cache instead.
- The 3 glTF Mask modifiers remove 2,184 verts (20,911 → 18,727 evaluated); any duplicate-mesh comparison must account for the reindexing.
- Collision modifier has no `thickness_outer` in 5.2 (defaults apply).
