# Adri / original Kiriko mapping for the Scruppy97 authored sequence

Source: ~/workspace/face-tongue-wiring/mappings/adri.md and kiriko-original.md
(verified from file: Adri phone GLB + original blend; Kiriko work/original blend +
shipped GLB). Control names below are copied exactly from those mappings.
Rotation axes, directions, and weights are NOT verified in the mapping job and
must be tested before any render — this document maps names, it does not claim
a tested drive.

## Face controls used by the authored sequence

| ARKit shape (authored value guide) | Adri (bone, phone GLB) | Original Kiriko — Genesis names (shipped GLB) | Original Kiriko — Rigify equivalents |
|---|---|---|---|
| jawOpen | lowerJaw | lowerJaw | lowerJaw |
| mouthPucker | lipCorner.L, lipCorner.R, nasolabialMouthCorner.L, nasolabialMouthCorner.R, lipUpperMiddle, lipLowerMiddle | lLipCorner, rLipCorner, lNasolabialMouthCorner, rNasolabialMouthCorner, LipUpperMiddle, LipLowerMiddle | lipCorner.L/R, nasolabialMouthCorner.L/R, lipUpperMiddle, lipLowerMiddle |
| mouthFunnel | CANDIDATE — same pucker controls (no dedicated funnel bones) | CANDIDATE — same pucker controls | CANDIDATE — same pucker controls |
| mouthClose | lipUpperMiddle, lipLowerMiddle, lowerJaw | LipUpperMiddle, LipLowerMiddle, lowerJaw | lipUpperMiddle, lipLowerMiddle, lowerJaw |
| eyeBlinkLeft / eyeBlinkRight | eyelidUpper.L/R, eyelidUpperInner.L/R, eyelidUpperOuter.L/R, eyelidLower.L/R, eyelidLowerInner.L/R, eyelidLowerOuter.L/R | lEyelidUpper/Inner/Outer, lEyelidLower/Inner/Outer; rEyelidUpper/Inner/Outer, rEyelidLower/Inner/Outer | eyelidUpper.L/R (+Inner/Outer), eyelidLower.L/R (+Inner/Outer) |
| eyeLookUp / eyeLook (gaze to camera) | eye.L, eye.R | lEye, rEye | eye.L, eye.R |
| eyeWide | eyelidUpper sets (same bones as blink, opposite direction, unverified) | l/rEyelidUpper sets (same caveat) | eyelidUpper sets (same caveat) |
| browInnerUp | browInner.L, browInner.R, centerBrow | lBrowInner, rBrowInner, CenterBrow | browInner.L/R, centerBrow |
| browDown | browInner.L/R, browMid.L/R | lBrowInner/Mid, rBrowInner/Mid | browInner.L/R, browMid.L/R |
| cheekSquint | cheekUpper.L/R, cheekLower.L/R | lCheekUpper/Lower, rCheekUpper/Lower | cheekUpper.L/R, cheekLower.L/R |
| noseSneer | nostril.L/R, lipBelowNose.L/R | lNostril, lLipBelowNose; rNostril, rLipBelowNose | nostril.L/R, lipBelowNose.L/R |
| tongueOut | tongue01–tongue04, ik_tongue01–04, tongue_root (18 tongue bones) | tongue01–tongue04 Genesis (8) / Rigify 19 unique incl. ik_tongue01–04, tongue_root, tongue_parent | tongue01–04, ik_tongue01–04, tongue_root, tongue_parent |

## Gaps that stay gaps (do not work around them silently)

- cheekPuff is UNMAPPED on bone for BOTH models (Adri and Kiriko). Adri's
  original blend has morphs facs_bs_CheekPuffLeft_div2 / facs_bs_CheekPuffRight_div2,
  but the phone GLB carries 0 morphs, so puff cannot drive the phone model as
  shipped. Any cheek-puff/suck beat in the authored sequence is therefore listed
  as OWED on the phone models until a re-export carries those morphs — it is not
  mapped to a squint control.
- Kiriko's face is bone-driven: her original mesh carries 415 shape keys, but only
  9 are face-named (mostly body). Do not quote 415 as face morphs.
- Kiriko's shipped phone GLB is Genesis-only (123 face bones) — the known
  re-export fault. The original full rig is 253 face bones (123 Genesis + 134
  Rigify approx). Proof work must use the original rig, not the shipped GLB,
  until that fault is fixed.
- Adri's phone GLB: 727 joints, 0 morphs. Her original blend mesh carries 557
  shape keys incl. a near-complete facs_* set (incl. facs_bs_TongueOut) — an
  alternative for a future re-export, NOT a claim about the phone GLB.

## Body controls (joint-group level — exact body bone names NOT invented here)

The face mappings do not list body bones. The authored sequence therefore maps
body motion at joint-group level only, to be verified against each rig dump
before any drive or render:

- Head pitch / bob → head + neck joints
- Spine lean / arch → spine chain
- Hip sway / bounce → pelvis + hip joints
- Shoulder line / counter-rotation → shoulder + clavicle joints
- Arms at sides / near hip → upper-arm, forearm, wrist joints
- Weight shift → pelvis translation + leg joints (only where legs are in frame;
  in the rear close-up stills the legs are partial, so leg motion is OWED, not
  authored as precise)

No body bone name is asserted in this document. Any future drive script must
read the names from the rig and list them, or mark the group unverified.

## Which model first (per Jay's order)

Adri first, original Kiriko second — same authored sequence, same timing, each
model's own controls from the table above. No control is copied from one model
to the other by name: Genesis names and .L/.R names are kept separate per column.
