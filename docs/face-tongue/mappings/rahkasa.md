# Rahkasa — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (mouth/eyes/cheeks) — morphs are body-only, NOT face morphs
- **Source measured:** all-models-work/phone-glbs/rahkasa_phone.glb (skins: RahkasaRIG 975 joints; RahkasaRIG_Deform 134 joints; body mesh 98 morph targets with targetNames) and browser-download original Rahkasa.blend (rig 975 bones; rig_deform 133 bones; RahkasaBody 99 shape keys incl. Basis)
- **Verification:** VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the original blend)
- **Coverage:** 12 mapped / 28 candidate (shared or unverified deformation) / 12 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | candidate | `lowermouthMid`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | No jaw bone exists; jawOpen is approximated by lowering the lower-lip bones. |
| jawForward | unmapped | — | No jaw bone and no jaw morph. |
| jawLeft | unmapped | — | No jaw bone and no jaw morph. |
| jawRight | unmapped | — | No jaw bone and no jaw morph. |
| mouthClose | candidate | `uppermouthMid`, `lowermouthMid` | Lip mids together; no jaw bone to close. |
| mouthFunnel | candidate | `uppermouthMid`, `lowermouthMid`, `uppermouth01.L`, `uppermouth02.L`, `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | No corner bones and no *_out bones; funnel is approximate. |
| mouthPucker | candidate | `uppermouthMid`, `lowermouthMid`, `uppermouth01.L`, `uppermouth02.L`, `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | No corner bones; pucker is approximate. |
| mouthLeft | candidate | `uppermouth01.L`, `uppermouth02.L`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` | Same-side segments only; no corner bone. |
| mouthRight | candidate | `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | Same-side segments only; no corner bone. |
| mouthSmileLeft | candidate | `uppermouth01.L`, `uppermouth02.L`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` | No corner bone; smile is approximate. |
| mouthSmileRight | candidate | `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | No corner bone; smile is approximate. |
| mouthFrownLeft | candidate | `uppermouth01.L`, `uppermouth02.L`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` | Same segments as smile; direction is opposite and unverified here. |
| mouthFrownRight | candidate | `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | Same segments as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | candidate | `cheek.L` | Dimple is approximate; no dedicated dimple bone. |
| mouthDimpleRight | candidate | `cheek.R` | Dimple is approximate; no dedicated dimple bone. |
| mouthStretchLeft | candidate | `uppermouth01.L`, `uppermouth02.L`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` |  |
| mouthStretchRight | candidate | `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` |  |
| mouthRollLower | candidate | `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R`, `lowermouthMid` |  |
| mouthRollUpper | candidate | `uppermouth01.L`, `uppermouth02.L`, `uppermouth01.R`, `uppermouth02.R`, `uppermouthMid` |  |
| mouthShrugLower | candidate | `lowermouthMid`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` | Shrug direction unverified here. |
| mouthShrugUpper | candidate | `uppermouthMid`, `uppermouth01.L`, `uppermouth02.L`, `uppermouth01.R`, `uppermouth02.R` | Shrug direction unverified here. |
| mouthPressLeft | candidate | `uppermouth01.L`, `uppermouth02.L`, `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` |  |
| mouthPressRight | candidate | `uppermouth01.R`, `uppermouth02.R`, `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` |  |
| mouthLowerDownLeft | candidate | `lowermouth01.L`, `lowermouth02.L`, `lowermouth03.L` |  |
| mouthLowerDownRight | candidate | `lowermouth01.R`, `lowermouth02.R`, `lowermouth03.R` |  |
| mouthUpperUpLeft | candidate | `uppermouth01.L`, `uppermouth02.L` |  |
| mouthUpperUpRight | candidate | `uppermouth01.R`, `uppermouth02.R` |  |
| browDownLeft | unmapped | — | No brow bones and no brow morphs. |
| browDownRight | unmapped | — | No brow bones and no brow morphs. |
| browInnerUp | unmapped | — | No brow bones and no brow morphs. |
| browOuterUpLeft | unmapped | — | No brow bones and no brow morphs. |
| browOuterUpRight | unmapped | — | No brow bones and no brow morphs. |
| cheekPuff | unmapped | — | Cheek bones exist (cheek.L/R) but no forward/puff control by name. |
| cheekSquintLeft | mapped | `cheek.L` |  |
| cheekSquintRight | mapped | `cheek.R` |  |
| eyeBlinkLeft | mapped | `uppereye01.L`, `uppereye02.L`, `uppereye03.L`, `lowereye01.L`, `lowereye02.L`, `lowereye03.L`, `eyelash01.L`, `eyelash02.L`, `eyelash03.L`, `eyelash04.L`, `eyelash05.L`, `eyelash06.L` |  |
| eyeBlinkRight | mapped | `uppereye01.R`, `uppereye02.R`, `uppereye03.R`, `lowereye01.R`, `lowereye02.R`, `lowereye03.R`, `eyelash01.R`, `eyelash02.R`, `eyelash03.R`, `eyelash04.R`, `eyelash05.R`, `eyelash06.R` |  |
| eyeSquintLeft | candidate | `lowereye01.L`, `lowereye02.L`, `lowereye03.L`, `cheek.L` |  |
| eyeSquintRight | candidate | `lowereye01.R`, `lowereye02.R`, `lowereye03.R`, `cheek.R` |  |
| eyeWideLeft | candidate | `uppereye01.L`, `uppereye02.L`, `uppereye03.L` | Same upper-eye bones as blink; direction is opposite and unverified here. |
| eyeWideRight | candidate | `uppereye01.R`, `uppereye02.R`, `uppereye03.R` | Same upper-eye bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `eyeball.L` |  |
| eyeLookDownRight | mapped | `eyeball.R` |  |
| eyeLookInLeft | mapped | `eyeball.L` |  |
| eyeLookInRight | mapped | `eyeball.R` |  |
| eyeLookOutLeft | mapped | `eyeball.L` |  |
| eyeLookOutRight | mapped | `eyeball.R` |  |
| eyeLookUpLeft | mapped | `eyeball.L` |  |
| eyeLookUpRight | mapped | `eyeball.R` |  |
| noseSneerLeft | unmapped | — | No nose bones and no nose morphs. |
| noseSneerRight | unmapped | — | No nose bones and no nose morphs. |
| tongueOut | unmapped | — | TONGUE BONES: ZERO and tongue morphs: ZERO. No tongue target exists; fallback = author a tongue later, or leave the tongue still. No chain is faked here. |

## face_bones

```json
40
```

## mouth_bones

```json
12
```

## tongue_bones

```json
0
```

## tongue

```json
{
 "count": 0,
 "bone_names": [],
 "note": "Zero tongue bones in both rigs and zero tongue morphs. tongueOut is UNMAPPED."
}
```

## mouth

```json
{
 "upper_lip": [
  "uppermouthMid",
  "uppermouth01.L",
  "uppermouth02.L",
  "uppermouth01.R",
  "uppermouth02.R"
 ],
 "lower_lip": [
  "lowermouthMid",
  "lowermouth01.L",
  "lowermouth02.L",
  "lowermouth03.L",
  "lowermouth01.R",
  "lowermouth02.R",
  "lowermouth03.R"
 ],
 "corners": [],
 "jaw": [],
 "chin": [],
 "teeth": [],
 "note": "No corner, jaw, chin or teeth bones exist. Mouth shapes use upper/lower segments only."
}
```

## brows

```json
{
 "bones": [],
 "note": "No brow bones exist."
}
```

## eyes

```json
{
 "eyeballs": [
  "eyeball.L",
  "eyeball.R"
 ],
 "upper_L": [
  "uppereye01.L",
  "uppereye02.L",
  "uppereye03.L"
 ],
 "upper_R": [
  "uppereye01.R",
  "uppereye02.R",
  "uppereye03.R"
 ],
 "lower_L": [
  "lowereye01.L",
  "lowereye02.L",
  "lowereye03.L"
 ],
 "lower_R": [
  "lowereye01.R",
  "lowereye02.R",
  "lowereye03.R"
 ],
 "eyelashes_L": [
  "eyelash01.L",
  "eyelash02.L",
  "eyelash03.L",
  "eyelash04.L",
  "eyelash05.L",
  "eyelash06.L"
 ],
 "eyelashes_R": [
  "eyelash01.R",
  "eyelash02.R",
  "eyelash03.R",
  "eyelash04.R",
  "eyelash05.R",
  "eyelash06.R"
 ]
}
```

## cheeks

```json
{
 "left": [
  "cheek.L"
 ],
 "right": [
  "cheek.R"
 ]
}
```

## nose

```json
{
 "bones": [],
 "note": "No nose bones exist."
}
```

## morphs

```json
{
 "total_targets": 98,
 "total_shape_keys_in_original_incl_basis": 99,
 "face_related": 0,
 "all_morph_target_names": [
  "Local Adjust Shapes",
  "Torso Shapes",
  "PelvisWidth",
  "WaistWidth",
  "ChestWidth",
  "ShoulderWidth",
  "BackCurve",
  "RibcageDefine",
  "WaistBoneDefine",
  "Legs Shapes",
  "HipsThiccness",
  "HipsSlim",
  "AnklesThiccness",
  "ThighGap",
  "FeetCurve",
  "Arms Shapes",
  "ArmsThiccness",
  "ArmsSlim",
  "ForearmsDefined",
  "NailsLonger",
  "Breasts Shapes",
  "BreastsLarge",
  "BreastsSmall",
  "BreastsUpwards",
  "BreastsRounded",
  "BreastsGrab",
  "BreastsPaizuri",
  "BreastsBalloons",
  "BreastsApart",
  "BreastsTogether",
  "BreastsCleavage",
  "BreastsRaise",
  "BreastsLonger",
  "BreastsDefine",
  "BreastsSpread",
  "BreastsWider",
  "BreastsSmoosh",
  "Nipple Shapes",
  "No Nipples",
  "BreastsNipplePerky",
  "BreastsNippleSize",
  "BreastsNippleOutwards",
  "BreastsNippleRound",
  "BreastsNippleInvertedTriangle",
  "BreastsNippleInvertedLine",
  "BreastsNippleCannon",
  "BreastsAreolaBigger",
  "Belly Shapes",
  "BellyPregnant",
  "BellyDefine",
  "BellyChubby",
  "BellyUndefined",
  "BulgeGroin1",
  "BulgeGroin2",
  "Inflation Shapes",
  "BellyStuffed",
  "BellyBalloon",
  "BellyBulgeStruggle1",
  "BellyBulgeStruggle2",
  "BellyBulgeStruggle3",
  "BellyBulgeStruggle4",
  "BellyBulgeStruggle5",
  "BellyBulgeStruggle6",
  "Ass Shapes",
  "AssThiccness",
  "AssUndefined",
  "AssLowered",
  "Fitness Shapes",
  "Genitals Shapes",
  "Vagina Shapes",
  "VagOpen",
  "VagOpen2",
  "VagOpen3",
  "VagPuffy",
  "VagLipsPuffy",
  "VagClitBigger",
  "AnusOpen",
  "Fullbody Shapes",
  "BodyPositive",
  "BodyPetite",
  "BodyDefine",
  "BodyshapeMale",
  "NONFUNCTIONAL (RIG CHANGE REQUIRED)",
  "BodyshapeShortstack",
  "FOR SHAPEKEY TRANSFERS",
  "ShapeV5Old",
  "ShapeV4",
  "ShapeV3",
  "ShapeV4.1",
  "Corrective Shapes",
  "KneeBendCorrect.L",
  "KneeBendCorrect.R",
  "FootBendCorrect.L",
  "FootBendCorrect.R",
  "ToesBendCorrect.L",
  "ToesBendCorrect.R",
  "ArmBendCorrect.L",
  "ArmBendCorrect.R"
 ],
 "count_correction": "CORRECTION TO TASK PREMISE: the task brief called Rahkasa's 98 morphs face morphs. Measured: all 98 are body/breast/belly/genital/corrective shapes; ZERO are face expressions. Rahkasa's face is bone-driven (mouth/eye/cheek bones above), not morph-driven. The 98 names are listed in full in this JSON for audit."
}
```

## counts

```json
{
 "mapped": 12,
 "candidate": 28,
 "unmapped": 12
}
```

## unmapped

```json
[
 "jawForward",
 "jawLeft",
 "jawRight",
 "browDownLeft",
 "browDownRight",
 "browInnerUp",
 "browOuterUpLeft",
 "browOuterUpRight",
 "cheekPuff",
 "noseSneerLeft",
 "noseSneerRight",
 "tongueOut"
]
```

## candidates

```json
[
 "jawOpen",
 "mouthClose",
 "mouthFunnel",
 "mouthPucker",
 "mouthLeft",
 "mouthRight",
 "mouthSmileLeft",
 "mouthSmileRight",
 "mouthFrownLeft",
 "mouthFrownRight",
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
 "eyeSquintLeft",
 "eyeSquintRight",
 "eyeWideLeft",
 "eyeWideRight"
]
```
