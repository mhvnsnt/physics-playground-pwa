# Pond — ARKit 52 face/tongue mapping

Private only. Nothing pushed. Mapping tables only — no animation was applied to any model in this job.

- **Control type:** bone (224-bone original rig, rebuilt boots file)
- **Source measured:** pond-boots-work/pond_boots.glb (skin: tsuyu rig, 224 joints). NOT the shipped hold-none-work/src/Pond.glb, which carries only the 52-bone Western Heart skeleton with 0 face bones.
- **Verification:** VERIFIED from file (GLB JSON-chunk parse of pond_boots.glb)
- **Coverage:** 43 mapped / 8 candidate (shared or unverified deformation) / 1 unmapped, out of 52 ARKit shapes.

Kinds: **mapped** = a control whose name denotes that region/action. **candidate** = a control exists for the region but the exact ARKit action is a shared/secondary use, or (for morphs) its deformation was not verified in this mapping-only job. **unmapped** = no counterpart found — nothing was invented for these rows. Rotation axes, directions and weights are NOT verified here; the animation job must test them.

## ARKit 52 mapping

| ARKit shape | Kind | Target control(s) — exact names | Note |
|---|---|---|---|
| jawOpen | mapped | `Jaw` |  |
| jawForward | candidate | `Jaw` | No dedicated protrusion bone. |
| jawLeft | candidate | `Jaw` | No dedicated lateral jaw bone. |
| jawRight | candidate | `Jaw` | No dedicated lateral jaw bone. |
| mouthClose | mapped | `toplip`, `bottomlip`, `Jaw` |  |
| mouthFunnel | candidate | `Head_lip_corner_left`, `Head_lip_corner_right`, `Head_lip_upper_middle`, `Head_lip_lower_middle` | No *_out lip bones; funnel shares the pucker controls. |
| mouthPucker | mapped | `Head_lip_corner_left`, `Head_lip_corner_right`, `Head_lip_upper_middle`, `Head_lip_lower_middle` |  |
| mouthLeft | mapped | `Head_lip_corner_left`, `cornermouth.L`, `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L`, `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L` |  |
| mouthRight | mapped | `Head_lip_corner_right`, `cornermouth.R`, `Head_lip_upper1a.R`, `Head_lip_upper1b.R`, `Head_lip_upper1c.R`, `Head_lip_lower1a.R`, `Head_lip_lower1b.R`, `Head_lip_lower1c.R` |  |
| mouthSmileLeft | mapped | `Head_lip_corner_left`, `cornermouth.L` |  |
| mouthSmileRight | mapped | `Head_lip_corner_right`, `cornermouth.R` |  |
| mouthFrownLeft | mapped | `Head_lip_corner_left`, `cornermouth.L` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthFrownRight | mapped | `Head_lip_corner_right`, `cornermouth.R` | Same corner bones as smile; direction is opposite and unverified here. |
| mouthDimpleLeft | candidate | `Head_lip_corner_left`, `Head_cheek_left_1a`, `Head_cheek_left_1b`, `Head_cheek_left_1c`, `Head_cheek_left_1d` | Dimple is approximate; no dedicated dimple bone. |
| mouthDimpleRight | candidate | `Head_lip_corner_right`, `Head_cheek_right_1a`, `Head_cheek_right_1b`, `Head_cheek_right_1c`, `Head_cheek_right_1d` | Dimple is approximate; no dedicated dimple bone. |
| mouthStretchLeft | mapped | `Head_lip_corner_left`, `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L`, `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L` |  |
| mouthStretchRight | mapped | `Head_lip_corner_right`, `Head_lip_upper1a.R`, `Head_lip_upper1b.R`, `Head_lip_upper1c.R`, `Head_lip_lower1a.R`, `Head_lip_lower1b.R`, `Head_lip_lower1c.R` |  |
| mouthRollLower | mapped | `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L`, `Head_lip_lower_middle` |  |
| mouthRollUpper | mapped | `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L`, `Head_lip_upper_middle` |  |
| mouthShrugLower | mapped | `Head_lip_lower_middle`, `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L` | Shrug direction unverified here. |
| mouthShrugUpper | mapped | `Head_lip_upper_middle`, `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L` | Shrug direction unverified here. |
| mouthPressLeft | mapped | `Head_lip_corner_left`, `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L`, `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L` |  |
| mouthPressRight | mapped | `Head_lip_corner_right`, `Head_lip_upper1a.R`, `Head_lip_upper1b.R`, `Head_lip_upper1c.R`, `Head_lip_lower1a.R`, `Head_lip_lower1b.R`, `Head_lip_lower1c.R` |  |
| mouthLowerDownLeft | mapped | `Head_lip_lower1a.L`, `Head_lip_lower1b.L`, `Head_lip_lower1c.L` |  |
| mouthLowerDownRight | mapped | `Head_lip_lower1a.R`, `Head_lip_lower1b.R`, `Head_lip_lower1c.R` |  |
| mouthUpperUpLeft | mapped | `Head_lip_upper1a.L`, `Head_lip_upper1b.L`, `Head_lip_upper1c.L` |  |
| mouthUpperUpRight | mapped | `Head_lip_upper1a.R`, `Head_lip_upper1b.R`, `Head_lip_upper1c.R` |  |
| browDownLeft | mapped | `browinner.L`, `browmid.L` |  |
| browDownRight | mapped | `browinner.R`, `browmid.R` |  |
| browInnerUp | mapped | `browinner.L`, `browinner.R` |  |
| browOuterUpLeft | mapped | `browouter.L` |  |
| browOuterUpRight | mapped | `browouter.R` |  |
| cheekPuff | unmapped | — | Cheek segment bones exist (Head_cheek_*_1a-1d) but no forward/puff control by name. |
| cheekSquintLeft | mapped | `Head_cheek_left_1a`, `Head_cheek_left_1b`, `Head_cheek_left_1c`, `Head_cheek_left_1d` |  |
| cheekSquintRight | mapped | `Head_cheek_right_1a`, `Head_cheek_right_1b`, `Head_cheek_right_1c`, `Head_cheek_right_1d` |  |
| eyeBlinkLeft | mapped | `Head_eyelid_left_upper_1a`, `Head_eyelid_left_upper_1b`, `Head_eyelid_left_upper_1c`, `Head_eyelid_left_upper_1d`, `Head_eyelid_left_lower_1a`, `Head_eyelid_left_lower_1b`, `Head_eyelid_left_lower_1c`, `Head_eyelid_left_lower_1d`, `Head_eyelid_left_inner`, `Head_eyelid_left_outer` |  |
| eyeBlinkRight | mapped | `Head_eyelid_right_upper_1a`, `Head_eyelid_right_upper_1b`, `Head_eyelid_right_upper_1c`, `Head_eyelid_right_upper_1d`, `Head_eyelid_right_lower_1a`, `Head_eyelid_right_lower_1b`, `Head_eyelid_right_lower_1c`, `Head_eyelid_right_lower_1d`, `Head_eyelid_right_inner`, `Head_eyelid_right_outer` |  |
| eyeSquintLeft | mapped | `Head_eyelid_left_lower_1a`, `Head_eyelid_left_lower_1b`, `Head_eyelid_left_lower_1c`, `Head_eyelid_left_lower_1d`, `Head_cheek_left_1a`, `Head_cheek_left_1b`, `Head_cheek_left_1c`, `Head_cheek_left_1d` |  |
| eyeSquintRight | mapped | `Head_eyelid_right_lower_1a`, `Head_eyelid_right_lower_1b`, `Head_eyelid_right_lower_1c`, `Head_eyelid_right_lower_1d`, `Head_cheek_right_1a`, `Head_cheek_right_1b`, `Head_cheek_right_1c`, `Head_cheek_right_1d` |  |
| eyeWideLeft | mapped | `Head_eyelid_left_upper_1a`, `Head_eyelid_left_upper_1b`, `Head_eyelid_left_upper_1c`, `Head_eyelid_left_upper_1d` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeWideRight | mapped | `Head_eyelid_right_upper_1a`, `Head_eyelid_right_upper_1b`, `Head_eyelid_right_upper_1c`, `Head_eyelid_right_upper_1d` | Same upper-lid bones as blink; direction is opposite and unverified here. |
| eyeLookDownLeft | mapped | `Eye_L` |  |
| eyeLookDownRight | mapped | `Eye_R` |  |
| eyeLookInLeft | mapped | `Eye_L` |  |
| eyeLookInRight | mapped | `Eye_R` |  |
| eyeLookOutLeft | mapped | `Eye_L` |  |
| eyeLookOutRight | mapped | `Eye_R` |  |
| eyeLookUpLeft | mapped | `Eye_L` |  |
| eyeLookUpRight | mapped | `Eye_R` |  |
| noseSneerLeft | candidate | `Head_nose` | Only one nose bone exists; there is no per-side nostril bone. |
| noseSneerRight | candidate | `Head_nose` | Only one nose bone exists; there is no per-side nostril bone. |
| tongueOut | mapped | `Tongue1`, `Tongue1B`, `Tongue2`, `Tongue2B`, `Tongue3` | Main chain. A second tongue system, Tuyutongue_A-L, is also in the rig (see tongue section); test which chain deforms the tongue mesh before driving both. |

## face_bones

```json
101
```

## mouth_bones

```json
24
```

## tongue

```json
{
 "count": 17,
 "main_chain": [
  "Tongue1",
  "Tongue1B",
  "Tongue2",
  "Tongue2B",
  "Tongue3"
 ],
 "second_chain": [
  "Tuyutongue_A",
  "Tuyutongue_B",
  "Tuyutongue_C",
  "Tuyutongue_D",
  "Tuyutongue_E",
  "Tuyutongue_F",
  "Tuyutongue_G",
  "Tuyutongue_H",
  "Tuyutongue_I",
  "Tuyutongue_J",
  "Tuyutongue_K",
  "Tuyutongue_L"
 ],
 "all_tongue_bone_names": [
  "Tongue1",
  "Tongue1B",
  "Tongue2",
  "Tongue2B",
  "Tongue3",
  "Tuyutongue_A",
  "Tuyutongue_B",
  "Tuyutongue_C",
  "Tuyutongue_D",
  "Tuyutongue_E",
  "Tuyutongue_F",
  "Tuyutongue_G",
  "Tuyutongue_H",
  "Tuyutongue_I",
  "Tuyutongue_J",
  "Tuyutongue_K",
  "Tuyutongue_L"
 ],
 "note": "Two tongue systems coexist in one rig; the mapping drives the Tongue1 chain first and lists Tuyutongue_A-L as the second system to test, not as a merged chain."
}
```

## mouth

```json
{
 "upper_lip": [
  "Head_lip_upper1a.L",
  "Head_lip_upper1b.L",
  "Head_lip_upper1c.L",
  "Head_lip_upper1a.R",
  "Head_lip_upper1b.R",
  "Head_lip_upper1c.R",
  "Head_lip_upper_middle",
  "toplip"
 ],
 "lower_lip": [
  "Head_lip_lower1a.L",
  "Head_lip_lower1b.L",
  "Head_lip_lower1c.L",
  "Head_lip_lower1a.R",
  "Head_lip_lower1b.R",
  "Head_lip_lower1c.R",
  "Head_lip_lower_middle",
  "bottomlip"
 ],
 "corners": [
  "Head_lip_corner_left",
  "Head_lip_corner_right",
  "cornermouth.L",
  "cornermouth.R"
 ],
 "jaw": [
  "Jaw"
 ],
 "chin": [],
 "teeth": [
  "Head_teeth_upper",
  "Head_teeth_lower"
 ],
 "extra": [
  "mouth_template"
 ],
 "note": "toplip/bottomlip and mouth_template are alternate/older lip names in the same rig; Head_lip_* is the primary set."
}
```

## brows

```json
{
 "inner": [
  "browinner.L",
  "browinner.R"
 ],
 "mid": [
  "browmid.L",
  "browmid.R"
 ],
 "outer": [
  "browouter.L",
  "browouter.R"
 ],
 "segments_L": [
  "Head_eyebrow_left_1a",
  "Head_eyebrow_left_1b",
  "Head_eyebrow_left_1c",
  "Head_eyebrow_left_1d",
  "Head_eyebrow_left_1e"
 ],
 "segments_R": [
  "Head_eyebrow_right_1a",
  "Head_eyebrow_right_1b",
  "Head_eyebrow_right_1c",
  "Head_eyebrow_right_1d",
  "Head_eyebrow_right_1e"
 ],
 "adjust_L": [
  "Head_eyebrow_left_adj_1a",
  "Head_eyebrow_left_adj_1b",
  "Head_eyebrow_left_adj_1c",
  "Head_eyebrow_left_adj_1d",
  "Head_eyebrow_left_adj_1e"
 ],
 "adjust_R": [
  "Head_eyebrow_right_adj_1a",
  "Head_eyebrow_right_adj_1b",
  "Head_eyebrow_right_adj_1c",
  "Head_eyebrow_right_adj_1d",
  "Head_eyebrow_right_adj_1e"
 ]
}
```

## eyes

```json
{
 "eyeballs": [
  "Eye_L",
  "Eye_R"
 ],
 "control": [
  "Eye-ctrl"
 ],
 "eyelid_upper_L": [
  "Head_eyelid_left_upper_1a",
  "Head_eyelid_left_upper_1b",
  "Head_eyelid_left_upper_1c",
  "Head_eyelid_left_upper_1d"
 ],
 "eyelid_upper_R": [
  "Head_eyelid_right_upper_1a",
  "Head_eyelid_right_upper_1b",
  "Head_eyelid_right_upper_1c",
  "Head_eyelid_right_upper_1d"
 ],
 "eyelid_lower_L": [
  "Head_eyelid_left_lower_1a",
  "Head_eyelid_left_lower_1b",
  "Head_eyelid_left_lower_1c",
  "Head_eyelid_left_lower_1d"
 ],
 "eyelid_lower_R": [
  "Head_eyelid_right_lower_1a",
  "Head_eyelid_right_lower_1b",
  "Head_eyelid_right_lower_1c",
  "Head_eyelid_right_lower_1d"
 ]
}
```

## cheeks

```json
{
 "left": [
  "Head_cheek_left_1a",
  "Head_cheek_left_1b",
  "Head_cheek_left_1c",
  "Head_cheek_left_1d"
 ],
 "right": [
  "Head_cheek_right_1a",
  "Head_cheek_right_1b",
  "Head_cheek_right_1c",
  "Head_cheek_right_1d"
 ]
}
```

## nose

```json
{
 "single": [
  "Head_nose"
 ]
}
```

## forehead

```json
{
 "single": [
  "Head_forehead"
 ]
}
```

## morphs

```json
{
 "count_in_glb_body": 66,
 "note": "Body morphs (66 on Tsuyu, 9 on the suit per the audit) are body morphs; face mapping here is bone-driven and does not use them."
}
```

## counts

```json
{
 "mapped": 43,
 "candidate": 8,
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
 "noseSneerLeft",
 "noseSneerRight"
]
```
