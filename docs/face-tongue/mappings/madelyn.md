# Madelyn — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (tongue + eyes + single Mouth/eyebrow controls) — NO morphs found in the measured file
- **Source measured:** hold-none-work/src/Madelyn.glb and hold-none-work/phone-glbs/madelyn_phone.glb (both: skin Control Rig, 522 joints; 0 morph targets). No Madelyn original blend was found on disk.
- **Verification:** PARTIALLY VERIFIED — bones from GLB JSON-chunk parse (both GLB copies agree: 522 joints, tongue00-19). Morph claim UNVERIFIED: no original blend on disk and the measured GLBs carry 0 morph targets.
- **Coverage:** 9 mapped / 11 candidate (shared or unverified deformation) / 32 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | candidate | `Mouth` | Single Mouth bone only; no jaw bone exists. Whether Mouth opens the jaw is unverified. |
| jawForward | unmapped | — | No jaw bone. |
| jawLeft | unmapped | — | No jaw bone. |
| jawRight | unmapped | — | No jaw bone. |
| mouthClose | candidate | `Mouth` | Single shared Mouth bone; close direction unverified. |
| mouthFunnel | unmapped | — | No lip/corner segmentation. |
| mouthPucker | unmapped | — | No lip/corner segmentation. |
| mouthLeft | unmapped | — | No per-side lip bones. |
| mouthRight | unmapped | — | No per-side lip bones. |
| mouthSmileLeft | candidate | `Mouth` | Single shared Mouth bone; smile is approximate at best. |
| mouthSmileRight | candidate | `Mouth` | Single shared Mouth bone; smile is approximate at best. |
| mouthFrownLeft | candidate | `Mouth` | Single shared Mouth bone; frown is approximate at best. |
| mouthFrownRight | candidate | `Mouth` | Single shared Mouth bone; frown is approximate at best. |
| mouthDimpleLeft | unmapped | — | No cheek/dimple bones. |
| mouthDimpleRight | unmapped | — | No cheek/dimple bones. |
| mouthStretchLeft | unmapped | — | No lip segmentation. |
| mouthStretchRight | unmapped | — | No lip segmentation. |
| mouthRollLower | unmapped | — | No lip bones. |
| mouthRollUpper | unmapped | — | No lip bones. |
| mouthShrugLower | unmapped | — | No lip bones. |
| mouthShrugUpper | unmapped | — | No lip bones. |
| mouthPressLeft | unmapped | — | No lip bones. |
| mouthPressRight | unmapped | — | No lip bones. |
| mouthLowerDownLeft | unmapped | — | No lip bones. |
| mouthLowerDownRight | unmapped | — | No lip bones. |
| mouthUpperUpLeft | unmapped | — | No lip bones. |
| mouthUpperUpRight | unmapped | — | No lip bones. |
| browDownLeft | candidate | `eyebrow_control` | Single bilateral eyebrow control; no per-side brow bones. |
| browDownRight | candidate | `eyebrow_control` | Single bilateral eyebrow control; no per-side brow bones. |
| browInnerUp | candidate | `eyebrow_control` | Single bilateral control; inner/outer split does not exist. |
| browOuterUpLeft | candidate | `eyebrow_control` | Single bilateral control; no per-side split. |
| browOuterUpRight | candidate | `eyebrow_control` | Single bilateral control; no per-side split. |
| cheekPuff | unmapped | — | No cheek bones and no morphs in the measured GLB. |
| cheekSquintLeft | unmapped | — | No cheek bones and no morphs in the measured GLB. |
| cheekSquintRight | unmapped | — | No cheek bones and no morphs in the measured GLB. |
| eyeBlinkLeft | unmapped | — | No eyelid bones in the measured GLB (eye controls are eye_master/eyeL_ctrl/eyeR_ctrl/J_Adj_FaceEye only). |
| eyeBlinkRight | unmapped | — | No eyelid bones in the measured GLB. |
| eyeSquintLeft | unmapped | — | No eyelid/cheek bones. |
| eyeSquintRight | unmapped | — | No eyelid/cheek bones. |
| eyeWideLeft | unmapped | — | No eyelid bones. |
| eyeWideRight | unmapped | — | No eyelid bones. |
| eyeLookDownLeft | mapped | `eyeL_ctrl` |  |
| eyeLookDownRight | mapped | `eyeR_ctrl` |  |
| eyeLookInLeft | mapped | `eyeL_ctrl` |  |
| eyeLookInRight | mapped | `eyeR_ctrl` |  |
| eyeLookOutLeft | mapped | `eyeL_ctrl` |  |
| eyeLookOutRight | mapped | `eyeR_ctrl` |  |
| eyeLookUpLeft | mapped | `eyeL_ctrl` |  |
| eyeLookUpRight | mapped | `eyeR_ctrl` |  |
| noseSneerLeft | unmapped | — | No nose bones and no morphs in the measured GLB. |
| noseSneerRight | unmapped | — | No nose bones and no morphs in the measured GLB. |
| tongueOut | mapped | `tongue00`, `tongue01`, `tongue02`, `tongue03`, `tongue04`, `tongue05`, `tongue06`, `tongue07`, `tongue08`, `tongue09`, `tongue10`, `tongue11`, `tongue12`, `tongue13`, `tongue14`, `tongue15`, `tongue16`, `tongue17`, `tongue18`, `tongue19` | Full 20-bone chain tongue00-19. This is Madelyn's strongest face system; lips/jaw are the weak side, not the tongue. |

## face_bones_measured_glb

```json
28
```

## mouth_bones_measured_glb

```json
1
```

## tongue

```json
{
 "count": 20,
 "chain": [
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
  "tongue14",
  "tongue15",
  "tongue16",
  "tongue17",
  "tongue18",
  "tongue19"
 ],
 "all_tongue_bone_names": [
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
  "tongue14",
  "tongue15",
  "tongue16",
  "tongue17",
  "tongue18",
  "tongue19"
 ],
 "note": "CORRECTION TO TASK PREMISE: the task brief said tongue 16 (tongue00, tongue05-19) and 92 morphs. Measured GLB chain is 20 consecutive bones, tongue00 through tongue19. The 16-count and the 92-morph figure were NOT reproduced from any file on disk and are NOT used here."
}
```

## mouth

```json
{
 "single_bone": [
  "Mouth"
 ],
 "upper_lip": [],
 "lower_lip": [],
 "corners": [],
 "jaw": [],
 "chin": [],
 "teeth": [],
 "note": "Lips and jaw have NO bones at all except the single Mouth bone. Do not map lip segments for Madelyn — they do not exist in the measured file."
}
```

## brows

```json
{
 "single": [
  "eyebrow_control"
 ]
}
```

## eyes

```json
{
 "controls": [
  "eye_master",
  "eyeL_ctrl",
  "eyeR_ctrl"
 ],
 "adjust": [
  "J_Adj_L_FaceEye",
  "J_Adj_R_FaceEye"
 ],
 "facebase": [
  "facebase"
 ]
}
```

## cheeks

```json
{
 "bones": []
}
```

## nose

```json
{
 "bones": []
}
```

## morphs

```json
{
 "count_in_measured_glb": 0,
 "note": "UNVERIFIED CLAIM: the ranking/task premise of 92 morphs could not be reproduced — no Madelyn blend was found on disk and both GLB copies carry 0 morph targets. If a 92-morph Madelyn file exists elsewhere, it was not measured here and its keys are not listed."
}
```

## counts

```json
{
 "mapped": 9,
 "candidate": 11,
 "unmapped": 32
}
```

## unmapped

```json
[
 "jawForward",
 "jawLeft",
 "jawRight",
 "mouthFunnel",
 "mouthPucker",
 "mouthLeft",
 "mouthRight",
 "mouthDimpleLeft",
 "mouthDimpleRight",
 "mouthStretchLeft",
 "mouthStretchRight",
 "mouthRollLower",
 "mouthRollUpper",
 "mouthShrugLower",
 "mouthShrugUpper",
 "mouthPressLeft",
 "mouthPressRight",
 "mouthLowerDownLeft",
 "mouthLowerDownRight",
 "mouthUpperUpLeft",
 "mouthUpperUpRight",
 "cheekPuff",
 "cheekSquintLeft",
 "cheekSquintRight",
 "eyeBlinkLeft",
 "eyeBlinkRight",
 "eyeSquintLeft",
 "eyeSquintRight",
 "eyeWideLeft",
 "eyeWideRight",
 "noseSneerLeft",
 "noseSneerRight"
]
```

## candidates

```json
[
 "jawOpen",
 "mouthClose",
 "mouthSmileLeft",
 "mouthSmileRight",
 "mouthFrownLeft",
 "mouthFrownRight",
 "browDownLeft",
 "browDownRight",
 "browInnerUp",
 "browOuterUpLeft",
 "browOuterUpRight"
]
```
