# Lae'zel female (default) — bone map DRAFT (confirm from build log)

Source copy: `lane11-work/laezel/laezel_src.blend` (675,653,991 B).
From `laezel-wire-100/laezel-bone-map.json` (GLB-era map, to be re-confirmed
on the blend): rig BG3 Female Rig, 417 bones in blend; hips `pelvis`,
spine `abdomenLower`, chest `chestUpper`, neck `neckLower`, head `head`;
L: collar `Collar.L`, upper `ShldrBend.L`, fore `ForearmBend.L`, hand
`Hand.L`, thigh `ThighBend.L`, shin `Shin.L`, foot `Foot.L`, toe `Toe.L`;
R mirrored. Secondary: ThighTwist/ForearmTwist/ShldrTwist, Spine.IK.1-3,
abdomenUpper/chestLower/neckUpper (intermediate links, not primary jobs).

## REAL clip (the key item)

- `BG3 Female Rig.001|Scene`, full source range 1–501 (NOT the 1–151 phone
  excerpt). Confirm from the blend inspect which armature object owns this
  action before authoring: if it is not the main skinned rig, report the
  split plainly and keep REAL on its own export path.
- Old excerpt diagnosis: see `lane11-work/laezel/arm-diagnosis.md`
  (28/417 rotation channels move; motion frozen after key ~70; head/pelvis
  static in the excerpt).
- New: textured REAL render step 5 (101 frames, bright plain) + REAL_JIGGLE
  bake (0.06 rad, 48f period, 0.8 rad lag) + 9 AUTHORED clips, all in one
  set GLB when the rigs match, else two verified GLBs with the split stated.
