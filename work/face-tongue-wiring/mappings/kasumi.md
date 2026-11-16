# Kasumi — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (Rigify-style + head-* bones in a single rig)
- **Source measured:** failed-unverified-2026-11-03/exports/kasumi_phone.glb (skin: Kasumi_rig, 875 joints). Original 350 MB blend was NOT re-opened; this mapping is GLB-verified only.
- **Verification:** VERIFIED from file (GLB JSON-chunk parse). Original blend not re-opened (size) — see note.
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
| mouthFunnel | candidate | `lip.T`, `lip.B`, `lips.L`, `lips.R` | No *_out lip bones; funnel shares the pucker controls. |
| mouthPucker | mapped | `lip.T`, `lip.B`, `lips.L`, `lips.R` |  |
| mouthLeft | mapped | `lips.L`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthRight | mapped | `lips.R`, `lip.T.R.001`, `lip.B.R.001` |  |
| mouthSmileLeft | mapped | `lips.L` |  |
| mouthSmileRight | mapped | `lips.R` |  |
| mouthFrownLeft | mapped | `lips.L` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `lips.R` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | candidate | `lips.L`, `cheek.B.L.001` | Dimple is approximate; no dedicated dimple bone. |
| mouthDimpleRight | candidate | `lips.R`, `cheek.B.R.001` | Dimple is approximate; no dedicated dimple bone. |
| mouthStretchLeft | mapped | `lips.L`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthStretchRight | mapped | `lips.R`, `lip.T.R.001`, `lip.B.R.001` |  |
| mouthRollLower | mapped | `lip.B`, `lip.B.L.001`, `lip.B.R.001` |  |
| mouthRollUpper | mapped | `lip.T`, `lip.T.L.001`, `lip.T.R.001` |  |
| mouthShrugLower | mapped | `lip.B`, `lip.B.L.001`, `lip.B.R.001` | Shrug direction unverified here. |
| mouthShrugUpper | mapped | `lip.T`, `lip.T.L.001`, `lip.T.R.001` | Shrug direction unverified here. |
| mouthPressLeft | mapped | `lips.L`, `lip.T.L.001`, `lip.B.L.001` |  |
| mouthPressRight | mapped | `lips.R`, `lip.T.R.001`, `lip.B.R.001` |  |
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
| eyeBlinkLeft | mapped | `head eyelid upper left`, `head eyelid lower left a`, `head eyelid lower left b` |  |
| eyeBlinkRight | mapped | `head eyelid upper right`, `head eyelid lower right a`, `head eyelid lower right b` |  |
| eyeSquintLeft | mapped | `head eyelid lower left a`, `head eyelid lower left b`, `cheek.T.L.001` |  |
| eyeSquintRight | mapped | `head eyelid lower right a`, `head eyelid lower right b`, `cheek.T.R.001` |  |
| eyeWideLeft | mapped | `head eyelid upper left` | Same upper-lid bone as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `head eyelid upper right` | Same upper-lid bone as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `head eyeball left`, `eye.L` |  |
| eyeLookDownRight | mapped | `head eyeball right`, `eye.R` |  |
| eyeLookInLeft | mapped | `head eyeball left`, `eye.L` |  |
| eyeLookInRight | mapped | `head eyeball right`, `eye.R` |  |
| eyeLookOutLeft | mapped | `head eyeball left`, `eye.L` |  |
| eyeLookOutRight | mapped | `head eyeball right`, `eye.R` |  |
| eyeLookUpLeft | mapped | `head eyeball left`, `eye.L` |  |
| eyeLookUpRight | mapped | `head eyeball right`, `eye.R` |  |
| noseSneerLeft | mapped | `nose.L`, `head nose left a`, `head nose left b` |  |
| noseSneerRight | mapped | `nose.R`, `head nose right a`, `head nose right b` |  |
| tongueOut | mapped | `tongue`, `tongue.001`, `tongue.002`, `tongue.003`, `tongue_master` | Control chain plus tongue_master. Deforming chain is DEF-tongue, DEF-tongue.001, DEF-tongue.002; head tongue a/head tongue b are the second naming for the tongue in the same rig. |

## face_bones

```json
275
```

## mouth_bones

```json
72
```

## tongue

```json
{
 "count": 15,
 "control_chain": [
  "tongue",
  "tongue.001",
  "tongue.002",
  "tongue.003",
  "tongue_master"
 ],
 "deforming_chain": [
  "DEF-tongue",
  "DEF-tongue.001",
  "DEF-tongue.002"
 ],
 "all_tongue_bone_names": [
  "MCH-tongue.001",
  "tongue.001",
  "DEF-tongue.001",
  "head tongue a",
  "ORG-tongue.001",
  "MCH-tongue.002",
  "tongue.002",
  "DEF-tongue.002",
  "ORG-tongue.002",
  "tongue.003",
  "tongue_master",
  "tongue",
  "DEF-tongue",
  "head tongue b",
  "ORG-tongue"
 ],
 "note": "tongue.003 has no DEF/ORG/MCH counterpart in the joint list; it is listed exactly as found."
}
```

## mouth

```json
{
 "upper_lip": [
  "lip.T",
  "lip.T.L.001",
  "lip.T.R.001",
  "head lip upper middle",
  "head lip upper left",
  "head lip upper right"
 ],
 "lower_lip": [
  "lip.B",
  "lip.B.L.001",
  "lip.B.R.001",
  "head lip lower middle",
  "head lip lower left",
  "head lip lower right"
 ],
 "corners": [
  "lips.L",
  "lips.R",
  "head lip corner left",
  "head lip corner right"
 ],
 "jaw": [
  "jaw",
  "jaw.L",
  "jaw.R",
  "jaw_master",
  "head jaw"
 ],
 "chin": [
  "chin",
  "chin.L",
  "chin.R",
  "chin.001",
  "chin.002"
 ],
 "teeth": [
  "teeth.T",
  "teeth.B"
 ]
}
```

## brows

```json
{
 "top_L": [
  "brow.T.L",
  "brow.T.L.001",
  "brow.T.L.002",
  "brow.T.L.003"
 ],
 "top_R": [
  "brow.T.R",
  "brow.T.R.001",
  "brow.T.R.002",
  "brow.T.R.003"
 ],
 "bottom_L": [
  "brow.B.L",
  "brow.B.L.001",
  "brow.B.L.002"
 ],
 "bottom_R": [
  "brow.B.R",
  "brow.B.R.001",
  "brow.B.R.002"
 ],
 "head_names": [
  "head eyebrow left a",
  "head eyebrow left b",
  "head eyebrow left c",
  "head eyebrow right a",
  "head eyebrow right b",
  "head eyebrow right c",
  "head eyebrow middle"
 ]
}
```

## eyes

```json
{
 "eyeballs": [
  "head eyeball left",
  "head eyeball right",
  "eye.L",
  "eye.R"
 ],
 "masters": [
  "master_eye.L",
  "master_eye.R"
 ],
 "eyelids": [
  "head eyelid upper left",
  "head eyelid upper right",
  "head eyelid lower left a",
  "head eyelid lower left b",
  "head eyelid lower right a",
  "head eyelid lower right b"
 ]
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
 ],
 "head_names": [
  "head cheek left a",
  "head cheek left b",
  "head cheek left c",
  "head cheek right a",
  "head cheek right b",
  "head cheek right c"
 ]
}
```

## nose

```json
{
 "left": [
  "nose.L",
  "nose.L.001",
  "head nose left a",
  "head nose left b",
  "head nose left c",
  "head nose left d"
 ],
 "right": [
  "nose.R",
  "nose.R.001",
  "head nose right a",
  "head nose right b",
  "head nose right c",
  "head nose right d"
 ],
 "center": [
  "nose",
  "nose_master",
  "head nose middle"
 ]
}
```

## forehead

```json
{
 "left": [
  "head forehead left"
 ],
 "right": [
  "head forehead right"
 ]
}
```

## morphs

```json
{
 "count_in_glb": 0,
 "note": "Kasumi GLB carries 0 morph targets; face is bone-driven."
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
