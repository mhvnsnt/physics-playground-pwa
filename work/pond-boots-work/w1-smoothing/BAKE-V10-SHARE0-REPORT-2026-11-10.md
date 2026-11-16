# Pond v10 retarget RE-BAKE at --situp-share 0.0 — verification report (2026-11-10, ~20:20 CST)

Bake agent 723c3877. Scope was the re-bake ONLY (no pelvic build, life layers, or re-render).

## Deliverables

- **Baked blend:** `~/workspace/models-do-top15/out/v471-pond-v10-share0.blend`
  18,430,878 B, SHA-256 `855bbdbbe0677301ce21801e89a6c313c9fe4a74fbb6b81918020e0d4f80da91`
- **Bake JSON:** `~/workspace/models-do-top15/out/v471-pond-v10-share0.json`
  1,183,790 B, SHA-256 `5a34f646df7eefc2e91924af6d3b36db8ef0e1ffceab9a39564d99dd39a5d4f2`
- Action `RETARGETED_TOP15_v471_pond_v10_share0` + shape action `..._share0_SHAPE`
- Bake log: `~/workspace/pond-boots-work/w1-smoothing/bake_v10_share0.log` (no errors/tracebacks)
- Script: `~/workspace/models-do-top15/scripts/retarget_top15_v10.py`
  SHA-256 `9e27ba4d783cf6a056a569efcfc17e671055c2ed9a292afdf75c184bb76c8b6f`
  (1523 lines, unchanged — roll fix verified present before baking:
  `_roll10 = (1.0 - _stand_now) * (math.pi / 2.0)`, Root `rotation_mode="ZYX"`,
  `rotation_euler=(0.0, _tip10, _roll10)`, `_pose_rot` set to the same ZYX matrix)

## Bake parameters (as run — one change from the share-0.5 bake)

`--situp-share 0.0 --hip-z-scale 1.0 --face-axis 0 --face-scale 0.35`,
hide `suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx`,
from `pond_boots_work.blend` (SHA `a0f4f147…` — identical to the share-0.5 input),
pose/face/hands `video471/v471_pose.csv`, `v471_face_blendshapes.csv`,
`v471_hands.csv` (NOT the fixS8 89-row variants — row counts match the
share-0.5 bake: 3615 detected pose rows, 1439 hand rows, 13 face rows),
mapping `face-tongue-wiring/mappings/pond.json`,
shape-map `models-do-top15/scripts/shape_maps/pond.json`,
ground `pond-boots-work/w1-smoothing/ground-471.json`.
Ran 2026-11-11 02:03–02:09 UTC (~6 min), Blender 5.2.0, exit clean.
Bake diagnostics identical to the share-0.5 run (ZSMOOTH 14460, STAND
3615 frames median 1.00, FACE_FILTER same 10 dropped frames, GROUND 482,
FINGERS 30 bones, FEET medians L 34.4 / R 23.2).

## VERDICT — torso restored, legs broken in a NEW way: DO NOT use as the base either

The re-bake fixes the headline defect (no more sitting up) but does NOT
reproduce v7's lying pose. The share parameter trades the torso against
the legs: 0.5 gets the legs right and the torso wrong; 0.0 gets the torso
right and the legs wrong. **No single share value reproduces v7.** This
bake must NOT go forward as the pelvic/life base — same as share 0.5,
different defect. A re-render from it would show her lying flat with
both legs hanging down, neither foot on the floor and neither leg raised.

## Verification (identical probe method as the v10 report — same scripts,
## same frames: tops [1896, 1946, 1999, 2047], bottoms [1871, 1926, 1977, 2028, 2079];
## probe reproduces the v10 report's v7 and share-0.5 numbers exactly, so the
## comparison is apples-to-apples)

| W1 measure | v7 (delivered) | v10 share 0.5 | v10 share 0.0 (this bake) | Target |
|---|---|---|---|---|
| Roll, all 236 W1 frames | +90.0° | +90.0° | **+90.0° (0/236 bad)** | +90.0° — PASS |
| Hip-Z delta (Root loc Z tops − bottoms) | — | +0.0719 m | **+0.0719 m** (tops +0.0127, bottoms −0.0592) | +0.0719 — PASS |
| Torso above horizontal, tops | 16.7–21.4° | 44–53° | **14.3–21.5°** | 17–26° — lying flat restored; 2 tops ~2–3° low |
| Torso above horizontal, bottoms | 22.0–26.3° | 49.5–52.5° | **26.7–32.5°** | — up to 6° above v7 |
| Pelvis (spine head) Z, tops mean | 0.756 m | 1.72 m | **0.671 m** | ~0.77 — 0.085 low |
| Pelvis (spine head) Z, bottoms mean | 1.029 m | 1.82 m | **1.234 m** | ~1.03 — 0.20 high |
| Pelvis inversion (tops − bottoms) | −0.273 m | −0.10 m | **−0.563 m** | −0.23 — DOUBLED, worse than v7 |
| Planted (lower) foot Z at thrust tops | −0.04–0.20 m | 0.73–0.74 m | **0.27–0.38 m** | 0.04–0.20 — floats ~0.3 m, FAIL |
| Raised (higher) foot Z at thrust tops | 1.97–2.37 m | 2.05–2.20 m | **0.48–1.02 m** | 2.04–2.37 — COLLAPSED, FAIL |
| Coverage | 253 fcurves / 80 bones | 365 / 110 | **365 / 110, fingers 120, foot.L/R 6, shape 20** | matches share 0.5 — PASS |
| Face rows keyed / hand rows detected / finger frames aimed | — | 3 / 1439 / 1286 | **3 / 1439 / 1286** | identical to share 0.5 — PASS |

## What is GOOD in this bake

1. **Sitting-up defect GONE.** Torso 14–22° at thrust tops (was 44–53°),
   pelvis head Z tops mean 0.67 m (was 1.72 m). She lies flat again.
2. **Roll exact at every W1 frame** (+90.0°, 0 bad of 236 — fcurve
   evaluation, not just the 9 probed frames).
3. **Hip-Z sign exact** (+0.0719 m, tops +0.0127 / bottoms −0.0592 —
   identical to the share-0.5 bake, exactly the source hip signal).
4. **Coverage identical to share 0.5** (365 fcurves / 110 bones, 120
   finger fcurves, 30 finger bones, 1286 aimed frames, 20 shape fcurves).

## What is WRONG in this bake

1. **The raised leg does not rise.** At thrust tops the higher foot is
   0.48–1.02 m (v7: 1.97–2.37 m; share 0.5: 2.05–2.20 m). Both thighs
   point down-ish (thigh tails 0.27–1.11 m vs v7's 0.82–1.71 m up).
   The legs do not spread.
2. **The planted foot floats ~0.3 m** (0.27–0.38 m vs v7's −0.04–0.20 m).
   Better than share 0.5's 0.73 m, still not on the floor.
3. **Pelvis inversion worse than v7** (−0.56 m vs −0.23 m): pelvis head Z
   bottoms mean 1.23 m vs v7's 1.03 m — the pelvis rides ~0.20 m too
   high at thrust bottoms. Root tip swings wider than v7 (tops −66 to
   −77° vs v7 −66 to −73°; bottoms −51 to −57° vs v7 −58 to −64°).

## Root cause (measured, not guessed)

The thigh/shin keyed LOCALS are **identical** in the share-0.5 and
share-0.0 bakes (thigh.L −140.1° at f1896 in both; thigh.R −23.7°;
shin.L 67.7°; shin.R 816.8° — to the tenth of a degree at all 4 tops).
The leg locals do not depend on the share at all — they are computed
against `_pelvis_img`, which is derived from the FULL tip before the
share split. But the legs' parent (the Root) carries only
`(1 − share)` of the tip. So the legs' world direction moves with the
share while their locals stay fixed: the legs can only be right at one
share value. Measured against the source CSV image angles
(`seg_angle` on hip→knee):

| frame | source thigh (up leg) | share 0.5 | share 0.0 |
|---|---|---|---|
| f1896 L | −145.7° | −142.5° (off 3°) | −105.4° (off 40°) |
| f1946 R | −169.8° | −142.4° (off 27°) | −103.8° (off 66°) |
| f1999 L | −159.3° | −146.3° (off 13°) | −113.0° (off 46°) |
| f2047 R | −174.6° | −143.8° (off 31°) | −106.4° (off 68°) |

The up-leg lands right only near share 0.5; the torso lands right only
at share 0.0 (torso parent chain Root + spine.001 sums to the full tip
at any share, so the torso is share-conserved; the legs' parent is the
Root alone, so they are not). **The v10 situp-share as implemented
cannot satisfy torso and legs at once.** (For completeness: v7 gets the
DOWN leg within 2–5° of the source and overshoots the UP leg to ±180°;
share 0.5 gets the UP leg right and the DOWN leg wrong by ~60°; share
0.0 gets neither leg right. The 2D swing model cannot capture both legs
at once in any of these bakes — but v7's numbers are the task's stated
target, and share 0.0 fails them on feet/legs.)

## Recommended next step (parent's call, NOT taken)

Fix the share itself, as the v10 report already named: make the share
rotate the pelvis about the Root tip's world axis (so the legs' parent
carries the full tip at any share), OR make the leg reference
(`_pelvis_img`) use the post-share Root tip so the leg locals
compensate — then re-bake and verify torso AND legs against v7 in one
bake. Do NOT re-bake at another share value hoping for a compromise:
the measurement above shows the legs move 1:1 with the Root tip while
their locals stay fixed, so any middle share just splits the error
between torso and legs.

## Watch items carried over (unchanged from the v10 report)

- Pole twist ±120° clamp ENGAGES; twist log flips sign at f3611–3616.
- Foot sign `_V10_FOOT_SIGN = -1` is UNMEASURED — verify by watch.
- Finger aim: 1,286/3,615 frames aimed; undetected frames hold last value.
- Face effectively untracked in W1 (13/3,621 frames) — gaze via Eye-ctrl.

## Verification method

Bake log grep (0 tracebacks); JSON summary read; independent Blender
probes opening the baked blend and evaluating the action via the Blender
5.2 channelbag API — `/tmp/verify_v10_share0.py` (coverage, Root euler +
location, spine head Z, 4 tops + 5 bottoms), `/tmp/verify_multi.py` +
`/tmp/verify_multi2.py` (spine head Z, foot L/R Z, torso angle),
`/tmp/probe_legs.py` (thigh/shin/foot head+tail world Z),
`/tmp/probe_keyed_locals.py` (keyed thigh/shin/Root/spine.001 rotations),
`/tmp/probe_img_angles.py` (baked limb image-plane angles vs source CSV
`seg_angle`), `/tmp/probe_roll_all.py` (Root euler Z at all 236 W1 frames).
v7 (`v471-pond-v7smooth.blend`) and share-0.5 (`v471-pond-v10.blend`)
opened with the identical probes.

Blender lock released after verification (owner.txt back to FREE).
