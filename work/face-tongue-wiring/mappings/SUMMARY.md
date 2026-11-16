# Face/tongue mapping — summary

Private only. Nothing pushed. Mapping tables only — no animation was applied in this job.

How to read: **mapped** = a control whose name denotes that region/action. **candidate** = region control exists but the ARKit action is a shared/secondary use or its deformation is unverified. **unmapped** = no counterpart found. Counts are out of the 52 ARKit shapes. Bone/morph names are exact copies from the parsed files; nothing was invented.

| Model | Control type | Tongue chain | Mouth control | Mapped / Candidate / Unmapped | Verification |
|---|---|---|---|---|---|
| Qhala | bone (Rigify, two rigs in one GLB) | 94 unique (main rig 94 + 2nd rig 16, 2nd-rig names subset of main); control chain tongue00-14 | Lip segments 01-05 per side + masters + *_out; jaw; NO chin/teeth bones found | 48 / 4 / 0 | VERIFIED from file (GLB JSON-chunk parse) |
| Adri | bone (Genesis/Daz-style) + original-only morphs (not in phone GLB) | 18: tongue01-04 + ik_tongue01-04 + inv + root/parent | Genesis lip inner/outer/middle + corners; lowerJaw; chin; teeth | 47 / 4 / 1 | VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the original blend) |
| Kiriko (original full rig) | bone (Genesis + Rigify, two rigs in the original) | Genesis 8 + Rigify 19 (unique 19 across rigs) | Genesis lip inner/outer/middle + corners; lowerJaw; chin; teeth | 47 / 4 / 1 | VERIFIED from file (read-only headless-Blender dump of the work/original blend + GLB JSON parse of the shipped Genesis-only GLB) |
| Daldri | bone (Rigify, main rig + metarig) | 13 main (control: tongue; segments DEF/tweak) + 3 metarig (tongue, tongue.001, tongue.002) | lip.T/B + side segments; lip_end as corners; jaw_master; chin; teeth.T/B | 42 / 9 / 1 | VERIFIED from file (GLB JSON-chunk parse + read-only headless-Blender dump of the work blend) |
| Kasumi | bone (Rigify-style + head-* bones in a single rig) | 15: tongue, tongue.001-003, tongue_master + layers | lip.T/B + side segments; lips.L/R corners; jaw_master; chin; teeth.T/B | 42 / 9 / 1 | VERIFIED from file (GLB JSON-chunk parse). Original blend not re-opened (size) — see note. |
| Pond | bone (224-bone original rig, rebuilt boots file) | 17: Tongue1/1B/2/2B/3 + Tuyutongue_A-L | Head_lip_upper/lower 1a-c + middles; corners; Jaw; teeth | 43 / 8 / 1 | VERIFIED from file (GLB JSON-chunk parse of pond_boots.glb) |
| Jessy | morph (face) + eye bones only (gaze) | ZERO bones; morph candidates Longue, Longue :3 (unverified) | 28 face morphs (Mouth Open A/B, Sad, Happy, FF/E/U/Oh, etc.); NO mouth bones | 10 / 21 / 21 | VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the work/original blend) |
| Rahkasa | bone (mouth/eyes/cheeks) — morphs are body-only, NOT face morphs | ZERO bones, ZERO tongue morphs | uppermouth01/02 + lowermouth01-03 + mids; NO corner/jaw/chin/teeth bones | 12 / 28 / 12 | VERIFIED from file (GLB JSON-chunk parse with targetNames + read-only headless-Blender dump of the original blend) |
| Madelyn | bone (tongue + eyes + single Mouth/eyebrow controls) — NO morphs found in the measured file | 20: tongue00-19 (measured GLB) | Single Mouth bone only; NO lip/jaw/chin/teeth bones | 9 / 11 / 32 | PARTIALLY VERIFIED — bones from GLB JSON-chunk parse (both GLB copies agree: 522 joints, tongue00-19). Morph claim UNVERIFIED: no original blend on disk and the measured GLBs carry 0 morph targets. |

## Corrections to the task brief / ranking premises (measured, not assumed)

- **Jessy face keys: 28, not 14.** Measured on Esfera.004 in the phone GLB and on Jessy.Body in the original blend (46 keys incl. New Base). The 14 figure was not reproduced from either file.
- **Rahkasa morphs are body-only, not face morphs.** All 98 targets are torso/breast/belly/genital/corrective shapes; 0 are face expressions. Rahkasa's face is bone-driven (mouth/eye/cheek bones, 0 tongue bones, 0 brow bones, 0 nose bones).
- **Madelyn: 20 tongue bones and 0 morphs in the measured files, not 16 tongue / 92 morphs.** Both GLB copies (src + phone) carry the 522-bone Control Rig with tongue00-19 and 0 morph targets. No Madelyn original blend was found on disk, so the 92-morph claim is UNVERIFIED, not repeated as fact.
- **Qhala: no chin or teeth bones found** in either GLB skin by name, despite the ranking's mouth description mentioning chin/teeth. Chin/teeth actions are therefore not mapped to a bone for Qhala.
- **Daldri face-count note:** the work-blend dump's loose face pattern gave 384 main + 81 metarig vs the ranking's 402 + 87; tongue counts (13 + 3) agree exactly, so the difference is pattern scope, not missing bones.
- **Kiriko:** the shipped GLB is Genesis-only (the known re-export fault). The mapping in kiriko-original uses the original blend's Genesis + Rigify rigs; the shipped GLB alone would understate her face system.
- **Pond:** the shipped src GLB (52-bone Western Heart skeleton, 0 face bones) is NOT the mapping source. The mapping uses pond_boots.glb (224-bone original rig).

## Unmapped highlights (per model)

- **Qhala** (0 unmapped): none — every ARKit shape has at least a candidate control.
  - Candidates (4): jawForward, jawLeft, jawRight, cheekPuff
- **Adri** (1 unmapped): cheekPuff
  - Candidates (4): jawForward, jawLeft, jawRight, mouthFunnel
- **Kiriko (original full rig)** (1 unmapped): cheekPuff
  - Candidates (4): jawForward, jawLeft, jawRight, mouthFunnel
- **Daldri** (1 unmapped): cheekPuff
  - Candidates (9): jawForward, jawLeft, jawRight, mouthFunnel, mouthDimpleLeft, mouthDimpleRight, browInnerUp, browOuterUpLeft, browOuterUpRight
- **Kasumi** (1 unmapped): cheekPuff
  - Candidates (9): jawForward, jawLeft, jawRight, mouthFunnel, mouthDimpleLeft, mouthDimpleRight, browInnerUp, browOuterUpLeft, browOuterUpRight
- **Pond** (1 unmapped): cheekPuff
  - Candidates (8): jawForward, jawLeft, jawRight, mouthFunnel, mouthDimpleLeft, mouthDimpleRight, noseSneerLeft, noseSneerRight
- **Jessy** (21 unmapped): jawForward, jawLeft, jawRight, mouthLeft, mouthRight, mouthDimpleLeft, mouthDimpleRight, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthPressLeft, mouthPressRight, mouthUpperUpLeft, mouthUpperUpRight, browInnerUp, cheekPuff, cheekSquintLeft, cheekSquintRight, noseSneerLeft, noseSneerRight
  - Candidates (21): mouthClose, mouthFunnel, mouthSmileLeft, mouthSmileRight, mouthFrownLeft, mouthFrownRight, mouthStretchLeft, mouthStretchRight, mouthLowerDownLeft, mouthLowerDownRight, browDownLeft, browDownRight, browOuterUpLeft, browOuterUpRight, eyeBlinkLeft, eyeBlinkRight, eyeSquintLeft, eyeSquintRight, eyeWideLeft, eyeWideRight, tongueOut
- **Rahkasa** (12 unmapped): jawForward, jawLeft, jawRight, browDownLeft, browDownRight, browInnerUp, browOuterUpLeft, browOuterUpRight, cheekPuff, noseSneerLeft, noseSneerRight, tongueOut
  - Candidates (28): jawOpen, mouthClose, mouthFunnel, mouthPucker, mouthLeft, mouthRight, mouthSmileLeft, mouthSmileRight, mouthFrownLeft, mouthFrownRight, mouthDimpleLeft, mouthDimpleRight, mouthStretchLeft, mouthStretchRight, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthPressLeft, mouthPressRight, mouthLowerDownLeft, mouthLowerDownRight, mouthUpperUpLeft, mouthUpperUpRight, eyeSquintLeft, eyeSquintRight, eyeWideLeft, eyeWideRight
- **Madelyn** (32 unmapped): jawForward, jawLeft, jawRight, mouthFunnel, mouthPucker, mouthLeft, mouthRight, mouthDimpleLeft, mouthDimpleRight, mouthStretchLeft, mouthStretchRight, mouthRollLower, mouthRollUpper, mouthShrugLower, mouthShrugUpper, mouthPressLeft, mouthPressRight, mouthLowerDownLeft, mouthLowerDownRight, mouthUpperUpLeft, mouthUpperUpRight, cheekPuff, cheekSquintLeft, cheekSquintRight, eyeBlinkLeft, eyeBlinkRight, eyeSquintLeft, eyeSquintRight, eyeWideLeft, eyeWideRight, noseSneerLeft, noseSneerRight
  - Candidates (11): jawOpen, mouthClose, mouthSmileLeft, mouthSmileRight, mouthFrownLeft, mouthFrownRight, browDownLeft, browDownRight, browInnerUp, browOuterUpLeft, browOuterUpRight

## Files in this folder

- `qhala.json` + `qhala.md` — Qhala
- `adri.json` + `adri.md` — Adri
- `kiriko-original.json` + `kiriko-original.md` — Kiriko (original full rig)
- `daldri.json` + `daldri.md` — Daldri
- `kasumi.json` + `kasumi.md` — Kasumi
- `pond.json` + `pond.md` — Pond
- `jessy.json` + `jessy.md` — Jessy
- `rahkasa.json` + `rahkasa.md` — Rahkasa
- `madelyn.json` + `madelyn.md` — Madelyn
- `SUMMARY.md` — this file

## What was NOT done (by design)

- No animation was applied to any model. No bone was rotated, no morph weight was set, no file was written back into a model file. The running 143-expression test job's files were not touched.
- Directions, rotation axes and morph weights are not verified by these tables; they are the animation job's test step.
