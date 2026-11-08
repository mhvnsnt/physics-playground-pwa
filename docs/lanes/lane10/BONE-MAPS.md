# Lane 10 bone maps — each model's OWN rig only, no substitutions

## Ann — Ann_rig, 485 bones (+ Ann_skselector, 14, expression selector)
Motion roles: root `c_traj`, spine `c_spine_02.x`, head `c_head.x`,
armL `c_arm_fk.l`, armR `c_arm_fk.r`, legL `c_thigh_fk.l`, legR `c_thigh_fk.r`.
Breast: `Breast.L` / `Breast.R`. Fingers: `c_index/middle/ring/pinky/thumb{1,2,3}.l/r`
(the rig_fist bones). Full list: `audit/ann_bones.json`. File: `bonemaps/ann.json`.

## Rahkasa — RahkasaRIG, 975 bones (Rigify) + RahkasaRIG_Deform, 133
Motion roles: root `root`, spine `spine_fk.001`, head `head`,
armL `upper_arm_fk.L`, armR `upper_arm_fk.R`, legL `thigh_fk.L`, legR `thigh_fk.R`.
Breast: `ORG/DEF-breast.{Inn,Out,B,T}.L/R` + controls. Hips bone: `hips`.
Full list: `audit/rahkasa_bones.json`. File: `bonemaps/rahkasa.json`.

## Madelyn — Control Rig, 522 bones
Motion roles: root `c_traj`, spine `c_spine_02.x`, head `c_head.x`,
armL `c_arm_fk.l`, armR `c_arm_fk.r`, legL `c_thigh_fk.l`, legR `c_thigh_fk.r`.
Breast: `LeftBreast1-3` / `RightBreast1-3`. Butt: `LeftButtock`, `LeftButt`,
`RightButtock`, `RightButt`. FK chains also present (`thigh_fk`, `leg_fk`,
`foot_fk`, `arm_fk`, `forearm_fk`). Full 522-name list is in the source GLB
skin joints (see audit). File: `bonemaps/madelyn.json`.

## Pond / Menajerii / Megami / Chatur — WH_Skeleton, 52 bones (shared rig family,
## each model's own instance — never another character's weights)
Hips, Spine, Spine1, Spine2, Neck, Head,
LeftShoulder, LeftArm, LeftForeArm, LeftHand, LeftHandThumb/Index/Middle/Ring/Pinky{1,2,3},
RightShoulder, RightArm, RightForeArm, RightHand, RightHandThumb/Index/Middle/Ring/Pinky{1,2,3},
LeftUpLeg, LeftLeg, LeftFoot, LeftToeBase,
RightUpLeg, RightLeg, RightFoot, RightToeBase.
NO breast/butt bones on this rig. Motion roles: root `Hips`, spine `Spine1`,
head `Head`, armL `LeftArm`, armR `RightArm`, legL `LeftUpLeg`, legR `RightUpLeg`.
File: `bonemaps/wh52.json`.

## Ryusan / Tobi — rig, 73 bones (WH rig + breast bones)
Same 52 as above, plus: LeftBreast, RightBreast, LeftArm.001, LeftForeArm.001,
LeftHandPalm1-4, RightArm.001, RightForeArm.001, RightHandPalm1-4, HeadTop,
LeftPelvis, RightPelvis, LeftUpLeg.001, LeftLeg.001, RightUpLeg.001, RightLeg.001.
Full list: `bonemaps/ryusan_tobi73.json`.

## Scarlett — RIG-SCARLETT, 1,111 bones (Rigify)
Action.001 drives 20 bones: hips, DEF-spine, DEF-spine.003, DEF-spine.006,
DEF-thigh/shin/foot/toe.L/R, DEF-upper_arm/forearm/hand.L/R, neck, head.
Full 1,111-bone list is in the phone GLB skin joints. Decode-only scope here.
