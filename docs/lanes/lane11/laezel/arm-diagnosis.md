# Lae'zel female — why the old clay motion looked still / arms locked (measured)

Source of the old video: phone GLB `real-model-demo-v2/laezel_real.glb`
(4,756,452 B), action `BG3 Female Rig.001|Scene`, excerpt frames 1–151
(150 keys, 0.03–5.00 s). The full source clip is frames 1–501.

## Measured from the GLB (parsed directly, no Blender load)

- 1,251 animation channels = 417 nodes × 3 paths (translation/rotation/scale).
  Arm channels ARE present (48): Collar, ShldrBend, ShldrTwist, ForearmBend,
  ForearmTwist, Hand, Hand.FK, Hand.IK, L + R, all three paths each.
- But only **28 of 417 rotation channels actually move** (range > 0.001).
  Head, pelvis, abdomenLower: 2 keys, zero range — frozen for the whole excerpt.
  ChestUpper: 150 keys but range 0.005 — effectively frozen.
- Arm FK bones DO move, but only in a burst: ShldrBend.L changes keys 13–70
  (t 0.47–2.37 s), ForearmBend.L keys 23–58, ThighBend.L keys 6–70, Shin.L
  keys 1–70. **After key ~70 (t ≈ 2.37 s) the excerpt is frozen** — every
  sampled value is identical to the end of the 150-key range.
- So the old 16-frame clay video (frames 1–151 step 10, at 5 fps, 3.2 s)
  showed ~1.6 s of moving pose and ~1.6 s of literally frozen pose, in dark
  lighting, with a static head/pelvis. That is what Jay saw as "too still,
  arms locked in world space, stiff/inactive". It was NOT a dropped-channel
  export: the arm channels were exported, but the source excerpt itself
  holds after ~2.4 s, and the video sampled the frozen half too.
- The excerpt did NOT drop arm channels. The fix is therefore NOT a
  re-export of the same excerpt: it is the FULL 1–501 clip, textured,
  bright-lit, with the arm/head/pelvis movement of the full range verified
  bone by bone from the source blend (see the Lae'zel set report), plus a
  labelled REAL+AUTHORED-jiggle bake alongside the untouched pure REAL clip.

## What the new textured motion must prove (before the parent delivers it)

- Frame range 1–501 stated exactly, sampled step 5 for video (101 frames).
- Arm bones (ShldrBend/ForearmBend/Hand L+R) moving across the FULL range,
  not just an early burst — per-bone ranges reported from the source action.
- Head/pelvis movement across the full range (or plainly reported if the
  source clip itself holds them — the source is not re-animated to fake it).
- Bright lighting, plain light background, textured (never clay), full body.
- Pure REAL and REAL_JIGGLE kept as separate GLB animations; the video is
  labelled with which one it shows.
