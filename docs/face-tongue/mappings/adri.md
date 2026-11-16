# Adri — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (Genesis/Daz-style) + original-only morphs (not in phone GLB)
- **Source measured:** hold-none-work/phone-glbs/adri_phone.glb (skin: Adri Rig, 727 joints) for bones; real-model-demo-v2/_adri/Adrii_v5.2.blend (rig 727 joints; Adri Mesh 557 shape keys) for morph alternatives
- **Verification:** VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the original blend)
- **Coverage:** 47 mapped / 4 candidate (shared or unverified deformation) / 1 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `lowerJaw` |  |
| jawForward | candidate | `lowerJaw` | No dedicated protrusion bone; jaw rotation only. |
| jawLeft | candidate | `lowerJaw` | No dedicated lateral jaw bone; jaw rotation only. |
| jawRight | candidate | `lowerJaw` | No dedicated lateral jaw bone; jaw rotation only. |
| mouthClose | mapped | `lipUpperMiddle`, `lipLowerMiddle`, `lowerJaw` | Lip middles together + jaw closed. |
| mouthFunnel | candidate | `lipCorner.L`, `nasolabialMouthCorner.L`, `lipCorner.R`, `nasolabialMouthCorner.R`, `lipUpperMiddle`, `lipLowerMiddle` | No *_out lip bones in the Genesis rig; funnel shares the pucker controls. |
| mouthPucker | mapped | `lipCorner.L`, `nasolabialMouthCorner.L`, `lipCorner.R`, `nasolabialMouthCorner.R`, `lipUpperMiddle`, `lipLowerMiddle` |  |
| mouthLeft | mapped | `lipCorner.L`, `nasolabialMouthCorner.L`, `lipUpperInner.L`, `lipUpperOuter.L`, `lipLowerInner.L`, `lipLowerOuter.L` |  |
| mouthRight | mapped | `lipCorner.R`, `nasolabialMouthCorner.R`, `lipUpperInner.R`, `lipUpperOuter.R`, `lipLowerInner.R`, `lipLowerOuter.R` |  |
| mouthSmileLeft | mapped | `lipCorner.L`, `nasolabialMouthCorner.L` |  |
| mouthSmileRight | mapped | `lipCorner.R`, `nasolabialMouthCorner.R` |  |
| mouthFrownLeft | mapped | `lipCorner.L`, `nasolabialMouthCorner.L` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `lipCorner.R`, `nasolabialMouthCorner.R` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | mapped | `nasolabialMouthCorner.L` | Nasolabial corner is the closest named dimple-region control. |
| mouthDimpleRight | mapped | `nasolabialMouthCorner.R` | Nasolabial corner is the closest named dimple-region control. |
| mouthStretchLeft | mapped | `lipCorner.L`, `nasolabialMouthCorner.L`, `lipUpperInner.L`, `lipUpperOuter.L`, `lipLowerInner.L`, `lipLowerOuter.L` |  |
| mouthStretchRight | mapped | `lipCorner.R`, `nasolabialMouthCorner.R`, `lipUpperInner.R`, `lipUpperOuter.R`, `lipLowerInner.R`, `lipLowerOuter.R` |  |
| mouthRollLower | mapped | `lipLowerInner.L`, `lipLowerOuter.L`, `lipLowerMiddle` |  |
| mouthRollUpper | mapped | `lipUpperInner.L`, `lipUpperOuter.L`, `lipUpperMiddle` |  |
| mouthShrugLower | mapped | `lipLowerMiddle`, `lipLowerInner.L`, `lipLowerOuter.L` | Lower-lip controls; shrug direction unverified here. |
| mouthShrugUpper | mapped | `lipUpperMiddle`, `lipUpperInner.L`, `lipUpperOuter.L` | Upper-lip controls; shrug direction unverified here. |
| mouthPressLeft | mapped | `lipCorner.L`, `nasolabialMouthCorner.L`, `lipUpperInner.L`, `lipUpperOuter.L`, `lipLowerInner.L`, `lipLowerOuter.L` |  |
| mouthPressRight | mapped | `lipCorner.R`, `nasolabialMouthCorner.R`, `lipUpperInner.R`, `lipUpperOuter.R`, `lipLowerInner.R`, `lipLowerOuter.R` |  |
| mouthLowerDownLeft | mapped | `lipLowerInner.L`, `lipLowerOuter.L` |  |
| mouthLowerDownRight | mapped | `lipLowerInner.R`, `lipLowerOuter.R` |  |
| mouthUpperUpLeft | mapped | `lipUpperInner.L`, `lipUpperOuter.L` |  |
| mouthUpperUpRight | mapped | `lipUpperInner.R`, `lipUpperOuter.R` |  |
| browDownLeft | mapped | `browInner.L`, `browMid.L` |  |
| browDownRight | mapped | `browInner.R`, `browMid.R` |  |
| browInnerUp | mapped | `browInner.L`, `browInner.R`, `centerBrow` |  |
| browOuterUpLeft | mapped | `browOuter.L` |  |
| browOuterUpRight | mapped | `browOuter.R` |  |
| cheekPuff | unmapped | — | Cheek bones exist (cheekUpper/cheekLower) but no forward/puff control by name; puff is not mapped to a squint control. |
| cheekSquintLeft | mapped | `cheekUpper.L`, `cheekLower.L` |  |
| cheekSquintRight | mapped | `cheekUpper.R`, `cheekLower.R` |  |
| eyeBlinkLeft | mapped | `eyelidUpper.L`, `eyelidUpperInner.L`, `eyelidUpperOuter.L`, `eyelidLower.L`, `eyelidLowerInner.L`, `eyelidLowerOuter.L` |  |
| eyeBlinkRight | mapped | `eyelidUpper.R`, `eyelidUpperInner.R`, `eyelidUpperOuter.R`, `eyelidLower.R`, `eyelidLowerInner.R`, `eyelidLowerOuter.R` |  |
| eyeSquintLeft | mapped | `eyelidLower.L`, `eyelidLowerInner.L`, `eyelidLowerOuter.L`, `cheekUpper.L`, `cheekLower.L` |  |
| eyeSquintRight | mapped | `eyelidLower.R`, `eyelidLowerInner.R`, `eyelidLowerOuter.R`, `cheekUpper.R`, `cheekLower.R` |  |
| eyeWideLeft | mapped | `eyelidUpper.L`, `eyelidUpperInner.L`, `eyelidUpperOuter.L` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `eyelidUpper.R`, `eyelidUpperInner.R`, `eyelidUpperOuter.R` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `eye.L` |  |
| eyeLookDownRight | mapped | `eye.R` |  |
| eyeLookInLeft | mapped | `eye.L` |  |
| eyeLookInRight | mapped | `eye.R` |  |
| eyeLookOutLeft | mapped | `eye.L` |  |
| eyeLookOutRight | mapped | `eye.R` |  |
| eyeLookUpLeft | mapped | `eye.L` |  |
| eyeLookUpRight | mapped | `eye.R` |  |
| noseSneerLeft | mapped | `nostril.L`, `lipBelowNose.L` |  |
| noseSneerRight | mapped | `nostril.R`, `lipBelowNose.R` |  |
| tongueOut | mapped | `tongue01`, `tongue02`, `tongue03`, `tongue04`, `ik_tongue01`, `ik_tongue02`, `ik_tongue03`, `ik_tongue04`, `tongue_root` | Segment chain; (drv) duplicates and inv/parent helpers are listed in the tongue section, not driven directly. |

## face_bones

```json
137
```

## mouth_bones

```json
47
```

## tongue

```json
{
 "count": 18,
 "control_chain": [
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04"
 ],
 "ik_chain": [
  "ik_tongue01",
  "ik_tongue02",
  "ik_tongue03",
  "ik_tongue04"
 ],
 "all_tongue_bone_names": [
  "ik_tongue01",
  "ik_tongue02",
  "ik_tongue03",
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04",
  "tongue04(drv)",
  "tongue03(drv)",
  "tongue02(drv)",
  "tongue01(drv)",
  "tongue_parent",
  "ik_tongue04",
  "inv_tongue04",
  "inv_tongue03",
  "inv_tongue02",
  "inv_tongue01",
  "tongue_root"
 ],
 "note": "tongue_parent and tongue_root are helpers in the same set; inv_tongue01-04 are inverse helpers. (drv) names are driver duplicates of tongue01-04."
}
```

## mouth

```json
{
 "upper_lip": [
  "lipUpperInner.L",
  "lipUpperOuter.L",
  "lipUpperInner.R",
  "lipUpperOuter.R",
  "lipUpperMiddle"
 ],
 "lower_lip": [
  "lipLowerInner.L",
  "lipLowerOuter.L",
  "lipLowerInner.R",
  "lipLowerOuter.R",
  "lipLowerMiddle"
 ],
 "corners": [
  "lipCorner.L",
  "lipCorner.R",
  "nasolabialMouthCorner.L",
  "nasolabialMouthCorner.R"
 ],
 "jaw": [
  "lowerJaw",
  "belowJaw",
  "jawClench.L",
  "jawClench.R"
 ],
 "chin": [
  "chin"
 ],
 "teeth": [
  "lowerTeeth",
  "upperTeeth"
 ],
 "extra": [
  "lipBelow",
  "lipBelowNose.L",
  "lipBelowNose.R",
  "lipNasolabialCrease.L",
  "lipNasolabialCrease.R"
 ]
}
```

## brows

```json
{
 "left": [
  "browInner.L",
  "browMid.L",
  "browOuter.L"
 ],
 "right": [
  "browInner.R",
  "browMid.R",
  "browOuter.R"
 ],
 "center": [
  "centerBrow"
 ]
}
```

## eyes

```json
{
 "eyeballs": [
  "eye.L",
  "eye.R"
 ],
 "eyelid_upper_L": [
  "eyelidUpper.L",
  "eyelidUpperInner.L",
  "eyelidUpperOuter.L"
 ],
 "eyelid_upper_R": [
  "eyelidUpper.R",
  "eyelidUpperInner.R",
  "eyelidUpperOuter.R"
 ],
 "eyelid_lower_L": [
  "eyelidLower.L",
  "eyelidLowerInner.L",
  "eyelidLowerOuter.L"
 ],
 "eyelid_lower_R": [
  "eyelidLower.R",
  "eyelidLowerInner.R",
  "eyelidLowerOuter.R"
 ]
}
```

## cheeks

```json
{
 "left": [
  "cheekUpper.L",
  "cheekLower.L"
 ],
 "right": [
  "cheekUpper.R",
  "cheekLower.R"
 ]
}
```

## nose

```json
{
 "left": [
  "nostril.L",
  "lipBelowNose.L"
 ],
 "right": [
  "nostril.R",
  "lipBelowNose.R"
 ],
 "center": [
  "nose",
  "midNoseBridge"
 ]
}
```

## morphs

```json
{
 "count_in_phone_glb": 0,
 "count_in_original_blend_mesh": 557,
 "face_named_in_original": 135,
 "note": "Phone GLB carries 0 morph targets, so morphs cannot drive the phone model as shipped. The original blend's Adri Mesh carries a near-complete ARKit-like facs_* set (see original_morph_mapping); that set is an alternative for a future re-export, NOT a claim about the phone GLB."
}
```

## original_morph_mapping

```json
{
 "jawOpen": "facs_cbs_JawOpen_div2",
 "jawForward": "facs_cbs_JawForward_div2",
 "jawLeft": "facs_cbs_JawLeft_div2",
 "jawRight": "facs_cbs_JawRight_div2",
 "mouthClose": "facs_bs_MouthClose_div2",
 "mouthFunnel": "facs_bs_MouthFunnel_div2",
 "mouthPucker": "facs_bs_MouthPucker_div2",
 "mouthLeft": "facs_bs_MouthLeft_div2",
 "mouthRight": "facs_bs_MouthRight_div2",
 "mouthSmileLeft": "facs_bs_MouthSmileLeft_div2",
 "mouthSmileRight": "facs_bs_MouthSmileRight_div2",
 "mouthFrownLeft": "facs_bs_MouthFrownLeft_div2",
 "mouthFrownRight": "facs_bs_MouthFrownRight_div2",
 "mouthDimpleLeft": "facs_bs_MouthDimpleLeft_div2",
 "mouthDimpleRight": "facs_bs_MouthDimpleRight_div2",
 "mouthStretchLeft": "facs_bs_MouthStretchLeft_div2",
 "mouthStretchRight": "facs_bs_MouthStretchRight_div2",
 "mouthRollLower": "facs_bs_MouthRollLower_div2",
 "mouthRollUpper": "facs_bs_MouthRollUpper_div2",
 "mouthShrugLower": "facs_bs_MouthShrugLower_div2",
 "mouthShrugUpper": "facs_bs_MouthShrugUpper_div2",
 "mouthPressLeft": "facs_bs_MouthPressLeft_div2",
 "mouthPressRight": "facs_bs_MouthPressRight_div2",
 "mouthLowerDownLeft": "facs_bs_MouthLowerDownLeft_div2",
 "mouthLowerDownRight": "facs_bs_MouthLowerDownRight_div2",
 "mouthUpperUpLeft": "facs_bs_MouthUpperUpLeft_div2",
 "mouthUpperUpRight": "facs_bs_MouthUpperUpRight_div2",
 "browDownLeft": "facs_BrowDownLeft",
 "browDownRight": "facs_BrowDownRight",
 "browInnerUp": "facs_bs_BrowInnerUpLeft_div2 + facs_bs_BrowInnerUpRight_div2 (two keys, one per side)",
 "browOuterUpLeft": "facs_BrowOuterUpLeft",
 "browOuterUpRight": "facs_BrowOuterUpRight",
 "cheekPuff": "facs_bs_CheekPuffLeft_div2 + facs_bs_CheekPuffRight_div2 (two keys; no per-side ARKit split in the key names beyond L/R)",
 "cheekSquintLeft": "facs_bs_CheekSquintLeft_div2",
 "cheekSquintRight": "facs_bs_CheekSquintRight_div2",
 "eyeBlinkLeft": "facs_cbs_EyeBlinkLeft_div2",
 "eyeBlinkRight": "facs_cbs_EyeBlinkRight_div2",
 "eyeSquintLeft": "facs_bs_EyeSquintLeft_div2",
 "eyeSquintRight": "facs_bs_EyeSquintRight_div2",
 "eyeWideLeft": "facs_cbs_EyesWideLeft_div2",
 "eyeWideRight": "facs_cbs_EyesWideRight_div2",
 "eyeLookDownLeft": "facs_cbs_EyeLookDownLeft_div2",
 "eyeLookDownRight": "facs_cbs_EyeLookDownRight_div2",
 "eyeLookInLeft": "facs_bs_EyeLookInLeft_div2",
 "eyeLookInRight": "facs_bs_EyeLookInRight_div2",
 "eyeLookOutLeft": "facs_bs_EyeLookOutLeft_div2",
 "eyeLookOutRight": "facs_bs_EyeLookOutRight_div2",
 "eyeLookUpLeft": "facs_cbs_EyeLookUpLeft_div2",
 "eyeLookUpRight": "facs_cbs_EyeLookUpRight_div2",
 "noseSneerLeft": "facs_bs_NoseSneerLeft_div2",
 "noseSneerRight": "facs_bs_NoseSneerRight_div2",
 "tongueOut": "facs_bs_TongueOut"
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
