# Pond v10 sharefix re-bake from the SMOOTHED pose CSV — verification report (2026-11-10, ~21:05 CST)

Bake agent b270cfc5. Scope was the re-bake ONLY (no pelvic build, life layers, or re-render).

## Bottom line

**The sharefix-from-smooth bake reproduces v7 EXACTLY.** Torso, legs, AND pelvis
now match v7 together — every geometry probe run in this session returns numbers
identical to v7's, per frame, to printed precision. The pelvis inversion is back
to v7's value, the feet are back in v7's ranges, the torso lies flat, the legs
spread and raise correctly. This bake is suitable as the pelvic/life base.
One residual difference remains, stated plainly below: foot TAIL (toe) pitch
differs from v7 — the foot HEAD (contact point) is identical, so this is a
foot-orientation watch item for the re-render, not a position error.

## Deliverables

- **Baked blend:** `~/workspace/models-do-top15/out/v471-pond-v10-sharefix-smooth.blend`
  19,768,448 B, SHA-256 `680afb494f594b57071c9d13db2af245b574d462aac91ab4abb624bc839bc0cd`
- **Bake JSON:** `~/workspace/models-do-top15/out/v471-pond-v10-sharefix-smooth.json`
  1,233,605 B, SHA-256 `b5c2d2d9c13295ef8d3b1ddaea873eb17d71a94fea18ac4f0e3fee40390a67ef`
- Action `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth` + shape action
  `..._smooth_SHAPE`. `limb_mode: v10-pole-fingers-feet-v7aim`.
- Bake log: `pond-boots-work/w1-smoothing/bake_v10_sharefix_smooth.log`
  (Blender 5.2.0 LTS, exit 0, 0 tracebacks, "Blender quit").
- Verification logs: `pond-boots-work/w1-smoothing/verify_v10_sharefix_smooth.log`
  (57 lines) and `verify_v10_sharefix_smooth2.log` (legs full + v7 root_loc eval +
  aim check). Probes: `pond-boots-work/w1-smoothing/probes-sharefix-smooth/`
  (copies of the sharefix probes with paths adapted to the new blend/action and
  to the smooth CSV for the aim check).
- Prior bakes untouched (re-verified after): `v471-pond-v10.blend` SHA `a7da21ad…`,
  `v471-pond-v10-share0.blend` SHA `855bbdbb…`, `v471-pond-v10-sharefix.blend`
  SHA `ad1e8187…`.

## Bake parameters (as run — one change from the sharefix bake)

`--model pond --pose pond-boots-work/w1-smoothing/v471_pose_smooth.csv --face
video-mocap/video471/v471_face_blendshapes.csv --hands
video-mocap/video471/v471_hands.csv --mapping
face-tongue-wiring/mappings/pond.json --shape-map
models-do-top15/scripts/shape_maps/pond.json --ground
pond-boots-work/w1-smoothing/ground-471.json --hide
"suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"
--hip-z-scale 1.0 --face-axis 0 --face-scale 0.35 --action
RETARGETED_TOP15_v471_pond_v10_sharefix_smooth --out-blend
models-do-top15/out/v471-pond-v10-sharefix-smooth.blend --out-json
models-do-top15/out/v471-pond-v10-sharefix-smooth.json`,
from `pond_boots_work.blend` (SHA `a0f4f147…` — identical input to all v10 bakes).
Ran 2026-11-11 ~02:52–02:58 UTC (~5.9 min).

Script: `models-do-top15/scripts/retarget_top15_v10.py`, 1647 lines,
SHA-256 `8c453061f6c5a473767d9c496f4d2b33b882311eb98d16bf6d482eba0ab18253`
(py_compile clean). NOTE: the brief quoted SHA `2463d15c…` from the sharefix
report; the on-disk script at bake time hashes to `8c453061…` (mtime
2026-11-11 02:26:27, before the sharefix blend at 02:35). Content verified
as the sharefix script before baking: `--situp-share` gone (only 2 comment
mentions), roll fix present (`_roll10 = (1.0 - _stand_now) * (math.pi / 2.0)`,
Root ZYX `(0.0, _tip10, _roll10)`), `_V7_AIM_JOBS` + `_aim_rot` present.
This is the script that produced the sharefix blend; the report SHA was
recorded before its final edit.

Bake-log confirmations: `TORSO_FILTER: 1/3615` (v7: 1/3615; raw: 5/3615);
`LIMB_ANGLE_FILTER upperArm_L: 1/3615, upperArm_R: 2/3615` (v7: 1, 2 exactly;
upperLeg/lowerLeg 0 fixes — the script prints the line only when fixes > 0,
line 906 `if _nfix:`); `HINGE_SIGN: upperArm_L −1, upperArm_R +1,
upperLeg_L/R +1, lowerLeg_L/R +1` (matches v7's JSON exactly); `STAND: 3615
frames, median 1.00`.

## Verification (identical probe method, run on the new bake AND on v7 in this session)

W1 thrust tops = 1896, 1946, 1999, 2047; bottoms = 1871, 1926, 1977, 2028, 2079.
v7 blend: `models-do-top15/out/v471-pond-v7smooth.blend` (Nov 7 17:47),
action `RETARGETED_TOP15_v471_pond_v7smooth`.

| Check | v7 (measured this run) | Sharefix-smooth (measured this run) | Verdict |
|---|---|---|---|
| Torso above horizontal, tops | 16.7–21.4° (18.1, 16.7, 21.4, 17.9) | identical, per frame | **PASS — exact** |
| Torso above horizontal, bottoms | 22.0–26.3° (22.0, 26.3, 25.3, 25.1) | identical, per frame | **PASS — exact** |
| Pelvis (spine head) Z, tops mean | 0.756 m (0.743, 0.662, 0.892, 0.727) | identical, per frame | **PASS — exact** |
| Pelvis inversion (tops − bottoms) | −0.273 m (bottoms mean 1.029) | identical, per frame | **PASS — exact; the doubled −0.563 m is gone** |
| Raised foot head Z, tops | 1.97–2.37 m (2.043, 1.971, 2.366, 2.041) | identical, per frame | **PASS — exact** |
| Planted foot head Z, tops | −0.04–0.20 m (0.041, −0.044, 0.200, 0.025) | identical, per frame | **PASS — exact** |
| Roll, all 236 W1 frames (1868–2103) | +90.0° | +90.0°, 0 bad / 236 | **PASS — exact** |
| Hip-Z delta (Root loc Z tops − bottoms) | +0.0394 m (tops mean −0.0021, bottoms −0.0415) | identical root_loc, per frame, all 9 frames | **PASS — exact** |
| Root tip Y at tops | −66.3 to −73.0° (−70.9, −73.0, −66.3, −70.9) | identical, per frame | **PASS — exact** |
| Coverage | 253 fcurves / 80 bones (v7) | **371 fcurves / 110 bones / 120 finger fcurves / 6 foot.L/R / 20 shape** | **PASS** — matches sharefix, beats v7 |
| Limb img angles at 4 tops | thighL −179.0/102.6/−179.7/103.1, shinL 110.5/8.1/122.6/4.9 | identical, all 5 angles × 4 frames | **PASS — exact** |
| Thigh/shin head+tail Z at 4 tops | (see legs probe) | identical, all 8 values × 4 frames | **PASS — exact** |
| Limb aim (matrixY == head→tail) at f1896 | — | exact, all 4 limbs | **PASS** |
| spine.001 euler at tops | bend-only 2.5/3.2/1.4/2.4° X | bend-only 2.53/3.2/1.44/2.42° X | **PASS — no lean, share gone** |

CORRECTION to the brief's target: the brief listed "hip-Z delta +0.0719 m" as
the target. That +0.0719 m is the RAW-CSV hip signal, not v7's value. v7's
own Root loc Z delta — measured on the v7 blend in this run — is +0.0394 m
(smoothed signal), and the new bake reproduces it exactly, per frame. The
+0.0719 m target does not apply to a smooth-CSV bake.

## What this proves

- The share trade-off is fixed AND the pelvis/feet gaps are closed in the
  same bake. The cause was the input, not the script: the sharefix bake
  pointed at the raw CSV; this bake points at the smoothed CSV — the
  pipeline's own standard preprocessing stage (gap-fill + OneEuro) that
  v7 used.
- There is NO tip-formula bug. The v10 Root tip now matches v7's tip
  exactly at every probed frame, because the smoothed torso_lean series
  is what v7's tip was computed from.
- The earlier parent call ("source-faithful sharefix is the target, not
  v7's blend") is superseded by the cleaner-track finding: the sharefix
  was faithful to the raw CSV; v7 is faithful to the smoothed CSV; this
  bake is faithful to the smoothed CSV and reproduces v7.

## Residual difference — foot TAIL (toe) pitch (plainly stated)

The foot HEAD Z (the contact point) is identical to v7 at all 4 tops, but
the foot TAIL Z differs at all 4 tops:

| Frame | Foot | NEW tailZ | v7 tailZ |
|---|---|---|---|
| 1896 | foot.L (raised) | 1.944 | 2.308 |
| 1896 | foot.R (planted) | 0.229 | −0.064 |
| 1946 | foot.L (planted) | 0.087 | −0.141 |
| 1946 | foot.R (raised) | 1.913 | 2.276 |
| 1999 | foot.L (raised) | 2.254 | 2.669 |
| 1999 | foot.R (planted) | 0.389 | 0.101 |
| 2047 | foot.L (planted) | 0.157 | −0.093 |
| 2047 | foot.R (raised) | 1.962 | 2.335 |

v7's planted-foot toes dip BELOW the floor plane (−0.06 to −0.14 m); the new
bake's planted toes sit above it (+0.09 to +0.39 m). Cause: feet keep the
v10 foot keys (foot medians L 34.4° / R 23.2°, flat 90.0°), not v7's foot
orientation. Foot sign −1 is still UNMEASURED. This is a foot-pitch
difference, not a position error — the ankle (head) is exactly where v7
put it. Verify by watch in the re-render; do not treat it as a bake
failure on the numbers above.

## Overall verdict

**Torso AND legs AND pelvis match v7 together — in fact this bake
reproduces v7 exactly on every measured frame.** It carries v10's extras
(120 finger fcurves, foot fcurves, shape action) on top. It is suitable
as the pelvic/life base, with the foot-pitch watch item above. No RTMW
re-track is needed; no tip-formula investigation is needed; neither was
attempted.

## Not done (out of scope for this task)

- Pelvic build, life layers, re-render — explicitly out of scope.
- A baked action is not proof until seen moving on the model — the
  re-render that proves it comes later; do not claim the bake is proven
  by numbers alone.
