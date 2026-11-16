# Full-bones / skin / texture audit — 2026-11-04

Audit only. NO Blender, NO rendering, NO pushes, NO file moves. Private only.

## Rule audited against (Jay's hard requirement)

ALL models need their ORIGINAL full bones and skinned and textured meshes from the original files. No reduced substitutes presented as original:
1. **FULL BONES** — the original's complete bone set, never a reduced skeleton substituted, never bones dropped to simplify.
2. **SKINNED** — full skin weights from the original: every mesh weighted to the original rig, including feet/toes/hands/face where the original weights them. Parsed from the GLB BIN chunk (JOINTS_0/WEIGHTS_0 accessors): vertices with all-zero weights counted, vertices/meshes with no JOINTS attribute flagged RIGID/UNWEIGHTED.
3. **TEXTURED MESHES** — every mesh textured from the original's images at full size: no clay/untextured exports, no flat-colour substitutes where the original has an image, no dropped images to shrink a file.

### How verdicts were decided
- **PASS** = all three axes proven (deform rig exact; every staged character mesh weighted with 0 zero-weight verts, or no rig in the original; every original diffuse/base-colour image present per mesh).
- **FAULT** = at least one proven loss: deform-rig reduction, a missing second/control rig under Jay's literal full-bone rule, a missing mesh, a named diffuse drop, or a clay/0-image export.
- **UNVERIFIED** = the original figures are not recoverable from the cited reports without Blender, so equality cannot be proven. This is **not** a pass, and no count was guessed.
- **Exclusions (not faults):** Blender 'Render Result', environment HDRs, rig-widget (WGT-/cs_*) objects, original hide_render meshes (Pond Penis/Bulge), plain-colour or untextured-in-source materials, SSS maps that glTF has no slot for, and +1 root bones added on export.
- **RIGID/UNWEIGHTED flag:** a mesh with no JOINTS attribute (bone-parented) is flagged, not passed. It is a FAULT only if the original weighted that mesh; where the original's per-mesh skinning is unverified, it is listed as a flag, not a proven loss.
- **SIZE-REDUCTION flag (separate from a missing-image FAULT):** GLB JSON does not record image pixel size reliably, so size is recorded from the cited export reports only: Conduit 1024 px, Melanie 512 px, Kasumi 512 px, Chun-li 1024 px, Qhala phone 2048 px (original 4096 px), HTST rock maps 4K -> 1K. Spooki fixed was exported at original size (no downscale).
- **Meshopt warning:** GLBs using EXT_meshopt_compression cannot be weight-decoded by a plain BIN parser. For those files JOINTS_0 presence is reported, but weight counts are marked UNREADABLE — never guessed, and no zero-weight number from a meshopt file is quoted as fact in this report. Kiriko meshopt is judged on its full-textured twin (same content profile per audit.json).

## Counts

| Set | PASS | FAULT | UNVERIFIED | Total |
|---|---:|---:|---:|---:|
| 31 audit rows | 14 | 13 | 4 | 31 |
| 6 Western Heart rows | 0 | 4 | 2 | 6 |
| **All rows** | **14** | **17** | **6** | **37** |

Pond appears in both sets (same shipped file), so 37 rows = 36 distinct models. Kiriko appears twice in the 31 (meshopt + full-textured files of one model). Fixed-staged checks below are extra and are not counted in the 37.

## Per-model table

| Model | Original bones | Staged bones | Bones | Skin (verts skinned / total, zero-weight) | Texture (original -> staged images) | Overall |
|---|---|---|---|---|---|---|
| Adri (favorite) | 727 (Adri Rig) + 89 (Hair 1 Rig) + 57 (Hair 2 Rig) = 873 total, working-copy inspect | Adri Rig 727 | FAULT | 22852/22852, zero-weight 0, rigid 0 | UNVERIFIED (LARGE-LOAD 355 MB; no image list in cited inspect) -> staged 20 | **FAULT** |
| Kiriko original meshopt (favorite) | 246 (Kiriko) + 624 (Kiriko_RIGIFY) = 870 total | Kiriko 246 | FAULT | 184/259879 readable, weights UNREADABLE (meshopt) | 74 original images vs 14 staged -> staged 14 | **FAULT** |
| Kiriko original full textured | 246 (Kiriko) + 624 (Kiriko_RIGIFY) = 870 total | Kiriko 246 | FAULT | 259879/259879, zero-weight 0, rigid 0 | 74 original images vs 14 staged -> staged 14 | **FAULT** |
| Qhala complete (favorite) | 1463 (qhala_rig) + 774 (cobra_girl_metarig) = 2237 total | qhala_rig 1463, cobra_girl_metarig 774 | PASS | 33354/33354, zero-weight 0, rigid 0 | 14 original (13 character + chinese_garden_4k.hdr env) vs 10 staged -> staged 10 | **FAULT** |
| Daldri (favorite) | 1046 (Daldri Rig) + 174 (metarig) = 1220 total | Daldri Rig 1047 | FAULT (secondary rig) | 64640/66577, zero-weight 0, rigid 1937 | 31 with data (+ Render Result) vs 13 staged -> staged 13 | **FAULT** |
| Astra | 1099 (Armature_Astra) + 15 (Carbine S0) + 299 (metarig) = 1413 total | Armature_Astra 1099 | FAULT (secondary rigs) | 46376/46376, zero-weight 0, rigid 0 | 45 original vs 1 staged ('Image') -> staged 1 | **FAULT** |
| Rahkasa | 975 (RahkasaRIG) + 133 (RahkasaRIG_Deform) = 1108 total; staged 975 + 134 (+1 root, not a loss) | RahkasaRIG 975, RahkasaRIG_Deform 134 | PASS | 46620/46620, zero-weight 0, rigid 0 | 7 data images (+ Render Result, not a texture) vs 7 staged -> staged 7 | **PASS** |
| Milking machine v1.03 | 37 vs staged 38 (+1, not a loss) | Armature 38 | PASS | 288114/306428, zero-weight 0, rigid 18314 | 13 original (incl. studio HDR, not a part texture) vs 7 staged -> staged 7 | **FAULT** |
| Conduit (favorite) | 663 (Rig) + 18 (conduit upper kit) + 7 (hair) + 535 (Genesis 8 Female.001) = 1223 total; staged lacks Genesis 535 | hair 7, conduit upper kit 18, Rig 663 | FAULT (secondary rig) | 255583/256425, zero-weight 0, rigid 842 | 116/119 source images loaded vs 44 staged (exact missing names not in exports.json) -> staged 44 | **FAULT** |
| Melanie Hazelton (favorite) | 436 (LBF RIG) + 39 (AFRO) + 4 (BIG PONYTAIL) + 4 (BRAIDS) + 8 (SIDE BANGS) = 491 total; all present in GLB | MEL BIG PONYTAIL RIG 4, MEL HAIR BRAIDS RIG 4, MEL HAIR SIDE BANGS RIG 8, LBF RIG 436, MEL AFRO RIG 39 | PASS | 711448/738754, zero-weight 0, rigid 27306 | 105 packed images (exports.json) vs 64 staged; 18 image links genuinely missing in the source itself (never packed) -> staged 64 | **UNVERIFIED** |
| Kasumi (favorite) | 875 (Kasumi_rig) exact | Kasumi_rig 875 | PASS | 468343/474627, zero-weight 0, rigid 6284 | 154 source images loaded vs 110 staged (exact missing names not in exports.json) -> staged 110 | **UNVERIFIED** |
| Chun-li Summer (favorite) | 669 (Rig, source) + 14 (Chun-Li_Hair) = 683; staged Rig 670 (+1) + Hair 14 | Chun-Li_Hair 14, Rig 670 | PASS | 205937/207785, zero-weight 0, rigid 1848 | 77 resized texture files vs 26 staged (exact missing names not in exports.json) -> staged 26 | **UNVERIFIED** |
| Jessy 2.0 (favorite) | 525 (Rig.BloodySussy) + 104 (Rig.Base.BloodySussy) = 629; staged 526 (+1) + 104 | Rig.BloodySussy 526, Rig.Base.BloodySussy 104 | PASS | 21689/21689, zero-weight 0, rigid 0 | 10 original vs 7 staged (difference = 'Render Result' + 2 normal maps, see faults note) -> staged 7 | **PASS** |
| Lae'zel female (clay) | 418 (BG3 Female Rig) in GLB; original rig list UNVERIFIED (LARGE-LOAD 675 MB) | BG3 Female Rig 418 | UNVERIFIED | 27997/27997, zero-weight 0, rigid 0 | UNVERIFIED count (LARGE-LOAD); staged 0 images -> staged 0 | **FAULT** |
| GoldenThumbs | 706 (rig) + 159 (metarig) = 865 total; staged only rig 706 | rig 706 | FAULT (secondary rig) | 1306/1310, zero-weight 0, rigid 4 | 0 = 0 (original has no material images, only 'Render Result') -> staged 0 | **FAULT** |
| Studio Female | 706 (rig) + 159 (metarig) = 865 total; staged only rig 706 | rig 706 | FAULT (secondary rig) | 46692/46692, zero-weight 0, rigid 0 | 0 = 0 (original has no material images, only 'Render Result') -> staged 0 | **FAULT** |
| Build-A-Bod Female | 174 (armature) exact | armature 174 | PASS | 23890/23890, zero-weight 0, rigid 0 | 0 = 0 (original: no materials, no images) -> staged 0 | **PASS** |
| Wolf womens | 0 rigs in the Sketchfab source GLB (24 meshes, 8 images, 0 skins) | — | N/A (original unrigged) | 0/37326, zero-weight 0, rigid 37326 | 8 = 8 -> staged 8 | **PASS** |
| Wolf werewolf | 0 rigs in original (24 separate meshes, no rig); staged ADDS a 707-joint 'rig' — an addition, not a reduction, so not a FAULT | rig 707 | PASS (rig added, none lost) | 37073/37073, zero-weight 0, rigid 0 | 8 = 8 -> staged 8 | **PASS** |
| Spooki | 284 (Armature) exact | Armature 284 | PASS | 33136/33296, zero-weight 0, rigid 160 | 35 original vs 1 staged ('Image', shared as metallicRoughnessTexture only) -> staged 1 | **FAULT** |
| YeahGal | 74 (Rig) exact | Rig 74 | PASS | 29247/29247, zero-weight 0, rigid 0 | 0 = 0 (original has no material images; only 'interior.exr' env + 'Render Result') -> staged 0 | **PASS** |
| YeahBoy (existing male, keep only) | 74 (Rig) exact | Rig 74 | PASS | 29426/29426, zero-weight 0, rigid 0 | 0 = 0 (original has no material images) -> staged 0 | **PASS** |
| HTST variant2 | 2 (Condom Packaged) + 7 (String) + 53 (Gag Rig) + 9 (DildoK2Rig) all present; GLB additionally has DildoK2Rig.001/.002 (5 each, foreign additions, not losses) | Condom Packaged Armature 2, Condom Packaged String Armature 7, DildoK2Rig 9, DildoK2Rig.002 5, Gag Rig 53, DildoK2Rig.001 5 | PASS | 16779/59886, zero-weight 0, rigid 43107 | 12 original vs 10 staged (difference = 'Render Result' + rock maps downscaled, see note) -> staged 10 | **PASS** |
| OWTBP | 0 skins in either file | — | N/A (no rig in either) | 0/29687, zero-weight 0, rigid 29687 | 14 = 14 -> staged 14 | **PASS** |
| Speculum | 0 rigs in either file | — | N/A (no rig in either) | 0/4878, zero-weight 0, rigid 4878 | 0 = 0 (original's only image is 'Render Result') -> staged 0 | **PASS** |
| Fusta | 3 (Fusta_rig) exact | Fusta_rig 3 | PASS | 3335/3335, zero-weight 0, rigid 0 | 0 = 0 -> staged 0 | **PASS** |
| Cum Geometry v3 | 0 rigs in either file | — | N/A (no rig in either) | 0/159, zero-weight 0, rigid 159 | 1 = 1 ('check_rim_dark.jpg' on the textured material; 'Materiais.001' untextured in both) -> staged 1 | **PASS** |
| CandyShop candycorn | 0 rigs in either file | — | N/A (no rig in either) | 0/132, zero-weight 0, rigid 132 | 0 = 0 (original's only image is 'Render Result') -> staged 0 | **PASS** |
| Town square lot (environment) | NO ORIGINAL FOUND (audit.json: no external original identified) | — | UNVERIFIED | 0/2040, zero-weight 0, rigid 2040 | NO ORIGINAL FOUND -> staged 0 | **UNVERIFIED** |
| AnalHook (prop) | 3 (AnalHook_Armature) exact | AnalHook_Armature 3 | PASS | 442/442, zero-weight 0, rigid 0 | 0 = 0 (original images are 'noon.exr' env + 'Render Result' only) -> staged 0 | **PASS** |
| Pond | 224 (tsuyu rig, Western Heart intake original) vs shipped 52 (WH_Skeleton Mixamo-style) | — | FAULT | no GLB parsed | Intake original packed images incl. Tsuyu_skin, skin_face, suit_Base_color, suit_Roughness, boots_Base_color, boots_Roughness, hair, eyes, googles_mask, outfit vs shipped 5 (eyes/hair/googles_mask/outfit untextured in shipped) -> staged 0 | **FAULT** |
| WH Pond | 224 (tsuyu rig, intake original) vs WH file 52 (WH_Skeleton) | WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52, WH_Skeleton 52 | FAULT | 1284/295975 readable, weights UNREADABLE (meshopt) | Intake packed set (see Pond row) vs 5 in WH file; eyes/hair/googles_mask/outfit untextured -> staged 5 | **FAULT** |
| WH Ryusan | 73 (rig73 re-rig, incl. LeftBreast/RightBreast) — WH baseline; pre-WH source rig unverified (no intake blend on disk) | rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73 | PASS (WH baseline) | 0/219951 readable, weights UNREADABLE (meshopt) | 0 staged vs any textured source (WH audit: fix lane baking intake textures, refresh pending) -> staged 0 | **FAULT** |
| WH Tobi | 73 (rig73 re-rig) — WH baseline; pre-WH source rig unverified | rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73, rig 73 | PASS (WH baseline) | 0/266980 readable, weights UNREADABLE (meshopt) | 6 staged; materials 'Eyes', 'Eyeshadow', 'Hair', 'Body' (ears) have NO image in the GLB -> staged 6 | **FAULT** |
| WH Menajerii | 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified | WH_Skeleton 52 | PASS (WH baseline) | 230694/230694, zero-weight 0, rigid 0 | 0 staged (65 materials, none textured) -> staged 0 | **FAULT** |
| WH Megami | 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified | WH_Skeleton 52 | PASS (WH baseline) | 46359/200215 readable, weights UNREADABLE (meshopt) | 65 staged; owner flag: clothing textures incomplete in source (WH fix lane, refresh pending) — exact missing names unverified -> staged 65 | **UNVERIFIED** |
| WH Chatur | 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified | WH_Skeleton 52 | PASS (WH baseline) | 0/176555 readable, weights UNREADABLE (meshopt) | 5 staged, all 3 materials textured (Rahkasa_Body/Head/Eyes BaseColor+Emission) -> staged 5 | **UNVERIFIED** |

## Per-model fault lists (exact names)

### Adri (favorite) — FAULT
- Bones: FAULT — original: 727 (Adri Rig) + 89 (Hair 1 Rig) + 57 (Hair 2 Rig) = 873 total, working-copy inspect
- Skin: PASS (present mesh only)
- Texture: UNVERIFIED — UNVERIFIED (LARGE-LOAD 355 MB; no image list in cited inspect)
- Staged image names: Noise, Blue Torso Bump, Blue Torso Diffuse, Bimbofication_Face_B, Adria Head rgb fixed2, Bimbofication_Face_D, Mouth_R_2, Mouth_D_2, MicroDetail_Main, Blue Legs Diffuse, Blue Face Bump, Blue Face Diffuse, Blue Arms Bump, Blue Arms Diffuse, G8Eyes Bump, G8Eyes02, Blue Legs Bump, GoldenPalace_WetMap, GoldenPalace_Specularity, GoldenPalace_Translucency
- Original file: browser_downloads/sess-3768164200/Adrii_v5.2.rar (339,853,206 B) + extracted real-model-demo-v2/_adri/Adrii_v5.2.blend (355,696,902 B) — LARGE-LOAD, not opened; comparison basis is bare-base-work/adri/adri_bare.blend inspect (deformation-work/adri_inspect.json)
- Source of original figures: adri_inspect: bare-base-work/adri/adri_bare.blend inspect (deformation-work/adri_inspect.json); raw original real-model-demo-v2/_adri/Adrii_v5.2.blend (355,696,902 B, LARGE-LOAD, not opened)
- FAULT/NOTE: Missing meshes: Hair 1 (63,720 verts), Hair 2 (86,237 verts), Dress, Top, Bottom, Pantie — staged GLB has only 'Adri Mesh' (22,852 verts).
- FAULT/NOTE: Missing rigs: Hair 1 Rig 89 bones, Hair 2 Rig 57 bones — staged GLB has only Adri Rig 727.

### Kiriko original meshopt (favorite) — FAULT
- Bones: FAULT — original: 246 (Kiriko) + 624 (Kiriko_RIGIFY) = 870 total
- Skin: UNREADABLE (meshopt)
- Texture: FAULT — 74 original images vs 14 staged
- Staged image names: eyelashes_D, hair_N, hair_D, base_N, base_D, hairA_RGBA, hairB_RGBA, body_D, face_D, mouth_D, legs_D, arms_D, eyes_N, eyes_D
- Original file: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected)
- Source of original figures: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected per audit.json); confirmed by all-done-100-work/diffeo-wiggle/kiriko_inspect.json (armatures 246+624, images 74, materials 32, actions []) and physics-rugged-work/kiriko_inspect.json
- FAULT/NOTE: Missing second rig: Kiriko_RIGIFY 624 bones not in GLB (only Genesis rig 246).
- FAULT/NOTE: Missing meshes: 'Mask' (1,017 verts, no armature modifier in the original inspect — rigid accessory) and 'PS Panty Mesh' (596 verts, ARMATURE SkinBinding; 268 shapekeys per audit.json).
- FAULT/NOTE: Missing texture: EyeMoisture-4 material has no texture; original used 'Kiriko_Eyes_B'.
- FAULT/NOTE: Image count drop 74 -> 14; tattoo/overlay/HDR variants from the original are not in the GLB (exact variant names not in any cited inspect JSON — UNVERIFIED-BY-THIS-AUDIT, not guessed).
- FAULT/NOTE: Weights unreadable by plain BIN parse (EXT_meshopt_compression); use the full-textured twin for weight evidence (0 zero-weight verts).

### Kiriko original full textured — FAULT
- Bones: FAULT — original: 246 (Kiriko) + 624 (Kiriko_RIGIFY) = 870 total
- Skin: PASS (present meshes)
- Texture: FAULT — 74 original images vs 14 staged
- Staged image names: eyelashes_D, hair_N, hair_D, base_N, base_D, hairA_RGBA, hairB_RGBA, body_D, face_D, mouth_D, legs_D, arms_D, eyes_N, eyes_D
- Original file: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected)
- Source of original figures: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B); confirmed by all-done-100-work/diffeo-wiggle/kiriko_inspect.json (armatures 246+624, images 74, materials 32, actions []) and physics-rugged-work/kiriko_inspect.json
- FAULT/NOTE: Missing second rig: Kiriko_RIGIFY 624 bones not in GLB (only Genesis rig 246).
- FAULT/NOTE: Missing meshes: 'Mask' (1,017 verts, no armature modifier in the original inspect — rigid accessory) and 'PS Panty Mesh' (596 verts, ARMATURE SkinBinding in the original).
- FAULT/NOTE: Missing texture: EyeMoisture-4 material has no texture; original used 'Kiriko_Eyes_B'.
- FAULT/NOTE: Image count drop 74 -> 14 (exact variant names UNVERIFIED-BY-THIS-AUDIT).

### Qhala complete (favorite) — FAULT
- Bones: PASS — original: 1463 (qhala_rig) + 774 (cobra_girl_metarig) = 2237 total
- Skin: PASS
- Texture: FAULT — 14 original (13 character + chinese_garden_4k.hdr env) vs 10 staged
- Staged image names: body_glow_trim_only, body_Normal, body_BaseColor, nails_BaseColor, head_glow_trim_only, head_Normal, head_BaseColor, mouth_Glow, mouth_Normal, mouth_BaseColor
- Original file: browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend (117,072,476 B); original inventory qhala-complete-100/inventory_original.json (Blender inspect of the original, not re-opened here)
- Source of original figures: qhala-complete-100/inventory_original.json (Blender inspect of Qhala_Upgrade_Version_1.1 blend, 117,072,476 B)
- FAULT/NOTE: Missing diffuse/glow images: 'body_glow.png', 'head_glow.png', 'head_eyemask.png' — GLB keeps only the *_glowTrim variants.
- FAULT/NOTE: SIZE-REDUCTION flag: original textures 4096x4096 (inventory_original.json); phone GLB at 2048 px (per task brief). Separate from the missing-image FAULT.

### Daldri (favorite) — FAULT
- Bones: FAULT (secondary rig) — original: 1046 (Daldri Rig) + 174 (metarig) = 1220 total
- Skin: FLAG (rigid teeth/gums)
- Rigid (no JOINTS) meshes in staged GLB: Torus, Torus.001 (1937 verts)
- Texture: FAULT — 31 with data (+ Render Result) vs 13 staged
- Staged image names: skindeets_normal.png, skindeets_normal.png, Hair_Test, Hair_Test_Norm, Hair_Test, Daldri Body, Daldri Body Roughness, Daldri Makeup, bump_reticular_05k, fabric-70-black_diffuse, fabric-70_roughness, Hyouga socks, skindeets_normal
- Original file: browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend (108,735,384 B, SHA-256 296a75db… per daldri-work/daldri-report.md); original inspect daldri-work/inspect.json
- Source of original figures: daldri-work/inspect.json (Blender inspect of Daldri_Final_2.02.blend, 108,735,384 B)
- FAULT/NOTE: Missing second rig: metarig 174 bones not in GLB (main rig 1047 vs 1046, +1 root, not a loss).
- FAULT/NOTE: Wrong face texture: material 'Daldri Face.002' samples 'Daldri Makeup'; original diffuse 'Daldri Face.002' (2048) and 'Human Face.png.002' absent.
- FAULT/NOTE: Missing images: 'Daldri ears', 'Shimapan bottom', 'skindetail.png', 'T_F_MED_StreetFashionSummer' body maps, 'rope1.d.png', 'T_BlackMask.png', 'fabric-70_normal.jpg'; 'Daldri Skin.001' has a normal map but no base-colour texture.
- FAULT/NOTE: Rigid meshes: Torus + Torus.001 (teeth/gums, 594 verts) have no JOINTS/WEIGHTS — original teeth/gums skinning unverified, so flagged, not counted as a proven skin loss.

### Astra — FAULT
- Bones: FAULT (secondary rigs) — original: 1099 (Armature_Astra) + 15 (Carbine S0) + 299 (metarig) = 1413 total
- Skin: PASS (present meshes)
- Texture: FAULT — 45 original vs 1 staged ('Image')
- Staged image names: Image
- Original file: browser_downloads/sess-3768164200/browser-download-20261102T220554.597209273Z-5-foxxo7d_astra_gndIjvl.blend (13,839,497 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-3768164200/...foxxo7d_astra_gndIjvl.blend (13,839,497 B, Blender-inspected per audit.json)
- FAULT/NOTE: Missing rigs: 'Carbine S0' 15 bones and 'metarig' 299 bones not in GLB (main rig 1099 exact).
- FAULT/NOTE: Clay export: body materials 'Torso-4', 'Face-3', 'Legs-3', 'Arms-3', 'Genitalia-1' have NO texture; original body materials each carried 5 images (diffuse, bump, normal, specular, SSS).
- FAULT/NOTE: Missing meshes: 'Astra_Hair', 'Astra_Shoes', 'Astra_Shirt', 'Astra_Pants', 'Astra_Vest', 'Astra_Hood', 'Astra_Glove', 'Astra_Bracelet', 'Astra_Earrings', 'Astra_Equipment' (per audit.json; GLB has only merged body geometry + 20 carbine pieces).

### Rahkasa — PASS
- Bones: PASS — original: 975 (RahkasaRIG) + 133 (RahkasaRIG_Deform) = 1108 total; staged 975 + 134 (+1 root, not a loss)
- Skin: PASS
- Texture: PASS — 7 data images (+ Render Result, not a texture) vs 7 staged
- Staged image names: Rahkasa_Hair_BaseColor, Rahkasa_Hair_Normal, Rahkasa_Body_Emission, Rahkasa_Body_BaseColor, Rahkasa_Head_Emission, Rahkasa_Head_BaseColor, Rahkasa_Eyes_BaseColor
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T010712.710408734Z-8-Rahkasa.blend (11,017,893 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...Rahkasa.blend (11,017,893 B, Blender-inspected per audit.json). NOTE: WH Chatur file is a different, smaller file — figures NOT merged.
- No faults under this rule.

### Milking machine v1.03 — FAULT
- Bones: PASS — original: 37 vs staged 38 (+1, not a loss)
- Skin: FLAG (rigid tubes)
- Rigid (no JOINTS) meshes in staged GLB: BezierCurve, BezierCurve.001, BezierCurve.002, BezierCurve.003, BezierCurve.004, BezierCurve.005, Plane.002 (18314 verts)
- Texture: FAULT — 13 original (incl. studio HDR, not a part texture) vs 7 staged
- Staged image names: None_Normal_OpenGL, None_BaseColor, None_Metallic.png-None_Roughness.png, guage meter, iron brushed_normal, iron brushed_albedo, iron brushed_metallic-iron brushed_roughness
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRVjL.blend (37,834,254 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...milking_machine_-_v1.03_auMRVjL.blend (37,834,254 B, Blender-inspected per audit.json)
- FAULT/NOTE: Missing images: 'Handle' (used by original textured materials 'Grip Rubber' and 'White plastic', both untextured in GLB) and 'Wheel' (used by 'Material.001', untextured in GLB).
- FAULT/NOTE: Rigid meshes: BezierCurve tube meshes + Plane.002, 18,314 verts, no JOINTS/WEIGHTS — original tube skinning unverified, flagged only.

### Conduit (favorite) — FAULT
- Bones: FAULT (secondary rig) — original: 663 (Rig) + 18 (conduit upper kit) + 7 (hair) + 535 (Genesis 8 Female.001) = 1223 total; staged lacks Genesis 535
- Skin: FLAG (rigid accessories)
- Rigid (no JOINTS) meshes in staged GLB: conduit kit-1, left ear piercing-1, right ear piercing-1 (842 verts)
- Texture: UNVERIFIED (count drop) — 116/119 source images loaded vs 44 staged (exact missing names not in exports.json)
- Staged image names: Art_FlowSuit_03B, Art_FlowSuit_03T, conduit_base_body_emissiveTexture, conduit_base_body_specTexture, conduit_base_body_normalTexture, conduit_base_body_albedoTexture, conduit_base_body_glossTexture, conduit_base_hair_specTexture, conduit_base_hair_normalTexture, conduit_base_hair_albedoTexture, conduit_base_hair_glossTexture, conduit_base_kit_emissiveTexture, conduit_base_kit_specTexture, conduit_base_kit_normalTexture, conduit_base_kit_albedoTexture, conduit_base_kit_glossTexture, conduit_base_gear_emissiveTexture, conduit_base_gear_specTexture, conduit_base_gear_normalTexture, conduit_base_gear_albedoTexture, conduit_base_gear_glossTexture, SG_Torso_N, torso dfs, SG_Face_N, face dfs, G8FBaseMouthMapB_1005, G8FBaseMouthMapD_1005, SG_Legs_N, legs dfs, SG_Arms_N, arms dfs, G8FBaseEyesB_1007, eyes conduit, G8FBaseArmsMapS_1004, G8FBaseArmsMapB_1004, G8FBaseLegsMapS_1003, G8FBaseLegsMapB_1003, G8FBaseEyelashes_1006, BHarness_bump03, BHarness_tex03, BHarness_met03-BHarness_rough03, BHarness_bumpA03, BHarness_texA03, BHarness_metA03-BHarness_roughA03
- Original file: browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar (540,977,380 B) + extracted keep-working-100/extracted/conduit/Conduit Model.blend (635,180,277 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json (recovery export report)
- Source of original figures: failed-unverified-2026-11-03/exports/exports.json (recovery export report; extracted Conduit Model.blend 635,180,277 B LARGE-LOAD, not opened)
- FAULT/NOTE: Missing rig: 'Genesis 8 Female.001' 535 bones present in the source blend (exports.json armatures) but absent from the GLB. Body mesh is driven by 'Rig' 663 in the GLB, so this is a secondary/duplicate-rig loss, not a deform loss — labelled as such.
- FAULT/NOTE: SIZE-REDUCTION flag: source textures relinked and reduced to max 1024 px (exports.json).
- FAULT/NOTE: Rigid meshes: 'conduit kit-1' (766 verts), 'left ear piercing-1', 'right ear piercing-1' (38 verts each) — original accessory skinning unverified, flagged only.
- FAULT/NOTE: Texture count drop 116 -> 44: exact missing image names UNVERIFIED-BY-THIS-AUDIT (exports.json gives counts, not a per-material source image list). The 4 untextured GLB materials match the source (plain colour / no texture in source), so no diffuse drop is proven from them.

### Melanie Hazelton (favorite) — UNVERIFIED
- Bones: PASS — original: 436 (LBF RIG) + 39 (AFRO) + 4 (BIG PONYTAIL) + 4 (BRAIDS) + 8 (SIDE BANGS) = 491 total; all present in GLB
- Skin: FLAG (rigid accessories)
- Rigid (no JOINTS) meshes in staged GLB: 80FD5747496750.002, CGLO Coat G9, Cube.002, Cube.004, LOOD LASHES, Plane.002, Plane.015 (27306 verts)
- Texture: UNVERIFIED — 105 packed images (exports.json) vs 64 staged; 18 image links genuinely missing in the source itself (never packed)
- Staged image names: CGLO_Coat_Normal, CGLO_Coat_Basecolor02, CGLO_Coat_Metallic-CGLO_Coat_Roughness, CLOVER LOGOS, Used Metal_normal, Used Metal_metallic.jpg-Used Metal_roughness.jpg, HAIR_Curly_Short_A_MSKA, HAIR_Curly_Short_A_MSKA, HAIR_Afro_A_MSKA, HAIR_Afro_A_MSKA, HYBikiniPanV9, HYBikini3PanGr, HYBikini3PanTr, leopard pattern-HYBikini3PanTr, HYBikiniBraV9, HYBikini3BraGr, HYBikini3BraTr, leopard pattern-HYBikini3BraTr, LIGHTNING W CROWN N, LIGHTNING W CROWN x, FLAG PATCH_normal, FLAG PATCH, FACEEEE_Face_Normal, JUNORAW1, FACEEEE_Face_OcclusionRoughnessMetallic, LOODHEADTEX, LOODBODYTEX, LOODARMSTEX, LOODLEGSTEX, LOODNAILSTEX, G9GP_NormalMap, CGLO_Pants_Normal, CGLO_Pants_Basecolor01, CGLO_Pants_Metallic-CGLO_Pants_Roughness, CGLO_Pants_Opacity, CGLO_Pants_Roughness, Base_Tee_Normal, BADBRAINS LOGO, Base_Tee_Roughness, genesis9_eyes_sclera_02_nm, genesis9_eyes_iris_04, T_1050001_Hair_D-T_1050001_Hair_M, Leather032_2K_Normal, Leather032_2K_Color, Leather032_2K_Roughness, 3DStyle_CB_Top_Border_Stitches_B_NORM, 3DStyle_CB_Holder_B, LOOD SHOE LOGO2, Fabric_Emissive, Fabric_Normal, Fabric_BaseColor-Fabric_Alpha, Fabric_Metallic-Fabric_Roughness, 3DStyle_CB_Sole_Stries, 3DStyle_CB_Stitches_Top_Sole_White, 3DStyle_CB_Stitches_Top_Sole, BCHokerG9_BaseB, Base_Tee_Diffuse, DEATH GRIPS LOGO, SM_TShorts2_G1, SM_TShorts2_B301, SM_TShorts2_D301-SM_TShorts2_Op301, SM_JButton2_N, SM_JButton2_D, SM_JButton2_M-SM_JButton2_B
- Original file: browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend (355,661,664 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json
- Source of original figures: failed-unverified-2026-11-03/exports/exports.json (MEL_LBF_V2_P.blend 355,661,664 B LARGE-LOAD, not opened)
- FAULT/NOTE: Rigid meshes (flag only, original accessory skinning unverified): '80FD5747496750.002' glasses (2,107 verts), 'CGLO Coat G9' (8,432), 'Cube.002'/'Cube.004' braces (16,162), 'LOOD LASHES' (100), 'Plane.002', 'Plane.015' — 27,306 rigid verts total.
- FAULT/NOTE: SIZE-REDUCTION flag: packed textures scaled to 512 px and repacked (exports.json).
- FAULT/NOTE: UNVERIFIED, not a proven FAULT: 105 -> 64 image count drop cannot be mapped to exact missing diffuse names from exports.json; the 18 source-missing links (Nike Air UDIM maps, glasses scratch/noise, Africa necklace, Bad Brains tee maps — creator-machine paths, never packed) are source absences, not staged drops.

### Kasumi (favorite) — UNVERIFIED
- Bones: PASS — original: 875 (Kasumi_rig) exact
- Skin: FLAG (rigid accessories)
- Rigid (no JOINTS) meshes in staged GLB: 40_outfit katana a_0.1_16_16, Mesh14, Mesh20, Куб.002 (6284 verts)
- Texture: UNVERIFIED — 154 source images loaded vs 110 staged (exact missing names not in exports.json)
- Staged image names: DOA_Body_N, DOA_Torso_D6, DOA_Body_S, FWSANancyArms_1004, FWSANancyLegs_1003, o-l_nrm, o-l_basecontrast, o-l_spec, o-i_nrm, MPR_Muscle_Character_KASCOS008_katana_kidsnmh, MPR_Muscle_Character_KASCOS008_katana_kidsalbcontrast, MPR_Muscle_Character_KASCOS008_katana_kidsalb, eyelashes_upper, eyelashes_lower, face_nrm, face_basecontrast, eyeshadow, face_base, bbbracelet l base 01, bbbracelet r base 01, llf-cutie-braceletpink, MPR_Muscle_Character_MAICOS014_a01_kidsnmh, L_12edit, L_12sedit, fishnet4_tr, fishnet3_d-fishnet4_tr, L_19n, L_19edit, MPR_Muscle_Character_MAICOS014_c01_kidsnmh, L_16edit, nyaoaccessories_01t, bbearrings base 01, kas_pony_01_nrm, kas_pony_04_nrm, kas_pony_04_spe, kas_pony_03_nrm, kas_pony_02_nrm, kas_pony_02_spe, kas_pony_05_nrm, kas_pony_05_spe, kas_fronthair_nrm, kas_ponyribbon_nrm_N, kas_ponyribbon_basecontrast, kas_backhair_nrm, kas_hairbase_nrm, kas_hairbase_spe, kas_hair_nrm, kas_rib_nrm, kas_rib_base, kas_tail_nrm, kas_tail_spe, tessalingeriebranm, p3dhotworkbratr, 01_glamoroustessalingeriegarterpanties, 04_glamoroustessalingeriestockings, 0901-blouse-ribon-bump, 0901-blouse-ribon-01, 0901-blouse-ribon-01-0901-blouse-ribon-opacity1, black_l_shoes_base_color, 11Sweater_NormalDetail, 11Sweater_Detail, black_r_shoes_base_color, 0901-skirt-bump, 0901-skirt-012, grungeschoolgirl_01bikinitank_normal, grungeschoolgirl_bikinitanktr01, sexyshoet_black, sexyshoetyellow, sexyshoett_black, black_normal_opengl, black_base_color, black_r_normal_opengl, black_r_base_color, socouture01, All_bikini_nrm, 11pioneer_harness_back_n, bikini_nrm, bikini_base, bikini_base, o-a_nrm, o-a_base, o-b_nrm, o-b_base, sweetbratrans4, All_bikini_nrm, All_bikini_base, All_metal_base, xf_bs2__n, o-a_nrm, o-a_basecontrast, o-f_nrm, o-f_basecontrast, o-h_nrm, o-h_basecontrast, o-m_nrm, o-m_base, o-k_nrm, o-k_basecontrast, o-k_spec, o-g_nrm, o-j_nrm, o-e_nrm, o-b_spec, o-b_nrm, o-b_basecontrast, MPR_Muscle_Character_KASCOS008_a01_kidsnmh, MPR_Muscle_Character_KASCOS008_a01_kidsalb_contrast, o-h_base, MPR_Muscle_Character_KASCOS008_c01_kidsnmh, MPR_Muscle_Character_KASCOS008_b01_kidsalb
- Original file: browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend (350,636,704 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json
- Source of original figures: failed-unverified-2026-11-03/exports/exports.json (DOA_-_Kasumi.blend 350,636,704 B LARGE-LOAD, not opened)
- FAULT/NOTE: Rigid meshes (flag only): '40_outfit katana' (2,710 verts), 'Mesh14'/'Mesh20' costume meshes, 'Куб.002' — 6,284 rigid verts total; original accessory skinning unverified.
- FAULT/NOTE: SIZE-REDUCTION flag: packed textures scaled to 512 px and repacked (exports.json).
- FAULT/NOTE: UNVERIFIED, not a proven FAULT: 154 -> 110 count drop cannot be mapped to exact missing diffuse names from exports.json.

### Chun-li Summer (favorite) — UNVERIFIED
- Bones: PASS — original: 669 (Rig, source) + 14 (Chun-Li_Hair) = 683; staged Rig 670 (+1) + Hair 14
- Skin: FLAG (rigid earrings)
- Rigid (no JOINTS) meshes in staged GLB: Chun-Li S4_Earrings-1 (1848 verts)
- Texture: UNVERIFIED — 77 resized texture files vs 26 staged (exact missing names not in exports.json)
- Staged image names: cay_struct_bump, cay_stockings_trans, Chun-Li_Suit_Bake1_PBR_Roughness, Chun-Li_Suit_Bake1_PBR_Normal, Chun-Li_Suit_Bake1_PBR_Diffuse, Chun-Li_Suit_Bake1_PBR_Metalness-Chun-Li_Suit_Bake1_PBR_Roughness, esf004_000_02_Hair_ATOS_R.png, Chun-Li_Hair_Bake1_PBR_D-esf004_000_02_Hair_ATOS_R_png, Chun-Li_Hair_Bake1_PBR_Metalness-esf004_000_02_Hair_ATOS_R_png, Chun-Li_Hair_Bake1_PBR_Diffuse, Chun_LiG8_Torso_D0, Chun_LiG8_Head_D, G8F_Mouth_DPS_B, Chun_LiG8_Mouth_D, Chun_LiG8_Legs_D, Chun_LiG8_Arms_D, Chun_LiG8_Eyes_B, Chun_LiG8_Eyes_D0, Chun_LiG8_Arms_R, Chun-Li_Nails_B, Chun_LiG8_Legs_R, Chun-Li_Nails_B00, Chun-Li_Lash_Bake1_PBR_Roughness, Chun-Li_Lash_Bake1_PBR_Normal, Chun-Li_Lash_Bake1_PBR_D-Chun-Li_Lash_Bake1_PBR_Alpha, Chun-Li_Lash_Bake1_PBR_Metalness-Chun-Li_Lash_Bake1_PBR_Roughness
- Original file: browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar (482,206,622 B) + extracted keep-working-100/extracted/chunli-summer/Chunli Summer .blend (363,405,392 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json
- Source of original figures: failed-unverified-2026-11-03/exports/exports.json (Chunli Summer .blend 363,405,392 B LARGE-LOAD, not opened)
- FAULT/NOTE: Rigid mesh (flag only): 'Chun-Li S4_Earrings-1' (1,848 verts); original earring skinning unverified.
- FAULT/NOTE: SIZE-REDUCTION flag: source textures resized to max 1024 px (exports.json).
- FAULT/NOTE: UNVERIFIED, not a proven FAULT: 77 -> 26 count drop cannot be mapped to exact missing diffuse names from exports.json.

### Jessy 2.0 (favorite) — PASS
- Bones: PASS — original: 525 (Rig.BloodySussy) + 104 (Rig.Base.BloodySussy) = 629; staged 526 (+1) + 104
- Skin: PASS
- Texture: PASS — 10 original vs 7 staged (difference = 'Render Result' + 2 normal maps, see faults note)
- Staged image names: JessyHair, dfdf6c501361c77a39e0262fc11d0076, Jessy.Skin, Condensation_Roughness_Mix, Clothes.Tex, fabric-seamless-texture-normal-map-d-texturing-programms-can-be, jessy_eye4
- Original file: browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend (27,588,506 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-3768164200/...Jessy_v2.blend (27,588,506 B, Blender-inspected per audit.json)
- FAULT/NOTE: NOT counted as FAULTs: missing 'CondensationNormal.jpg' and 'seamless-human-skin-normal-map_550v550.jpg' are NORMAL maps, not diffuse/base-colour drops (GLB keeps a combined 'Condensation_Roughness_Mix' and the fabric normal map); 'Teeth'/'Oscuro' untextured in both. No diffuse loss proven. (Jessy's arm/T-pose issue is a posing job, outside this bones/skin/texture audit.)

### Lae'zel female (clay) — FAULT
- Bones: UNVERIFIED — original: 418 (BG3 Female Rig) in GLB; original rig list UNVERIFIED (LARGE-LOAD 675 MB)
- Skin: PASS (present meshes)
- Texture: FAULT — UNVERIFIED count (LARGE-LOAD); staged 0 images
- Original file: real-model-demo-v2/_laezel/Lae'zel.blend (675,653,991 B) + lane11-work/laezel/laezel_src.blend (same size) — LARGE-LOAD, not opened; clay status per prior inventory report
- Source of original figures: real-model-demo-v2/_laezel/Lae'zel.blend (675,653,991 B, LARGE-LOAD, not opened)
- FAULT/NOTE: Clay export: GLB has 0 images and all 7 materials untextured ('BG3 Eye Moisture', 'Female Githyanki Body', 'Fingernails', 'Toenails', 'Female Eyelashes', "Lae'zel Eyes", "Lae'zel Head"). A textured original cannot match a 0-image GLB, so this is a FAULT even though the original image names/count are UNVERIFIED-BY-THIS-AUDIT.
- FAULT/NOTE: Original rig list unverified — the textured re-export must first recover the original armature list from the prior inventory (no Blender in this audit).

### GoldenThumbs — FAULT
- Bones: FAULT (secondary rig) — original: 706 (rig) + 159 (metarig) = 865 total; staged only rig 706
- Skin: PASS (character mesh)
- Rigid (no JOINTS) meshes in staged GLB: Plane (4 verts)
- Texture: PASS — 0 = 0 (original has no material images, only 'Render Result')
- Original file: hold-none-work/held-back/goldenthumbs_rigged.blend (3.9 MB, Blender-inspected)
- Source of original figures: hold-none-work/held-back/goldenthumbs_rigged.blend (3.9 MB, Blender-inspected per audit.json)
- FAULT/NOTE: Missing rig: 'metarig' 159 bones not in GLB (main rig 706 exact). Secondary-rig FAULT under Jay's literal full-bone rule; the deform rig itself is intact.
- FAULT/NOTE: NOT a fault: 'Plane' ground mesh (4 verts) is rigid — it is ground, not a character mesh, and the original 'Ground' object is likewise unskinned in the audit record.

### Studio Female — FAULT
- Bones: FAULT (secondary rig) — original: 706 (rig) + 159 (metarig) = 865 total; staged only rig 706
- Skin: PASS
- Texture: PASS — 0 = 0 (original has no material images, only 'Render Result')
- Original file: no-homework-work/studio-female/studio-female-realistic-rigified.blend (14 MB, Blender-inspected)
- Source of original figures: no-homework-work/studio-female/studio-female-realistic-rigified.blend (14 MB, Blender-inspected per audit.json)
- FAULT/NOTE: Missing rig: 'metarig' 159 bones not in GLB (main rig 706 exact). Secondary-rig FAULT under the literal rule; deform rig intact.

### Build-A-Bod Female — PASS
- Bones: PASS — original: 174 (armature) exact
- Skin: PASS
- Texture: PASS — 0 = 0 (original: no materials, no images)
- Original file: real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend (104 MB, Blender-inspected; original download browser-download-20261102T210615.854597374Z-1-BuildABod_Female_1_3.7z, 4,386,706 B)
- Source of original figures: real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend (104 MB, Blender-inspected per audit.json)
- No faults under this rule.

### Wolf womens — PASS
- Bones: N/A (original unrigged) — original: 0 rigs in the Sketchfab source GLB (24 meshes, 8 images, 0 skins)
- Skin: N/A (original unrigged)
- Rigid (no JOINTS) meshes in staged GLB: Object_0, Object_1, Object_10, Object_11, Object_12, Object_13, Object_14, Object_15, Object_16, Object_17, Object_18, Object_19, Object_2, Object_20, Object_21, Object_22, Object_23, Object_3, Object_4, Object_5, Object_6, Object_7, Object_8, Object_9 (37326 verts)
- Texture: PASS — 8 = 8
- Staged image names: Image_5, Image_4, Image_6, Image_7, Image_1, Image_2, Image_3, Image_0
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the-wolf-rig-blender-womens-version-porn.zip (37,448,458 B) — original is a Sketchfab GLB; phone GLB compared against the Sketchfab source profile (24 meshes, 8 images, 0 skins, 0 animations)
- Source of original figures: Sketchfab source GLB per audit.json (browser_downloads sess-1454347494 ...the-wolf-rig-blender-womens-version-porn.zip)
- FAULT/NOTE: CONFLICT NOTE (not a fault on this evidence): MEMORY.md records Jay's firsthand statement that the Wolf Blender file rig works in Prisma 3D. The audit basis here is the Sketchfab source GLB, which audit.json records as unrigged. If a rigged .blend is produced, this row must be re-audited against it.

### Wolf werewolf — PASS
- Bones: PASS (rig added, none lost) — original: 0 rigs in original (24 separate meshes, no rig); staged ADDS a 707-joint 'rig' — an addition, not a reduction, so not a FAULT
- Skin: PASS
- Texture: PASS — 8 = 8
- Staged image names: Image_0, Image_1, Image_2, Image_3, Image_5, Image_4, Image_6, Image_7
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the_wolf__rig_blender_werewolf_version.glb (35,225,136 B, GLB-JSON parsed — no Blender needed)
- Source of original figures: browser_downloads/sess-1454347494/...the_wolf__rig_blender_werewolf_version.glb (35,225,136 B, GLB-JSON parsed per audit.json)
- FAULT/NOTE: NOT a fault: staged GLB merges 24 original meshes into 1 mesh ('Object_1', 37,073 verts). Mesh merging is outside the bones/skin/texture rule and no texture or bone is lost by it.

### Spooki — FAULT
- Bones: PASS — original: 284 (Armature) exact
- Skin: FLAG (rigid eyes)
- Rigid (no JOINTS) meshes in staged GLB: Spooki-Eye.L, Spooki-Eye.R (160 verts)
- Texture: FAULT — 35 original vs 1 staged ('Image', shared as metallicRoughnessTexture only)
- Staged image names: Image
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip (9,289,900 B) → extracted Spooki.blend (12,491,752 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...Spooki_-_Public_Release.zip -> Spooki.blend (12,491,752 B, Blender-inspected per audit.json)
- FAULT/NOTE: No base-colour texture anywhere: the single staged image 'Image' is a metallicRoughnessTexture on every material. Original per-part baked diffuse maps absent: Spooki-Body, Brows, Flame, Hair, Lashes, Teeth, Panties, Sweater diffuse/roughness/specular/SSS, 'Spooki_Eyes.png', 'Fabric019_2K_Color'/'Fabric019_2K_Displacement'.
- FAULT/NOTE: Rigid meshes: 'Spooki-Eye.L'/'Spooki-Eye.R' (80 verts each) have no JOINTS/WEIGHTS — original eye skinning unverified, flagged only.
- FAULT/NOTE: SUPERSEDED (see fixed-staged check): spooki_fixed_idle.glb restores the diffuse set (24 images) — land that file instead of re-exporting from scratch.

### YeahGal — PASS
- Bones: PASS — original: 74 (Rig) exact
- Skin: PASS
- Texture: PASS — 0 = 0 (original has no material images; only 'interior.exr' env + 'Render Result')
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T005757.567774144Z-1-yeahgal_v2.blend (2,224,563 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...yeahgal_v2.blend (2,224,563 B, Blender-inspected per audit.json)
- No faults under this rule.

### YeahBoy (existing male, keep only) — PASS
- Bones: PASS — original: 74 (Rig) exact
- Skin: PASS
- Texture: PASS — 0 = 0 (original has no material images)
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T010033.941397608Z-4-yeahboy.blend (2,316,541 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...yeahboy.blend (2,316,541 B, Blender-inspected per audit.json)
- No faults under this rule.

### HTST variant2 — PASS
- Bones: PASS — original: 2 (Condom Packaged) + 7 (String) + 53 (Gag Rig) + 9 (DildoK2Rig) all present; GLB additionally has DildoK2Rig.001/.002 (5 each, foreign additions, not losses)
- Skin: N/A (prop set)
- Rigid (no JOINTS) meshes in staged GLB: Circle, Circle.002, Circle.011, Plug, Plug.001, mesh (43107 verts)
- Texture: PASS — 12 original vs 10 staged (difference = 'Render Result' + rock maps downscaled, see note)
- Staged image names: Colorful-Candy-Corn-PNG-Image, 24_package1_5_0_0_n, IMG_2171, Untitled_3, gag_ball_v2_n_png_b78e8260, gag_ball_v2_d_png_78737cb8, rock_06_nor_4k, rock_06_diff_1k, rock_06_rough_1k, IMG_2170 (2)
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend (10,588,951 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...HTST.blend (10,588,951 B, Blender-inspected per audit.json)
- FAULT/NOTE: NOT faults: foreign materials 'Main', 'GlowEye', 'dildo.001' and extra DildoK2Rig.001/.002 skins are additions, not original losses. Rock maps downscaled 4K -> 1K ('rock_06_diff_1k'/'rock_06_rough_1k' vs original 'diff_4k'/'Disp_4k') = SIZE-REDUCTION flag only. Prop meshes (Pumpkin, Plugs, Circles, 43,107 verts) are rigid in the GLB; a prop set has no character-skinning requirement and original prop skinning is unverified — listed, not counted as a skin FAULT.

### OWTBP — PASS
- Bones: N/A (no rig in either) — original: 0 skins in either file
- Skin: N/A (no rig in either)
- Rigid (no JOINTS) meshes in staged GLB: IMG_2703, IMG_2703.001, Plug, Plug.001, Plug.002, Plug.003, Plug.006, R.001, image, image.001, st,small,507x507-pad,600x600,f8f8f8.u3 (29687 verts)
- Texture: PASS — 14 = 14
- Staged image names: st,small,507x507-pad,600x600,f8f8f8, D.MON E, D.MON, IMG_9858, IMG_9860, IMG_9860 - Copy, IMG_9884 - Copy, IMG_9884, IMG_2703, st,small,507x507-pad,600x600,f8f8f8.u3, st,small,507x507-pad,600x600,f8f8f8.u3, Talon E, Talon, R
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T005902.566714316Z-3-OWTBP_ywjBsWZ.blend (2,273,490 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...OWTBP_ywjBsWZ.blend (2,273,490 B, Blender-inspected per audit.json)
- FAULT/NOTE: NOT a fault: original material 'Gem' (untextured) has no GLB counterpart — no visual loss. Prop meshes are rigid in both files (no rig exists to skin to).

### Speculum — PASS
- Bones: N/A (no rig in either) — original: 0 rigs in either file
- Skin: N/A (no rig in either)
- Rigid (no JOINTS) meshes in staged GLB: bot, nut.001, screw, top (4878 verts)
- Texture: PASS — 0 = 0 (original's only image is 'Render Result')
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend (292,889 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...Speculum.blend (292,889 B, Blender-inspected per audit.json)
- No faults under this rule.

### Fusta — PASS
- Bones: PASS — original: 3 (Fusta_rig) exact
- Skin: PASS
- Texture: PASS — 0 = 0
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend (1,639,292 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...Fusta.blend (1,639,292 B, Blender-inspected per audit.json)
- No faults under this rule.

### Cum Geometry v3 — PASS
- Bones: N/A (no rig in either) — original: 0 rigs in either file
- Skin: N/A (no rig in either)
- Rigid (no JOINTS) meshes in staged GLB: Cubo.001, Cubo.013 (159 verts)
- Texture: PASS — 1 = 1 ('check_rim_dark.jpg' on the textured material; 'Materiais.001' untextured in both)
- Staged image names: check_rim_dark
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer.blend (149,250 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...Cum_Geometry_v3_by_Ren_Ceifer.blend (149,250 B, Blender-inspected per audit.json)
- No faults under this rule.

### CandyShop candycorn — PASS
- Bones: N/A (no rig in either) — original: 0 rigs in either file
- Skin: N/A (no rig in either)
- Rigid (no JOINTS) meshes in staged GLB: CandyCorn.Geo (132 verts)
- Texture: PASS — 0 = 0 (original's only image is 'Render Result')
- Original file: browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blend (132,748 B, Blender-inspected)
- Source of original figures: browser_downloads/sess-1454347494/...candyshop_candycorn_1_0_0.blend (132,748 B, Blender-inspected per audit.json)
- No faults under this rule.

### Town square lot (environment) — UNVERIFIED
- Bones: UNVERIFIED — original: NO ORIGINAL FOUND (audit.json: no external original identified)
- Skin: N/A (authored env, no rig)
- Rigid (no JOINTS) meshes in staged GLB: Cone, Cone.001, Cone.002, Cube, Cube.001, Cube.002, Cube.003, Cube.004, Cube.005, Cube.006, Cube.007, Cube.008, Cube.009, Cube.010, Cube.011, Cube.012, Cylinder, Cylinder.001, Cylinder.002, Cylinder.003, Cylinder.004, Cylinder.005, Cylinder.006 (2040 verts)
- Texture: UNVERIFIED — NO ORIGINAL FOUND
- Original file: NO EXTERNAL ORIGINAL FOUND — paths checked: browser_downloads sessions (no file identified as a town-square-lot source), menus-v4-work/ (the GLB itself + harness/stage files, authored in-repo), land-fold-work/inventory.json (lists it as an environment GLB with no original field). Not claimed from any SmutBase file on a name guess.
- Source of original figures: NONE FOUND — menus-v4-work/town-square-lot.glb is the only file; land-fold inventory lists it with no original field
- FAULT/NOTE: MISSING-ORIGINAL: no base file to compare against, so no bones/skin/texture verdict can be given. GLB itself is internally consistent (23 meshes, 6 plain-colour materials, 0 images, 0 animations) as an authored low-poly environment.

### AnalHook (prop) — PASS
- Bones: PASS — original: 3 (AnalHook_Armature) exact
- Skin: PASS
- Texture: PASS — 0 = 0 (original images are 'noon.exr' env + 'Render Result' only)
- Original file: browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend (197,772 B, Blender-inspected); recovery exports.json confirms the same source
- Source of original figures: browser_downloads/sess-1062573267/...AnalHook_V1.0.0.blend (197,772 B, Blender-inspected per audit.json)
- No faults under this rule.

### Pond — FAULT
- Bones: FAULT — original: 224 (tsuyu rig, Western Heart intake original) vs shipped 52 (WH_Skeleton Mixamo-style)
- Skin: FAULT (shipped)
- Texture: FAULT — Intake original packed images incl. Tsuyu_skin, skin_face, suit_Base_color, suit_Roughness, boots_Base_color, boots_Roughness, hair, eyes, googles_mask, outfit vs shipped 5 (eyes/hair/googles_mask/outfit untextured in shipped)
- Original file: NO .blend ORIGINAL ON DISK (per pond-fix-work/POND-FIX-REPORT.md). Separate boots job folder EXISTS: pond-boots-work/wh-source/intake/ with 'Tsuyu Asui IK.blend' + textures (Tsuyu_skin.png, boots_Base_color.png, boots_Roughness.png, penis.png, skin_face.png, suit_Base_color.png, suit_Roughness.png). This audit did NOT redo Pond.
- Source of original figures: pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend (14,248,117 B, SHA-256 034d0972… per BOOTS-REPORT.md) — Western Heart intake copy of the SmutBase original; no SmutBase project URL survives in any record (not guessed)
- FAULT/NOTE: Shipped/live GLB rig is a reduced 52-bone Mixamo-style skeleton, not the original 224-bone 'tsuyu rig' (foot/toe/shin/thigh/knee bones lost as a rig).
- FAULT/NOTE: Shipped boots piece (Mesh0000_003) sits at hip/crotch height, not at the feet; no foot-boot geometry wears boots_Base_color in the shipped file.
- FAULT/NOTE: Shipped eyes/hair/googles_mask/outfit materials have no image.
- FAULT/NOTE: SUPERSEDED (see fixed-staged check): pond_boots.glb (11,763,020 B) restores the original 224-bone rig, all-skinned meshes, and all visible-mesh textures — land that file instead of re-exporting from the shipped file. This audit does NOT re-audit Pond from the shipped file beyond the contrast figures above.

### WH Pond — FAULT
- Bones: FAULT — original: 224 (tsuyu rig, intake original) vs WH file 52 (WH_Skeleton)
- Skin: UNREADABLE (meshopt)
- Texture: FAULT — Intake packed set (see Pond row) vs 5 in WH file; eyes/hair/googles_mask/outfit untextured
- Staged image names: Tsuyu_skin.png, skin_face.png, suit_Base_color.png, penis.png, boots_Base_color.png
- Original file: hold-none-work/src/Pond.glb (WH intake GLB); original intake blend as in Pond row
- Source of original figures: hold-none-work/src/Pond.glb (WH intake GLB); original intake blend as in Pond row
- FAULT/NOTE: Same shipped file as the audit Pond row (hold-none-work/src/Pond.glb = cleanui-test/examples/pond/Pond.glb, 7,053,488 B) — counted in both sets per the task, once per set.
- FAULT/NOTE: Weights unreadable by plain BIN parse (EXT_meshopt_compression + KHR_mesh_quantization); JOINTS_0 present on all prims, so skinning intent is present but zero-weight counts cannot be verified from this file.
- FAULT/NOTE: Fix is the staged pond_boots.glb, not a re-export from this WH file.

### WH Ryusan — FAULT
- Bones: PASS (WH baseline) — original: 73 (rig73 re-rig, incl. LeftBreast/RightBreast) — WH baseline; pre-WH source rig unverified (no intake blend on disk)
- Skin: UNREADABLE (meshopt)
- Texture: FAULT — 0 staged vs any textured source (WH audit: fix lane baking intake textures, refresh pending)
- Original file: hold-none-work/src/Ryusan.glb (2,121,260 B, WH intake GLB; source model Mina Ashido, Tekken base Lucky Chloe per wh-audit.json)
- Source of original figures: hold-none-work/src/Ryusan.glb (2,121,260 B, WH intake GLB; source model Mina Ashido, Tekken base Lucky Chloe per wh-audit.json)
- FAULT/NOTE: 0 embedded textures: materials 'body' and 'eyes' have no image in the file. WH audit defect flag: 0 textures, intake bake pending.
- FAULT/NOTE: Weights unreadable by plain BIN parse (EXT_meshopt_compression); JOINTS_0 present on all prims.

### WH Tobi — FAULT
- Bones: PASS (WH baseline) — original: 73 (rig73 re-rig) — WH baseline; pre-WH source rig unverified
- Skin: UNREADABLE (meshopt)
- Texture: FAULT — 6 staged; materials 'Eyes', 'Eyeshadow', 'Hair', 'Body' (ears) have NO image in the GLB
- Staged image names: mirko-belt_Base_color.png, mirko_penis.png, miruko-hero-suit_Base_color.png, Mirko_body.png, Neck.png, Face.png
- Original file: hold-none-work/src/Tobi.glb (4,119,856 B, WH intake GLB; source model Miruko, Tekken base Hwoarang)
- Source of original figures: hold-none-work/src/Tobi.glb (4,119,856 B, WH intake GLB; source model Miruko, Tekken base Hwoarang)
- FAULT/NOTE: Untextured materials with no image: 'Eyes', 'Eyeshadow', 'Hair', and the 'Body' material on the ear meshes — the exact missing image names are UNVERIFIED-BY-THIS-AUDIT (no intake texture list on disk; do not guess).
- FAULT/NOTE: Weights unreadable by plain BIN parse (EXT_meshopt_compression); JOINTS_0 present on all prims.

### WH Menajerii — FAULT
- Bones: PASS (WH baseline) — original: 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified
- Skin: PASS
- Texture: FAULT — 0 staged (65 materials, none textured)
- Original file: hold-none-work/src/Menajerii.glb (13,896,480 B, WH intake GLB; source model Vixen, Tekken base Roger Jr.)
- Source of original figures: hold-none-work/src/Menajerii.glb (13,896,480 B, WH intake GLB; source model Vixen, Tekken base Roger Jr.)
- FAULT/NOTE: 0 embedded textures. Owner flag 2026-10-23 in models.json (per wh-audit.json): 'Vixen missing textures fully; WH fix lane baking intake textures, refresh pending.'
- FAULT/NOTE: Skin is genuinely PASS here: all 230,694 verts across 28 meshes carry JOINTS_0/WEIGHTS_0 with 0 zero-weight verts (non-meshopt file, fully readable).

### WH Megami — UNVERIFIED
- Bones: PASS (WH baseline) — original: 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified
- Skin: UNREADABLE (meshopt, mostly)
- Texture: UNVERIFIED — 65 staged; owner flag: clothing textures incomplete in source (WH fix lane, refresh pending) — exact missing names unverified
- Staged image names: XF_Roses_Bows_Garter_B, XF_Roses_Bows_Garter_D01-XF_Roses_Bows_Garter_O, XF_Roses_Bows_Garter_R, XF_Roses_Bows_Garter_D01, XF_Roses_Bows_Garter_R, Bodystocking_tran03_obsessive03, Bodystocking_tran03_obsessive03, V2, V2_BLK_BC_1002-V2_BLK_OP_1002, V2_BLK_ML_1002-V2_BLK_RN_1002, V2.BLK, V2_BLK_BC_1001-V2_BLK_OP_1001, V2_BLK_ML_1001-V2_BLK_RN_1001, XF_Roses_Bows_Top_B, XF_Roses_Bows_Top_D01-XF_Roses_Bows_Top_O, XF_Roses_Bows_Top_R, XF_Roses_Bows_Top_D01, XF_Roses_Bows_Top_R, XF-Sugar Choker_B, XF-Sugar Choker_D01, XF-Sugar_Choker_M-XF-Sugar_Choker_R, XF-Sugar ChokerM_B, XF-Sugar ChokerM_D01, G8FBaseEyelashes_1006, cgi0422_nadia_Glove_Normal, cgi0422_nadia_Glove_Diffuse, WFFloraCapN, WFFloraCapT, Kayla HH Metal BM, Kayla HH Velvet NM, Kayla HH Inside CM, Logo BM, Tracy_tx_In_Color, Tracy_tx_In_Roughness, Tracy_tx_B_4k, Tracy_tx_BCW_4k, MTT_IO SHP 00N, XF_Roses_Bows_Bottom_B, XF_Roses_Bows_Bottom_D01-XF_Roses_Bows_Bottom_O, XF_Roses_Bows_Bottom_R, XF_Roses_Bows_Bottom_D01, XF_Roses_Bows_Bottom_R, G8FBaseTorsoMapS_1002, G8FBaseTorsoMapB_1002, Parvati_Torso, G8FBaseFaceMapS_1001, G8FBaseFaceMapB_1001, Parvati, G8FBaseMouthMapB_1005, G8FBaseMouthMapD_1005, G8FBaseLegsMapS_1003, G8FBaseLegsMapB_1003, Parvati_Leg, G8FBaseArmsMapS_1004, G8FBaseArmsMapB_1004, Parvati_Arm, G8FBaseEyesB_1007, G8FBaseEyes01_1007, AGD--Sofie8FullMats--e8 eye 1, XF_Roses_Bows_Stocking_R, XF_Roses_Bows_Stocking_B, XF_Roses_Bows_Stocking_D01-XF_Roses_Bows_Stocking_O, YF02_02_Normal_OpenGL, YF02_02_Base_Color-YF02_02_Opacity, YF02_02_Metallic-YF02_02_Roughness
- Original file: hold-none-work/src/Megami.glb (19,511,148 B, WH intake GLB; source model Parvati, Tekken base Jun Kazama)
- Source of original figures: hold-none-work/src/Megami.glb (19,511,148 B, WH intake GLB; source model Parvati, Tekken base Jun Kazama)
- FAULT/NOTE: UNVERIFIED, not a proven FAULT: 65 images are present and all 24 meshes carry JOINTS_0; the readable prefix shows 15 zero-weight verts, but most of the file's weight data is meshopt-compressed and unreadable by this parser, so no zero-weight verdict is claimed.
- FAULT/NOTE: Clothing-texture completeness cannot be proven from wh-audit.json (sample names only); do not merge with any other Megami/Parvati file.

### WH Chatur — UNVERIFIED
- Bones: PASS (WH baseline) — original: 52 (Mixamo-style WH_Skeleton) — WH baseline; pre-WH source rig unverified
- Skin: UNREADABLE (meshopt)
- Texture: PASS (WH baseline) — 5 staged, all 3 materials textured (Rahkasa_Body/Head/Eyes BaseColor+Emission)
- Staged image names: Rahkasa_Body_BaseColor.png, Rahkasa_Body_Emission.png, Rahkasa_Head_BaseColor.png, Rahkasa_Head_Emission.png, Rahkasa_Eyes_BaseColor.png
- Original file: hold-none-work/src/Chatur.glb (2,361,776 B, WH intake GLB; source model Rahkasa 'Oversoul spirit body', Tekken base True Ogre)
- Source of original figures: hold-none-work/src/Chatur.glb (2,361,776 B, WH intake GLB; source model Rahkasa 'Oversoul spirit body', Tekken base True Ogre)
- FAULT/NOTE: DO NOT MERGE: this is a DIFFERENT, smaller file from the staged Rahkasa (2,361,776 B, 1 mesh, 5 images, 52 bones vs staged Rahkasa 51,012,464 B, 2 meshes, 7 images, 975+134 bones). Its figures are reported separately throughout.
- FAULT/NOTE: No hair mesh and no hair image in this file (vs full Rahkasa's RahkasaHair + Hair BaseColor/Normal) — recorded as a difference from full Rahkasa, NOT as a proven drop from Chatur's own WH baseline, which has no hair record on disk.
- FAULT/NOTE: Weights unreadable by plain BIN parse (EXT_meshopt_compression); JOINTS_0 present on all 4 prims. Overall UNVERIFIED on skin alone.

## Fixed-staged checks (not counted in the 37)

### Pond boots (FIXED-STAGED) — PASS (staged, not yet landed)
- File: `workspace/pond-boots-work/pond_boots.glb` (11763020 B)
- Bones: PASS — 224 (tsuyu rig) exact vs intake original 224
- Skin: PASS — 29,866/29,866 verts skinned, 0 zero-weight verts
- Texture: PASS (visible meshes) — 10 images: Tsuyu_skin, skin_face, suit_Base_color, suit_Roughness, boots_Base_color, boots_Roughness, hair, eyes, googles_mask, outfit. Original Penis/Bulge meshes are hide_render=True in the original and correctly absent from the GLB — not a drop.
- Note: Per BOOTS-REPORT.md: boots mesh is GLB mesh-data name Cube (object boots, material tsuyu-boots), at the feet with foot/toe/shin weights in the original. Land this file; do not re-export from the shipped 52-bone file.

### Spooki fixed (FIXED-STAGED) — PASS* (staged, with eye-rigid flag outstanding)
- File: `workspace/all-models-fix/spooki/spooki_fixed_idle.glb` (15234992 B)
- Bones: PASS — 284 (Armature) exact vs original 284
- Skin: FLAG — 98,656/98,816 verts skinned, 0 zero-weight; Spooki-Eye.L/R (160 verts) rigid (no JOINTS). Original eye skinning unverified (no Spooki inspect JSON on disk), so this is a flag, not a proven loss.
- Texture: PASS (diffuse) — 24 images: per-part baked diffuse+roughness (+specular in file) for Body, Brows, Flame, Hair, Lashes, Panties, Teeth; Sweater via Fabric019_2K_Color; Eyes via Spooki_Eyes; Shirt VertexPaint untextured as in original. The 35 -> 24 gap is SSS-type maps that glTF has no slot for (per task brief) — only diffuse/base-colour drops would be FAULTs, and none remain.
- Note: Per data-patch.json + FIX-REPORT.md: textures at original size, no downscale. Before calling it fully skinned, verify eye parenting from Spooki.blend (12.5 MB, small original — inspect JSON route, no Blender in this audit).

## What this audit did NOT do
- No Blender was opened, no file was rendered, moved, or pushed, and no model was fixed.
- For LARGE-LOAD originals (Adri 355 MB, Lae'zel 675 MB, Qhala 117 MB, Daldri 108 MB, Conduit/Melanie/Kasumi/Chun-li extracted blends) no original was re-opened; figures come from the cited inspect/export reports listed per model. Where a cited report gives no figure, the field is UNVERIFIED-BY-THIS-AUDIT.
- For small originals (<50 MB) with no Blender-inspect JSON on disk (e.g. Kiriko variant image names, Spooki eye skinning, WH intake texture names), the figure is likewise UNVERIFIED-BY-THIS-AUDIT — never guessed, never loaded in Blender.
- Machine-readable version of this whole audit, including per-mesh weight coverage and per-mesh images, is `full-bones-skin-texture-audit.json` in this folder.