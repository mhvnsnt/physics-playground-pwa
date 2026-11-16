# Kiriko (original full rig) — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (Genesis + Rigify, two rigs in the original)
- **Source measured:** all-models-fix/kiriko/kiriko_work.blend (armatures: Kiriko 246 bones = Genesis; Kiriko_RIGIFY 624 bones), read-only headless-Blender dump. Shipped GLB kiriko-phone-local/kiriko_phone_textured.glb carries Genesis only (246 joints, 123 face) — that is the known re-export fault, not the original.
- **Verification:** VERIFIED from file (read-only headless-Blender dump of the work/original blend + GLB JSON parse of the shipped Genesis-only GLB)
- **Coverage:** 47 mapped / 4 candidate (shared or unverified deformation) / 1 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `lowerJaw` |  |
| jawForward | candidate | `lowerJaw` | No dedicated protrusion bone; jaw rotation only. |
| jawLeft | candidate | `lowerJaw` | No dedicated lateral jaw bone; jaw rotation only. |
| jawRight | candidate | `lowerJaw` | No dedicated lateral jaw bone; jaw rotation only. |
| mouthClose | mapped | `LipUpperMiddle`, `LipLowerMiddle`, `lowerJaw` | Lip middles together + jaw closed. |
| mouthFunnel | candidate | `lLipCorner`, `lNasolabialMouthCorner`, `rLipCorner`, `rNasolabialMouthCorner`, `LipUpperMiddle`, `LipLowerMiddle` | No *_out lip bones in the Genesis rig; funnel shares the pucker controls. |
| mouthPucker | mapped | `lLipCorner`, `lNasolabialMouthCorner`, `rLipCorner`, `rNasolabialMouthCorner`, `LipUpperMiddle`, `LipLowerMiddle` |  |
| mouthLeft | mapped | `lLipCorner`, `lNasolabialMouthCorner`, `lLipUpperInner`, `lLipUpperOuter`, `lLipLowerInner`, `lLipLowerOuter` |  |
| mouthRight | mapped | `rLipCorner`, `rNasolabialMouthCorner`, `rLipUpperInner`, `rLipUpperOuter`, `rLipLowerInner`, `rLipLowerOuter` |  |
| mouthSmileLeft | mapped | `lLipCorner`, `lNasolabialMouthCorner` |  |
| mouthSmileRight | mapped | `rLipCorner`, `rNasolabialMouthCorner` |  |
| mouthFrownLeft | mapped | `lLipCorner`, `lNasolabialMouthCorner` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `rLipCorner`, `rNasolabialMouthCorner` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | mapped | `lNasolabialMouthCorner` | Nasolabial corner is the closest named dimple-region control. |
| mouthDimpleRight | mapped | `rNasolabialMouthCorner` | Nasolabial corner is the closest named dimple-region control. |
| mouthStretchLeft | mapped | `lLipCorner`, `lNasolabialMouthCorner`, `lLipUpperInner`, `lLipUpperOuter`, `lLipLowerInner`, `lLipLowerOuter` |  |
| mouthStretchRight | mapped | `rLipCorner`, `rNasolabialMouthCorner`, `rLipUpperInner`, `rLipUpperOuter`, `rLipLowerInner`, `rLipLowerOuter` |  |
| mouthRollLower | mapped | `lLipLowerInner`, `lLipLowerOuter`, `LipLowerMiddle` |  |
| mouthRollUpper | mapped | `lLipUpperInner`, `lLipUpperOuter`, `LipUpperMiddle` |  |
| mouthShrugLower | mapped | `LipLowerMiddle`, `lLipLowerInner`, `lLipLowerOuter` | Lower-lip controls; shrug direction unverified here. |
| mouthShrugUpper | mapped | `LipUpperMiddle`, `lLipUpperInner`, `lLipUpperOuter` | Upper-lip controls; shrug direction unverified here. |
| mouthPressLeft | mapped | `lLipCorner`, `lNasolabialMouthCorner`, `lLipUpperInner`, `lLipUpperOuter`, `lLipLowerInner`, `lLipLowerOuter` |  |
| mouthPressRight | mapped | `rLipCorner`, `rNasolabialMouthCorner`, `rLipUpperInner`, `rLipUpperOuter`, `rLipLowerInner`, `rLipLowerOuter` |  |
| mouthLowerDownLeft | mapped | `lLipLowerInner`, `lLipLowerOuter` |  |
| mouthLowerDownRight | mapped | `rLipLowerInner`, `rLipLowerOuter` |  |
| mouthUpperUpLeft | mapped | `lLipUpperInner`, `lLipUpperOuter` |  |
| mouthUpperUpRight | mapped | `rLipUpperInner`, `rLipUpperOuter` |  |
| browDownLeft | mapped | `lBrowInner`, `lBrowMid` |  |
| browDownRight | mapped | `rBrowInner`, `rBrowMid` |  |
| browInnerUp | mapped | `lBrowInner`, `rBrowInner`, `CenterBrow` |  |
| browOuterUpLeft | mapped | `lBrowOuter` |  |
| browOuterUpRight | mapped | `rBrowOuter` |  |
| cheekPuff | unmapped | — | Cheek bones exist (cheekUpper/cheekLower) but no forward/puff control by name; puff is not mapped to a squint control. |
| cheekSquintLeft | mapped | `lCheekUpper`, `lCheekLower` |  |
| cheekSquintRight | mapped | `rCheekUpper`, `rCheekLower` |  |
| eyeBlinkLeft | mapped | `lEyelidUpper`, `lEyelidUpperInner`, `lEyelidUpperOuter`, `lEyelidLower`, `lEyelidLowerInner`, `lEyelidLowerOuter` |  |
| eyeBlinkRight | mapped | `rEyelidUpper`, `rEyelidUpperInner`, `rEyelidUpperOuter`, `rEyelidLower`, `rEyelidLowerInner`, `rEyelidLowerOuter` |  |
| eyeSquintLeft | mapped | `lEyelidLower`, `lEyelidLowerInner`, `lEyelidLowerOuter`, `lCheekUpper`, `lCheekLower` |  |
| eyeSquintRight | mapped | `rEyelidLower`, `rEyelidLowerInner`, `rEyelidLowerOuter`, `rCheekUpper`, `rCheekLower` |  |
| eyeWideLeft | mapped | `lEyelidUpper`, `lEyelidUpperInner`, `lEyelidUpperOuter` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `rEyelidUpper`, `rEyelidUpperInner`, `rEyelidUpperOuter` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `lEye` |  |
| eyeLookDownRight | mapped | `rEye` |  |
| eyeLookInLeft | mapped | `lEye` |  |
| eyeLookInRight | mapped | `rEye` |  |
| eyeLookOutLeft | mapped | `lEye` |  |
| eyeLookOutRight | mapped | `rEye` |  |
| eyeLookUpLeft | mapped | `lEye` |  |
| eyeLookUpRight | mapped | `rEye` |  |
| noseSneerLeft | mapped | `lNostril`, `lLipBelowNose` |  |
| noseSneerRight | mapped | `rNostril`, `rLipBelowNose` |  |
| tongueOut | mapped | `tongue01`, `tongue02`, `tongue03`, `tongue04` | Segment chain; (drv) duplicates and inv/parent helpers are listed in the tongue section, not driven directly. |

> ARKit rows below use the Genesis rig names (the rig the shipped GLB actually carries). The Rigify rig uses the same control layout under Adri-style .L/.R names; its grouped bones are listed in rigify_groups, and its tongue chain is listed in the tongue section. A per-row Rigify column was not duplicated because the two rigs' controls are the same shapes under the two naming styles, and duplicating 52 rows would risk a transcription error.

## face_bones_genesis

```json
123
```

## face_bones_rigify_approx

```json
134
```

## face_bones_original_total

```json
253
```

## mouth_bones_per_rig

```json
47
```

## tongue

```json
{
 "count_genesis": 8,
 "count_rigify": 19,
 "count_sum_across_rigs": 27,
 "count_unique_across_rigs": 19,
 "genesis_chain": [
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04"
 ],
 "rigify_chain": [
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04"
 ],
 "rigify_ik": [
  "ik_tongue01",
  "ik_tongue02",
  "ik_tongue03",
  "ik_tongue04"
 ],
 "rigify_all": [
  "tongue01(drv)",
  "tongue01",
  "tongue02(drv)",
  "tongue02",
  "tongue03(drv)",
  "tongue03",
  "tongue04(drv)",
  "tongue04",
  "tongue_parent",
  "ik_tongue04",
  "inv_tongue04",
  "inv_tongue03",
  "inv_tongue02",
  "inv_tongue01",
  "ik_tongue03",
  "ik_tongue02",
  "ik_tongue01",
  "tongue",
  "tongue_root"
 ],
 "genesis_all": [
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04",
  "tongue04(drv)",
  "tongue03(drv)",
  "tongue02(drv)",
  "tongue01(drv)"
 ],
 "note": "Genesis tongue01-04 names are shared by both rigs (plus (drv) duplicates). Rigify adds tongue, tongue_root, tongue_parent, ik_tongue01-04 and inv_tongue01-04. Unique tongue names across both rigs = 19."
}
```

## mouth

```json
{
 "genesis_upper": [
  "lLipUpperInner",
  "lLipUpperOuter",
  "rLipUpperInner",
  "rLipUpperOuter",
  "LipUpperMiddle"
 ],
 "genesis_lower": [
  "lLipLowerInner",
  "lLipLowerOuter",
  "rLipLowerInner",
  "rLipLowerOuter",
  "LipLowerMiddle"
 ],
 "genesis_corners": [
  "lLipCorner",
  "rLipCorner",
  "lNasolabialMouthCorner",
  "rNasolabialMouthCorner"
 ],
 "rigify_upper": [
  "lipUpperInner.L",
  "lipUpperOuter.L",
  "lipUpperInner.R",
  "lipUpperOuter.R",
  "lipUpperMiddle"
 ],
 "rigify_lower": [
  "lipLowerInner.L",
  "lipLowerOuter.L",
  "lipLowerInner.R",
  "lipLowerOuter.R",
  "lipLowerMiddle"
 ],
 "rigify_corners": [
  "lipCorner.L",
  "lipCorner.R",
  "nasolabialMouthCorner.L",
  "nasolabialMouthCorner.R"
 ],
 "jaw": [
  "lowerJaw",
  "BelowJaw",
  "lJawClench",
  "rJawClench"
 ],
 "chin": [
  "Chin"
 ],
 "teeth": [
  "lowerTeeth",
  "upperTeeth"
 ]
}
```

## brows

```json
{
 "genesis_left": [
  "lBrowInner",
  "lBrowMid",
  "lBrowOuter"
 ],
 "genesis_right": [
  "rBrowInner",
  "rBrowMid",
  "rBrowOuter"
 ],
 "genesis_center": [
  "CenterBrow"
 ],
 "rigify_left": [
  "browInner.L",
  "browMid.L",
  "browOuter.L"
 ],
 "rigify_right": [
  "browInner.R",
  "browMid.R",
  "browOuter.R"
 ],
 "rigify_center": [
  "centerBrow"
 ]
}
```

## eyes

```json
{
 "genesis_eyeballs": [
  "lEye",
  "rEye"
 ],
 "genesis_lid_upper_L": [
  "lEyelidUpper",
  "lEyelidUpperInner",
  "lEyelidUpperOuter"
 ],
 "genesis_lid_upper_R": [
  "rEyelidUpper",
  "rEyelidUpperInner",
  "rEyelidUpperOuter"
 ],
 "genesis_lid_lower_L": [
  "lEyelidLower",
  "lEyelidLowerInner",
  "lEyelidLowerOuter"
 ],
 "genesis_lid_lower_R": [
  "rEyelidLower",
  "rEyelidLowerInner",
  "rEyelidLowerOuter"
 ],
 "rigify_eyeballs": [
  "eye.L",
  "eye.R"
 ],
 "rigify_lid_upper_L": [
  "eyelidUpper.L",
  "eyelidUpperInner.L",
  "eyelidUpperOuter.L"
 ],
 "rigify_lid_upper_R": [
  "eyelidUpper.R",
  "eyelidUpperInner.R",
  "eyelidUpperOuter.R"
 ],
 "rigify_lid_lower_L": [
  "eyelidLower.L",
  "eyelidLowerInner.L",
  "eyelidLowerOuter.L"
 ],
 "rigify_lid_lower_R": [
  "eyelidLower.R",
  "eyelidLowerInner.R",
  "eyelidLowerOuter.R"
 ]
}
```

## cheeks

```json
{
 "genesis_left": [
  "lCheekUpper",
  "lCheekLower"
 ],
 "genesis_right": [
  "rCheekUpper",
  "rCheekLower"
 ],
 "rigify_left": [
  "cheekUpper.L",
  "cheekLower.L"
 ],
 "rigify_right": [
  "cheekUpper.R",
  "cheekLower.R"
 ]
}
```

## nose

```json
{
 "genesis_left": [
  "lNostril",
  "lLipBelowNose"
 ],
 "genesis_right": [
  "rNostril",
  "rLipBelowNose"
 ],
 "rigify_left": [
  "nostril.L",
  "lipBelowNose.L"
 ],
 "rigify_right": [
  "nostril.R",
  "lipBelowNose.R"
 ],
 "center": [
  "Nose",
  "MidNoseBridge"
 ]
}
```

## morphs

```json
{
 "count_in_original_main_mesh": 415,
 "face_named_in_original_main_mesh": 9,
 "face_named_keys": [
  "PHMBrowCompression_HD_div2",
  "ePHMCheekCreaseL",
  "ePHMCheekCreaseR",
  "PHMCheeksDimpleCreaseL_HD_div2",
  "PHMCheeksDimpleCreaseR_HD_div2",
  "PHMNoseCompression_HD_div2",
  "eJCMFrown_HD_div2",
  "eJCMSmileFullFace_HD_div2",
  "eJCMSmileOpenFullFace_HD_div2"
 ],
 "note": "Kiriko's face is bone-driven; the 415 keys on Kiriko Mesh are mostly body morphs. Do not quote 415 as face morphs. Eyelash and eyebrow meshes each carry 5 of the same face keys."
}
```

## rigify_groups

```json
{
 "jaw": [
  "lowerJaw"
 ],
 "chin": [
  "chin"
 ],
 "teeth": [
  "lowerTeeth",
  "upperTeeth"
 ],
 "cornerL": [
  "lipCorner.L",
  "nasolabialMouthCorner.L"
 ],
 "cornerR": [
  "lipCorner.R",
  "nasolabialMouthCorner.R"
 ],
 "upperL": [
  "lipUpperInner.L",
  "lipUpperOuter.L"
 ],
 "upperR": [
  "lipUpperInner.R",
  "lipUpperOuter.R"
 ],
 "lowerL": [
  "lipLowerInner.L",
  "lipLowerOuter.L"
 ],
 "lowerR": [
  "lipLowerInner.R",
  "lipLowerOuter.R"
 ],
 "upperMid": [
  "lipUpperMiddle"
 ],
 "lowerMid": [
  "lipLowerMiddle"
 ],
 "browIL": [
  "browInner.L"
 ],
 "browIR": [
  "browInner.R"
 ],
 "browML": [
  "browMid.L"
 ],
 "browMR": [
  "browMid.R"
 ],
 "browOL": [
  "browOuter.L"
 ],
 "browOR": [
  "browOuter.R"
 ],
 "lidUL": [
  "eyelidUpper.L",
  "eyelidUpperInner.L",
  "eyelidUpperOuter.L"
 ],
 "lidUR": [
  "eyelidUpper.R",
  "eyelidUpperInner.R",
  "eyelidUpperOuter.R"
 ],
 "lidLL": [
  "eyelidLower.L",
  "eyelidLowerInner.L",
  "eyelidLowerOuter.L"
 ],
 "lidLR": [
  "eyelidLower.R",
  "eyelidLowerInner.R",
  "eyelidLowerOuter.R"
 ],
 "cheekL": [
  "cheekUpper.L",
  "cheekLower.L"
 ],
 "cheekR": [
  "cheekUpper.R",
  "cheekLower.R"
 ],
 "noseL": [
  "nostril.L",
  "lipBelowNose.L"
 ],
 "noseR": [
  "nostril.R",
  "lipBelowNose.R"
 ],
 "eyeL": [
  "eye.L"
 ],
 "eyeR": [
  "eye.R"
 ],
 "tongue_chain": [
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04"
 ],
 "tongue_ik": [
  "ik_tongue01",
  "ik_tongue02",
  "ik_tongue03",
  "ik_tongue04"
 ],
 "tongue_all": [
  "tongue01(drv)",
  "tongue01",
  "tongue02(drv)",
  "tongue02",
  "tongue03(drv)",
  "tongue03",
  "tongue04(drv)",
  "tongue04",
  "tongue_parent",
  "ik_tongue04",
  "inv_tongue04",
  "inv_tongue03",
  "inv_tongue02",
  "inv_tongue01",
  "ik_tongue03",
  "ik_tongue02",
  "ik_tongue01",
  "tongue",
  "tongue_root"
 ]
}
```

## counts

```json
{
 "mapped": 47,
 "candidate": 4,
 "unmapped": 1
}
```

## unmapped

```json
[
 "cheekPuff"
]
```

## candidates

```json
[
 "jawForward",
 "jawLeft",
 "jawRight",
 "mouthFunnel"
]
```
