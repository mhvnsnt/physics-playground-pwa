# Jessy — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** morph (face) + eye bones only (gaze)
- **Source measured:** all-models-work/phone-glbs/jessy_phone.glb (body mesh Esfera.004, 45 morph targets) and all-models-fix/jessy/jessy_work.blend = Jessy_v2.blend (Jessy.Body 46 shape keys incl. New Base; Jessy.Bra 29 keys)
- **Verification:** VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the work/original blend)
- **Coverage:** 10 mapped / 21 candidate (shared or unverified deformation) / 21 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `Mouth Open A`, `Mouth Open B` | Morphs on Esfera.004 (body mesh). A vs B deformation difference is unverified; both are listed, A first. |
| jawForward | unmapped | — | No forward-jaw morph and no jaw bone. |
| jawLeft | unmapped | — | No lateral-jaw morph and no jaw bone. |
| jawRight | unmapped | — | No lateral-jaw morph and no jaw bone. |
| mouthClose | candidate | — | No dedicated close key; closed is the rest pose (all mouth keys at 0). Listed as candidate, not as a key. |
| mouthFunnel | candidate | `Oh` | Oh is the rounded-mouth key; funnel deformation is unverified. |
| mouthPucker | mapped | `U` | U is the puckered vowel key; name-based mapping. |
| mouthLeft | unmapped | — | No per-side mouth key. |
| mouthRight | unmapped | — | No per-side mouth key. |
| mouthSmileLeft | candidate | `Smile` | Smile is bilateral; there is no per-side smile key. |
| mouthSmileRight | candidate | `Smile` | Smile is bilateral; there is no per-side smile key. |
| mouthFrownLeft | candidate | `Frown` | Frown is bilateral; there is no per-side frown key. |
| mouthFrownRight | candidate | `Frown` | Frown is bilateral; there is no per-side frown key. |
| mouthDimpleLeft | unmapped | — | No dimple key. |
| mouthDimpleRight | unmapped | — | No dimple key. |
| mouthStretchLeft | candidate | `Scare Open` | Scare Open is the wide-open key; stretch deformation is approximate. |
| mouthStretchRight | candidate | `Scare Open` | Scare Open is the wide-open key; stretch deformation is approximate. |
| mouthRollLower | unmapped | — | No lip-roll key. |
| mouthRollUpper | unmapped | — | No lip-roll key. |
| mouthShrugLower | unmapped | — | No lip-shrug key. |
| mouthShrugUpper | unmapped | — | No lip-shrug key. |
| mouthPressLeft | unmapped | — | No lip-press key. |
| mouthPressRight | unmapped | — | No lip-press key. |
| mouthLowerDownLeft | candidate | `Mouth Sad Open` | Sad-open is the closest lower-lip-down shape; approximate. |
| mouthLowerDownRight | candidate | `Mouth Sad Open` | Sad-open is the closest lower-lip-down shape; approximate. |
| mouthUpperUpLeft | unmapped | — | No upper-lip-up key. |
| mouthUpperUpRight | unmapped | — | No upper-lip-up key. |
| browDownLeft | candidate | `Angry Eyes` | Angry Eyes is bilateral; there is no per-side brow-down key. |
| browDownRight | candidate | `Angry Eyes` | Angry Eyes is bilateral; there is no per-side brow-down key. |
| browInnerUp | unmapped | — | No brow-inner-up key and no brow bones. |
| browOuterUpLeft | candidate | `Doubt Eye.L` | Doubt Eye.L is the per-side doubtful/raised-brow key; exact brow motion is unverified. |
| browOuterUpRight | candidate | `Doubt Eye.R` | Doubt Eye.R is the per-side doubtful/raised-brow key; exact brow motion is unverified. |
| cheekPuff | unmapped | — | No cheek key and no cheek bones. |
| cheekSquintLeft | unmapped | — | No cheek key and no cheek bones. |
| cheekSquintRight | unmapped | — | No cheek key and no cheek bones. |
| eyeBlinkLeft | candidate | `Blinks` | Blinks is bilateral; there is no per-side blink key. |
| eyeBlinkRight | candidate | `Blinks` | Blinks is bilateral; there is no per-side blink key. |
| eyeSquintLeft | candidate | `Happy Eyes` | Happy Eyes is the closed happy-eye shape; bilateral. |
| eyeSquintRight | candidate | `Happy Eyes` | Happy Eyes is the closed happy-eye shape; bilateral. |
| eyeWideLeft | candidate | `Open Eyes` | Open Eyes is bilateral; there is no per-side wide key. |
| eyeWideRight | candidate | `Open Eyes` | Open Eyes is bilateral; there is no per-side wide key. |
| eyeLookDownLeft | mapped | `Eye.L` | Bone, not morph: Jessy's only face bones are the eye bones. |
| eyeLookDownRight | mapped | `Eye.R` | Bone, not morph. |
| eyeLookInLeft | mapped | `Eye.L` | Bone, not morph. |
| eyeLookInRight | mapped | `Eye.R` | Bone, not morph. |
| eyeLookOutLeft | mapped | `Eye.L` | Bone, not morph. |
| eyeLookOutRight | mapped | `Eye.R` | Bone, not morph. |
| eyeLookUpLeft | mapped | `Eye.L` | Bone, not morph. |
| eyeLookUpRight | mapped | `Eye.R` | Bone, not morph. |
| noseSneerLeft | unmapped | — | No nose key and no nose bones. |
| noseSneerRight | unmapped | — | No nose key and no nose bones. |
| tongueOut | candidate | `Longue`, `Longue :3` | TONGUE BONES: ZERO (verified). Longue (tongue) keys exist on the body mesh and are the only tongue-related controls found, but their deformation was NOT verified in this mapping-only job. If Longue does not protrude the tongue, the fallback is to author a dedicated tongue-out shape key later, or leave the tongue still. NEVER present a tongue bone chain for Jessy — none exists. |

## face_bones

```json
6
```

## mouth_bones

```json
0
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
 "morph_candidates": [
  "Longue",
  "Longue :3"
 ],
 "note": "TONGUE BONE COUNT IS ZERO in both the GLB (Rig.BloodySussy + Rig.Base.BloodySussy) and the original blend (metarig.001 + rig.001). tongueOut has no bone target. Morph candidates Longue / Longue :3 are unverified deformations; fallback = author a tongue-out shape key later, or leave the tongue still."
}
```

## mouth

```json
{
 "morph_keys": [
  "Mouth Open A",
  "Mouth Open B",
  "Mouth Sad",
  "Mouth Sad Open",
  "Mouth Happy",
  "Mouth Happy Open",
  "FF",
  "E",
  "U",
  "Oh",
  "Scare Open",
  "Gein",
  "Gein Open",
  "Frown",
  "Smile",
  ":3",
  "Maw"
 ],
 "jaw": [],
 "chin": [],
 "teeth": [],
 "note": "No jaw, lip, corner, chin or teeth bones exist; all mouth shapes are morphs."
}
```

## brows

```json
{
 "morph_keys": [
  "Angry Eyes",
  "Doubt Eye.L",
  "Doubt Eye.R"
 ],
 "bones": []
}
```

## eyes

```json
{
 "bones": [
  "Eye.L",
  "Eye.R"
 ],
 "morph_keys": [
  "Blinks",
  "Open Eyes",
  "Angry Eyes",
  "Happy Eyes",
  "Doubt Eye.L",
  "Doubt Eye.R"
 ]
}
```

## cheeks

```json
{
 "morph_keys": [],
 "bones": []
}
```

## nose

```json
{
 "morph_keys": [],
 "bones": []
}
```

## morphs

```json
{
 "total_targets_on_body_mesh": 45,
 "face_related_on_body_mesh": 28,
 "face_related_keys": [
  "Blinks",
  "Open Eyes",
  "Angry Eyes",
  "Happy Eyes",
  "Doubt Eye.L",
  "Doubt Eye.R",
  "Mouth Open A",
  "Mouth Open B",
  "Mouth Sad",
  "Mouth Sad Open",
  "Mouth Happy",
  "Mouth Happy Open",
  "FF",
  "E",
  "U",
  "Oh",
  "Scare Open",
  "Gein",
  "Gein Open",
  "Frown",
  "Smile",
  ":3",
  "Longue",
  "Longue :3",
  "Maw",
  "Throat contract",
  "Esophagus contract 1",
  "Esophagus contract 2"
 ],
 "bra_face_keys": [
  "Blinks",
  "Open Eyes",
  "Angry Eyes",
  "Happy Eyes",
  "Doubt Eye.L",
  "Doubt Eye.R",
  "Mouth Open A",
  "Mouth Open B",
  "Mouth Sad",
  "Mouth Sad Open",
  "Mouth Happy",
  "Mouth Happy Open"
 ],
 "non_face_body_targets_note": "Remaining body targets are body/genital/breast/belly shapes (Fat_Pussy, Open_Pussy, Belly, Fat, Hyper_Ass, etc.) plus Key 45; they are not face controls.",
 "count_correction": "CORRECTION TO TASK PREMISE: the task brief said 14 face keys. Measured: 28 face-related keys on the body mesh (6 eye + 6 mouth-open/sad/happy + 4 vowel + 6 scare/gein/frown/smile/:3 + 3 tongue/maw + 3 throat/esophagus). The 14 figure was not reproduced from either the GLB or the original blend and is NOT used here."
}
```

## counts

```json
{
 "mapped": 10,
 "candidate": 21,
 "unmapped": 21
}
```

## unmapped

```json
[
 "jawForward",
 "jawLeft",
 "jawRight",
 "mouthLeft",
 "mouthRight",
 "mouthDimpleLeft",
 "mouthDimpleRight",
 "mouthRollLower",
 "mouthRollUpper",
 "mouthShrugLower",
 "mouthShrugUpper",
 "mouthPressLeft",
 "mouthPressRight",
 "mouthUpperUpLeft",
 "mouthUpperUpRight",
 "browInnerUp",
 "cheekPuff",
 "cheekSquintLeft",
 "cheekSquintRight",
 "noseSneerLeft",
 "noseSneerRight"
]
```

## candidates

```json
[
 "mouthClose",
 "mouthFunnel",
 "mouthSmileLeft",
 "mouthSmileRight",
 "mouthFrownLeft",
 "mouthFrownRight",
 "mouthStretchLeft",
 "mouthStretchRight",
 "mouthLowerDownLeft",
 "mouthLowerDownRight",
 "browDownLeft",
 "browDownRight",
 "browOuterUpLeft",
 "browOuterUpRight",
 "eyeBlinkLeft",
 "eyeBlinkRight",
 "eyeSquintLeft",
 "eyeSquintRight",
 "eyeWideLeft",
 "eyeWideRight",
 "tongueOut"
]
```
