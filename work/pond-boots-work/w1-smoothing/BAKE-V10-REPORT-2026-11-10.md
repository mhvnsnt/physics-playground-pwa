# Pond v10 retarget BAKE — verification report (2026-11-10, ~20:10 CST)

Bake agent 797e05a1. Scope was the v10 bake ONLY (no pelvic build, life layers, or re-render).

## Deliverables

- **Baked blend:** `~/workspace/models-do-top15/out/v471-pond-v10.blend`
  18,435,622 B, SHA-256 `a7da21adc93341f6ab17be90287d6fc1ebbd6b5a850bebe49f58e1e59de5c80e`
- **Bake JSON:** `~/workspace/models-do-top15/out/v471-pond-v10.json`
  1,183,786 B, SHA-256 `f5273ab820a027fbaab9d36893db44da053a7cb1a54da23db51e0498cf698314`
- Action `RETARGETED_TOP15_v471_pond_v10` + shape action `RETARGETED_TOP15_v471_pond_v10_SHAPE`
- Bake log: `~/workspace/pond-boots-work/w1-smoothing/bake_v10.log` (no errors/tracebacks)
- Script: `~/workspace/models-do-top15/scripts/retarget_top15_v10.py`
  SHA-256 `9e27ba4d783cf6a056a569efcfc17e671055c2ed9a292afdf75c184bb76c8b6f`
  (1523 lines; includes the roll fix below — the script changed, the inputs did not)

## Bake parameters (as run)

`--situp-share 0.5 --hip-z-scale 1.0 --face-axis 0 --face-scale 0.35`,
hide `suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx`,
from `pond_boots_work.blend` (working copy, SHA `a0f4f147…`).
Ran 2026-11-11 01:50–01:55 UTC (~5.5 min), Blender 5.2.0, exit clean.

## What VERIFIED GOOD

1. **Supine roll RESTORED (the fix I applied before baking).**
   The v10 script had lost the v6 roll in the v7→v8 rewrite (v8/v9 keyed the
   Root tip only). I restored the verbatim v7 code, adapted for the situp
   split: Root `rotation_mode="ZYX"`, `rotation_euler=(0, tip, roll)`,
   `roll = (1-stand)*90°`, `_pose_rot` set to the same ZYX matrix.
   Measured in the baked blend at every W1 frame: Root euler ZYX
   `(0.0, -37.1, +90.0)` at f1896 (thrust top); roll is exactly **+90.0°**
   at all W1 frames. v7 was `(0, -70.9, +90.0)`; v8 was `(0, -74.2, 0.0)`.
   The roll itself is correct.
2. **Hip-Z sign check PASSES.** Root loc Z at thrust tops mean **+0.0127 m**
   vs bottoms mean **−0.0592 m**: delta **+0.0719 m**, exactly the source
   hip signal (hip_cy tops 0.5157 vs bottoms 0.5876, 92 px on 1280).
   Positive scale raises the Root at tops. Confirmed both in the bake
   diagnostics AND by evaluating the baked blend.
3. **Coverage beats v7.** **365 fcurves / 110 bones** (v7: 253 / 80).
   Finger fcurves **120** (30 finger bones × 4; v7: 0), aimed frames 1,286,
   curl log 1,286 frames. Foot.L/R fcurves 6. Shape action 20 fcurves
   (20 shape keys). Frames keyed 3,615 (1–3621). Hands detected 1,439 rows.
   Face channels keyed 43, skipped 9 (same 9 as v7).
4. **Face rows keyed = 3 is NOT a defect.** The face is detected in only
   13 of 3,621 frames (feet-end camera); the v9 filter drops first-after-gap
   frames, keeping the one contiguous run (2317–2319). v7 keyed all 13.
   Face look keys are driver-overridden on eval anyway (gaze via Eye-ctrl).

## DEFECT — situp-share 0.5 does NOT conserve the torso orientation (BAKE NOT GOOD AS-IS)

The v10 comment claims "Root + spine = total_tip" conserves the torso's
world orientation. Measured against the delivered v7 bake (same probe
method, same frames — my probe reproduces the earlier v7/v8 numbers
exactly: spine head Z 0.7427 / 0.5900 at f1896), it does NOT:

| W1 frames (4 tops, 3 bottoms) | v7 (delivered) | v10 (this bake) |
|---|---|---|
| Torso above horizontal | 17–26° (lying nearly flat) | **44–53° (sitting up)** |
| Pelvis (spine head) Z, tops | 0.66–0.89 m (mean 0.77) | **1.68–1.79 m (mean 1.72)** |
| Pelvis (spine head) Z, bottoms | 0.93–1.10 m (mean 1.03) | **1.80–1.84 m (mean 1.82)** |
| Pelvis inversion (tops − bottoms) | −0.23 m | −0.10 m (halved, NOT fixed) |
| Planted foot Z at thrust tops | 0.04–0.20 m (on the floor/bed) | **0.73–0.74 m (floating ~0.7 m)** |
| Raised leg Z at thrust tops | 2.04–2.37 m | 2.05–2.20 m (matches) |

At f1896: v7 pelvis head (−1.96, 0, 0.74), torso direction 35° above
horizontal, foot R at Z 0.04. v10 pelvis head (−1.21, 0, 1.72), torso
69° above horizontal, foot R at Z 0.74. The body is folded upright
instead of lying flat, and the planted foot cannot reach the floor.

**Root cause (measured, not guessed):** the share moves tip off the Root
onto `spine.001` (pond map: `mp["spine"] = "spine.001"`; the bone named
"spine" is the pelvis and gets no share rotation). The Root's tip is a
ZYX-euler Y rotation applied BEFORE the 90° roll (acts in the image
plane); `spine.001`'s share rotation is about its local Z in the rolled
frame — rotations about DIFFERENT world axes, so they do not sum to the
same total tip. The pelvis direction in v10 matches the Root-only
computation exactly, proving the share never pitches the pelvis — it
bends the torso above a pelvis that stays too upright. The share only
works as "conserving" when there is no roll (standing); lying down, it
folds the torso.

**Consequence:** this bake must NOT go forward as the base for the pelvic
build / life layers / re-render at share 0.5 — the re-render would show
her sitting up ~45–50° with the planted foot floating, a visible
regression vs the delivered v7 video.

**Recommended next step (parent's call, not taken):** re-bake at
`--situp-share 0.0` (= v9 behaviour + roll fix + fingers + feet), which
reproduces v7's proven lying pose; fix the pelvis inversion (−0.23 m)
with a correct method afterwards (the share as implemented cannot do it,
and the `pelvis_correction_w1.json` +0.2296 m fallback lifts the whole
body including the feet). Alternatively fix the share to rotate the
pelvis about the Root tip's world axis and re-bake at 0.5.

## Watch items for the re-render (whenever a good bake lands)

- Pole twist: 3,329 frames logged; L keyed 2,610 / R 2,545 frames; the
  ±120° clamp ENGAGES (min/max hit ±120°) — check elbows on clamped frames.
  Twist log flips sign at the tail (f3611–3616, lowerArm_R +92° → −97°).
- Foot sign `_V10_FOOT_SIGN = -1` is UNMEASURED — verify by watch
  (foot medians L 34.43° / R 23.2°, flat 90.0°).
- Finger aim: 1,286 frames aimed of 3,615; undetected frames hold last value.
- Face: effectively untracked in W1 (13/3,621 frames detected) — gaze must
  come from the Eye-ctrl bone, as already known.

## Verification method

Bake log grep (no errors); JSON summary read; independent Blender probes
(`/tmp/verify_v10.py`, `/tmp/probe_roll_check.py`, `/tmp/verify_layout.py`,
`/tmp/verify_multi.py`) opening the baked blend and evaluating the action
via the Blender 5.2 channelbag API — fcurve/bone counts, Root euler +
location, spine head world Z, foot world Z, torso angle, at tops
[1896, 1946, 1999, 2047] and bottoms [1871, 1926, 1977, 2028, 2079].
v7/v8 comparison blends opened with the identical probe script.

Blender lock released after verification (owner.txt back to FREE).
