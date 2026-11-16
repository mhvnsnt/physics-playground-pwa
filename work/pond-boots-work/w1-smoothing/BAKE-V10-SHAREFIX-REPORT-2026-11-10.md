# BAKE-V10-SHAREFIX REPORT — 2026-11-10

## What this is

The v10 situp-share is removed and v7's quaternion limb aim is restored
verbatim in `retarget_top15_v10.py`. Re-baked as
`v471-pond-v10-sharefix`. The two share defects are gone (no sit-up, no
leg collapse) — torso AND legs move correctly in ONE bake for the first
time. But the bake does **not** exactly reproduce v7's feet/pelvis
numbers. The remaining error is **not** the share and **not** the limb
aim — it is the v10 Root-tip formula plus an unexplained deviation in
v7's own blend. Reported plainly below; nothing here is presented as a
full v7 reproduction.

## The fix (script)

`models-do-top15/scripts/retarget_top15_v10.py` — was 1523 lines, SHA
`9e27ba4d…`; now 1647 lines, SHA
`2463d15ca0cdcd7de2d7f0bd3444e9b759098ed05d8d287f24f37df5b94a7bb0`
(`py_compile` clean). Roll fix KEPT (Root ZYX (0, tip, roll), roll =
(1−stand)·90°).

- `--situp-share` REMOVED (argparse, all uses, JSON field). Root carries
  the FULL tip again: `_tip10 = (1−stand)·_total_tip`. spine.001 keeps
  only bend + the standing lean (`−stand·total_tip`), as in v7.
- v7 limb aim restored VERBATIM from `retarget_top15_v7.py` (diffed line
  by line after the bake): `_limb_ang` absolute-angle pre-pass
  (visibility-gated v≥0.5, unwrapped, median-3 filtered 0.15 rad),
  `_aim_rot` (long axis → source direction `(sin, 0, −cos)`, swing axis
  pinned to camera axis Y), `_hinge_sign`. Applied to 6 jobs:
  upperArm_L/R, upperLeg_L/R, lowerLeg_L/R. Forearms keep the v9 3D
  aim; feet keep the v10 keys.
- The v8/v9 `_unwrapped_dev` / `_bend` series are retained as
  diagnostics only — the limb loop no longer keys them.
- Aim jobs are quaternion-keyed (v7 pattern); the keyframe loop keys
  `rotation_quaternion` for `_V9_AIM_JOBS` and `_V7_AIM_JOBS`.
- Hinge signs (printed by the bake, match v7's JSON exactly):
  `upperArm_L −1, upperArm_R +1, upperLeg_L/R +1, lowerLeg_L/R +1`.

Why this fix and not a middle share: measured twice — the thigh/shin
keyed locals are IDENTICAL in the share-0.5 and share-0.0 bakes, so leg
locals never depended on the share; the legs' parent (Root) carries
(1−share) of the tip, so leg world direction moves with the share
while locals stay fixed. The v8/v9 rewrite replaced v7's quaternion
aim with single-axis euler swings, and no single-axis swing about a
parent-fixed axis can reach the target direction once the Root roll
(+90°) moves the swing axis out of the camera axis (v7 header: "the
target direction in parent space sits nearly ALONG the hinge axis").

## The bake

- Command: `blender -b pond_boots_work.blend --python
  retarget_top15_v10.py -- --model pond --pose
  video-mocap/video471/v471_pose.csv --face
  video-mocap/video471/v471_face_blendshapes.csv --hands
  video-mocap/video471/v471_hands.csv --mapping
  face-tongue-wiring/mappings/pond.json --shape-map
  models-do-top15/scripts/shape_maps/pond.json --ground
  pond-boots-work/w1-smoothing/ground-471.json --hide
  "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"
  --hip-z-scale 1.0 --face-axis 0 --face-scale 0.35 --action
  RETARGETED_TOP15_v471_pond_v10_sharefix --out-blend
  models-do-top15/out/v471-pond-v10-sharefix.blend --out-json
  models-do-top15/out/v471-pond-v10-sharefix.json`
  (same inputs/params as the share-0 bake, minus the share flag).
- Outputs:
  - `models-do-top15/out/v471-pond-v10-sharefix.blend` —
    19,493,305 B, SHA-256
    `ad1e81870c4302885a5723d3cab65771bece7d6bf6ca4d63e1183232ec473c7c`
  - `models-do-top15/out/v471-pond-v10-sharefix.json` — 1,177,033 B,
    SHA-256 `ce514120df2637db8a1697fa9673827d6e28d8c513589bdcd8bc76bd9b4672c8`
  - Action `RETARGETED_TOP15_v471_pond_v10_sharefix`, 3615 frames
    keyed, range 1–3621. `limb_mode: v10-pole-fingers-feet-v7aim`.
- Bake log: `pond-boots-work/w1-smoothing/bake_v10_sharefix.log`
  (Blender quit clean, no tracebacks; `HINGE_SIGN` + 6×
  `LIMB_ANGLE_FILTER` lines present; `STAND: 3615 frames, median 1.00`).
- Prior bakes untouched (re-verified after): `v471-pond-v10.blend`
  SHA `a7da21ad…`, `v471-pond-v10-share0.blend` SHA `855bbdbb…`.

## Verification (identical probe method, run on sharefix AND v7)

Probes: `pond-boots-work/w1-smoothing/probes-sharefix/` (copies of the
/tmp scripts used by the share-0 agent, plus `probe_aim_check.py` and
`probe_torso2047.py`). Logs: `verify_v10_sharefix.log`,
`verify_v7_compare.log`. W1 thrust tops = 1896, 1946, 1999, 2047;
bottoms = 1871, 1926, 1977, 2028, 2079. v7 numbers below were
re-measured with the same probes on `v471-pond-v7smooth.blend`
(the brief's "0.04–0.20 m planted foot" is corrected by measurement:
v7's planted foot is −0.04–0.20 m; v7's pelvis inversion is −0.277 m
by the 4-bottoms measure, −0.23 m per the earlier report).

| Check | v7 (measured) | Sharefix (measured) | Verdict |
|---|---|---|---|
| Torso above horizontal, tops | 16.7–21.4° (18.1, 16.7, 21.4, 17.9) | 14.3–21.5° (16.3, 14.3, 21.5, 15.4) | **PASS** — lies flat; 1.8–2.5° flatter at 3 tops, identical at f1999 |
| Roll, all W1 frames (1868–2103) | +90.0° | +90.0°, 0 bad / 236 | **PASS** |
| Hip-Z delta (Root loc Z tops − bottoms) | +0.0719 m | +0.0719 m exact (tops +0.0127, bottoms −0.0592) | **PASS** |
| Coverage | 365 fcurves / 110 bones / 120 fingers | 371 fcurves / 110 bones / 120 fingers | **PASS** (+6 = quaternion aim keys 4 channels/bone vs 3 euler) |
| Raised foot, tops | 1.97–2.37 m (2.043, 1.971, 2.366, 2.041) | 2.22–2.61 m (2.216, 2.375, 2.610, 2.368) | **PARTIAL** — 3/4 in range; f1999 2.610 is +0.24 m high |
| Planted foot, tops | −0.04–0.20 m (0.041, −0.044, 0.200, 0.025) | −0.28–0.17 m (−0.146, −0.277, 0.174, −0.135) | **PARTIAL** — 1/4 in range; f1946 −0.277 is −0.24 m low |
| Pelvis head Z, tops mean | 0.756 m (0.743, 0.662, 0.892, 0.727) | 0.671 m (0.647, 0.531, 0.900, 0.605) | **MISS** — 0.085 m low |
| Pelvis inversion (tops − bottoms) | −0.277 m (bottoms mean 1.033) | −0.563 m (bottoms mean 1.234) | **MISS** — doubled; identical to share-0's −0.563 |
| spine.001 euler, tops | bend-only (2.5, 3.2, 1.4, 2.4° X) | bend-only (3.9, 4.8, 1.7, 3.6° X) | **PASS** — no lean, share gone |
| Keyed locals, thigh.L f1896 | quat [0.401, −0.58, 0.409, −0.579] | quat [0.238, −0.666, 0.245, −0.663] | aim jobs are quaternions in both; values differ (see §2) |

## 1. What the sharefix proves

- The sit-up is gone and the leg collapse is gone **in the same bake**.
  The share trade-off is eliminated, not split: torso = share-0's
  accepted flat torso, legs = moving correctly (alternating raised /
  planted at every top, raised foot in v7's range at 3 of 4 tops).
- The limb aim is **faithful to the source to 0.1°**. Independent
  recomputation of the v7 `_limb_ang` pre-pass from
  `v471_pose.csv` (seg_angle, unwrap, median-3) matches the baked
  limb image-plane angles exactly at all 4 tops, all 4 limbs
  (e.g. f1896: thighL −145.7°, thighR 97.9°, shinL 146.6°,
  shinR 1.1°). The matrix Y-column and head→tail agree. The aim
  code is a verified verbatim port of v7's.

## 2. What is still wrong (plainly)

**(a) Pelvis inversion doubled (−0.563 m vs v7 −0.277 m).**
The pelvis rides ~0.20 m too HIGH at thrust bottoms (bottoms mean
1.234 m vs v7's 1.033 m) and 0.085 m too LOW at tops. Cause: the v10
Root tip swings wider than v7's — tops −66.5 to −77.2° (v7 −66.3 to
−73.0°), bottoms −50.7 to −56.7° (v7 −58.3 to −63.8°). This is a
v10-vs-v7 difference in the Root-tip/torso machinery, NOT the share:
share-0 had the identical tip values and the identical −0.563 m
inversion. The tip is `(1−stand)·wrap(π − torso_now)` in both
scripts, `_torso_smooth` and `_stand` are the same code, the CSV is
the same file — yet the baked tips differ. The sharefix tip equals
the RAW `torso_lean_deg` conversion exactly (f1896: raw −105.8° →
tip −74.2°); v7's tip is a smoothed version pulled 3–8° toward the
middle (tops less tip, bottoms more tip). No cause found in the
on-disk scripts. NOT fixed by this task; needs a tip-formula
investigation, not another share value.

**(b) v7's own blend deviates from the source CSV by 20–36° on the
left leg at the thrust tops.** v7's baked limb angles (f1896:
thighL −179.0°, shinL 110.5°) do not match the `_limb_ang` series
from the CSV (−145.7°, 146.6°); the sharefix matches it exactly.
Ruled out: CSV version (current and `.pre-swapfix` give identical
angles and torso at all tops), the fixS8 file (covers only f2837–
2925, not W1), `seg_angle` (identical in v7/v10: `atan2(dx, dy)`,
no negation), the aim math (diffed verbatim), hinge signs / limb
axes (identical — confirmed from v7's own JSON), the keyframe loop
(clean, no overwrite), stale cache (`_posed_cache` reset per frame
in both). The v7 script file (mtime 2026-11-07 17:42) predates the
v7 blend (17:47) by 5 minutes, so it should be the bake script —
yet the blend does not reproduce from it + the current CSV. So
"match v7's blend" and "match the source CSV" conflict at these
frames: the sharefix follows the source, v7 does not. The parent
needs to decide which is the target. (Consequence for the feet:
the sharefix's raised foot overshoots v7 by up to +0.24 m and the
planted foot undershoots by up to −0.24 m, because its shin follows
the source's steep angle where v7's shin sits more horizontal.)

## Overall verdict

**Torso AND legs pass together in the sense the task asked — the
share trade-off is fixed and both move correctly in one bake — but
this is NOT an exact v7 reproduction.** The pelvis inversion and
foot heights are still off (see table). Do NOT use this bake as the
pelvic/life base without a parent call on (a) and (b): the pelvic
build needs the pelvis in the right place (it rides 0.20 m too high
at bottoms), and the feet need either the tip fix or a decision that
the source-faithful legs (not v7's blend) are the target.

## Addendum (2026-11-10 ~02:50, after the report was written)

**§2b is now explained: v7 was baked from a different pose CSV than
the one on disk now.** The v7 bake log
(`pond-boots-work/w1-smoothing/bake_v7smooth.log`, 2026-11-07 17:47:58
— the bake minute, action `RETARGETED_TOP15_v471_pond_v7smooth`,
3615 frames) shows every `_limb_ang` job with **3615 values and 0–3
median-filter fixes** (upperArm_L 1, upperArm_R 2, lowerArm_L 1,
lowerArm_R 3, foot_L 2; the leg jobs and foot_R printed no line =
0 fixes). The identical pre-pass run on the current
`v471_pose.csv` gives **2829–3590 values per job and 25–70 fixes**
(upperLeg_L 25/3590, lowerLeg_R 52/3457, upperArm_L 34/2896).
`TORSO_FILTER` also differs (v7: 1/3615; sharefix: 5/3615), while
`STAND` is identical (3615 frames, median 1.00). The `_limb_ang`
pre-pass gates on both endpoints visible (v≥0.5), so 3615 values per
job means v7's source had every joint visible in every frame; the
current CSV gates hundreds of frames per job. **Therefore the v7
blend's pose source was cleaner and fully visible, and it is not the
current `v471_pose.csv`.** (How the file differs despite its Nov 6
03:56 mtime predating the bake is not established — the bake may
have read a different path, or the file was replaced with mtime
preserved. The current and `.pre-swapfix` CSVs agree with each other
at the tops, so neither is v7's source.)

Consequence: the sharefix is faithful to the **current** source
(baked angles == current `_limb_ang` to 0.1°); v7's numbers come
from a cleaner source that no longer exists on disk in that form.
The remaining foot/pelvis gaps (§2a–§2b) are at least partly a
**source-data difference, not a sharefix bug** — v7's smoother tip
and more-horizontal left shin are what its cleaner track produced.
Chasing v7's exact numbers may mean chasing a source file that no
longer exists; the parent's call should weigh that.

## Not done (out of scope for this task)

- Pelvic build, life layers, re-render — explicitly out of scope.
- Root-tip formula fix — not attempted; it is a separate defect
  from the share (see §2a).
- No middle share value was tried (correctly — it would only split
  the error, per the measured root cause).
- A baked action is not proof until seen moving on the model — the
  re-render that proves it comes later.
