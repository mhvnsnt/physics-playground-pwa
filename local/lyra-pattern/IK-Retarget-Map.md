# IK Retarget Map — Physique Lab to Manny/Quinn (PREP ONLY)

Source of truth (data): `../finish-everything/unreal/ik-retarget-map.json`
(schema physique-lab.unreal-ik-retarget/1) + `../pullin-1to6/wh-canonical-map.json`
(WH-Canonical-22, Mixamo49/Rigify13).

Rule: one IK Rig + IK Retargeter per SOURCE RIG TYPE, not per model:
Rigify, Genesis (Diffeomorphic), Mixamo, VRM 1.0 -> Manny/Quinn.
Extra chains (tail, ears, hair, breast, butt, thigh, belly) are NOT Manny/Quinn
bones — map them by hand per character type in Unreal, never force them onto
Manny bones. Cross-engine lock: same impulse must match within frequency ±20%,
amplitude ±25%, settle ±30% between Unreal Chaos and the PWA Verlet rope
before a profile is called locked. No retarget asset has been created in-editor yet.
