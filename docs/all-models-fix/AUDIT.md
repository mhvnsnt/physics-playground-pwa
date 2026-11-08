# All-models phone-GLB vs original audit (audit only, 2026-11-04)

**No Blender rendering, no pushes, no file moves, no fixes.** GLBs were parsed from their JSON chunk with Python (no Blender). Originals under 300 MB were opened with Blender 5.2.0 in background mode to LIST objects/materials/images/actions/armatures only — nothing rendered, exported, or saved over originals. Originals over 300 MB are marked LARGE-LOAD and were compared via existing work reports instead of a forced load. Private only.

## Counts

- total_rows: **31**
- ISSUED: **11**
- PASS: **18**
- MISSING-ORIGINAL: **1**
- BLOCKED: **1**

Verdicts: PASS = no Pond-type issue found (caveats/observations still listed). ISSUED = at least one Pond-type issue (missing accessory/hair/footwear, missing/wrong texture, clay export, foreign material/animation, missing morph targets driving existing animations). MISSING-ORIGINAL = no base file found, so no comparison is possible. BLOCKED = Pond, owned by the separate boots job, not re-audited here.

## Per-model table

| Model | Status | GLB meshes / images / anims | Original file + size | Issues (Pond-type) | Verdict |
|---|---|---|---|---|---|
| Adri (favorite) | STAGED | 1 / 20 / 1 | browser_downloads/sess-3768164200/Adrii_v5.2.rar (339,853,206 B) + extracted real-model-demo-v2/_adri/Adrii_v5… | Missing hair: original working copy has 'Hair 1' (63,720 verts) and 'Hair 2' (86,237 verts); phone GLB has no hair mesh at all (only 'Adri Mesh').; Missing clothing: working copy has 'Dress', 'Top', 'Bottom', 'Pantie'; phone GLB has only 'Adri Mesh' (22,852 verts). | **ISSUED** |
| Kiriko original meshopt (favorite) | STAGED | 4 / 14 / 0 | real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected) | Missing accessory meshes: original has 'Mask' and 'PS Panty Mesh' (268 shapekeys); phone GLB has neither (only Genesis8FemaleEyelashes, Kiriko Eyebrowns, Kiriko Final Hair, Genesis8Female). Panty material 'Panty-1' and 'Helmet-1' also absent from GLB materials.; Missing texture image: GLB 'PHONE_EyeMoisture-4' has no texture; original 'EyeMoisture-4' used 'Kiriko_Eyes_B'.; Morph targets 0 on all GLB meshes vs original shapekeys: Kiriko Mesh 415, Eyelashes 12, Eyebrowns 12 (recorded; morph loss is outside the Pond taxonomy but stated here because the phone build claims textured completeness). | **ISSUED** |
| Kiriko original full textured | STAGED | 4 / 14 / 0 | real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected) | Same issues as the meshopt file (byte-identical GLB content profile: 4 meshes, 14 images, 29 materials, 0 animations): missing 'Mask' and 'PS Panty Mesh', missing EyeMoisture texture, 0 morph targets vs 415/12/12 original shapekeys. | **ISSUED** |
| Qhala complete (favorite) | STAGED | 8 / 10 / 3 | browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMdd… | Missing morph targets: GLB 'Cube' (eyebrows) has 0 targets vs original 7 shapekeys; 'Cube.002' (eyelashes) 0 vs 40; 'Tiny Eye 1.043' 0 vs 15 — while GLB animations QHala_AUTHORED_LIFE_v01 and QHala_AUTHORED_LIFE_lash_shapekeys contain weights channels targeting exactly those three meshes, so those morph animations have no targets to drive.; Missing texture images: GLB images 10 vs original 14 — 'body_glow.png', 'head_glow.png', 'head_eyemask.png' absent (GLB keeps only the *_glowTrim variants); chinese_garden_4k.hdr is an environment map, not a character texture. | **ISSUED** |
| Daldri (favorite) | STAGED | 31 / 13 / 0 | browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend… | Wrong/missing face texture: GLB material 'Daldri Face.002' base colour is 'Daldri Makeup'; the original face diffuse 'Daldri Face.002' (2048) and 'Human Face.png.002' are absent from the GLB's 13 images, so the face samples the makeup map instead of its diffuse map.; Missing texture images: GLB 13 images vs original 31 with data — absent include 'Daldri ears', 'Shimapan bottom', 'skindetail.png', 'T_F_MED_StreetFashionSummer' body maps, 'rope1.d.png', 'T_BlackMask.png', 'fabric-70_normal.jpg'; GLB material 'Daldri Skin.001' has a normal map but no base-colour texture.; Phone GLB is a reduced subset: 31 generic-named meshes vs original 538 meshes (the GLB keeps body, hair, ears, teeth, eyes, eyebrows, eyelashes, Seamstress shirt/shoes/skirt/stockings/soles, tail, tongue by node name; the remaining ~500 original meshes, mostly small props/accessories, are not in the GLB). | **ISSUED** |
| Astra | STAGED | 21 / 1 / 4 | browser_downloads/sess-3768164200/browser-download-20261102T220554.597209273Z-5-foxxo7d_astra_gndIjvl.blend (1… | Clay/untextured export: GLB body materials 'Torso-4', 'Face-3', 'Legs-3', 'Arms-3', 'Genitalia-1' have NO texture; original body materials each carry 5 images (diffuse, bump, normal, specular, SSS). GLB has exactly 1 image ('Image') vs original 45 images.; Missing meshes: GLB contains only merged 'geometry' (body, 6 primitives, body materials only) plus 20 'CS_Rift_S0_Skelmesh.md' carbine pieces; original outfit/hair pieces are absent as geometry: 'Astra_Hair', 'Astra_Shoes', 'Astra_Shirt', 'Astra_Pants', 'Astra_Vest', 'Astra_Hood', 'Astra_Glove', 'Astra_Bracelet', 'Astra_Earrings', 'Astra_Equipment', 'Astra_Eyes/EyeShadow/EyesReflect', 'Astra_FaceThings/HairThings/HandThing', 'Astra_Eyelashes1/2', 'Astra_MouthParts', 'Astra_Arm'. No footwear in the GLB although the original has 'Astra_Shoes' (bare-feet-vs-footwear defect).; Foreign animation: GLB animation 'TOBI_u_1_2_WHtimed' (1 s) is not in the original action list (original: 'Armature_Astra' single-frame, 'Armature_Astra.001' single-frame, 'PoseLib' 1–5). Tobi is a different character name; this clip does not come from the Astra original. | **ISSUED** |
| Rahkasa | STAGED | 2 / 7 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T010712.710408734Z-8-Rahkasa.blend (11,017,893 B, B… | None | **PASS** |
| Milking machine v1.03 | STAGED | 26 / 7 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRV… | Missing texture images: original textured materials 'Grip Rubber' and 'White plastic' used the 'Handle' image, and 'Material.001' used 'Wheel' — all three GLB materials are untextured and 'Handle'/'Wheel' are absent from the GLB's 7 images (GLB 7 vs original 13, incl. the studio HDR which is not a part texture).; GLB merges some maps ('None_Metallic.png-None_Roughness.png', 'iron brushed_metallic-iron brushed_roughness') where the original kept them separate — recorded, not itself counted as a missing texture. | **ISSUED** |
| Conduit (favorite) | STAGED | 10 / 44 / 0 | browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar (540,977,380 B… | None | **PASS** |
| Melanie Hazelton (favorite) | STAGED | 41 / 64 / 1 | browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend (355,661,664… | None | **PASS** |
| Kasumi (favorite) | STAGED | 68 / 110 / 0 | browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend (350,636,704… | None | **PASS** |
| Chun-li Summer (favorite) | STAGED | 13 / 26 / 0 | browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar (482,206,622 … | None | **PASS** |
| Jessy 2.0 (favorite) | LANDED-IN-REPO-PER-PRIOR-REPORT | 8 / 7 / 4 | browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend (27,588,506 B, … | Missing texture images (minor): GLB has 7 images vs original 10 — 'CondensationNormal.jpg' and 'seamless-human-skin-normal-map_550v550.jpg' are absent (GLB keeps a combined 'Condensation_Roughness_Mix' and the fabric normal map; 'Render Result' is not a texture). | **ISSUED** |
| Lae'zel female (clay) | LANDED-IN-REPO-PER-PRIOR-REPORT | 2 / 0 / 1 | real-model-demo-v2/_laezel/Lae'zel.blend (675,653,991 B) + lane11-work/laezel/laezel_src.blend (same size) — L… | Clay/untextured export: GLB has 0 images and all 7 materials untextured ('BG3 Eye Moisture', 'Female Githyanki Body', 'Fingernails', 'Toenails', 'Female Eyelashes', "Lae'zel Eyes", "Lae'zel Head"). The textured version is still owed (prior report's caveat, confirmed here by GLB parse). | **ISSUED** |
| GoldenThumbs | LANDED-IN-REPO-PER-PRIOR-REPORT | 2 / 0 / 2 | hold-none-work/held-back/goldenthumbs_rigged.blend (3.9 MB, Blender-inspected) | None | **PASS** |
| Studio Female | LANDED-IN-REPO-PER-PRIOR-REPORT | 3 / 0 / 1 | no-homework-work/studio-female/studio-female-realistic-rigified.blend (14 MB, Blender-inspected) | None | **PASS** |
| Build-A-Bod Female | LANDED-IN-REPO-PER-PRIOR-REPORT | 1 / 0 / 1 | real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend (104 MB, Blender-inspected; original download browser… | None | **PASS** |
| Wolf womens | LANDED-IN-REPO-PER-PRIOR-REPORT | 24 / 8 / 1 | browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the-wolf-rig-blender-womens-v… | None | **PASS** |
| Wolf werewolf | LANDED-IN-REPO-PER-PRIOR-REPORT | 1 / 8 / 1 | browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the_wolf__rig_blender_werewol… | None | **PASS** |
| Spooki | LANDED-IN-REPO-PER-PRIOR-REPORT | 11 / 1 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip (… | Missing texture images (severe): GLB has exactly 1 image ('Image') shared as the metallicRoughnessTexture of every textured material, and NO base-colour texture on any material. Original has 35 images incl. per-part baked diffuse maps: Spooki-Body, Brows, Flame, Hair, Lashes, Teeth, Panties, Sweater diffuse/roughness/specular/SSS + Spooki_Eyes.png + Fabric019_2K_Color/Displacement. None of those diffuse maps is in the GLB.; Consequence: GLB materials 'Eye', 'VertexPaint', 'Sweater' are untextured, and the remaining materials sample one shared image instead of their own baked diffuse maps. | **ISSUED** |
| YeahGal | LANDED-IN-REPO-PER-PRIOR-REPORT | 30 / 0 / 1 | browser_downloads/sess-1454347494/browser-download-20261103T005757.567774144Z-1-yeahgal_v2.blend (2,224,563 B,… | None | **PASS** |
| YeahBoy (existing male, keep only) | LANDED-IN-REPO-PER-PRIOR-REPORT | 31 / 0 / 1 | browser_downloads/sess-1454347494/browser-download-20261103T010033.941397608Z-4-yeahboy.blend (2,316,541 B, Bl… | None | **PASS** |
| HTST variant2 | LANDED-IN-REPO-PER-PRIOR-REPORT | 14 / 10 / 3 | browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend (10,588,951 B, Blen… | Foreign materials (minor): GLB materials 'Main', 'GlowEye' and 'dildo.001' do not exist in the original's 12 materials; GLB also adds 'DildoK2Rig.001' (5 joints) and 'DildoK2Rig.002' (5 joints) beside the original 'DildoK2Rig' (9), and ships 3 near-zero-length 'DildoK2RigAction' clips (0.0175 s) where the original has 1 action at 0 frames. No original content is missing, so this is minor — but the extras are not from the HTST original. | **ISSUED** |
| OWTBP | LANDED-IN-REPO-PER-PRIOR-REPORT | 11 / 14 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T005902.566714316Z-3-OWTBP_ywjBsWZ.blend (2,273,490… | None | **PASS** |
| Speculum | LANDED-IN-REPO-PER-PRIOR-REPORT | 4 / 0 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend (292,889 B, Ble… | None | **PASS** |
| Fusta | LANDED-IN-REPO-PER-PRIOR-REPORT | 1 / 0 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend (1,639,292 B, Ble… | None | **PASS** |
| Cum Geometry v3 | LANDED-IN-REPO-PER-PRIOR-REPORT | 2 / 1 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer… | None | **PASS** |
| CandyShop candycorn | LANDED-IN-REPO-PER-PRIOR-REPORT | 1 / 0 / 0 | browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blen… | None | **PASS** |
| Town square lot (environment) | LANDED-IN-REPO-PER-PRIOR-REPORT | 23 / 0 / 0 | NO EXTERNAL ORIGINAL FOUND — paths checked: browser_downloads sessions (no file identified as a town-square-lo… | MISSING-ORIGINAL: no base file to compare against, so no Pond-type verdict can be given for this item. | **MISSING-ORIGINAL** |
| AnalHook (prop) | LANDED-IN-REPO-PER-PRIOR-REPORT | 1 / 0 / 1 | browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend (197,772… | None | **PASS** |
| Pond | BLOCKED | — | NO .blend ORIGINAL ON DISK (per pond-fix-work/POND-FIX-REPORT.md). Separate boots job folder EXISTS: pond-boot… | BLOCKED (not re-audited here): no foot-boot shape in any Pond file; v1 Pond_fixed.glb flawed (boots mesh removed); v2 keeps the boots mesh (Mesh0000_003, 24,852 verts, boots material) but FAILED the render boots test and must NOT land as boots-fixed (per POND-FIX-REPORT.md). The boots job running separately owns this. | **BLOCKED** |

## Per-model evidence

### Adri (favorite) — ISSUED (STAGED)

- GLB source: `hold-none-work/phone-glbs/adri_phone.glb` → dest `examples/adri/Adri.glb`, 85,331,312 B
- GLB: 1 meshes, 18 materials, 20 images, skins [('Adri Rig', 727)], animations [('AUTHORED_idle_60', 2.5)]
- GLB mesh names: Adri Mesh
- GLB images: Noise, Blue Torso Bump, Blue Torso Diffuse, Bimbofication_Face_B, Adria Head rgb fixed2, Bimbofication_Face_D, Mouth_R_2, Mouth_D_2, MicroDetail_Main, Blue Legs Diffuse, Blue Face Bump, Blue Face Diffuse, Blue Arms Bump, Blue Arms Diffuse, G8Eyes Bump, G8Eyes02, Blue Legs Bump, GoldenPalace_WetMap, GoldenPalace_Specularity, GoldenPalace_Translucency
- GLB untextured materials: Pupils-2, Cornea-2
- Original: browser_downloads/sess-3768164200/Adrii_v5.2.rar (339,853,206 B) + extracted real-model-demo-v2/_adri/Adrii_v5.2.blend (355,696,902 B) — LARGE-LOAD, not opened; comparison basis is bare-base-work/adri/adri_bare.blend inspect (deformation-work/adri_inspect.json) (355,696,902 B)
- Issues:
  - Missing hair: original working copy has 'Hair 1' (63,720 verts) and 'Hair 2' (86,237 verts); phone GLB has no hair mesh at all (only 'Adri Mesh').
  - Missing clothing: working copy has 'Dress', 'Top', 'Bottom', 'Pantie'; phone GLB has only 'Adri Mesh' (22,852 verts).
- Evidence / notes:
  - Rig matches exactly: GLB skin 'Adri Rig' 727 joints = working-copy armature 727 bones.
  - GLB images 20 (Blue Torso/Face/Legs/Arms diffuse+bump, G8Eyes, GoldenPalace maps); original SmutBase image count unverified (LARGE-LOAD).
  - GLB animation AUTHORED_idle_60 (2.5 s); original action list unverified (LARGE-LOAD), so no missing-action claim is made.
  - SmutBase title mapping did not return an Adri project title (the c53057b4 URL maps to 'Gadriel (BG3 Angel)', not Adri); creator/licence not recovered — not guessed.

### Kiriko original meshopt (favorite) — ISSUED (STAGED)

- GLB source: `kiriko-phone-local/kiriko_phone_textured_meshopt.glb` → dest `examples/kiriko/Kiriko.glb`, 27,063,092 B
- GLB: 4 meshes, 29 materials, 14 images, skins [('Kiriko', 246)], animations []
- GLB mesh names: Genesis8FemaleEyelashes, Kiriko Eyebrowns_18680, Kiriko FInal Hair_217516, Genesis8Female
- GLB images: eyelashes_D, hair_N, hair_D, base_N, base_D, hairA_RGBA, hairB_RGBA, body_D, face_D, mouth_D, legs_D, arms_D, eyes_N, eyes_D
- GLB untextured materials: PHONE_EyeMoisture-5, PHONE_Layer1-1, PHONE_Layer2-1, PHONE_EyeMoisture-4, PHONE_Cornea-3
- Original: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected) (28,463,254 B)
- Issues:
  - Missing accessory meshes: original has 'Mask' and 'PS Panty Mesh' (268 shapekeys); phone GLB has neither (only Genesis8FemaleEyelashes, Kiriko Eyebrowns, Kiriko Final Hair, Genesis8Female). Panty material 'Panty-1' and 'Helmet-1' also absent from GLB materials.
  - Missing texture image: GLB 'PHONE_EyeMoisture-4' has no texture; original 'EyeMoisture-4' used 'Kiriko_Eyes_B'.
  - Morph targets 0 on all GLB meshes vs original shapekeys: Kiriko Mesh 415, Eyelashes 12, Eyebrowns 12 (recorded; morph loss is outside the Pond taxonomy but stated here because the phone build claims textured completeness).
- Evidence / notes:
  - Rig matches exactly: GLB skin 'Kiriko' 246 joints = original armature 'Kiriko' 246 bones (a second original armature Kiriko_RIGIFY 624 bones is not in the GLB — the GLB uses the 246-bone rig).
  - Hair, eyebrows, eyelashes present. 0 animations = 0 original actions. Original bare feet = GLB bare feet (no footwear in either).
  - GLB images 14 (eyelashes_D, hair_N/D, base_N/D, hairA/B_RGBA, body_D, face_D, mouth_D, legs_D, arms_D, eyes_N/D) vs original 74 images — the GLB keeps the base diffuse/normal set; tattoo/overlay/HDR variants from the original are not in the GLB.

### Kiriko original full textured — ISSUED (STAGED)

- GLB source: `kiriko-phone-local/kiriko_phone_textured.glb` → dest `examples/kiriko/Kiriko_full.glb`, 39,333,284 B
- GLB: 4 meshes, 29 materials, 14 images, skins [('Kiriko', 246)], animations []
- GLB mesh names: Genesis8FemaleEyelashes, Kiriko Eyebrowns_18680, Kiriko FInal Hair_217516, Genesis8Female
- GLB images: eyelashes_D, hair_N, hair_D, base_N, base_D, hairA_RGBA, hairB_RGBA, body_D, face_D, mouth_D, legs_D, arms_D, eyes_N, eyes_D
- GLB untextured materials: PHONE_EyeMoisture-5, PHONE_Layer1-1, PHONE_Layer2-1, PHONE_EyeMoisture-4, PHONE_Cornea-3
- Original: real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend (28,463,254 B, Blender-inspected) (28,463,254 B)
- Issues:
  - Same issues as the meshopt file (byte-identical GLB content profile: 4 meshes, 14 images, 29 materials, 0 animations): missing 'Mask' and 'PS Panty Mesh', missing EyeMoisture texture, 0 morph targets vs 415/12/12 original shapekeys.
- Evidence / notes:
  - Rig 246 joints exact match; hair/eyebrows/eyelashes present; 0 animations = 0 original actions.

### Qhala complete (favorite) — ISSUED (STAGED)

- GLB source: `qhala-complete-100/qhala_phone_complete.glb` → dest `examples/qhala/Qhala_complete.glb`, 30,880,812 B
- GLB: 8 meshes, 8 materials, 10 images, skins [('qhala_rig', 1463), ('cobra_girl_metarig', 774)], animations [('QHala_AUTHORED_LIFE_v01', 6), ('QHala_AUTHORED_LIFE_lash_shapekeys', 0.8391306400299072), ('QHala_AUTHORED_LIFE_head_shapekeys', 0.8391306400299072)]
- GLB mesh names: cobra_girl_body_MESH, Cube, Cube.002, cobra_girl_feet_claws_MESH, cobra_girl_hand_claws_MESH, cobra_girl_head_MESH, Tiny Eye 1.043, cobra_girl_tongue_MESH
- GLB images: body_glow_trim_only, body_Normal, body_BaseColor, nails_BaseColor, head_glow_trim_only, head_Normal, head_BaseColor, mouth_Glow, mouth_Normal, mouth_BaseColor
- GLB untextured materials: Material, socket_inner, Tiny Iris 1.3 (Cat Default Constrict), Tiny Sclera 1.3 (Cat Default Constrict)
- Original: browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend (117,072,476 B); original inventory qhala-complete-100/inventory_original.json (Blender inspect of the original, not re-opened here) (117,072,476 B)
- Issues:
  - Missing morph targets: GLB 'Cube' (eyebrows) has 0 targets vs original 7 shapekeys; 'Cube.002' (eyelashes) 0 vs 40; 'Tiny Eye 1.043' 0 vs 15 — while GLB animations QHala_AUTHORED_LIFE_v01 and QHala_AUTHORED_LIFE_lash_shapekeys contain weights channels targeting exactly those three meshes, so those morph animations have no targets to drive.
  - Missing texture images: GLB images 10 vs original 14 — 'body_glow.png', 'head_glow.png', 'head_eyemask.png' absent (GLB keeps only the *_glowTrim variants); chinese_garden_4k.hdr is an environment map, not a character texture.
- Evidence / notes:
  - Rigs match exactly: GLB qhala_rig 1463 + cobra_girl_metarig 774 = original armatures 1463 + 774.
  - All 8 original meshes present by node (qhala_body, qhala_eyebrows→Cube, qhala_eyelashes→Cube.002, feet/hand claws, head, TinyEye, tongue); 'Cube'/'Cube.002' are the original mesh-data names, not foreign placeholders — but their GLB vertex counts differ from the original inventory (Cube 124 vs 32 verts, Cube.002 212 vs 84, body 16,976 vs 15,439, head 8,527 vs 7,709), consistent with a subdivided/modified fixed master rather than the raw original.
  - Body morphs complete: 34 targets = 35 body shapekeys minus base; head 36 = 37 minus base; feet claws 1 = 2 minus base.
  - Original actions [] — the 3 GLB animations are authored additions, not missing-action defects.

### Daldri (favorite) — ISSUED (STAGED)

- GLB source: `daldri-work/daldri_phone_static.glb` → dest `examples/daldri/Daldri.glb`, 31,740,268 B
- GLB: 31 meshes, 23 materials, 13 images, skins [('Daldri Rig', 1047)], animations []
- GLB mesh names: Plane.002, Torus.001, Torus, NurbsPath.010, Plane.004, Sphere.009, Sphere.010, Sphere.004, Sphere.008, Plane, Cube.020, NurbsPath.007, NurbsPath.014, NurbsPath.015, NurbsPath.016, NurbsPath.006, NurbsPath, NurbsPath.003, NurbsPath.011, NurbsPath.012, NurbsPath.013, Plane.021, Plane.008, Plane.016, Plane.013, Plane.023, Plane.024, Plane.026, Plane.015, NurbsPath.009, Cube.016
- GLB images: skindeets_normal.png, skindeets_normal.png, Hair_Test, Hair_Test_Norm, Hair_Test, Daldri Body, Daldri Body Roughness, Daldri Makeup, bump_reticular_05k, fabric-70-black_diffuse, fabric-70_roughness, Hyouga socks, skindeets_normal
- GLB untextured materials: Gums, theeth, Nails.001, Eye glass, Black sclera, Black iris, Blue iris, Blue iris.001, White highlight, Eyelashes, Shirt, Deep purple clothes, Deep purple suela
- Original: browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend (108,735,384 B, SHA-256 296a75db… per daldri-work/daldri-report.md); original inspect daldri-work/inspect.json (108,735,384 B)
- Issues:
  - Wrong/missing face texture: GLB material 'Daldri Face.002' base colour is 'Daldri Makeup'; the original face diffuse 'Daldri Face.002' (2048) and 'Human Face.png.002' are absent from the GLB's 13 images, so the face samples the makeup map instead of its diffuse map.
  - Missing texture images: GLB 13 images vs original 31 with data — absent include 'Daldri ears', 'Shimapan bottom', 'skindetail.png', 'T_F_MED_StreetFashionSummer' body maps, 'rope1.d.png', 'T_BlackMask.png', 'fabric-70_normal.jpg'; GLB material 'Daldri Skin.001' has a normal map but no base-colour texture.
  - Phone GLB is a reduced subset: 31 generic-named meshes vs original 538 meshes (the GLB keeps body, hair, ears, teeth, eyes, eyebrows, eyelashes, Seamstress shirt/shoes/skirt/stockings/soles, tail, tongue by node name; the remaining ~500 original meshes, mostly small props/accessories, are not in the GLB).
- Evidence / notes:
  - Footwear present: nodes 'Seamstress shoes' and 'Seamstress soles' exist in the GLB (no bare-feet-vs-footwear defect). Hair present (Hair Back/front nodes).
  - Rig: GLB 'Daldri Rig' 1047 joints vs original 1046 bones (+1, likely an added root — noted, not a mismatch defect). Original second armature 'metarig' 174 bones is not in the GLB.
  - 0 animations = 0 original actions. Provenance: SmutBase https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/ ('Daldri 2.0 (Thicc Alien)'), creator Daldri, CC BY-NC-ND 4.0 (per daldri-report.md).

### Astra — ISSUED (STAGED)

- GLB source: `real-model-demo-v2/astra_animated.glb` → dest `examples/astra/Astra.glb`, 29,632,116 B
- GLB: 21 meshes, 9 materials, 1 images, skins [('Armature_Astra', 1099)], animations [('Armature_Astra', 0.36666666666666664), ('Armature_Astra.001', 0.8666666666666667), ('PoseLib', 0.26832315325737), ('TOBI_u_1_2_WHtimed', 1)]
- GLB mesh names: geometry, CS_Rift_S0_Skelmesh.md, CS_Rift_S0_Skelmesh.md.003, CS_Rift_S0_Skelmesh.md.016, CS_Rift_S0_Skelmesh.md.008, CS_Rift_S0_Skelmesh.md.011, CS_Rift_S0_Skelmesh.md.021, CS_Rift_S0_Skelmesh.md.014, CS_Rift_S0_Skelmesh.md.013, CS_Rift_S0_Skelmesh.md.015, CS_Rift_S0_Skelmesh.md.022, CS_Rift_S0_Skelmesh.md.007, CS_Rift_S0_Skelmesh.md.010, CS_Rift_S0_Skelmesh.md.019, CS_Rift_S0_Skelmesh.md.006, CS_Rift_S0_Skelmesh.md.002, CS_Rift_S0_Skelmesh.md.017, CS_Rift_S0_Skelmesh.md.004, CS_Rift_S0_Skelmesh.md.024, CS_Rift_S0_Skelmesh.md.005, CS_Rift_S0_Skelmesh.md.018
- GLB images: Image
- GLB untextured materials: Torso-4, Face-3, Legs-3, Arms-3, Genitalia-1, TP_Rift_MorphTest_L_Arm_MI, TP_Rift_S0_MI, TP_Rift_S0_Hair_MI
- Original: browser_downloads/sess-3768164200/browser-download-20261102T220554.597209273Z-5-foxxo7d_astra_gndIjvl.blend (13,839,497 B, Blender-inspected) (13,839,497 B)
- Issues:
  - Clay/untextured export: GLB body materials 'Torso-4', 'Face-3', 'Legs-3', 'Arms-3', 'Genitalia-1' have NO texture; original body materials each carry 5 images (diffuse, bump, normal, specular, SSS). GLB has exactly 1 image ('Image') vs original 45 images.
  - Missing meshes: GLB contains only merged 'geometry' (body, 6 primitives, body materials only) plus 20 'CS_Rift_S0_Skelmesh.md' carbine pieces; original outfit/hair pieces are absent as geometry: 'Astra_Hair', 'Astra_Shoes', 'Astra_Shirt', 'Astra_Pants', 'Astra_Vest', 'Astra_Hood', 'Astra_Glove', 'Astra_Bracelet', 'Astra_Earrings', 'Astra_Equipment', 'Astra_Eyes/EyeShadow/EyesReflect', 'Astra_FaceThings/HairThings/HandThing', 'Astra_Eyelashes1/2', 'Astra_MouthParts', 'Astra_Arm'. No footwear in the GLB although the original has 'Astra_Shoes' (bare-feet-vs-footwear defect).
  - Foreign animation: GLB animation 'TOBI_u_1_2_WHtimed' (1 s) is not in the original action list (original: 'Armature_Astra' single-frame, 'Armature_Astra.001' single-frame, 'PoseLib' 1–5). Tobi is a different character name; this clip does not come from the Astra original.
- Evidence / notes:
  - Rig matches exactly: GLB 'Armature_Astra' 1099 joints = original 1099 bones (original also has 'Carbine S0' 15 bones and 'metarig' 299 bones; GLB skin list shows only Armature_Astra).
  - Original actions Armature_Astra / Armature_Astra.001 / PoseLib are all present in the GLB (plus the foreign TOBI clip).

### Rahkasa — PASS (STAGED)

- GLB source: `all-models-work/phone-glbs/rahkasa_phone.glb` → dest `examples/rahkasa/Rahkasa.glb`, 51,012,464 B
- GLB: 2 meshes, 4 materials, 7 images, skins [('RahkasaRIG', 975), ('RahkasaRIG_Deform', 134)], animations []
- GLB mesh names: NurbsPath, ReVAmped_body_base_female_standard
- GLB images: Rahkasa_Hair_BaseColor, Rahkasa_Hair_Normal, Rahkasa_Body_Emission, Rahkasa_Body_BaseColor, Rahkasa_Head_Emission, Rahkasa_Head_BaseColor, Rahkasa_Eyes_BaseColor
- Original: browser_downloads/sess-1454347494/browser-download-20261103T010712.710408734Z-8-Rahkasa.blend (11,017,893 B, Blender-inspected) (11,017,893 B)
- Evidence / notes:
  - Nodes match original: 'RahkasaBody' and 'RahkasaHair' (mesh-data names differ — 'ReVAmped_body_base_female_standard' and 'NurbsPath' — but node names and materials are the original ones).
  - Images: GLB 7 = all 7 original data images (Body/Head BaseColor+Emission, Eyes BaseColor, Hair BaseColor+Normal; the 8th original image is Blender's 'Render Result', not a texture). All 4 GLB materials textured.
  - Rigs: GLB RahkasaRIG 975 = original 975; RahkasaRIG_Deform 134 vs original 133 (+1, noted). Morph targets 294 = 98 shapekeys × 3 body primitives (original body 99 shapekeys incl. base). Original actions [] and GLB 0 animations.

### Milking machine v1.03 — ISSUED (STAGED)

- GLB source: `lane3-props/phone-glbs/milking_machine_v1.03_phone.glb` → dest `examples/props/milking_machine_v1.03.glb`, 26,242,976 B
- GLB: 26 meshes, 27 materials, 7 images, skins [('Armature', 38)], animations []
- GLB mesh names: Cylinder.004, Cylinder.015, Cube, Cube.017, Cube.006, Cylinder.022, Cylinder, Circle, Cube.001, Circle.002, Cube.005, Circle.007, Cylinder.001, Cylinder.010, Cube.004, Cube.003, Cylinder.006, Cross Joint.001, Circle.011, BezierCurve, Plane.002, BezierCurve.005, BezierCurve.004, BezierCurve.002, BezierCurve.003, BezierCurve.001
- GLB images: None_Normal_OpenGL, None_BaseColor, None_Metallic.png-None_Roughness.png, guage meter, iron brushed_normal, iron brushed_albedo, iron brushed_metallic-iron brushed_roughness
- GLB untextured materials: Reservior, Cup, Seal, Painted Metal WHite, Brushed metal, screw metal, Tubing.002, White plastic, Hole, Painted Metal Light Blue , Grip Rubber, Brushed Aluminium, Brass, Black plastic, Rubber.001, Milk, Cable, Grey plastic, Metal Bar, Rubber, Painted Metal Yellow, Material.003, Tubing.001, Tubing
- Original: browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRVjL.blend (37,834,254 B, Blender-inspected) (37,834,254 B)
- Issues:
  - Missing texture images: original textured materials 'Grip Rubber' and 'White plastic' used the 'Handle' image, and 'Material.001' used 'Wheel' — all three GLB materials are untextured and 'Handle'/'Wheel' are absent from the GLB's 7 images (GLB 7 vs original 13, incl. the studio HDR which is not a part texture).
  - GLB merges some maps ('None_Metallic.png-None_Roughness.png', 'iron brushed_metallic-iron brushed_roughness') where the original kept them separate — recorded, not itself counted as a missing texture.
- Evidence / notes:
  - All 26 original meshes present by GLB node name (Connector back, Cups, Electric Engine, Electrical Outlet, Frame, Gauge, Lid, Milk can Glass/Metal, Milk Center/In Tank/level/slider, Plug, Regulator, Reservior, Switch, Switch Box, Vacuum Pump, Wheel Front, Wheels Back, Cable, Floor, Gauge Tube, PumpTube L/R, Reservior Tube, Vacuum Tube).
  - Rig: GLB 'Armature' 38 joints vs original 37 bones (+1, noted). 0 animations = 0 original actions. Original shapekeys (Cups 15, slider 2) vs GLB 57 morph targets.
  - Provenance title: 'Interrupting Octopus' Milking Machine' — https://smutba.se/project/f708291d-f53d-4c70-9b31-709caa20b22a (title mapping only; creator/licence not recovered).

### Conduit (favorite) — PASS (STAGED)

- GLB source: `failed-unverified-2026-11-03/exports/conduit_phone.glb` → dest `examples/conduit/Conduit.glb`, 44,804,972 B
- GLB: 10 meshes, 40 materials, 44 images, skins [('hair', 7), ('conduit upper kit', 18), ('Rig', 663)], animations []
- GLB mesh names: Flow II_66417, left ear piercing-1, right ear piercing-1, hair_3532, conduit upper kit_6675, conduit kit-1, suit_11929, Genesis8Female, Genesis8FemaleEyelashes, BodyHarness REDUX
- GLB images: Art_FlowSuit_03B, Art_FlowSuit_03T, conduit_base_body_emissiveTexture, conduit_base_body_specTexture, conduit_base_body_normalTexture, conduit_base_body_albedoTexture, conduit_base_body_glossTexture, conduit_base_hair_specTexture, conduit_base_hair_normalTexture, conduit_base_hair_albedoTexture, conduit_base_hair_glossTexture, conduit_base_kit_emissiveTexture, conduit_base_kit_specTexture, conduit_base_kit_normalTexture, conduit_base_kit_albedoTexture, conduit_base_kit_glossTexture, conduit_base_gear_emissiveTexture, conduit_base_gear_specTexture, conduit_base_gear_normalTexture, conduit_base_gear_albedoTexture, conduit_base_gear_glossTexture, SG_Torso_N, torso dfs, SG_Face_N, face dfs, G8FBaseMouthMapB_1005, G8FBaseMouthMapD_1005, SG_Legs_N, legs dfs, SG_Arms_N, arms dfs, G8FBaseEyesB_1007, eyes conduit, G8FBaseArmsMapS_1004, G8FBaseArmsMapB_1004, G8FBaseLegsMapS_1003, G8FBaseLegsMapB_1003, G8FBaseEyelashes_1006, BHarness_bump03, BHarness_tex03, BHarness_met03-BHarness_rough03, BHarness_bumpA03, BHarness_texA03, BHarness_metA03-BHarness_roughA03
- GLB untextured materials: Ruffle_Top-1, EyeMoisture-3, Cornea-2, EyeMoisture-4
- Original: browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar (540,977,380 B) + extracted keep-working-100/extracted/conduit/Conduit Model.blend (635,180,277 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json (recovery export report) (540,977,380 B)
- Evidence / notes:
  - GLB matches its own recovery export report exactly: 10 meshes, 44 images, 40 materials (36 textured), skins hair 7 / conduit upper kit 18 / Rig 663, 0 animations.
  - The 4 untextured GLB materials ('Ruffle_Top-1' plain colour in source, 'EyeMoisture-3', 'Cornea-2', 'EyeMoisture-4' no texture in source) match the source, so they are not defects.
  - Known limitations recorded (not Pond-taxonomy defects): 1468 source shape keys NOT baked into the GLB (morphs_in_glb=false); source textures relinked and reduced to max 1024 px; 116/119 source images loaded (missing: 1 EXR light file ×2, Render Result).
  - Original action list unverified (LARGE-LOAD); no missing-action claim is made. Provenance: creator lacoux3d, CC BY 4.0 (per exports.json).

### Melanie Hazelton (favorite) — PASS (STAGED)

- GLB source: `failed-unverified-2026-11-03/exports/melanie_phone.glb` → dest `examples/melanie/Melanie.glb`, 80,391,596 B
- GLB: 41 meshes, 79 materials, 64 images, skins [('MEL BIG PONYTAIL RIG', 4), ('MEL HAIR BRAIDS RIG', 4), ('MEL HAIR SIDE BANGS RIG', 8), ('LBF RIG', 436), ('MEL AFRO RIG', 39)], animations [('LBF RIGAction', 4.461426258087158)]
- GLB mesh names: Cube.002, Cube.004, CGLO Coat G9, Vert.001, 80FD5747496750.002, MEL BIG PONYTAIL, MEL HAIR BRAIDS, HAIR_HUM_F_Braids_Short_D_Mesh.001, PanG9, PanG9.001, BraG9, Plane.007, Elise_Bracelets, Plane.003, Torus.002, Plane.006, Plane.008, CGLO Coat G9.001, Cube.005, LB, CGLO Pants G9, Cube.001, Torus, Plane.001, LOOD EYES, LOOD LASHES.001, LOOD DOCS.004, MEL CHOKER, Mesh.001, dForce Y2K Tee for Genesis 9updatedUV, dForce Y2K Tee for Genesis 9updatedUV.001, Torus.004, Torus.001, Torus.003, SMJeansShorts2.001, spikechoker, Cube, LOOD LASHES, HAIR_HUM_M_Afro_Short_C_Mesh.002, Plane.002, Plane.015
- GLB images: CGLO_Coat_Normal, CGLO_Coat_Basecolor02, CGLO_Coat_Metallic-CGLO_Coat_Roughness, CLOVER LOGOS, Used Metal_normal, Used Metal_metallic.jpg-Used Metal_roughness.jpg, HAIR_Curly_Short_A_MSKA, HAIR_Curly_Short_A_MSKA, HAIR_Afro_A_MSKA, HAIR_Afro_A_MSKA, HYBikiniPanV9, HYBikini3PanGr, HYBikini3PanTr, leopard pattern-HYBikini3PanTr, HYBikiniBraV9, HYBikini3BraGr, HYBikini3BraTr, leopard pattern-HYBikini3BraTr, LIGHTNING W CROWN N, LIGHTNING W CROWN x, FLAG PATCH_normal, FLAG PATCH, FACEEEE_Face_Normal, JUNORAW1, FACEEEE_Face_OcclusionRoughnessMetallic, LOODHEADTEX, LOODBODYTEX, LOODARMSTEX, LOODLEGSTEX, LOODNAILSTEX, G9GP_NormalMap, CGLO_Pants_Normal, CGLO_Pants_Basecolor01, CGLO_Pants_Metallic-CGLO_Pants_Roughness, CGLO_Pants_Opacity, CGLO_Pants_Roughness, Base_Tee_Normal, BADBRAINS LOGO, Base_Tee_Roughness, genesis9_eyes_sclera_02_nm, genesis9_eyes_iris_04, T_1050001_Hair_D-T_1050001_Hair_M, Leather032_2K_Normal, Leather032_2K_Color, Leather032_2K_Roughness, 3DStyle_CB_Top_Border_Stitches_B_NORM, 3DStyle_CB_Holder_B, LOOD SHOE LOGO2, Fabric_Emissive, Fabric_Normal, Fabric_BaseColor-Fabric_Alpha, Fabric_Metallic-Fabric_Roughness, 3DStyle_CB_Sole_Stries, 3DStyle_CB_Stitches_Top_Sole_White, 3DStyle_CB_Stitches_Top_Sole, BCHokerG9_BaseB, Base_Tee_Diffuse, DEATH GRIPS LOGO, SM_TShorts2_G1, SM_TShorts2_B301, SM_TShorts2_D301-SM_TShorts2_Op301, SM_JButton2_N, SM_JButton2_D, SM_JButton2_M-SM_JButton2_B
- GLB untextured materials: Brace Metal 1, Brace Metal 2, AFRICA NECKLACE STRING, AFRICA NECKLACE 1, AFRICA NECKLACE 2, AFRICA NECKLACE 3, AFRICA NECKLACE 4, Glasses_Frame1, Glasses_Frame2, Glasses_Glass, Glasses_Metal, Metal-5.001, Pearl-1.001, BROWS, gold jewelry, G STRING, tongue, Brace Metal Wire, Braces Rubber, LACE PLASTIC, SHOE LACE METAL, SHOE STRIPS, MAIN SHOE, MAIN SHOE WHITE, MAIN SHOE LACES, ChokerBody-8
- Original: browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend (355,661,664 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json (355,661,664 B)
- Evidence / notes:
  - GLB matches its recovery export report: 41 meshes, 64 images, 79 materials, skins LBF RIG 436 / MEL AFRO 39 / BIG PONYTAIL 4 / BRAIDS 4 / SIDE BANGS 8, 1 animation 'LBF RIGAction' (4.46 s) = the source's single action.
  - Footwear present: 'LOOD DOCS.004' (boots) in the GLB mesh list. Hair systems present (BIG PONYTAIL, BRAIDS, AFRO meshes).
  - Untextured GLB materials are explained in the export report: mostly metal/glass/plain-colour materials plus materials whose textures are genuinely absent from the source (Nike Air UDIM maps, glasses scratch/noise, Africa necklace, Bad Brains tee maps — creator-machine paths, never packed; 18 genuinely-missing image links removed from the working copy).
  - Known limitations (not Pond-taxonomy defects): 113 source shape keys NOT baked; packed textures scaled to 512 px and repacked; 135 cs_* rig-widget objects stripped (not character geometry). Licence CC BY-NC-ND 4.0 (per exports.json).

### Kasumi (favorite) — PASS (STAGED)

- GLB source: `failed-unverified-2026-11-03/exports/kasumi_phone.glb` → dest `examples/kasumi/Kasumi.glb`, 45,008,308 B
- GLB: 68 meshes, 113 materials, 110 images, skins [('Kasumi_rig', 875)], animations []
- GLB mesh names: Genesis8Female, 40_outfit katana a_0.1_16_16, Mesh20, Mesh14, Куб.002, 7_face eyelashes upper_0.1_16_16, 40_face eyebubble_0.1_16_16, 7_face eye shadow_0.1_16_16, 40_face teeth_0.1_16_16, Bella Bleu Leftbracelet, Cutie-Bracelets-Gen8_1992, 24_suitb5_0.6_0_0, 24_suitb3_0.6_0_0, G3 Pantyhose_5176, 24_shoes_0.8_0_0, 24_suitc1_0.8_0_0.001, NyaoCollar_10792, p3dHotWorkNecklace_25414, Pearls_11274, p3dSG3_Choker_3290, nSailorDress_10063, GMPdress_21334, Bella Bleu Right Earring, p3dHotWorkEarR, RN MintoGlasses C_14344, huTchGlasses_13884, 25_hairbase2_0.3_1_1, 25_hairbase2_0.3_1_1.001, 24_ribb2_0.5_1_1, 24_ribb_0.5_1_1, 25_hairback010_0.3_1_1, 25_hair2_0.3_1_1, TessaLingerieBra_9553, TessaLingerieGarterbelt_16830, Pubic24_65898, DH_Panties, 223_22723, 223_22723.001, Shoes_&_Heel_foot_zero2_8018, p3dSG3_Skirt_8532, GrungeSchoolgirl_BikiniTank_3752, AS8_HighHeels_14336, Sexy Shoes_8944, JooJoo Sneakers C_47708, socouturestockings_g8f_R_1827, 24_bikini_0_0_0, MicroSwimsuit_8554, 40_bikini a_0.8_16_16, 40_outfit normal a_0.1_16_16, 41_outfit normal d_0.1_16_16, sweetnothing_bra_g3f_3629, babekini top_4750, 25_Metal_1.5_1_1, XF-Pretty Swimsuit, 40_outfit base c_0.1_16_16, 40_outfit base c_0.1_16_16.002, 40_outfit base c_0.1_16_16.001, 40_outfit base h_0.1_16_16, 40_outfit base c_0.1_16_16.003, 40_outfit tare front_0.1_16_16, Mesh12, Mesh12.001, Mesh13, Mesh13.001, Mesh12.002, Mesh12.003, 40_outfit tare front_0.1_16_16.001, Genesis8Female.001
- GLB images: DOA_Body_N, DOA_Torso_D6, DOA_Body_S, FWSANancyArms_1004, FWSANancyLegs_1003, o-l_nrm, o-l_basecontrast, o-l_spec, o-i_nrm, MPR_Muscle_Character_KASCOS008_katana_kidsnmh, MPR_Muscle_Character_KASCOS008_katana_kidsalbcontrast, MPR_Muscle_Character_KASCOS008_katana_kidsalb, eyelashes_upper, eyelashes_lower, face_nrm, face_basecontrast, eyeshadow, face_base, bbbracelet l base 01, bbbracelet r base 01, llf-cutie-braceletpink, MPR_Muscle_Character_MAICOS014_a01_kidsnmh, L_12edit, L_12sedit, fishnet4_tr, fishnet3_d-fishnet4_tr, L_19n, L_19edit, MPR_Muscle_Character_MAICOS014_c01_kidsnmh, L_16edit, nyaoaccessories_01t, bbearrings base 01, kas_pony_01_nrm, kas_pony_04_nrm, kas_pony_04_spe, kas_pony_03_nrm, kas_pony_02_nrm, kas_pony_02_spe, kas_pony_05_nrm, kas_pony_05_spe, kas_fronthair_nrm, kas_ponyribbon_nrm_N, kas_ponyribbon_basecontrast, kas_backhair_nrm, kas_hairbase_nrm, kas_hairbase_spe, kas_hair_nrm, kas_rib_nrm, kas_rib_base, kas_tail_nrm, kas_tail_spe, tessalingeriebranm, p3dhotworkbratr, 01_glamoroustessalingeriegarterpanties, 04_glamoroustessalingeriestockings, 0901-blouse-ribon-bump, 0901-blouse-ribon-01, 0901-blouse-ribon-01-0901-blouse-ribon-opacity1, black_l_shoes_base_color, 11Sweater_NormalDetail, 11Sweater_Detail, black_r_shoes_base_color, 0901-skirt-bump, 0901-skirt-012, grungeschoolgirl_01bikinitank_normal, grungeschoolgirl_bikinitanktr01, sexyshoet_black, sexyshoetyellow, sexyshoett_black, black_normal_opengl, black_base_color, black_r_normal_opengl, black_r_base_color, socouture01, All_bikini_nrm, 11pioneer_harness_back_n, bikini_nrm, bikini_base, bikini_base, o-a_nrm, o-a_base, o-b_nrm, o-b_base, sweetbratrans4, All_bikini_nrm, All_bikini_base, All_metal_base, xf_bs2__n, o-a_nrm, o-a_basecontrast, o-f_nrm, o-f_basecontrast, o-h_nrm, o-h_basecontrast, o-m_nrm, o-m_base, o-k_nrm, o-k_basecontrast, o-k_spec, o-g_nrm, o-j_nrm, o-e_nrm, o-b_spec, o-b_nrm, o-b_basecontrast, MPR_Muscle_Character_KASCOS008_a01_kidsnmh, MPR_Muscle_Character_KASCOS008_a01_kidsalb_contrast, o-h_base, MPR_Muscle_Character_KASCOS008_c01_kidsnmh, MPR_Muscle_Character_KASCOS008_b01_kidsalb
- GLB untextured materials: string, Suit_Bunny_Metall, NyaoCollarRibbon, NyaoCollarBell, Stone.002, Metal, Pearls.001, Base.002, Metal.001, Top, Lines, Cloth#1.001, bow.001, Glasses_Frame_Alt, Glasses_FrameBack, Glasses_Lens, EndPieces, Temples, Ribbon 1, plastic, pubic_hair.001, cloth.002, V7SHeels_Sole1, V7SHeels_Sole2, V7SHeels_Metal, BraTrim, Cloth, Bikini_Cloth, Bikini_Strap, Сostume_Classic_2_2
- Original: browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend (350,636,704 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json (350,636,704 B)
- Evidence / notes:
  - GLB matches its recovery export report: 68 meshes, 110 images, 113 materials (83 textured), skin Kasumi_rig 875, 0 animations.
  - Footwear present in abundance: '24_shoes', 'Shoes_&_Heel_foot_zero2', 'AS8_HighHeels', 'Sexy Shoes', 'JooJoo Sneakers' meshes. Hair, glasses, outfits, accessories present.
  - Known limitation (not a Pond-taxonomy defect): 252 source shape keys NOT baked into the GLB. Original action list unverified (LARGE-LOAD); no missing-action claim is made.
  - Provenance title: "Arhoangel's Kasumi (Dead Or Alive)" — https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e (title mapping only; licence not recovered).

### Chun-li Summer (favorite) — PASS (STAGED)

- GLB source: `failed-unverified-2026-11-03/exports/chunli_summer_phone.glb` → dest `examples/chunli-summer/ChunliSummer.glb`, 18,728,556 B
- GLB: 13 meshes, 56 materials, 26 images, skins [('Chun-Li_Hair', 14), ('Rig', 670)], animations []
- GLB mesh names: caypantiesg8f_250, Chun-Li S4_Earrings-1, Chun-Li_Hair_99994, caystockingsrg8f_1771, caysuitg8f_7840, Genesis8Female, Chun-Li S4_Belt_4310, Chun-Li S4_Legband_2954, Chun-Li S4_Shoes_19787, Chun-Li S4_Suit_23063, Chun-Li S4_Wristwraps_1868, Chun-Li_Brows_3360, Chun-Li_Lash_7118
- GLB images: cay_struct_bump, cay_stockings_trans, Chun-Li_Suit_Bake1_PBR_Roughness, Chun-Li_Suit_Bake1_PBR_Normal, Chun-Li_Suit_Bake1_PBR_Diffuse, Chun-Li_Suit_Bake1_PBR_Metalness-Chun-Li_Suit_Bake1_PBR_Roughness, esf004_000_02_Hair_ATOS_R.png, Chun-Li_Hair_Bake1_PBR_D-esf004_000_02_Hair_ATOS_R_png, Chun-Li_Hair_Bake1_PBR_Metalness-esf004_000_02_Hair_ATOS_R_png, Chun-Li_Hair_Bake1_PBR_Diffuse, Chun_LiG8_Torso_D0, Chun_LiG8_Head_D, G8F_Mouth_DPS_B, Chun_LiG8_Mouth_D, Chun_LiG8_Legs_D, Chun_LiG8_Arms_D, Chun_LiG8_Eyes_B, Chun_LiG8_Eyes_D0, Chun_LiG8_Arms_R, Chun-Li_Nails_B, Chun_LiG8_Legs_R, Chun-Li_Nails_B00, Chun-Li_Lash_Bake1_PBR_Roughness, Chun-Li_Lash_Bake1_PBR_Normal, Chun-Li_Lash_Bake1_PBR_D-Chun-Li_Lash_Bake1_PBR_Alpha, Chun-Li_Lash_Bake1_PBR_Metalness-Chun-Li_Lash_Bake1_PBR_Roughness
- GLB untextured materials: Metals-1, BowsCenter-5, BowsCenter-6, BowsCenter-8, BowsCenter-9, BowsCenter-7, EyeMoisture-2, Cornea-2
- Original: browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar (482,206,622 B) + extracted keep-working-100/extracted/chunli-summer/Chunli Summer .blend (363,405,392 B) — LARGE-LOAD, not opened; comparison basis is failed-unverified-2026-11-03/exports/exports.json (482,206,622 B)
- Evidence / notes:
  - GLB matches its recovery export report: 13 meshes, 26 images, 56 materials (48 textured), skins Chun-Li_Hair 14 / Rig 670, 0 animations.
  - Footwear present: 'Chun-Li S4_Shoes_19787' (20,129 verts). Hair, suit, belt, legband, wristwraps, earrings, brows, lashes, stockings all present.
  - Known limitation (not a Pond-taxonomy defect): 1646 source shape keys NOT baked. Original action list unverified (LARGE-LOAD); no missing-action claim is made.
  - Provenance title: 'Chun-li Summer Outfit' — https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80 (title mapping only; licence not recovered). Summer version only.

### Jessy 2.0 (favorite) — ISSUED (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/jessy_phone.glb` → dest `examples/jessy/Jessy.glb`, 15,701,368 B
- GLB: 8 meshes, 8 materials, 7 images, skins [('Rig.BloodySussy', 526), ('Rig.Base.BloodySussy', 104)], animations [('Esfera_acción.003', 0.39063382148742676), ('Esfera_acción.008', 0.39063382148742676), ('Esfera_acción.009', 0.39063382148742676), ('Esfera_acción.010', 0.39063382148742676)]
- GLB mesh names: Esfera.008, Esfera.004, Esfera.015, Esfera.013, Esfera.014, Esfera.016, Esfera.017, Cubo.001
- GLB images: JessyHair, dfdf6c501361c77a39e0262fc11d0076, Jessy.Skin, Condensation_Roughness_Mix, Clothes.Tex, fabric-seamless-texture-normal-map-d-texturing-programms-can-be, jessy_eye4
- GLB untextured materials: Teeth, Oscuro
- Original: browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend (27,588,506 B, Blender-inspected) (27,588,506 B)
- Issues:
  - Missing texture images (minor): GLB has 7 images vs original 10 — 'CondensationNormal.jpg' and 'seamless-human-skin-normal-map_550v550.jpg' are absent (GLB keeps a combined 'Condensation_Roughness_Mix' and the fabric normal map; 'Render Result' is not a texture).
- Evidence / notes:
  - All original character nodes present in the GLB, including footwear: node 'Jessy.Tennis' (mesh data renamed 'Cubo.001', 750 verts) — no bare-feet defect. Other nodes: Jeesy.Hair, Jessy.Body, Jessy.Bra, Jessy.Eye.L/R, Jessy.Pants, Jessy.shirt (mesh-data names Esfera.* are a working-file rename; node names and materials are the original ones).
  - Rigs: GLB Rig.BloodySussy 526 vs original 525 (+1, noted); Rig.Base.BloodySussy 104 = original 104. Animations: GLB 4 'Esfera_acción' clips = the original's only non-camera actions (Area/Camera actions correctly excluded).
  - Materials match: GLB 8 materials are the original's (Material.002, Jessy.Skin, Jessy.Noshine, Teeth, Oscuro, Skin.Clothes.Jessy.001, Jessy.Eye, Skin.Clothes.Jessy); Teeth/Oscuro untextured in both. GLB morph targets total 240 vs original shapekeys Body 46 / Bra 29 / Pants 17 / shirt 17.

### Lae'zel female (clay) — ISSUED (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `real-model-demo-v2/laezel_real.glb` → dest `examples/laezel/Laezel.glb`, 4,756,452 B
- GLB: 2 meshes, 7 materials, 0 images, skins [('BG3 Female Rig', 418)], animations [('BG3 Female Rig.001|Scene', 5)]
- GLB mesh names: BG3 Eye Moisture Mesh, BG3 Female Mesh
- GLB images: (none)
- GLB untextured materials: BG3 Eye Moisture, Female Githyanki Body, Female Githyanki Fingernails, Female Githyanki Toenails, Female Eyelashes, Lae'zel Eyes, Lae'zel Head
- Original: real-model-demo-v2/_laezel/Lae'zel.blend (675,653,991 B) + lane11-work/laezel/laezel_src.blend (same size) — LARGE-LOAD, not opened; clay status per prior inventory report (675,653,991 B)
- Issues:
  - Clay/untextured export: GLB has 0 images and all 7 materials untextured ('BG3 Eye Moisture', 'Female Githyanki Body', 'Fingernails', 'Toenails', 'Female Eyelashes', "Lae'zel Eyes", "Lae'zel Head"). The textured version is still owed (prior report's caveat, confirmed here by GLB parse).
- Evidence / notes:
  - Meshes present: 'BG3 Female Mesh' (26,879 verts) + 'BG3 Eye Moisture Mesh'. Rig name 'BG3 Female Rig' 418 joints. 1 animation 'BG3 Female Rig.001|Scene' (5 s). Original action list unverified (LARGE-LOAD); no missing-action claim beyond the texture defect.
  - Provenance title: "Lae'zel - (Baldur's Gate 3)" — https://smutba.se/project/d441579f-a611-42d9-bfa8-40f50984387d (title mapping only; licence not recovered). Female file is the default; the FUTA file is a separate switchable mode and is out of this audit's scope.

### GoldenThumbs — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `lane2b-work/goldenthumbs_phone_clip.glb` → dest `examples/goldenthumbs/GoldenThumbs.glb`, 876,948 B
- GLB: 2 meshes, 1 materials, 0 images, skins [('rig', 706)], animations [('AUTHORED_step_sway_loop', 2.8333333333333335), ('EmptyAction', 1)]
- GLB mesh names: Plane, CharacterMesh
- GLB images: (none)
- GLB untextured materials: GroundMaterial
- Original: hold-none-work/held-back/goldenthumbs_rigged.blend (3.9 MB, Blender-inspected) (3,900,000 B)
- Evidence / notes:
  - GLB 0 images is NOT a defect: the original has no material images at all (only Blender's 'Render Result'). GLB material 'GroundMaterial' untextured, consistent with the original.
  - Meshes: GLB 'Plane' (4 verts = Ground) + 'CharacterMesh' (1306 verts) = original 'Ground' + 'Character'. Rig: GLB 'rig' 706 = original 'rig' 706 (original also has 'metarig' 159, not in the GLB).
  - Animations: original action 'EmptyAction' (1–31) is present in the GLB; 'AUTHORED_step_sway_loop' is an added clip, not a missing-action defect.

### Studio Female — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `lane2b-work/studio_female_clip.glb` → dest `examples/studio-female/StudioFemale.glb`, 3,531,488 B
- GLB: 3 meshes, 1 materials, 0 images, skins [('rig', 706)], animations [('AUTHORED_step_sway_loop', 2.8333333333333335)]
- GLB mesh names: GEO-body_female_realistic, GEO-body_female_realistic.eye.L, GEO-body_female_realistic.eye.R
- GLB images: (none)
- GLB untextured materials: StudioFemaleSkin
- Original: no-homework-work/studio-female/studio-female-realistic-rigified.blend (14 MB, Blender-inspected) (14,000,000 B)
- Evidence / notes:
  - GLB 0 images is NOT a defect: the original has no material images (only 'Render Result'); GLB material 'StudioFemaleSkin' untextured, consistent.
  - Meshes match exactly: 'GEO-body_female_realistic' (42,340 verts) + eye L/R (2176 each). Rig: GLB 'rig' 706 = original 'rig' 706 (plus original 'metarig' 159, not in GLB).
  - Original actions [] — the GLB's single 'AUTHORED_step_sway_loop' is an added clip, not a missing-action defect.

### Build-A-Bod Female — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `lane2b-work/buildabod_phone_clip.glb` → dest `examples/buildabod/BuildABod.glb`, 1,682,040 B
- GLB: 1 meshes, 0 materials, 0 images, skins [('armature', 174)], animations [('AUTHORED_step_sway_loop', 2.8333333333333335)]
- GLB mesh names: G3F
- GLB images: (none)
- Original: real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend (104 MB, Blender-inspected; original download browser-download-20261102T210615.854597374Z-1-BuildABod_Female_1_3.7z, 4,386,706 B) (104,000,000 B)
- Evidence / notes:
  - Mesh 'G3F' (23,890 verts), rig 'armature' 174 bones, 0 images, 0 materials — all match the original exactly (original: G3F mesh, armature 174, no materials, no images, no actions).
  - Recorded limitation (not a Pond-taxonomy defect): original G3F has 277 shapekeys; GLB has 0 morph targets. GLB animation 'AUTHORED_step_sway_loop' is an added clip (original actions []).

### Wolf womens — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `hold-none-work/phone-glbs/wolf_womens_phone.glb` → dest `examples/wolf-womens/WolfWomens.glb`, 3,342,616 B
- GLB: 24 meshes, 15 materials, 8 images, skins [], animations [('AUTHORED_idle_60', 0.22313597798347473)]
- GLB mesh names: Object_10, Object_11, Object_14, Object_15, Object_16, Object_17, Object_18, Object_19, Object_20, Object_21, Object_12, Object_13, Object_22, Object_23, Object_0, Object_1, Object_2, Object_3, Object_4, Object_5, Object_6, Object_7, Object_8, Object_9
- GLB images: Image_5, Image_4, Image_6, Image_7, Image_1, Image_2, Image_3, Image_0
- GLB untextured materials: Paws, Mouth, Claws, Ears, Black, Eyes
- Original: browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the-wolf-rig-blender-womens-version-porn.zip (37,448,458 B) — original is a Sketchfab GLB; phone GLB compared against the Sketchfab source profile (24 meshes, 8 images, 0 skins, 0 animations) (37,448,458 B)
- Evidence / notes:
  - Meshes: GLB 24 meshes = original Sketchfab 24 meshes (Object_0–Object_23, incl. Hair, Hat, Cloth nodes). Images: GLB 8 = original 8. Skins: none in either (the original womens version is unrigged).
  - Note (not a defect): the GLB's only animation 'AUTHORED_idle_60' (0.22 s) targets only the 'Sketchfab_model' root translation — it is a root bob, not a skeletal idle, because there is no rig to animate. Original animations: none.

### Wolf werewolf — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `hold-none-work/phone-glbs/wolf_werewolf_phone.glb` → dest `examples/wolf-werewolf/WolfWerewolf.glb`, 6,650,388 B
- GLB: 1 meshes, 15 materials, 8 images, skins [('rig', 707)], animations [('AUTHORED_idle_60', 2.5)]
- GLB mesh names: Object_1
- GLB images: Image_0, Image_1, Image_2, Image_3, Image_5, Image_4, Image_6, Image_7
- GLB untextured materials: Paws, Mouth, Claws, Ears, Black, Eyes
- Original: browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the_wolf__rig_blender_werewolf_version.glb (35,225,136 B, GLB-JSON parsed — no Blender needed) (35,225,136 B)
- Evidence / notes:
  - Images: GLB 8 = original 8. Materials: GLB 15 = original 15 (Paws, Mouth, Claws, Ears, Black, Eyes untextured in both).
  - Difference recorded, not a defect: original is 24 separate meshes with NO rig and NO animations; the phone GLB merges them into 1 mesh ('Object_1', 37,073 verts) and ADDS a 707-joint 'rig' plus 'AUTHORED_idle_60' (2.5 s). A rig added where the original had none is the opposite of a rig-mismatch loss.

### Spooki — ISSUED (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/spooki_phone.glb` → dest `examples/spooki/Spooki.glb`, 2,706,916 B
- GLB: 11 meshes, 10 materials, 1 images, skins [('Armature', 284)], animations []
- GLB mesh names: Spooki-Body, Spooki-Eye.L, Spooki-Eye.R, Spooki-Brows, Spooki-Flame, Spooki-Hair, Spooki-Lashes, Spooki-Panties, Spooki-Shirt, Spooki-Sweater, Spooki-Teeth
- GLB images: Image
- GLB untextured materials: Eye, VertexPaint, Sweater
- Original: browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip (9,289,900 B) → extracted Spooki.blend (12,491,752 B, Blender-inspected) (12,491,752 B)
- Issues:
  - Missing texture images (severe): GLB has exactly 1 image ('Image') shared as the metallicRoughnessTexture of every textured material, and NO base-colour texture on any material. Original has 35 images incl. per-part baked diffuse maps: Spooki-Body, Brows, Flame, Hair, Lashes, Teeth, Panties, Sweater diffuse/roughness/specular/SSS + Spooki_Eyes.png + Fabric019_2K_Color/Displacement. None of those diffuse maps is in the GLB.
  - Consequence: GLB materials 'Eye', 'VertexPaint', 'Sweater' are untextured, and the remaining materials sample one shared image instead of their own baked diffuse maps.
- Evidence / notes:
  - All 11 original character meshes present (Spooki-Body, Eye L/R, Brows, Flame, Hair, Lashes, Panties, Shirt, Sweater, Teeth). Rig: GLB 'Armature' 284 = original 284. 0 animations = 0 original actions.
  - Provenance title: 'Spooki The Busty Ghost Aunt [Hyper Breast Model] (GuacamoleMuffler OC)' — https://smutba.se/project/b6a58440-7b80-4c28-9cff-7b510cb5c19d (title mapping only; licence not recovered).

### YeahGal — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/yeahgal_phone.glb` → dest `examples/yeahgal/YeahGal.glb`, 4,818,840 B
- GLB: 30 meshes, 16 materials, 0 images, skins [('Rig', 74)], animations [('AnonRigAction', 1)]
- GLB mesh names: Cube.008, Plane.003, mesh, Cube.006, Cube.007, mesh.004, Plane.008, Plane, Cube, Plane.009, Plane.006, mesh.001, Cube.003, Plane.013, Sphere.004, Vert, Sphere.001, Sphere.003, Cube.002, Cube.012, Plane.004, Plane.016, Plane.001, Plane.010, Plane.005, Cube.011, Cube.024, mesh.003, Cube.004, Plane.002
- GLB images: (none)
- GLB untextured materials: dhead, Shine, shadow, Body, White, SocksShine, Dick, BlackUnlitMaterial, outline, Hoodie, eyes, Shoes, ShoesLine, Bra, Material.002, AssistantEmissionGreenMatGlowing
- Original: browser_downloads/sess-1454347494/browser-download-20261103T005757.567774144Z-1-yeahgal_v2.blend (2,224,563 B, Blender-inspected) (2,224,563 B)
- Evidence / notes:
  - GLB 0 images is NOT a defect: the original has no material images (only 'interior.exr' environment + 'Render Result'). All 16 GLB materials untextured, consistent with the original's flat-colour/vertex style.
  - Nodes match original mesh names (body, boobs, areolas, Blush, brathing, Dick, Eyebrows, eyelashes, fishnets, g-strings, glasses, hairbun, head, hoodie, etc.); mesh-data names in the GLB are generic (Cube/Plane/mesh) but node names are the original ones. Rig 74 = original 74. Animation 'AnonRigAction' (1 s) = original action (frames 0–12).
  - YeahGal correctly lacks the 'bowtie' node that YeahBoy has (matches the originals).

### YeahBoy (existing male, keep only) — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/yeahboy_phone.glb` → dest `examples/yeahboy/YeahBoy.glb`, 5,439,332 B
- GLB: 31 meshes, 17 materials, 0 images, skins [('Rig', 74)], animations [('AnonRigAction', 1)]
- GLB mesh names: Cube.008, Plane.003, mesh, Cube.006, Cube.007, Cube.001, mesh.004, Plane.008, Plane, Cube, Plane.009, Plane.006, mesh.001, Cube.003, Plane.013, Sphere.004, Vert, Sphere.001, Sphere.003, Cube.002, Cube.012, Plane.004, Plane.016, Plane.001, Plane.010, Plane.005, Cube.011, Cube.024, mesh.003, Cube.004, Plane.002
- GLB images: (none)
- GLB untextured materials: dhead, Shine, shadow, Body, Black, White, SocksShine, Dick, BlackUnlitMaterial, outline, Hoodie, eyes, Shoes, ShoesLine, Bra, Material.002, AssistantEmissionGreenMatGlowing
- Original: browser_downloads/sess-1454347494/browser-download-20261103T010033.941397608Z-4-yeahboy.blend (2,316,541 B, Blender-inspected) (2,316,541 B)
- Evidence / notes:
  - Same profile as YeahGal: 0 images consistent with the original (no material images); rig 74 = original 74; 'AnonRigAction' present; nodes match original mesh names, including 'bowtie' (present in the YeahBoy original, absent in YeahGal's).
  - Kept only per the standing collection rule (existing males kept, no new males added).

### HTST variant2 — ISSUED (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `lane3-props/phone-glbs/htst_variant2_phone.glb` → dest `examples/props/htst_variant2.glb`, 14,503,888 B
- GLB: 14 meshes, 15 materials, 10 images, skins [('Condom Packaged Armature', 2), ('Condom Packaged String Armature', 7), ('DildoK2Rig', 9), ('DildoK2Rig.002', 5), ('Gag Rig', 53), ('DildoK2Rig.001', 5)], animations [('DildoK2RigAction', 0.017500000074505806), ('DildoK2RigAction.002', 0.017500000074505806), ('DildoK2RigAction.001', 0.017500000074505806)]
- GLB mesh names: Plug, Condom Packaged Mesh, Condom Packaged String Mesh, Cylinder.002, Cylinder.001, Cylinder.004, Circle.002, unnamed_1_ball_gag_metal_mesh, Circle, unnamed_1_ball_gag_leather_mesh, mesh, Cylinder.003, Circle.011, Plug.001
- GLB images: Colorful-Candy-Corn-PNG-Image, 24_package1_5_0_0_n, IMG_2171, Untitled_3, gag_ball_v2_n_png_b78e8260, gag_ball_v2_d_png_78737cb8, rock_06_nor_4k, rock_06_diff_1k, rock_06_rough_1k, IMG_2170 (2)
- GLB untextured materials: dildo.001, Main, GlowEye, Orange, Holes, Pumpkin, Pumpkin Plug, Plug TOT
- Original: browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend (10,588,951 B, Blender-inspected) (10,588,951 B)
- Issues:
  - Foreign materials (minor): GLB materials 'Main', 'GlowEye' and 'dildo.001' do not exist in the original's 12 materials; GLB also adds 'DildoK2Rig.001' (5 joints) and 'DildoK2Rig.002' (5 joints) beside the original 'DildoK2Rig' (9), and ships 3 near-zero-length 'DildoK2RigAction' clips (0.0175 s) where the original has 1 action at 0 frames. No original content is missing, so this is minor — but the extras are not from the HTST original.
- Evidence / notes:
  - All original nodes present (Candycorn, Condom Packaged Mesh/String, meshdildoBalls, meshdildoNoBalls ×3, Pumpkin ×3, Gag, Rings, Straps, ToT). All original textured materials present and textured in the GLB (ball_gag_leather/metal, CondomPackage, dildo incl. 'Untitled_3', Material.002, Plug Candy, Stem); original untextured materials (Holes, Orange, Plug TOT, Pumpkin, Pumpkin Plug) are untextured in the GLB too.
  - Images: GLB 10 vs original 12 (difference is 'Render Result' plus the rock 4K maps downscaled to 1K in the GLB: rock_06_diff_1k/rough_1k vs original diff_4k/Disp_4k). Core rigs match: Condom Packaged 2, String 7, Gag Rig 53.

### OWTBP — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/owtbp_phone.glb` → dest `examples/props/owtbp.glb`, 3,364,816 B
- GLB: 11 meshes, 15 materials, 14 images, skins [], animations []
- GLB mesh names: Plug, IMG_2703.001, Plug.001, Plug.002, Plug.003, IMG_2703, st,small,507x507-pad,600x600,f8f8f8.u3, image.001, image, R.001, Plug.006
- GLB images: st,small,507x507-pad,600x600,f8f8f8, D.MON E, D.MON, IMG_9858, IMG_9860, IMG_9860 - Copy, IMG_9884 - Copy, IMG_9884, IMG_2703, st,small,507x507-pad,600x600,f8f8f8.u3, st,small,507x507-pad,600x600,f8f8f8.u3, Talon E, Talon, R
- GLB untextured materials: Butt Plug, Butt Plug.002, Butt Plug2, Butt Plug3, Opal, Butt Plug.001
- Original: browser_downloads/sess-1454347494/browser-download-20261103T005902.566714316Z-3-OWTBP_ywjBsWZ.blend (2,273,490 B, Blender-inspected) (2,273,490 B)
- Evidence / notes:
  - All 11 original nodes present (Deadlock, DMON, Hashimoto, Kiriko, Kitsune, MEKA, Null Sector, Talon, Talon Empire, Vishkar, Viskar Gem). Images: GLB 14 = original 14. No skins, no animations in either.
  - Material texture mapping matches: original textured materials (Butt Plug Cap/Cap2/Cap3, D.MON, Deadlock, MEKA, Null Sector, Talon, Vishkar) are textured in the GLB; original untextured materials (Butt Plug family, Opal) are untextured in the GLB. Only difference: original material 'Gem' (untextured) has no GLB counterpart — no visual loss.

### Speculum — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/speculum_phone.glb` → dest `examples/props/speculum.glb`, 208,928 B
- GLB: 4 meshes, 2 materials, 0 images, skins [], animations []
- GLB mesh names: nut.001, screw, bot, top
- GLB images: (none)
- GLB untextured materials: DarkSteel, MedicSteel
- Original: browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend (292,889 B, Blender-inspected) (292,889 B)
- Evidence / notes:
  - Meshes match exactly: bot, nut, screw, top. Materials DarkSteel/MedicSteel untextured in both; GLB 0 images consistent (original's only image is 'Render Result'). No rig, no animations in either.
  - Provenance title: 'Vaginal Speculum' — https://smutba.se/project/cc036eb5-c08e-4e54-be2e-07dc831aa530 (title mapping only; licence not recovered).

### Fusta — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/fusta_phone.glb` → dest `examples/props/fusta.glb`, 215,720 B
- GLB: 1 meshes, 3 materials, 0 images, skins [('Fusta_rig', 3)], animations []
- GLB mesh names: Cylinder_Cylinder.000
- GLB images: (none)
- GLB untextured materials: Base, Decor, Fusta
- Original: browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend (1,639,292 B, Blender-inspected) (1,639,292 B)
- Evidence / notes:
  - Single mesh present (GLB mesh-data name 'Cylinder_Cylinder.000', 3335 verts; original object 'Fusta'). Rig: GLB 'Fusta_rig' 3 = original 3. Materials Base/Decor/Fusta untextured in both; GLB 0 images = original 0 images. No animations in either.

### Cum Geometry v3 — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/cum_geometry_phone.glb` → dest `examples/props/cum_geometry.glb`, 95,532 B
- GLB: 2 meshes, 2 materials, 1 images, skins [], animations []
- GLB mesh names: Cubo.001, Cubo.013
- GLB images: check_rim_dark
- GLB untextured materials: Materiais.001
- Original: browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer.blend (149,250 B, Blender-inspected) (149,250 B)
- Evidence / notes:
  - Meshes: GLB 'Cubo.001' + 'Cubo.013' vs original 'Cubo.001' + 'Cubo.012' (same naming family; .013 is a working-copy rename of .012). Materials: 'Materiais.001' untextured in both; the textured material ('cum by Ren Ceifer V3', image 'check_rim_dark.jpg') is present as the GLB's single image. No rig, no animations in either.
  - Provenance title: 'Cum Geometry - Fill your tank or spread with cum (Geometry Nodes)' — https://smutba.se/project/5893adc6-32af-49d5-a246-ef0ac1aebddc (title mapping only).

### CandyShop candycorn — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `all-models-work/phone-glbs/candycorn_phone.glb` → dest `examples/props/candycorn.glb`, 6,560 B
- GLB: 1 meshes, 1 materials, 0 images, skins [], animations []
- GLB mesh names: CandyCorn.Geo
- GLB images: (none)
- GLB untextured materials: CandyCorn
- Original: browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blend (132,748 B, Blender-inspected) (132,748 B)
- Evidence / notes:
  - Mesh 'CandyCorn' present (GLB mesh-data name 'CandyCorn.Geo', 132 verts). Material 'CandyCorn' untextured in both; GLB 0 images consistent (original's only image is 'Render Result'). No rig, no animations in either.

### Town square lot (environment) — MISSING-ORIGINAL (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `menus-v4-work/town-square-lot.glb` → dest `examples/environments/town-square-lot.glb`, 83,720 B
- GLB: 23 meshes, 6 materials, 0 images, skins [], animations []
- GLB mesh names: Cube.012, Cube.010, Cube.011, Cube.008, Cube.009, Cube.006, Cube.003, Cube.007, Cube.002, Cube.004, Cube.005, Cube.001, Cone, Cone.001, Cone.002, Cylinder.004, Cylinder.005, Cylinder.006, Cylinder, Cylinder.001, Cylinder.002, Cylinder.003, Cube
- GLB images: (none)
- GLB untextured materials: LotPad, Wall, Roof, Leaf, Trunk, Grass
- Original: NO EXTERNAL ORIGINAL FOUND — paths checked: browser_downloads sessions (no file identified as a town-square-lot source), menus-v4-work/ (the GLB itself + harness/stage files, authored in-repo), land-fold-work/inventory.json (lists it as an environment GLB with no original field). Not claimed from any SmutBase file on a name guess.
- Issues:
  - MISSING-ORIGINAL: no base file to compare against, so no Pond-type verdict can be given for this item.
- Evidence / notes:
  - GLB internally consistent: 23 meshes (12 Cube pads, 3 Cones, 8 Cylinders), 6 plain-colour materials (LotPad, Wall, Roof, Leaf, Trunk, Grass), 0 images, 0 animations — consistent with an authored low-poly environment, not a textured import. If the parent locates the authored source blend, this row can be re-audited.

### AnalHook (prop) — PASS (LANDED-IN-REPO-PER-PRIOR-REPORT)

- GLB source: `keep-working-100/exports/AnalHook_phone.glb` → dest `examples/props/AnalHook_phone.glb`, 47,460 B
- GLB: 1 meshes, 1 materials, 0 images, skins [('AnalHook_Armature', 3)], animations [('ArmatureAction', 2.25)]
- GLB mesh names: Hook.Geo
- GLB images: (none)
- GLB untextured materials: BrushedMetal
- Original: browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend (197,772 B, Blender-inspected); recovery exports.json confirms the same source (197,772 B)
- Evidence / notes:
  - Mesh 'Hook' present (GLB 'Hook.Geo', 442 verts). Rig: GLB 'AnalHook_Armature' 3 = original 3. Animation 'ArmatureAction' 2.25 s = original frames 1–54 at 24 fps. Material 'BrushedMetal' untextured in both; GLB 0 images consistent (original images are 'noon.exr' environment + 'Render Result'). Original Hook shapekeys 3 vs GLB 2 morph targets (base excluded — consistent).
  - Note: the landed 47,460 B GLB (keep-working-100/exports/AnalHook_phone.glb) is authoritative; the separate 32,624 B recovery export is a different file and is not audited here.

### Pond — BLOCKED (BLOCKED)

- GLB source: `pond-fix-work/Pond_fixed.glb (15,702,008 B, DO NOT STAGE) / pond-fix-work/Pond_fixed_v2.glb (18,208,864 B, DO NOT STAGE); served live file per prior report examples/pond/Pond.glb 7,053,488 B = hold-none-work/src/Pond.glb` → dest `examples/pond/Pond.glb`
- Original: NO .blend ORIGINAL ON DISK (per pond-fix-work/POND-FIX-REPORT.md). Separate boots job folder EXISTS: pond-boots-work/wh-source/intake/ with 'Tsuyu Asui IK.blend' + textures (Tsuyu_skin.png, boots_Base_color.png, boots_Roughness.png, penis.png, skin_face.png, suit_Base_color.png, suit_Roughness.png). This audit did NOT redo Pond.
- Issues:
  - BLOCKED (not re-audited here): no foot-boot shape in any Pond file; v1 Pond_fixed.glb flawed (boots mesh removed); v2 keeps the boots mesh (Mesh0000_003, 24,852 verts, boots material) but FAILED the render boots test and must NOT land as boots-fixed (per POND-FIX-REPORT.md). The boots job running separately owns this.
- Evidence / notes:
  - Pond diagnosis from the boots/fix report (not re-measured here): boots mesh sits at hip/crotch height (centroid z 0.757), not at the feet; boots_Base_color.png exists but no foot geometry wears it; eyes/hair/googles_mask/outfit have no image in the shipped file.

## Method notes and limits

- `images=0` was treated as a flag, not automatically a defect: GoldenThumbs, Studio Female, Build-A-Bod, YeahGal/YeahBoy, Speculum, Fusta, Candycorn and AnalHook have 0 images in the GLB because their originals also have no material images (only Blender `Render Result` / environment maps) — those are PASS, not clay defects. Lae'zel, Astra and Spooki are ISSUED because their originals DO have textures that the GLB dropped.
- Mesh-data renames (Jessy Esfera/Cubo, Rahkasa ReVAmped/NurbsPath, Milking Cube/Cylinder, Daldri Plane/Torus/NurbsPath, HTST/OWTBP Plug/IMG names) were resolved through GLB node names, which carry the original object names — a renamed mesh-data block is not counted as a missing mesh.
- Morph-target loss is outside the given Pond taxonomy but is recorded where it breaks existing animations (Qhala brows/lashes/eyes) or is large (Kiriko 415 shapekeys → 0 targets, recovery models' shapekeys not baked).
- SmutBase creator/licence was only stated where a work report or export record gave it (Daldri, Conduit, Melanie). Title-mapping URLs are given where the titled inventory returned them; where no mapping was recovered, that is stated rather than guessed.
- LANDED status is per the prior report, as in the landing inventory; this audit verified staged copies on disk, not the live repo.