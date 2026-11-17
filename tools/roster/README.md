# tools/roster — LAFAN1 retarget v2 + served Megami mesh repair

P1 proof-quality-upgrade lane, 2026-11-16/17. Two defects were found and
fixed here; both are needed for the served Megami walk to render clean.

## Defect 1 — served Megami mesh was quantized with no compensation

`examples/megami/Megami.glb` (as shipped) stores positions quantized into
[-1,1] (KHR_mesh_quantization) with NO compensating transform anywhere:
no node transform, no inverse-bind-matrix compensation. One skin covered
all 24 meshes. Result: the mesh sat in a [-1,1]^3 box while the skeleton
stands ~1.73 m tall — at rest the figure rendered as a floating
hips/torso fragment cluster, and the broken clip amplified it to a
4.05 m explosion. (Bones and morphs were healthy; the mesh-vs-skeleton
alignment was never checked before.)

Fix — `repair_mesh.py` (Kiriko pattern): split the 1 skin into 24 skins
(one per mesh), IBM' = IBM @ A_m, where A_m is a per-mesh uniform
scale + translation fit against the FLOAT source
(`_megami-rebuild-20261108/src/Megami-drivable-plain.glb`, never
quantized). Fit residual <= 0.0004 m; mapped vertices match the float
source to a median NN distance <= 0.00035 m on all 24 meshes.
`dequant_fit_final.json` holds the per-mesh (scale, translation) values.
Meshes, materials, textures, morphs, skeleton, JOINTS/WEIGHTS are
byte-identical; only the IBMs change (+82,944 B).

## Defect 2 — LAFAN1 retarget formula was wrong (systemic, all 8 clips)

`retarget_inject.py` (v1) applied an A-factor (90-180 deg per bone) and
used the source mixamo GLB's rest pose as its reference — but that rest
pose lies HORIZONTALLY while the animated pose is upright, so every
target bone carried a constant ~90-125 deg stand-up rotation. Walk
quats sat 72-180 deg from target rest at every keyframe. Scope check:
all 8 LAFAN1 clips (4 Megami + 4 Kiriko) were broken the same way.

Fix — `retarget_inject_v2.py` (copy of `retarget_inject_noamp.py` with
the transfer replaced): mean-calibrated world-orientation map, NO
A-factor, AMP off. Q_target_world(t) = Ws(t) x inv(Rs*) x Rt, where Rs*
is the quaternion mean (Markley) of the source bone's WORLD orientations
over the clip. Sampling, secondary expand, CLI identical to noamp.
`measure_glb.py` is its loader helper (same directory).

Verification (spec math, no Blender): v2 quat-dev vs rest, medians
5-15 deg (v1: 54-105 deg); skin extents bounded 1.34-1.78 m (rest
1.52/1.81); FK head at full height (Megami 1.48 m, Kiriko 1.63 m).
Residual >45 deg channels are real motion, not error: the Hips in
run/sprint/dance (the source subjects turn in the mocap volume — the
source clips themselves carry 45-58 deg mean hips variation) and
Kiriko fingertip curls (procedural secondary, unchanged from v1).
Blender own-eyes: served Megami walk renders clean at every sampled
frame (proof video in the lane record).

## Licence

LAFAN1 is CC BY-NC-ND 4.0 (Ubisoft La Forge Animation Dataset).
The clip GLBs in examples/megami/ and examples/kiriko/ are
internal/proof motion-matching data ONLY — not shipped commercial
content without an owner decision.
