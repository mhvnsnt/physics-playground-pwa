# Adri — bone map DRAFT (confirm from build log)

Source copy: `lane11-work/adri/adri_src.blend` (355,696,902 B).
From the earlier `fullbody-demos/adri/adri_bones.json` (GLB-era map, to be
re-confirmed on the blend): rig "Adri Rig", 727 bones; main hips `hips`,
spine `torso`, chest `chest`, neck `neck`, head `head`; L/R chains
`upper_arm_fk`, `forearm_fk`, `hand_fk`, `thigh_fk`, `shin_fk`, `foot_fk`,
`toe_fk` (.L/.R) — same FK family as Jessy, so the FK/IK switch repair in
the builder may apply here too; check the FK_SWITCH_FIXED count in the
build log (Jessy: 14 bones).

## Arm signs (must validate, do NOT assume Jessy's signs)

Adri's bone rolls may differ from Jessy's. Validate walk 7 + sit 37
visually before the full render: arms must hang relaxed, never T-pose.
If the baseline signs are wrong for Adri, add a per-character arm-z
override and rebuild before rendering.

## Existing material (kept listed, NOT double-counted)

- AUTHORED_LIFE demo → relabel "zombie walk / Frankenstein mummy walk"
  (staged patch; file kept, NOT counted as her normal walk).
- AUTHORED_idle_60: root-bob only (60f, loopable).
- Phone GLB body-only, no hair/clothes (renders use the original blend,
  NOT this GLB).
- Walk-fix job owns the mocap retarget walk; this lane's walk is AUTHORED
  (labelled). When the mocap walk lands, it replaces/extends this set's walk.
- New set: 9 AUTHORED clips, all loop-clean, bright plain background.
- Adri source blend has 0 actions; all motion here is AUTHORED.
