# Pond 295 — Retarget v3 Standing-Clip Check

**Date:** 2026-11-07 ~05:46–06:00 UTC. **Verdict: FAIL — v3 mirrors the arm swing on standing clips. Do NOT use v3 beyond 471. The Pond queue (333 → 471 W2 → 052) stays BLOCKED on v3.**
**Nothing pushed to the repo. Nothing delivered to Jay. Parent verifies first.**

## What was done
- **Re-bake:** `retarget_top15_v3.py` on the original `pond_boots_work.blend`, same source CSVs as the v2 bake (`video295/v295_pose.csv`, `v295_face_blendshapes.csv`, `v295_hands.csv`), same hide list, `--face-axis 0 --shape-map scripts/shape_maps/pond.json`. Output: `out/v295-pond-v3.blend` (14,151,030 B) + `out/v295-pond-v3.json`, action `RETARGETED_TOP15_v295_pond_v3`, 92/92 frames keyed, exit 0. The delivered v2 mp4 (`v295-pond.mp4`, 301,818 B) and the v2 bake (`v295-pond.blend`) are untouched.
- **Probes:** `probe_471_wayup.py` + `probe_471.py` (same meters as the 471 fix) on the v3 bake AND the v2 bake, plus a new limb-direction probe `scripts/probe_295_limbs.py` (bone world Y-axis projected onto X-Z, angle from straight down) on both bakes, compared against the source CSV's 2D segment angles (same `atan2(dx, dy)` convention as `torso_lean_deg`).
- **Spot renders:** f1, f45, f92 from the v3 bake via `render_clip_v2.py` (fixed camera `--cam-start 1 --cam-end 92 --frame-max-extent`, 540×960, 32 samples, bright background, anatomy fix on — expose/spread keyframed). 16–23 s each. Files in `~/workspace/pond-boots-work/295-v3-check/` (frame_0001/0045/0092.png). Compared against the delivered v2 mp4's f1/f45/f92 and the source video's f1/f45/f92 (both viewed before a /tmp wipe removed those comparison extracts; the v3 renders were re-rendered to the persistent `295-v3-check/` dir after the wipe and are byte-identical to the first set — same sizes 442237 / 438757 / 439660 B).

## What is CORRECT in v3 (the fix held where it was proven)
- **Torso / Root / which-way-up — PASS.** Spine angle from vertical median **8.61°** (standing, upright); pelvis Z median **2.06** (standing height); Root rot Y median **1.0°** (range −10.0 to +16.5, keys the torso lean); feet on the floor (R median 0.18; L median 0.52, max 1.32 — a lift, see below). The body stands correctly — not bent double, not lying down.
- **Spine matches the source EXACTLY.** V3 spine.001 angle = **170.7 / 171.8 / −170.2°** at f1/f45/f92 = the source `torso_lean_deg` to 0.1° at all three frames. The v2 spine is off by ~16° (−173.5 / −172.3 / −153.5). The Root/global-orientation fix is correct and carries over to standing clips.
- **No structural damage.** Dead fcurves 0, euler flips none, hip Z range 0.0922 (identical to v2 — the hips drive the same). Knee bend constant 8.0° in BOTH v2 and v3 (a probe/retarget artifact of this clip, not a v3 regression).
- **Anatomy in the spot renders:** vulva visible, no dark blob, no clothes, bright plain background. The anatomy fix carries over.

## The defect — v3 MIRRORS the arm swing (FAIL)
The left upper arm is the only limb reliably keyed at all three frames (l_shoulder + l_elbow visibility v>0.9 at f1/f45/f92; the right arm and both legs are mostly BELOW the 0.5 visibility gate — r_elbow v=0.11–0.16, r_knee v=0.05–0.21, ankles v=0.02–0.25 — so they hold/interpolate and their angles are not a reliable test). The left upper arm has large, clear swings, and it is decisive:

| L upperArm angle from down | f1 | f45 | f92 | change f1→f45 | change f45→f92 |
|---|---|---|---|---|---|
| **Source CSV (2D)** | −43.8° | −90.2° | −15.0° | **−46.4°** | **+75.2°** |
| **v2 bake** | +123.1° | +77.8° | −167.2° | **−45.3° (MATCHES)** | **+115° (same sign)** |
| **v3 bake** | −154.1° | −105.9° | −145.3° | **+48.2° (OPPOSITE)** | **−39.4° (OPPOSITE)** |

- V2 captures the left-arm swing almost exactly (f1→f45: −45.3° vs source −46.4°). V3 swings it the OPPOSITE way on BOTH swings (+48.2° vs −46.4°; −39.4° vs +75.2°). That is a vertical mirror of the arm: the arm that should point down ends up pointing up.
- **Visible in the renders:** v3 f1 has the left arm (image right) raised UP with the hand near her head; the source f1 has that arm extended DOWN toward the camera, and the v2 f1 has it out horizontally. V3's left arm is raised in ALL three spot renders (f1, f45, f92); the source raises it only at f45.
- The v3 negation (of the swing deviation) was proven correct for the 471 THIGH (leg, rest −180°) but is WRONG for the ARM (rest ±90°). The negation flips the arm swing vertically. The fix is a separate step — likely the arm swing must NOT be negated (or the arm rest reference differs) — but that fix is NOT attempted here, per the task.

## Legs — mixed / inconclusive (low visibility, do not over-read)
- V2's right leg is FROZEN (R thigh constant 0.4°, R shin constant 1.5° across f1/f45/f92 — no motion at all). V3's right leg moves. But the right knee/ankle visibility is v=0.02–0.25, so neither bake's right-leg angles are a reliable test of the retarget.
- L thigh f45→f92 (the one leg change where both endpoints are v≥0.5): source +2.2°, v3 +2.1° (matches), v2 −2.1° (opposite) — a tiny 2.2° signal favouring v3, too small to outweigh the arm.
- L foot lifts higher in v3 (foot Z L max 1.32 vs v2 max 0.44) — the L foot leaves the floor more in v3. Unclear whether that is real source motion (a step) or a v3 side-effect; the L ankle visibility is v=0.19–0.25, so the foot is not reliably tracked.

## Verdict: FAIL
- **v3 is NOT cleared for standing clips.** It mirrors the arm swing (left upper arm, the reliably-tracked limb). The torso/Root fix is correct and the legs are inconclusive, but a mirrored arm is a real defect — the model does not match the source pose.
- **Do NOT use v3 beyond 471.** The Pond queue (333 bake+render → 471 W2 squats → 052 bake+render) stays BLOCKED until the arm-swing fix is made and re-checked on 295.
- **Next step (separate job, not this one):** fix the v3 arm swing (investigate why the negation that is correct for the thigh/leg mirrors the arm — likely the arm swing must not be negated, or the arm rest reference is wrong), then RE-RUN this 295 check. Do not re-bake 333/052 or 471 W2 with v3 until the re-check passes.

## Files
- Bake: `~/workspace/models-do-top15/out/v295-pond-v3.blend` (14,151,030 B), `~/workspace/models-do-top15/out/v295-pond-v3.json`
- Probe script: `~/workspace/models-do-top15/scripts/probe_295_limbs.py`
- Spot renders: `~/workspace/pond-boots-work/295-v3-check/frame_0001.png`, `frame_0045.png`, `frame_0092.png` (v3 bake; re-rendered to this persistent dir after a /tmp wipe took the first set — byte-identical sizes)
- Reference: `~/workspace/pond-boots-work/471-W1-FIX.md` (v3 changes), `~/workspace/pond-boots-work/pond_status.md` §6 (295 history)
- BLENDER-LOCK: claimed as `pond-coord` (pond-295v3check) at 05:46 UTC, released when this check finished. No Blender running.
