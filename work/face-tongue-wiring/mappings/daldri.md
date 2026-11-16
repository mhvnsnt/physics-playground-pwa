# Daldri — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (Rigify, main rig + metarig)
- **Source measured:** daldri-work/daldri_phone_static.glb (skin: Daldri Rig, 1047 joints) for the shipped rig; daldri-work/daldri_work.blend (armatures: Daldri Rig 1046 bones; metarig 174 bones) for the metarig
- **Verification:** VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the work blend)
- **Coverage:** 42 mapped / 9 candidate (shared or unverified deformation) / 1 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `jaw_master`, `jaw` |  |
| jawForward | candidate | `jaw_master` | No dedicated protrusion bone. |
| jawLeft | candidate | `jaw_master`, `jaw.L` | jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified. |
| jawRight | candidate | `jaw_master`, `jaw.R` | jaw.L/jaw.R are the side jaw bones; lateral motion via jaw_master is unverified. |
| mouthClose | mapped | `lip.T`, `lip.B`, `jaw_master` |  |
| mouthFunnel | candidate | `lip.T`, `lip.B`, `lip_end.L.001`, `lip_end.R.001` | No *_out lip bones; funnel shares the pucker controls. |
| mouthPucker | mapped | `lip.T`, `lip.B`, `lip_end.L.001`, `lip_end.R.001` |  |
| mouthLeft | mapped | `lip_end.L.001`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthRight | mapped | `lip_end.R.001`, `lip.T.R.001`, `lip.B.R.001` |  |
| mouthSmileLeft | mapped | `lip_end.L.001` |  |
| mouthSmileRight | mapped | `lip_end.R.001` |  |
| mouthFrownLeft | mapped | `lip_end.L.001` | Same lip_end bone as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `lip_end.R.001` | Same lip_end bone as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | candidate | `lip_end.L.001`, `cheek.B.L.001` | lip_end is the lip-end/corner-position bone; dimple is approximate. |
| mouthDimpleRight | candidate | `lip_end.R.001`, `cheek.B.R.001` | lip_end is the lip-end/corner-position bone; dimple is approximate. |
| mouthStretchLeft | mapped | `lip_end.L.001`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthStretchRight | mapped | `lip_end.R.001`, `lip.T.R.001`, `lip.B.R.001` |  |
| mouthRollLower | mapped | `lip.B`, `lip.B.L.001`, `lip.B.R.001` |  |
| mouthRollUpper | mapped | `lip.T`, `lip.T.L.001`, `lip.T.R.001` |  |
| mouthShrugLower | mapped | `lip.B`, `lip.B.L.001`, `lip.B.R.001` | Shrug direction unverified here. |
| mouthShrugUpper | mapped | `lip.T`, `lip.T.L.001`, `lip.T.R.001` | Shrug direction unverified here. |
| mouthPressLeft | mapped | `lip_end.L.001`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthPressRight | mapped | `lip_end.R.001`, `lip.T.R.001`, `lip.B.R.001` |  |
| mouthLowerDownLeft | mapped | `lip.B.L.001` |  |
| mouthLowerDownRight | mapped | `lip.B.R.001` |  |
| mouthUpperUpLeft | mapped | `lip.T.L.001` |  |
| mouthUpperUpRight | mapped | `lip.T.R.001` |  |
| browDownLeft | mapped | `brow.B.L`, `brow.B.L.001` |  |
| browDownRight | mapped | `brow.B.R`, `brow.B.R.001` |  |
| browInnerUp | candidate | `brow.T.L`, `brow.T.R` | Brow segment order (inner vs outer) is unverified; T = top row. |
| browOuterUpLeft | candidate | `brow.T.L.003` | Brow segment order is unverified; .003 is the farthest numbered T segment. |
| browOuterUpRight | candidate | `brow.T.R.003` | Brow segment order is unverified; .003 is the farthest numbered T segment. |
| cheekPuff | unmapped | — | Cheek bones exist (cheek.T/B) but no forward/puff control by name. |
| cheekSquintLeft | mapped | `cheek.T.L.001`, `cheek.B.L.001` |  |
| cheekSquintRight | mapped | `cheek.T.R.001`, `cheek.B.R.001` |  |
| eyeBlinkLeft | mapped | `lid.T.L`, `lid.T.L.001`, `lid.T.L.002`, `lid.T.L.003`, `lid.B.L`, `lid.B.L.001`, `lid.B.L.002`, `lid.B.L.003` |  |
| eyeBlinkRight | mapped | `lid.T.R`, `lid.T.R.001`, `lid.T.R.002`, `lid.T.R.003`, `lid.B.R`, `lid.B.R.001`, `lid.B.R.002`, `lid.B.R.003` |  |
| eyeSquintLeft | mapped | `lid.B.L`, `lid.B.L.001`, `lid.B.L.002`, `lid.B.L.003`, `cheek.T.L.001` |  |
| eyeSquintRight | mapped | `lid.B.R`, `lid.B.R.001`, `lid.B.R.002`, `lid.B.R.003`, `cheek.T.R.001` |  |
| eyeWideLeft | mapped | `lid.T.L`, `lid.T.L.001`, `lid.T.L.002`, `lid.T.L.003` | Same top-lid bones as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `lid.T.R`, `lid.T.R.001`, `lid.T.R.002`, `lid.T.R.003` | Same top-lid bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `eye.L` |  |
| eyeLookDownRight | mapped | `eye.R` |  |
| eyeLookInLeft | mapped | `eye.L` |  |
| eyeLookInRight | mapped | `eye.R` |  |
| eyeLookOutLeft | mapped | `eye.L` |  |
| eyeLookOutRight | mapped | `eye.R` |  |
| eyeLookUpLeft | mapped | `eye.L` |  |
| eyeLookUpRight | mapped | `eye.R` |  |
| noseSneerLeft | mapped | `nose.L`, `nose_master` |  |
| noseSneerRight | mapped | `nose.R`, `nose_master` |  |
| tongueOut | mapped | `tongue` | Only plain tongue control in the shipped GLB. Segment deformation lives in DEF-tongue, DEF-tongue.001, DEF-tongue.002 and tweak_tongue, tweak_tongue.001, tweak_tongue.002, tweak_tongue.003; MCH-tongue.001/.002 are mechanism bones. No plain tongue.001/tongue.002 control bones exist in the main rig — those names occur only in the metarig (see tongue section). |

## face_bones_shipped_glb

```json
412
```

## mouth_bones_shipped_glb

```json
108
```

## face_bones_original_main_plus_metarig

```json
"489 per ranking (402 main + 87 metarig by ranking count; this dump's loose face pattern gave 384 main + 81 metarig — pattern difference, not a bone difference; tongue counts agree exactly)"
```

## tongue

```json
{
 "count_main_rig": 13,
 "count_metarig": 3,
 "control_chain": [
  "tongue"
 ],
 "control_chain_note": "CORRECTION: no plain tongue.001/tongue.002 control bones exist in the shipped GLB main rig; segment controls are the DEF and tweak bones listed below. The metarig (second armature, not in the shipped GLB) does have tongue, tongue.001, tongue.002.",
 "deforming_chain": [
  "DEF-tongue",
  "DEF-tongue.001",
  "DEF-tongue.002"
 ],
 "all_tongue_bone_names_main_rig": [
  "DEF-tongue",
  "DEF-tongue.001",
  "DEF-tongue.002",
  "MCH-tongue.001",
  "tweak_tongue.001",
  "MCH-tongue.002",
  "tweak_tongue.002",
  "ORG-tongue",
  "ORG-tongue.001",
  "ORG-tongue.002",
  "tongue",
  "tweak_tongue",
  "tweak_tongue.003"
 ],
 "metarig_chain": [
  "tongue",
  "tongue.001",
  "tongue.002"
 ],
 "note": "Metarig tongue names duplicate the main-rig control names; they belong to the second armature, not the shipped GLB skin."
}
```

## mouth

```json
{
 "upper_lip": [
  "lip.T",
  "lip.T.L.001",
  "lip.T.R.001"
 ],
 "lower_lip": [
  "lip.B",
  "lip.B.L.001",
  "lip.B.R.001"
 ],
 "lip_ends_as_corners": [
  "lip_end.L.001",
  "lip_end.R.001"
 ],
 "jaw": [
  "jaw",
  "jaw.L",
  "jaw.R",
  "jaw_master",
  "jaw_master_mouth"
 ],
 "chin": [
  "chin",
  "chin.L",
  "chin.R",
  "chin.001"
 ],
 "teeth": [
  "teeth.T",
  "teeth.B"
 ],
 "note": "No bone literally named lip_corner exists in Daldri; lip_end.L.001/lip_end.R.001 are the lip-end bones and are used as the corner controls, flagged as such in the notes."
}
```

## brows

```json
{
 "top_L": [
  "brow.T.L",
  "brow.T.L.001",
  "brow.T.L.003"
 ],
 "top_R": [
  "brow.T.R",
  "brow.T.R.001",
  "brow.T.R.003"
 ],
 "bottom_L": [
  "brow.B.L",
  "brow.B.L.001"
 ],
 "bottom_R": [
  "brow.B.R",
  "brow.B.R.001"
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
 "masters": [
  "eye_master.L",
  "eye_master.R"
 ],
 "lid_top_L": [
  "lid.T.L",
  "lid.T.L.001",
  "lid.T.L.002",
  "lid.T.L.003"
 ],
 "lid_top_R": [
  "lid.T.R",
  "lid.T.R.001",
  "lid.T.R.002",
  "lid.T.R.003"
 ],
 "lid_bottom_L": [
  "lid.B.L",
  "lid.B.L.001",
  "lid.B.L.002",
  "lid.B.L.003"
 ],
 "lid_bottom_R": [
  "lid.B.R",
  "lid.B.R.001",
  "lid.B.R.002",
  "lid.B.R.003"
 ],
 "note": "Eye shape keys on Eye L/R meshes are iris/pupil only (Cornea Bulge, Iris Grow/Shrink/Oval/Square, Pupil Size/Cat/Goat/Heart/Oval/Reptile/Square) — no blink morph. Blink is bone-driven via lid.T/B."
}
```

## cheeks

```json
{
 "left": [
  "cheek.T.L.001",
  "cheek.B.L.001"
 ],
 "right": [
  "cheek.T.R.001",
  "cheek.B.R.001"
 ]
}
```

## nose

```json
{
 "left": [
  "nose.L"
 ],
 "right": [
  "nose.R"
 ],
 "center": [
  "nose",
  "nose_master",
  "nose_end.004"
 ]
}
```

## forehead

```json
{
 "left": [
  "forehead.L",
  "forehead.L.001",
  "forehead.L.002"
 ],
 "right": [
  "forehead.R",
  "forehead.R.001",
  "forehead.R.002"
 ]
}
```

## morphs

```json
{
 "face_named_on_body": 4,
 "face_named_keys": [
  "O Lipples O",
  "M Smile M",
  "M Lip bite M",
  "New face"
 ],
 "note": "Body shape keys are mostly non-face; the 4 face-named keys above are listed for completeness and are NOT used in the ARKit rows (their deformations are unverified and their names do not map 1:1 to ARKit shapes)."
}
```

## counts

```json
{
 "mapped": 42,
 "candidate": 9,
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
 "mouthFunnel",
 "mouthDimpleLeft",
 "mouthDimpleRight",
 "browInnerUp",
 "browOuterUpLeft",
 "browOuterUpRight"
]
```
