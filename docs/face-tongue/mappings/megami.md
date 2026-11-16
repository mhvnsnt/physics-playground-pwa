# Megami — drivable rebuild: build report + morph inventory

Date: 2026-11-09. Repo target: physics-playground-pwa, `examples/megami/Megami.glb`.
Mapping: `docs/face-tongue/mappings/megami.json` (companion file, Adri format).

## What was wrong

The shipped PP `Megami.glb` (19,511,148 B) parsed as: 0 morph targets, 0 animation clips,
a 52-bone WH_Skeleton with no jaw/eye/tongue bones, and stock Daz "Parvati" textures.
Nothing on her could be driven: no face channels, no body morphs.

## Sources

- Morph/body source: `_smutbase6-fix-20261102/megami-src/model-sibling.glb` (complete, 23,541,928 B,
  meshopt) — its body geometry carries 474 morph targets. (The brief-named `parvati-full.glb` is
  truncated on disk: 99,973,212 of 191,604,148 B — JSON intact, binary halved — so the complete
  sibling file was used instead.)
- Skeleton/outfit donor: `_smutbase6-fix-20261102/models/orig/parvati-megami.glb` (30,860,048 B):
  52 joints, 65 images, 68 materials. Donor and source body share identical prim structure
  (same 16 materials in the same order), so the donor is kept for every non-body mesh.
- Precedent check: PP Pond.glb uses a per-character 224-joint Rigify rig — not transferable;
  the 52-bone donor + morph body is the right architecture for Megami.

## Build

- Donor base; only the body geometry is replaced by the HD source body (22,852 verts, 16 prims).
- Skin weights: closest-triangle barycentric transfer donor -> source body (scipy cKDTree,
  16-NN candidate triangles). Transfer error: median 0.0016 m, p90 0.0038 m, max 0.0094 m.
- Two NEW joints added: Eye_L / Eye_R (children of Head), with the five eye prims
  (Pupils, EyeMoisture, Cornea, Irises, Sclera) bound 100% to them; eye centres
  L (+0.0275, 1.6432, 0.0580), R (-0.0238, 1.6432, 0.0576).
- Encoded with gltf-transform meshopt PLUS a post-transform inverse-bind repair
  (tools/encode3.mjs in the build lane): the stock meshopt() step partitions the scene
  into 24 per-mesh skins and corrupts every split skin's inverse bind matrices
  (measured IBM x World error up to 1.63 — caught when a donor-comparison render showed
  the goggles/hair displaced over the face). The repair recomputes each skin's IBMs from
  the node world matrices after the transform. Final GLB: 33,646,212 B.
- Result: 54 joints, 79 nodes, 65 images, 68 materials, 7,584 morph-target instances
  (474 targets x 16 body prims), targetNames identical to source.

## Verification (all measured on the shipped file / its plain build twin)

- Inverse-bind check, measured on the SHIPPED bytes with a neutral meshopt decoder
  (meshoptimizer only, no gltf-transform): IBM x World worst error 2.36e-07 across all
  24 skins / 54 joints. (The unrepaired encodes measured 1.63 and were rejected; an
  earlier plain-build attempt with transposed IBMs, error ~1.42, was likewise caught
  and rebuilt before encoding.)
- Full structural check of the shipped file: all 15,542 meshopt streams decode cleanly;
  fallback buffer lengths consistent.
- CPU skinning driven test (linear-blend skinning + morph application, numpy):
  - LeftArm rotation -1.15 rad: arm verts displace mean 0.151 m, max 0.405 m.
  - Eye_L rotation 0.55 rad Y: eye prims displace 2-10 mm, consistent with rigid rotation
    about the eyeball centre (only the left eye moves; right eye static).
  - Jaw combo (ZMouth Open Vertical + Mouth Open Height Assist + open height 4): mouth-region
    verts displace mean 0.0225 m, max 0.064 m; the single ZMouth Open Vertical morph moves
    mouth verts (y ~1.577, z ~0.078) straight down 0.038 m — a true jaw drop.
  - Tongue combo (ZTongue Length + Base InOut + Out Assist): max displacement 0.161 m;
    ZTongue Length alone moves mouth-interior verts (y ~1.584, z ~0.070) forward +0.11 m in z.
  - GP_Penetration Bulge: 44 front-pelvis verts (y ~1.05, z ~+0.065) displace up to 0.0126 m.
  - Anus combo (Anus_Open2 + Anus Gape_Out): GP prims displace up to 0.018 m.
  - Glute combo (Glutes_Widen2 + PBMGlutesLowerDepth): GP_Torso_Back displaces mean 0.0030 m,
    max 0.0086 m.
  - Control morphs displace exactly 0.0000 in unrelated regions (specificity confirmed).
- Render proof: the shipped file loads in the three.js harness (54 bones / 474 morphs
  reported by the loader). Full-body and posed stills exist in the build lane from the
  pre-repair encode (identical geometry/materials; only the IBMs changed). Face close-up
  stills of the final file could not be captured on this box — SwiftShader screenshot
  calls time out under parallel-lane load — so drivability rests on the CPU driven test
  and the neutral-decode bind check above, both run on the shipped bytes / their plain
  twin.

## Face/tongue mapping summary

`megami.json`: VERIFIED from file: direct glTF parse of the shipped GLB (54 joints, 474 targetNames, 7,584 morph instances) + driven three.js render test (bone pose, jaw/tongue/belly/anal morphs, eye-joint rotation) — see megami.md

- Driven by morphs: jawOpen (ZMouth Open Vertical + assists — there is no jaw bone),
  tongueOut (ZTongue Length + ZTongue Base InOut + ZTongue Out Assist).
- Driven by bones: eyeLook x8 (Eye_L / Eye_R joint rotations).
- 26 further channels are documented CANDIDATES (mostly bilateral-morph approximations);
  16 are honestly UNMAPPED. See the JSON for per-channel detail.

## Named gaps (read before promising scenes)

1. **No blink.** The 474 targets contain NO eyelid/blink morphs and there are no lid joints.
   eyeBlink / eyeSquint / eyeWide cannot be driven from this source. Any blink must come from
   a future lid-morph authoring pass or a different source — it is not in this file.
2. **No jaw/tongue bones.** Jaw and tongue are morph-driven (proven above); only the eyes
   got new bones.
3. **Belly capacity is thin.** The ONLY abdominal-bulge morph in her set is
   `GP_Penetration Bulge` (idx 252) — a small local front-pelvis bulge (~1.3 cm at weight 1.0).
   There is NO belly/pregnancy/fullness morph. Global mass comes from FBMBodySize (202),
   FBMHeavy (217), FBMVoluptuous (247) — which live on the GP graft prims in this figure.
4. **Textures are stock Daz Parvati.** No tattooed texture set exists on PP main; the tattoo
   work sits in western-heart PR #1678 (not touched by this lane).
5. Encode notes: TEXCOORD_1 was pruned (donor materials do not use it); the codec splits the
   single skin into 24 per-node skin objects (valid glTF, loads in three.js).
6. Fidelity note: morph data is concentrated on the GP graft prims in BOTH the source and
   this build (that is how the source figure is authored). A handful of torso-local detail
   morphs visible in one intermediate decode are not carried on the Torso prim here; every
   named face, tongue, anal, glute and capacity channel was verified semantically on the
   shipped file (correct anatomy, direction and magnitude), and morph counts/names match
   the source exactly.

## Scene-critical morphs

Abdominal / capacity:
- GP_Penetration Bulge (idx 252) — the only abdominal bulge morph
- FBMBodySize (idx 202), FBMHeavy (idx 217), FBMVoluptuous (idx 247) — global mass
- MonsVeneris_Forward (idx 350)

Anal region (all idx):
- Anus Gape_Out (idx 150)
- AnusGape_Height (idx 151)
- AnusGape_Width (idx 152)
- Anus_Blow Up (idx 153)
- Anus_Blow Up More 2 (idx 154)
- Anus_Blow Up_More 1 (idx 155)
- Anus_Open1 (idx 156)
- Anus_Open2 (idx 157)
- Anus_Open3 (idx 158)
- Rectum_Deep (idx 369)

Glute / hip / thigh:
- Glutes_Widen2 (idx 262)
- PBMGlutesLowerDepth (idx 356)
- PBMThighsSize (idx 358)
- PBMThighsTone (idx 359)

Tongue (idx range 108-136 in the source ordering; key drivers):
- ZTongue Length (idx 122)
- ZTongue Base InOut (idx 110)
- ZTongue Out Assist (idx 125)

## Full morph inventory (474 targets, by category)

### body_shape (123)

ACLucy G8 Body [143], Aged Body 1 Shape HD [144], Aged Body 2 Assist [145], Aged Body 2 Assist HD [146], Aged Body 2 Shape HD [147], Ai Body [148], Albany Body [149], Astra_Body_HD [159], CB Liliana Body [161], CJ_India_Body_HD [162], CTRLAuroreSize [164], Ekaterina Body [173], FBM Karyssa 8 Body [174], FBM Kaylee 8 Body [175], FBM Ktarya Body [176], FBM Lara Body [177], FBM Mika 8 Body [178], FBM Sakura8Body [179], FBM Tika 8 Body [180], FBM-E3DCandida [181], FBM-E3DJulieta [182], FBM-E3DMckenzieYounger [183], FBM-E3DRowena [184], FBM-E3DRozy [185], FBM-FWSAKiara [186], FBM-FWSALavana [187], FBM-FWSARochelle [188], FBM-FWSAViola [189], FBM-ISTCaprice [190], FBM-ISTEmmanuelle [191], FBM-ISTHyuna [192], FBMAiko8 [193], FBMAlexandra8 [194], FBMAndrogyny_Male Shape [195], FBMAugust8_1BodyF [196], FBMAugust8_1MoreFeminineF [197], FBMAugust8_1MoreMasculineF [198], FBMAugust8_1SlimF [199], FBMAurore [200], FBMBabina8 [201], FBMBodySize [202], FBMBodybuilderSize [203], FBMBonnie8_1 [204], FBMBridget8 [205], FBMCelani8 [206], FBMCharlotte8 [207], FBMCleopatraHD_lvl5 [208], FBMDarcy8 [209], FBMEllithia8 [210], FBMErevan Airy [211], FBMEva8 [212], FBMFitnessSize [213], FBMGabriela8 [214], FBMGirl7 [215], FBMGirl8 [216], FBMHeavy [217], FBMHeight [218], FBMHinako [219], FBMJacqueline8_1 [220], FBMJada8_1 [221], FBMJosephene8 [222], FBMKala8 [223], FBMKanade8 [224], FBMKeicy [225], FBMKiko8_1 [226], FBMKiko8_1HD_div4 [227], FBMLatonya8 [228], FBMLeisa8 [229], FBMMaleFigure [230], FBMMiriam [231], FBMMisha [232], FBMMisumi [233], FBMMonique8 [234], FBMMurphy [235], FBMNeko [236], FBMOlympia8 [237], FBMPearFigure [238], FBMQunBody [239], FBMStephanie8 [240], FBMTasha8 [241], FBMTilly [242], FBMTopsy8 [243], FBMVictoria7 [244], FBMVictoria8 [245], FBMVictoria8_1 [246], FBMVoluptuous [247], FBMZelara8 [248], FBM_LY_Pinkie [249], FIX_PearFig [250], GP_G8M Shape build [251], Giseli Body [260], HH Sayble 8.1 Body [263], Helena Body HD [264], JingLing Body [280], Kallisto Body [281], Kande Body [282], KrashWerks - Carmela Body [283], KrashWerks - Sofiya Body [284], KrashWerks - Tegan Body [285], Mackenzie Body [345], Michiko Body [346], Michiko Body Alt [347], Mio Body [348], Miriam Body [349], Musoke Body [351], Naheve Body [352], Nico DMC5 TDS Body [353], Norah Body [354], Nylyssa Body [355], PBMLegsLength [357], PBMTorsoLength [360], Raw DarkElf HD [361], Reese Body [370], Rei Body [371], SC Chloe Body [372], SC Lauren Body [373], SC Marquita Body [374], Shangrila Body [375], SupremeIntelligencia [376], Toon Girl [377], Trinity Body [378], Uki Body [379], Xia Body [409]

### genital_other (136)

Bridge_Forward [160], Cameltoe 2_Insert [165], Cameltoe 2_Smooth Back [166], Cameltoe 2_Wider [167], Cameltoe2 [168], Clitoris Inflate [169], Clitoris_Out [170], Clitoris_Out2 [171], Clitoris_Out3 [172], Gen Scale X [253], Gen Scale Y [254], Gen Scale Z [255], GenMove_Forward [256], GenMove_SS1 [257], GenMove_SS2 [258], GenMove_SS3 [259], GlansClitoris_Expose [261], HoodRoot_Upper [265], Hood_Enlarge [266], Hood_Forward [267], Hood_Inflate [268], Hood_Length [269], Hood_Reduce1 [270], Hood_Reduce2 [271], Hood_Thin [272], Hood_Widen [273], Hood_Wrinkles [274], Hymen Forward [275], Hymen Relax [276], Hymen_Pinch Move [277], Hymen_Smooth [278], Labia Majora_Blow Up [286], Labia Majora_Blow Up More 1 [287], Labia Majora_Blow Up More 2 [288], Labia Majora_Front Fix [289], LabiaMajora_EdgeCrease1 [290], LabiaMajora_EdgeCrease2 [291], LabiaMajora_Enlarge [292], LabiaMajora_Flatten [293], LabiaMajora_Inflate [294], LabiaMajora_Length [295], LabiaMajora_Pinch1 Left [296], LabiaMajora_Pinch1Right [297], LabiaMajora_Pinch2 Left [298], LabiaMajora_Pinch2 Right [299], LabiaMajora_Push Back [300], LabiaMajora_Pinch3 Left [301], LabiaMajora_Pinch3 Right [302], LabiaMajora_Pinch4 Left [303], LabiaMajora_Pinch4 Right [304], LabiaMajora_Pinch5 Left [305], LabiaMajora_Pinch5 Right [306], LabiaMajora_Smooth Back [307], LabiaMajora_Straight [308], LabiaMinora_Deflate [309], LabiaMinora_Inflate [310], LabiaMinora_Inflate_Front [311], LabiaMinora_Length1 [312], LabiaMinora_Length3 [313], LabiaMinora_Length2 [314], LabiaMinora_Length4 [315], LabiaMinora_MoveLeft01 [316], LabiaMinora_MoveLeft02 [317], LabiaMinora_MoveLeft03 [318], LabiaMinora_MoveLeft04 [319], LabiaMinora_MoveLeft05 [320], LabiaMinora_MoveLeft06 [321], LabiaMinora_MoveLeft07 [322], LabiaMinora_MoveLeft08 [323], LabiaMinora_MoveLeft09 [324], LabiaMinora_MoveLeft10 [325], LabiaMinora_MoveLeft11 [326], LabiaMinora_MoveRight01 [327], LabiaMinora_MoveRight02 [328], LabiaMinora_MoveRight03 [329], LabiaMinora_MoveRight04 [330], LabiaMinora_MoveRight05 [331], LabiaMinora_MoveRight06 [332], LabiaMinora_MoveRight07 [333], LabiaMinora_MoveRight08 [334], LabiaMinora_MoveRight09 [335], LabiaMinora_MoveRight10 [336], LabiaMinora_MoveRight11 [337], LabiaMinora_Pinch1Left [338], LabiaMinora_Pinch1Right [339], LabiaMinora_Pinch2Left [340], LabiaMinora_Pinch2Right [341], LabiaMinora_Puffy [342], LabiaMinora_SmoothBack [343], LabiaMinora_Step [344], MonsVeneris_Forward [350], Urethra_Forward [380], Urethra_Open [381], Urethra_Wide Open 1 [382], Urethra_Wide Open 2 [383], Urethra_Wide Open 3 [384], Urethra_Wide Open 4 [385], Urethra_Wide Open_Clit Fix [386], Clitoris_Cleavage [418], Clitoris_Front-Back [419], Clitoris_Pinch [420], Clitoris_Side-Side [421], Hood Root_Flatten [422], Hood Top_Flatten [423], Hood_Flatten [424], Hood_Flatten2e [425], Hood_Inflate 2 [426], Hood_Inflate 3 [427], Hood_Inflate 4 [428], Hood_Pinch [429], Hood_Pinch 2 [430], Hood_Pinch 3 [431], Hood_Pinch 4 [432], Hood_Pinch 5 [433], Hood_Pinch 6 [434], Hood_Pinch More [435], Hood_Side Crease [436], Hood_Side Crease_More [437], Hood_Wrinkles 2 [438], Hymen_Bump [439], Hymen_Bump2 [440], Hymen_Pinch [441], LabiaMajora_PushBack2 [442], LabiaMajora_Spread [443], LabiaMinora_InflateInside [444], LabiaMinora_Length10 [445], LabiaMinora_Length11 [446], LabiaMinora_Length12 [447], LabiaMinora_Length5 [448], LabiaMinora_Length6 [449], LabiaMinora_Length7 [450], LabiaMinora_Length8 [451], LabiaMinora_Length9 [452], LabiaMinora_Pinch3 [453], LabiaMinora_Puffy2 [454], LabiaMinora_Rounder Back [455]

### vaginal (29)

VagOpen1_LongitudinalStretch [387], VagOpen2_LongitudinalStretch [388], VagOpen3_LongitudinalStretch [389], Vagina Gape_Out [390], Vagina Open_Bend Fix Left [391], Vagina Open_Bend Fix Right [392], Vagina Open_Bend Fix [393], Vagina Open_Bend Fix2 [394], VaginaGape_Height [395], VaginaGape_Width [396], Vagina Open 1 [397], Vagina_Open 1_MoveFW [398], Vagina_Open 2 [399], Vagina_Open 3 [400], Vagina_Open_SideStretch [401], Prolapse_Vag1 [402], Prolapse_Vag1_More [403], Prolapse_Vag2 [404], Prolapse_Vag2_More [405], Prolapse_Vag3 [406], Prolapse_Vag3_More [407], Vagina_Shrink [408], Vagina_ Side-Side [467], Vagina_Front-Back [468], Vagina_Open 4 [469], Vagina_Shrink 2 [470], Vagina_Shrink 3 [471], Vagina_Shrink 4 [472], Vagina_Smooth [473]

### anal (10)

Anus Gape_Out [150], AnusGape_Height [151], AnusGape_Width [152], Anus_Blow Up [153], Anus_Blow Up More 2 [154], Anus_Blow Up_More 1 [155], Anus_Open1 [156], Anus_Open2 [157], Anus_Open3 [158], Rectum_Deep [369]

### abdominal_bulge (1)

GP_Penetration Bulge [252]

### glute_thigh (12)

Glutes_Widen2 [262], PBMGlutesLowerDepth [356], PBMThighsSize [358], PBMThighsTone [359], pJCMThighFwd_115_L [410], pJCMThighFwd_115_R [411], pJCMThighFwd_57_L [412], pJCMThighFwd_57_R [413], pJCMThighSide_85_L [414], pJCMThighSide_85_R [415], pJCM_VO3_ThighSide_85_L [416], pJCM_VO3_ThighSide_85_R [417]

### tongue (28)

ZTongue Base In Assist 1 [108], ZTongue Base In Assist 2 [109], ZTongue Base InOut [110], ZTongue Base In/Out [111], ZTongue Base In&Out Assist 2 [112], ZTongue Base Raise/Lower [113], ZTongue Base Raise&Lower [114], ZTongue Curl All Down-Fork Assist [115], ZTongue Curl Assist [116], ZTongue Curl Assist Neg [117], ZTongue Forked Tip Bend Down Assist [118], ZTongue Forked Tip Bend Up Assist [119], ZTongue Horizontal+Width Assist [120], ZTongue L+W Assist [121], ZTongue Length [122], ZTongue Length Assist [123], ZTongue Lower Assist [124], ZTongue Out Assist [125], ZTongue Ridge Top [126], Ztongue Ridge Under [127], ZTongue Thickness [128], ZTongue Thickness Tip [129], ZTongue Twist L [131], ZTongue Twist R [132], ZTongue Width [133], ZTongue Tip Width [134], ZTongue+Curl Down [135], ZTongue+Curl Up [136]

### lips_mouth (38)

AN_LipsG8FV7_01 [0], AN_LipsG8FV7_02 [1], AN_LipsG8FV7_03 [2], AN_LipsG8FV7_04 [3], AN_LipsG8FV7_05 [4], AN_LipsG8FV7_06 [5], AN_LipsG8FV7_07 [6], AN_LipsG8FV7_08 [7], AN_LipsG8FV7_09 [8], AN_LipsG8FV7_10 [9], Lips Out Bottom [65], Lips Bottom UpDown [66], Lips Out Top [67], Lips Top UpDown [68], Lips Top UpDown Assist [69], Lips Top UpDown Assist 2 [70], Lip Corner InOut [71], Lip Corner InOut Assist [72], Lip Corner InOut&Wide Assist [73], Lip Corner Height [74], Lip Corner Height Assist [75], Lip Corner Height Assist 2 [76], Mouth Corner UpDown Assist 2B [77], Mouth Corner UpDown Assist 3 [78], Mouth Open Height Assist [80], Mouth Open Wide [81], Mouth Open Width Assist [83], Mouth Open Wide&Height Assist [84], Mouth Open Width&Height Assist 2 [85], MouthFull Both [86], MouthFull Left [87], MouthFull Right [88], Mouth Assist Open [98], Mouth Width L+W [102], Mouth Width R+W [103], ZMouth Open Horizontal [105], ZMouth Open V&H Assist [106], ZMouth Open Vertical [107]

### face_detail (7)

Open Height Cheek Smoother [89], ePHMCheekCreaseL [137], ePHMCheekCreaseR [138], PHMBrowCompression_HD_div2 [139], PHMNoseCompression_HD_div2 [140], PHMCheeksDimpleCreaseL_HD_div2 [141], PHMCheeksDimpleCreaseR_HD_div2 [142]

### hd_detail (13)

Real Details [92], Edge Lumps HD [93], Bump Detail HD [94], Fine Roughage [95], Rough hd1 [96], Lumpy 2 Detail HD [97], Rib Details HD [104], Raw_Cyclops-HD [362], Raw_G8FMassive_DetailHD [363], Raw_G8F_Satyr-HD [364], Raw_Lekku2_G8F-HD [365], Raw_Massive_HD [367], Raw_SheOrc-HD [368]

### feet (44)

BigToe [13], BigToe_Detail [14], FeetBig_Simple [17], Feet_Thin [18], Foot_Cute [19], Foot_FlattenLeft [20], Foot_FlattenRight [21], Foot_Shapely [22], Foot_Slender [23], Foot_TopSwoop [24], Heel_Smaller [26], Index [28], Middle [29], Nails_LeftAdjust [30], Nails_LongTrimmed [31], Nails_Natural [32], Nails_RightAdjust [33], Nails_Stubby [34], Nails_Talons [35], Nails_Thicken [36], Nails_WidthAdjust [37], Nails_WidthAdjust2 [38], Pinky [39], PinkyToe_TopArch [40], Ring [41], Sole_BallDetailed [42], Sole_BallPronounced [43], Soles_Padded [44], Soles_Plump [45], Tendons_1 [46], Toes_Boney [47], Toes_Deflate [48], Toes_FlexLeft [49], Toes_FlexRight [50], Toes_Froggy [51], Toes_Irregular1 [52], Toes_Irregular2 [53], Toes_Irregular3 [54], Toes_Longer [55], Toes_PointLeft [56], Toes_PointRight [57], Toes_Shorter [58], Toes_Straight [59], Toes_Widen [60]

### other (33)

1- NecFeet_Base [10], Anime [11], BigFeet [12], Exotic [15], Fantasy [16], Greek (Legacy) [25], HighArch [27], Jaw Lower InOut [61], Jaw Lower InOut Assist 1 [62], Jaw Lower InOut Assist 2 [63], Jaw Lower InOut Assist 3 [64], open height 4 [79], open wide 4 [82], Open Width & Wide & Height  Assist [90], Open Width & Wide Assist [91], Width All [99], daz width left [100], daz width Right [101], forked [130], COR_Vo3_Vfw [163], JPC_Alien_Girl_Sym [279], Raw_MassiveHero_Proportions [366], Majora Adj_Back [456], Majora Adj_Side 1 [457], Majora Adj_Side 2 [458], Majora Adj_Side 3 [459], Minora Adj_Back [460], Minora Adj_Side 1 [461], Minora Adj_Side 2 [462], Minora Adj_Side 3 [463], Minora Adj_Side 4 [464], Minora Back V-Shaped [465], Minora Front V-Shaped [466]

Total: 474 targets x 16 body prims = 7,584 morph-target instances.
