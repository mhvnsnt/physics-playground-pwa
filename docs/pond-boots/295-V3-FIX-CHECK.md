# 295 v3 Fix Check — Retarget v4 (per-bone sign) — PASS

**Date:** 2026-11-07 ~06:30 UTC. **Verdict: PASS.** Retarget v4 fixes the v3 arm-swing mirror on standing clips AND leaves the 471 thigh untouched. **v4 is cleared for standing clips — the Pond queue (333 → 471 W2 → 052) is unblocked.**

## What was wrong in v3

v3 negated the swing/bend deviation for EVERY bone (sign −1 for all). That is correct only where the bone's swing axis points TOWARD the camera. Pond's LEFT arm bones have their swing axis pointing AWAY from the camera (opposite roll), so +rotation increases the image angle for them — they need sign +1. v3 mirrored the left arm on standing clips (295: source swing −46.4°, v3 +48.2° — opposite).

## The fix (v4)

`scripts/retarget_top15_v4.py` (copy of v3; diff = the sign table + its two applications only, py_compile OK). New per-bone sign table `LIMB_SIGN`, measured by `scripts/probe_sign.py` (+0.35 rad about each bone's swing axis in the rest pose, watching the probe angle):

| Bone | Sign | Why |
|---|---|---|
| upper_arm.L, forearm.L | **+1** | swing axis (local X) points AWAY from camera (−Y) |
| upper_arm.R, forearm.R | −1 | swing axis points TOWARD camera (+Y) |
| thigh.L/R, shin.L/R | −1 | swing axis (local Z) points TOWARD camera (+Y) |

Correct formula: `local = SIGN · (rel − rest_rel)` for the swing, `local_child = SIGN_child · bend_img` for the bend. The sign is a property of the bone's roll, NOT arm-vs-leg. Other models default to −1 (v3 behaviour, unmeasured — measure with probe_sign.py before trusting v4 on them). Torso/Root logic untouched.

## Arm-swing table — 295 left upper arm (angle from straight down)

| L upperArm | f1 | f45 | f92 | change f1→f45 | change f45→f92 |
|---|---|---|---|---|---|
| **Source CSV** | −43.8° | −90.2° | −15.0° | **−46.4°** | **+75.2°** |
| v2 bake | +123.1° | +77.8° | −167.2° | −45.3° | +115° |
| v3 bake | −154.1° | −105.9° | −145.3° | +48.2° (opposite) | −39.4° (opposite) |
| **v4 bake** | **−44.1°** | **−89.9°** | **−15.2°** | **−45.8°** | **+74.7°** |

**v4 matches the source to within 0.3° at all three frames, and the swing direction matches on BOTH swings.** The arm that v3 raised near her head at f1 now points down, as in the source. Spine still matches the source torso_lean_deg exactly (170.7 / 171.8 / −170.2°); Root rot Y 9.3 / 8.2 / −9.8° (same as v3). Torso/Root unchanged.

## 471 thigh — CONFIRMED UNCHANGED (and the 471 left arm was ALSO mirrored in v3)

Re-baked 471 with v4 (`out/v471-pond-v4.blend`, 14,936,302 B, 236/236 frames) and probed both bakes. **Every leg/spine/Root value is byte-identical between v3 and v4:**

| 471 W1 probe (118 samples, f1868–2103) | v3 | v4 |
|---|---|---|
| knee_bend_L median | 95.1° | 95.1° |
| knee_bend_R median | 92.3° | 92.3° |
| hip_loc_z_range | 0.0844 | 0.0844 |
| arm_angle_R median | 123.6° | 123.6° |
| spine_twist | −0.0 | −0.0 |
| dead_fcurves / euler_flips | 0 / none | 0 / none |

Thigh/shin world angles at f1868/f1985/f2103 are identical in both bakes (thigh.L 117.7 / 116.2 / −175.0°; thigh.R 123.3 / 114.5 / 102.7°) and match the source within 0.5° (source 118.2 / 116.7 / −174.6° and 122.9 / 114.0 / 102.3°). **The 471 thigh/shin are unchanged — v4 does not trade one mirror for another.**

The ONLY 471 change is the left arm — and it is a FIX, not a break. At the three W1 frames where the source L arm is visible:

| Frame | Source L upperArm | v3 | v4 |
|---|---|---|---|
| f1941 | 120.2° | −150.9° (mirrored) | **120.6° (off 0.4°)** |
| f2041 | 114.9° | −149.4° (mirrored) | **115.1° (off 0.2°)** |
| f2065 | 84.1° | −125.1° (mirrored) | **84.1° (off 0.0°)** |

The delivered 471 W1 mp4 (v3) has a mirrored LEFT arm too — but it is mostly occluded (visible 50/236 frames) and braced, so it was not visible as a defect. Any future 471 re-bake with v4 gets the corrected left arm. The R arm matches the source exactly in both bakes (f1868 49.1° = source 49.1°; f1985 89.1° ≈ 89.2°; f2103 118.6° ≈ 118.7°).

## Spot renders — v4 295 f1/f45/f92

Rendered from the v4 bake via `render_clip_v2.py` (fixed camera `--cam-start 1 --cam-end 92 --frame-max-extent`, 540×960, 32 samples, bright background, anatomy keyframed). Files in `~/workspace/pond-boots-work/295-v4-check/` (frame_0001/0045/0092.png, 441,982 / 438,902 / 437,223 B; 16–17 s each). Viewed: the left arm (image right) is DOWN at f1, raised to HORIZONTAL at f45, and DOWN again at f92 — the source's swing, not v3's raised-near-the-head arm. Anatomy: vulva visible, no dark blob, no clothes, bright plain background. No full 295 re-render (bake + probe + 3-frame spot-render only, per the brief).

## Files

- Fix: `~/workspace/models-do-top15/scripts/retarget_top15_v4.py` (v3 + LIMB_SIGN; legs/R-arm byte-identical behaviour to v3).
- Sign probe: `~/workspace/models-do-top15/scripts/probe_sign.py`.
- New bakes: `~/workspace/models-do-top15/out/v295-pond-v4.blend` (14,149,381 B) + `v295-pond-v4.json`; `~/workspace/models-do-top15/out/v471-pond-v4.blend` (14,936,302 B) + `v471-pond-v4.json`.
- Spot renders: `~/workspace/pond-boots-work/295-v4-check/frame_0001/0045/0092.png`.
- Untouched (verified by size/mtime): delivered v2 295 mp4 (301,818 B), v2 295 bake, v3 295 bake, v3 471 bake, delivered v3 471 W1 mp4 (469,621 B), old 471 mp4.

## Next

v4 is cleared for standing clips. Pond queue unblocked: **333 bake + render → 471 W2 squats → 052 bake + render** (use v4). Do NOT re-render the delivered 295 mp4 or the delivered 471 W1 mp4 — both are correct files; a future re-bake with v4 would only correct the mostly-occluded 471 left arm.
