# Qhala — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (Rigify, two rigs in one GLB)
- **Source measured:** qhala-complete-100/qhala_phone_complete.glb (skins: qhala_rig 1463 joints; cobra_girl_metarig 774 joints)
- **Verification:** VERIFIED from file (GLB JSON-chunk parse)
- **Coverage:** 48 mapped / 4 candidate (shared or unverified deformation) / 0 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `jaw` | Control bone; DEF-jaw is the deforming bone. |
| jawForward | candidate | `jaw` | No dedicated protrusion bone; jaw rotation only. |
| jawLeft | candidate | `jaw` | No dedicated lateral jaw bone; jaw rotation only. |
| jawRight | candidate | `jaw` | No dedicated lateral jaw bone; jaw rotation only. |
| mouthClose | mapped | `lip_upper_master`, `lip_lower_master`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` | Lip segments close toward each other; jaw also closes. |
| mouthFunnel | mapped | `lip_upper_out`, `lip_lower_out`, `lip_corner_out.l`, `lip_corner_out.r` | Dedicated *_out lip bones exist in this rig. |
| mouthPucker | mapped | `lip_corner.l`, `lip_corner.r`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` | Corners inward + lip segments. |
| mouthLeft | mapped | `lip_corner.l`, `lip_corner_out.l`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l` |  |
| mouthRight | mapped | `lip_corner.r`, `lip_corner_out.r`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` |  |
| mouthSmileLeft | mapped | `lip_corner.l`, `lip_corner_out.l` |  |
| mouthSmileRight | mapped | `lip_corner.r`, `lip_corner_out.r` |  |
| mouthFrownLeft | mapped | `lip_corner.l` | Same corner bone as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `lip_corner.r` | Same corner bone as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | mapped | `lip_corner_out.l` |  |
| mouthDimpleRight | mapped | `lip_corner_out.r` |  |
| mouthStretchLeft | mapped | `lip_corner_out.l`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l` |  |
| mouthStretchRight | mapped | `lip_corner_out.r`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` |  |
| mouthRollLower | mapped | `lip_lower_master`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` | lip_lower_out also exists for the roll-out component. |
| mouthRollUpper | mapped | `lip_upper_master`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r` | lip_upper_out also exists for the roll-out component. |
| mouthShrugLower | mapped | `lip_lower_master`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` |  |
| mouthShrugUpper | mapped | `lip_upper_master`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r` |  |
| mouthPressLeft | mapped | `lip_corner.l`, `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l`, `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l` |  |
| mouthPressRight | mapped | `lip_corner.r`, `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r`, `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` |  |
| mouthLowerDownLeft | mapped | `lip_lower_01.l`, `lip_lower_02.l`, `lip_lower_03.l`, `lip_lower_04.l`, `lip_lower_05.l` |  |
| mouthLowerDownRight | mapped | `lip_lower_01.r`, `lip_lower_02.r`, `lip_lower_03.r`, `lip_lower_04.r`, `lip_lower_05.r` |  |
| mouthUpperUpLeft | mapped | `lip_upper_01.l`, `lip_upper_02.l`, `lip_upper_03.l`, `lip_upper_04.l`, `lip_upper_05.l` |  |
| mouthUpperUpRight | mapped | `lip_upper_01.r`, `lip_upper_02.r`, `lip_upper_03.r`, `lip_upper_04.r`, `lip_upper_05.r` |  |
| browDownLeft | mapped | `eyebrow_lower.L`, `eyebrow_01.l` | eyebrow_lower + innermost segment. |
| browDownRight | mapped | `eyebrow_lower.R`, `eyebrow_01.r` |  |
| browInnerUp | mapped | `eyebrow_01.l`, `eyebrow_01.r`, `eyebrow_lower.L`, `eyebrow_lower.R` | 01 = innermost brow segment; inner/outer order by segment number, not separately verified. |
| browOuterUpLeft | mapped | `eyebrow_outer.l`, `eyebrow_04.l` |  |
| browOuterUpRight | mapped | `eyebrow_outer.r`, `eyebrow_04.r` |  |
| cheekPuff | candidate | `cheek_forward_master.l`, `cheek_forward_master.r` | cheek_forward is the forward-moving cheek control; a true puff (inflation) control does not exist by name. |
| cheekSquintLeft | mapped | `cheek_master.l`, `cheek_01.l`, `cheek_02.l`, `cheek_03.l`, `cheek_04.l`, `cheek_05.l`, `cheek_bone_master.l`, `cheek_bone_01.l`, `cheek_bone_02.l`, `cheek_bone_03.l` |  |
| cheekSquintRight | mapped | `cheek_master.r`, `cheek_01.r`, `cheek_02.r`, `cheek_03.r`, `cheek_04.r`, `cheek_05.r`, `cheek_bone_master.r`, `cheek_bone_01.r`, `cheek_bone_02.r`, `cheek_bone_03.r` |  |
| eyeBlinkLeft | mapped | `eyelid_upper_master.l`, `eyelid_lower_master.l`, `eyelid_upper_01.l`, `eyelid_upper_02.l`, `eyelid_upper_03.l`, `eyelid_upper_04.l`, `eyelid_upper_05.l`, `eyelid_lower_01.l`, `eyelid_lower_02.l`, `eyelid_lower_03.l`, `eyelid_lower_04.l`, `eyelid_lower_05.l` |  |
| eyeBlinkRight | mapped | `eyelid_upper_master.r`, `eyelid_lower_master.r`, `eyelid_upper_01.r`, `eyelid_upper_02.r`, `eyelid_upper_03.r`, `eyelid_upper_04.r`, `eyelid_upper_05.r`, `eyelid_lower_01.r`, `eyelid_lower_02.r`, `eyelid_lower_03.r`, `eyelid_lower_04.r`, `eyelid_lower_05.r` |  |
| eyeSquintLeft | mapped | `eyelid_lower_01.l`, `eyelid_lower_02.l`, `eyelid_lower_03.l`, `eyelid_lower_04.l`, `eyelid_lower_05.l`, `cheek_01.l`, `cheek_02.l` |  |
| eyeSquintRight | mapped | `eyelid_lower_01.r`, `eyelid_lower_02.r`, `eyelid_lower_03.r`, `eyelid_lower_04.r`, `eyelid_lower_05.r`, `cheek_01.r`, `cheek_02.r` |  |
| eyeWideLeft | mapped | `eyelid_upper_master.l`, `eyelid_upper_01.l`, `eyelid_upper_02.l`, `eyelid_upper_03.l`, `eyelid_upper_04.l`, `eyelid_upper_05.l` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `eyelid_upper_master.r`, `eyelid_upper_01.r`, `eyelid_upper_02.r`, `eyelid_upper_03.r`, `eyelid_upper_04.r`, `eyelid_upper_05.r` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `eye.l` |  |
| eyeLookDownRight | mapped | `eye.r` |  |
| eyeLookInLeft | mapped | `eye.l` |  |
| eyeLookInRight | mapped | `eye.r` |  |
| eyeLookOutLeft | mapped | `eye.l` |  |
| eyeLookOutRight | mapped | `eye.r` |  |
| eyeLookUpLeft | mapped | `eye.l` |  |
| eyeLookUpRight | mapped | `eye.r` |  |
| noseSneerLeft | mapped | `nose_side.l`, `nose_tip.l` |  |
| noseSneerRight | mapped | `nose_side.r`, `nose_tip.r` |  |
| tongueOut | mapped | `tongue00`, `tongue01`, `tongue02`, `tongue03`, `tongue04`, `tongue05`, `tongue06`, `tongue07`, `tongue08`, `tongue09`, `tongue10`, `tongue11`, `tongue12`, `tongue13`, `tongue14`, `tongue00-master`, `tongue.base`, `tongue00-start`, `tongue00-end-twist` | Control chain tongue00-14. Deforming chain is DEF-tongue00-14; IK chain is MCH-tongue00.ik-14.ik. Drive the control chain in Three.js; do not drive DEF/MCH/ORG directly unless the rig test says so. |

## face_bones_main_rig

```json
695
```

## mouth_bones_main_rig

```json
241
```

## face_bones_unique

```json
697
```

## tongue

```json
{
 "count_main_rig": 94,
 "count_second_rig": 16,
 "count_unique_across_rigs": 94,
 "count_sum_across_rigs": 110,
 "control_chain": [
  "tongue00",
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04",
  "tongue05",
  "tongue06",
  "tongue07",
  "tongue08",
  "tongue09",
  "tongue10",
  "tongue11",
  "tongue12",
  "tongue13",
  "tongue14"
 ],
 "deforming_chain": [
  "DEF-tongue00",
  "DEF-tongue01",
  "DEF-tongue02",
  "DEF-tongue03",
  "DEF-tongue04",
  "DEF-tongue05",
  "DEF-tongue06",
  "DEF-tongue07",
  "DEF-tongue08",
  "DEF-tongue09",
  "DEF-tongue10",
  "DEF-tongue11",
  "DEF-tongue12",
  "DEF-tongue13",
  "DEF-tongue14"
 ],
 "ik_chain": [
  "MCH-tongue00.ik",
  "MCH-tongue01.ik",
  "MCH-tongue02.ik",
  "MCH-tongue03.ik",
  "MCH-tongue04.ik",
  "MCH-tongue05.ik",
  "MCH-tongue06.ik",
  "MCH-tongue07.ik",
  "MCH-tongue08.ik",
  "MCH-tongue09.ik",
  "MCH-tongue10.ik",
  "MCH-tongue11.ik",
  "MCH-tongue12.ik",
  "MCH-tongue13.ik",
  "MCH-tongue14.ik"
 ],
 "org_chain": [
  "ORG-tongue.base",
  "ORG-tongue00",
  "ORG-tongue01",
  "ORG-tongue02",
  "ORG-tongue03",
  "ORG-tongue04",
  "ORG-tongue05",
  "ORG-tongue06",
  "ORG-tongue07",
  "ORG-tongue08",
  "ORG-tongue09",
  "ORG-tongue10",
  "ORG-tongue11",
  "ORG-tongue12",
  "ORG-tongue13",
  "ORG-tongue14"
 ],
 "second_rig_chain": [
  "tongue.base",
  "tongue00",
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04",
  "tongue05",
  "tongue06",
  "tongue07",
  "tongue08",
  "tongue09",
  "tongue10",
  "tongue11",
  "tongue12",
  "tongue13",
  "tongue14"
 ],
 "all_tongue_bone_names_main_rig": [
  "DEF-tongue00",
  "DEF-tongue01",
  "DEF-tongue02",
  "DEF-tongue03",
  "DEF-tongue04",
  "DEF-tongue05",
  "DEF-tongue06",
  "DEF-tongue07",
  "DEF-tongue08",
  "DEF-tongue09",
  "DEF-tongue10",
  "DEF-tongue11",
  "DEF-tongue12",
  "DEF-tongue13",
  "DEF-tongue14",
  "MCH-tongue00-end-twist.stretch",
  "MCH-tongue00-end.parent",
  "MCH-tongue00-end.psocket",
  "MCH-tongue00-end01.hook",
  "MCH-tongue00-end01.parent",
  "MCH-tongue00-end02.hook",
  "MCH-tongue00-end02.parent",
  "MCH-tongue00-end03.hook",
  "MCH-tongue00-end03.parent",
  "MCH-tongue00-mid01.parent",
  "MCH-tongue00-mid02.parent",
  "MCH-tongue00-mid03.parent",
  "MCH-tongue00-start.psocket",
  "MCH-tongue00-start01.hook",
  "MCH-tongue00-start01.parent",
  "MCH-tongue00-start02.hook",
  "MCH-tongue00-start02.parent",
  "MCH-tongue00-start03.hook",
  "MCH-tongue00-start03.parent",
  "MCH-tongue00.ik",
  "MCH-tongue01.ik",
  "MCH-tongue02.ik",
  "MCH-tongue03.ik",
  "MCH-tongue04.ik",
  "MCH-tongue05.ik",
  "MCH-tongue06.ik",
  "MCH-tongue07.ik",
  "MCH-tongue08.ik",
  "MCH-tongue09.ik",
  "MCH-tongue10.ik",
  "MCH-tongue11.ik",
  "MCH-tongue12.ik",
  "MCH-tongue13.ik",
  "MCH-tongue14.ik",
  "ORG-tongue.base",
  "ORG-tongue00",
  "ORG-tongue01",
  "ORG-tongue02",
  "ORG-tongue03",
  "ORG-tongue04",
  "ORG-tongue05",
  "ORG-tongue06",
  "ORG-tongue07",
  "ORG-tongue08",
  "ORG-tongue09",
  "ORG-tongue10",
  "ORG-tongue11",
  "ORG-tongue12",
  "ORG-tongue13",
  "ORG-tongue14",
  "tongue.base",
  "tongue00",
  "tongue00-end",
  "tongue00-end-twist",
  "tongue00-end01",
  "tongue00-end02",
  "tongue00-end03",
  "tongue00-master",
  "tongue00-mid01",
  "tongue00-mid02",
  "tongue00-mid03",
  "tongue00-start",
  "tongue00-start01",
  "tongue00-start02",
  "tongue00-start03",
  "tongue01",
  "tongue02",
  "tongue03",
  "tongue04",
  "tongue05",
  "tongue06",
  "tongue07",
  "tongue08",
  "tongue09",
  "tongue10",
  "tongue11",
  "tongue12",
  "tongue13",
  "tongue14"
 ],
 "note": "No bone named chin or teeth was found in either Qhala skin; chin/teeth actions have no dedicated bone and are not mapped to one."
}
```

## mouth

```json
{
 "upper_lip_segments_L": [
  "lip_upper_01.l",
  "lip_upper_02.l",
  "lip_upper_03.l",
  "lip_upper_04.l",
  "lip_upper_05.l"
 ],
 "upper_lip_segments_R": [
  "lip_upper_01.r",
  "lip_upper_02.r",
  "lip_upper_03.r",
  "lip_upper_04.r",
  "lip_upper_05.r"
 ],
 "lower_lip_segments_L": [
  "lip_lower_01.l",
  "lip_lower_02.l",
  "lip_lower_03.l",
  "lip_lower_04.l",
  "lip_lower_05.l"
 ],
 "lower_lip_segments_R": [
  "lip_lower_01.r",
  "lip_lower_02.r",
  "lip_lower_03.r",
  "lip_lower_04.r",
  "lip_lower_05.r"
 ],
 "upper_lip_master": [
  "lip_upper_master",
  "lip_upper_midpoint"
 ],
 "lower_lip_master": [
  "lip_lower_master",
  "lip_lower_midpoint"
 ],
 "upper_lip_out": [
  "lip_upper_out",
  "lip_upper_out_01.l",
  "lip_upper_out_02.l",
  "lip_upper_out_03.l",
  "lip_upper_out_04.l",
  "lip_upper_out_05.l",
  "lip_upper_out_01.r",
  "lip_upper_out_02.r",
  "lip_upper_out_03.r",
  "lip_upper_out_04.r",
  "lip_upper_out_05.r"
 ],
 "lower_lip_out": [
  "lip_lower_out",
  "lip_lower_out_01.l",
  "lip_lower_out_02.l",
  "lip_lower_out_03.l",
  "lip_lower_out_04.l",
  "lip_lower_out_01.r",
  "lip_lower_out_02.r",
  "lip_lower_out_03.r",
  "lip_lower_out_04.r"
 ],
 "corners": [
  "lip_corner.l",
  "lip_corner.r",
  "lip_corner_out.l",
  "lip_corner_out.r"
 ],
 "jaw": [
  "jaw"
 ],
 "chin": [],
 "teeth": [],
 "deforming_mouth_bones": [
  "DEF-jaw",
  "DEF-lip_corner.l",
  "DEF-lip_corner.r",
  "DEF-lip_corner_out.l",
  "DEF-lip_corner_out.r",
  "DEF-lip_lower",
  "DEF-lip_upper",
  "DEF-lip_lower_01.l",
  "DEF-lip_lower_02.l",
  "DEF-lip_lower_03.l",
  "DEF-lip_lower_04.l",
  "DEF-lip_lower_05.l",
  "DEF-lip_lower_01.r",
  "DEF-lip_lower_02.r",
  "DEF-lip_lower_03.r",
  "DEF-lip_lower_04.r",
  "DEF-lip_lower_05.r",
  "DEF-lip_upper_01.l",
  "DEF-lip_upper_02.l",
  "DEF-lip_upper_03.l",
  "DEF-lip_upper_04.l",
  "DEF-lip_upper_05.l",
  "DEF-lip_upper_01.r",
  "DEF-lip_upper_02.r",
  "DEF-lip_upper_03.r",
  "DEF-lip_upper_04.r",
  "DEF-lip_upper_05.r"
 ],
 "note": "DEF-only face count in the main rig is 147 (ranking). Full MCH/ORG duplicates are in the GLB but are mechanism/original layers, not independent controls; they are not listed per ARKit row."
}
```

## brows

```json
{
 "left": [
  "eyebrow_master.l",
  "eyebrow_01.l",
  "eyebrow_02.l",
  "eyebrow_03.l",
  "eyebrow_04.l",
  "eyebrow_lower.L",
  "eyebrow_outer.l",
  "eyebrow_upper.L"
 ],
 "right": [
  "eyebrow_master.r",
  "eyebrow_01.r",
  "eyebrow_02.r",
  "eyebrow_03.r",
  "eyebrow_04.r",
  "eyebrow_lower.R",
  "eyebrow_outer.r",
  "eyebrow_upper.R"
 ]
}
```

## eyes

```json
{
 "eyeballs": [
  "eye.l",
  "eye.r"
 ],
 "eyetargets": [
  "eyetarget.l",
  "eyetarget.r"
 ],
 "eyelid_upper_L": [
  "eyelid_upper_01.l",
  "eyelid_upper_02.l",
  "eyelid_upper_03.l",
  "eyelid_upper_04.l",
  "eyelid_upper_05.l"
 ],
 "eyelid_upper_R": [
  "eyelid_upper_01.r",
  "eyelid_upper_02.r",
  "eyelid_upper_03.r",
  "eyelid_upper_04.r",
  "eyelid_upper_05.r"
 ],
 "eyelid_lower_L": [
  "eyelid_lower_01.l",
  "eyelid_lower_02.l",
  "eyelid_lower_03.l",
  "eyelid_lower_04.l",
  "eyelid_lower_05.l"
 ],
 "eyelid_lower_R": [
  "eyelid_lower_01.r",
  "eyelid_lower_02.r",
  "eyelid_lower_03.r",
  "eyelid_lower_04.r",
  "eyelid_lower_05.r"
 ]
}
```

## cheeks

```json
{
 "left": [
  "cheek_master.l",
  "cheek_01.l",
  "cheek_02.l",
  "cheek_03.l",
  "cheek_04.l",
  "cheek_05.l",
  "cheek_bone_master.l",
  "cheek_bone_01.l",
  "cheek_bone_02.l",
  "cheek_bone_03.l"
 ],
 "right": [
  "cheek_master.r",
  "cheek_01.r",
  "cheek_02.r",
  "cheek_03.r",
  "cheek_04.r",
  "cheek_05.r",
  "cheek_bone_master.r",
  "cheek_bone_01.r",
  "cheek_bone_02.r",
  "cheek_bone_03.r"
 ],
 "forward": [
  "cheek_forward_master.l",
  "cheek_forward_01.l",
  "cheek_forward_02.l",
  "cheek_forward_master.r",
  "cheek_forward_01.r",
  "cheek_forward_02.r"
 ]
}
```

## nose

```json
{
 "left": [
  "nose_side.l",
  "nose_side_upper.l",
  "nose_tip.l"
 ],
 "right": [
  "nose_side.r",
  "nose_side_upper.r",
  "nose_tip.r"
 ],
 "master": [
  "nose_master",
  "nose_base",
  "nose_bone",
  "nose_bone.L",
  "nose_bone.R",
  "nose_tip"
 ]
}
```

## morphs

```json
{
 "count_in_glb_max_per_primitive": 36,
 "note": "Morphs are secondary on Qhala (body 34, head 36 per primitive); face is bone-led. Morph target names were not enumerated because the phone rig is bone-driven and this job maps bones first."
}
```

## counts

```json
{
 "mapped": 48,
 "candidate": 4,
 "unmapped": 0
}
```

## unmapped

```json
[]
```

## candidates

```json
[
 "jawForward",
 "jawLeft",
 "jawRight",
 "cheekPuff"
]
```
