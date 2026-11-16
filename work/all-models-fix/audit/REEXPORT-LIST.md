# Re-export list — every FAULT model, and exactly what to restore

Audit only: nothing below has been re-exported, rendered, moved, or pushed by this audit.
Rule: re-export from the ORIGINAL file named, never from a shipped/staged GLB.
"Secondary rig" = a second/control rig (metarig, Rigify, duplicate Genesis rig) that is
missing from the GLB. Under Jay's literal full-bone rule it is a FAULT; the deform rig
itself is intact in those rows, and the re-export must carry the second rig as a second
skin (the Qhala precedent: qhala_rig 1463 + cobra_girl_metarig 774 both ship).

## 1. Adri (favorite) — FAULT
- Source original: `real-model-demo-v2/_adri/Adrii_v5.2.blend` (355,696,902 B; LARGE-LOAD — work on a copy).
- Restore: all 7 working-copy meshes — Adri Mesh, Hair 1, Hair 2, Dress, Top, Bottom, Pantie.
- Restore rigs: Adri Rig 727 + Hair 1 Rig 89 + Hair 2 Rig 57 (873 total).
- Restore: hair/clothing textures for the restored meshes (original SmutBase image list
  unverified — recover it from the original before export; do not guess names).

## 2. Kiriko original (one re-export covers both staged files) — FAULT
- Source original: `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend` (28,463,254 B).
- Restore rig: Kiriko_RIGIFY 624 as a second skin beside Kiriko 246 (870 total).
- Restore meshes: 'Mask' (1,017 verts, no armature modifier in the original inspect — rigid accessory, not a skin loss) and 'PS Panty Mesh' (596 verts, ARMATURE SkinBinding).
- Restore texture: 'Kiriko_Eyes_B' on the EyeMoisture-4 material.
- Restore: the original's base diffuse/normal image set (74 original images vs 14 staged;
  recover the exact variant names from the original before export).

## 3. Qhala complete (favorite) — FAULT (texture only; bones + skin pass)
- Source original: Qhala_Upgrade_Version_1.1 blend (117,072,476 B; inventory in
  `qhala-complete-100/inventory_original.json`).
- Restore images: `body_glow.png`, `head_glow.png`, `head_eyemask.png` (not just the
  *_glowTrim variants).
- Size: re-export at the original 4096 px (phone GLB is at 2048 px — size flag, separate
  from the missing-image fault).

## 4. Daldri (favorite) — FAULT
- Source original: `Daldri_Final_2.02.blend` (108,735,384 B; inspect in `daldri-work/inspect.json`).
- Restore rig: metarig 174 as a second skin beside Daldri Rig 1046 (main rig already 1047 with +1 root).
- Restore face: original diffuse `Daldri Face.002` (2048) and `Human Face.png.002` on the
  face material — stop sampling `Daldri Makeup` as the face diffuse.
- Restore images: `Daldri ears`, `Shimapan bottom`, `skindetail.png`,
  `T_F_MED_StreetFashionSummer` body maps, `rope1.d.png`, `T_BlackMask.png`,
  `fabric-70_normal.jpg`; give `Daldri Skin.001` its base-colour texture.
- Skin check: weight Torus/Torus.001 (teeth/gums, 594 verts) to Daldri Rig, or prove from
  the original that they are bone-parented.

## 5. Astra — FAULT
- Source original: `browser_downloads/sess-3768164200/...foxxo7d_astra_gndIjvl.blend` (13,839,497 B).
- Restore rigs: Carbine S0 15 + metarig 299 beside Armature_Astra 1099 (1413 total).
- Restore textures: all 45 original images (staged GLB has 1, 'Image'); body materials
  Torso-4, Face-3, Legs-3, Arms-3, Genitalia-1 must be textured, not clay.
- Restore meshes: Astra_Hair, Astra_Shoes, Astra_Shirt, Astra_Pants, Astra_Vest,
  Astra_Hood, Astra_Glove, Astra_Bracelet, Astra_Earrings, Astra_Equipment.

## 6. Milking machine v1.03 — FAULT (texture only)
- Source original: `browser_downloads/sess-1454347494/...milking_machine_-_v1.03_auMRVjL.blend` (37,834,254 B).
- Restore images: `Handle` (materials 'Grip Rubber' and 'White plastic') and `Wheel`
  (material 'Material.001').
- Skin check: weight the BezierCurve tube meshes + Plane.002 (18,314 verts), or prove
  from the original that they are bone-parented.

## 7. Conduit (favorite) — FAULT (secondary rig + size flag)
- Source original: extracted `Conduit Model.blend` (635,180,277 B; LARGE-LOAD — work on a copy;
  recovery report in `failed-unverified-2026-11-03/exports/exports.json`).
- ~~Restore rig: 'Genesis 8 Female.001' 535 as a second skin~~ — DECIDED 2026-11-04,
  DROPPED by file evidence (see CONDUIT-GENESIS-DECISION.md): Genesis drives no mesh,
  parent, cross-constraint, or external driver; bones needed are Rig 663 + upper kit
  18 + hair 7 = 688, exactly the staged GLB's skins. Do NOT restore Genesis 535.
- Size: re-export textures at original size (current GLB is max 1024 px).
- Skin check: weight 'conduit kit-1' and both ear piercings, or prove bone-parenting.
- Texture: recover the exact source image list before export — the 116 -> 44 count drop
  cannot be mapped to names from exports.json alone.

## 8. Lae'zel female (clay) — FAULT
- Source original: `real-model-demo-v2/_laezel/Lae'zel.blend` (675,653,991 B; LARGE-LOAD).
- Restore: a FULL TEXTURED export — all 7 materials textured (BG3 Eye Moisture, Female
  Githyanki Body, Fingernails, Toenails, Female Eyelashes, Lae'zel Eyes, Lae'zel Head).
  Staged GLB has 0 images; this is the owed textured version, not a patch to the clay file.
- Before export, recover the original armature list from the prior inventory (unverified
  in this audit) so no second rig is silently dropped.

## 9. GoldenThumbs — FAULT (secondary rig only)
- Source original: `hold-none-work/held-back/goldenthumbs_rigged.blend` (3.9 MB).
- Restore rig: metarig 159 beside rig 706 (865 total). Textures pass (0 = original);
  ground Plane stays rigid (it is ground, not a character mesh).

## 10. Studio Female — FAULT (secondary rig only)
- Source original: `no-homework-work/studio-female/studio-female-realistic-rigified.blend` (14 MB).
- Restore rig: metarig 159 beside rig 706 (865 total). Textures pass (0 = original).

## 11. Spooki (landed file) — FAULT, superseded by fixed-staged file
- Do NOT re-export from the landed `spooki_phone.glb` (1 shared image, no base colour).
- Land `all-models-fix/spooki/spooki_fixed_idle.glb` (15,234,992 B, 24 images, Armature 284)
  instead — it restores the per-part diffuse set. Outstanding flag before calling it
  fully skinned: verify Spooki-Eye.L/R (160 verts, rigid in the fixed file) against
  Spooki.blend — weight them to Armature 284 if the original weights them.

## 12. Pond (live/shipped file) — FAULT, superseded by fixed-staged file
- Do NOT re-export from the shipped 52-bone GLB.
- Land `pond-boots-work/pond_boots.glb` (11,763,020 B) instead: original tsuyu rig 224,
  all 29,866 verts skinned with 0 zero-weight verts, 10 images covering every visible
  mesh (Tsuyu_skin, skin_face, suit_Base_color, suit_Roughness, boots_Base_color,
  boots_Roughness, hair, eyes, googles_mask, outfit). Original Penis/Bulge meshes are
  hide_render=True in the original and correctly absent.

## 13. WH Pond — FAULT (same file as #12)
- Same shipped file (`hold-none-work/src/Pond.glb`); same fix: land pond_boots.glb.
  No separate re-export.

## 14. WH Ryusan — FAULT (texture only, vs WH baseline)
- Source: WH intake GLB `hold-none-work/src/Ryusan.glb` (2,121,260 B); intake texture
  bake is pending in the WH fix lane (per wh-audit.json).
- Restore: the full intake texture set for materials 'body' and 'eyes' (currently 0 images).
  Recover exact image names from the WH intake before export — none are on disk here.
- Also re-export weights in a non-meshopt form so JOINTS/WEIGHTS can be verified
  (current file is meshopt-compressed and unreadable by a plain BIN parse).

## 15. WH Tobi — FAULT (texture only, vs WH baseline)
- Source: WH intake GLB `hold-none-work/src/Tobi.glb` (4,119,856 B).
- Restore textures for materials 'Eyes', 'Eyeshadow', 'Hair', and the 'Body' material on
  the ear meshes (exact image names unverified — recover from the WH intake).
- Also re-export weights in a non-meshopt form for verification.

## 16. WH Menajerii — FAULT (texture only, vs WH baseline)
- Source: WH intake GLB `hold-none-work/src/Menajerii.glb` (13,896,480 B).
- Restore: the full intake texture set (currently 0 images across 65 materials; owner
  flag: 'Vixen missing textures fully', WH fix lane bake pending).
- Bones + skin already pass (52-bone WH_Skeleton; 230,694 verts, 0 zero-weight).

## NOT on this list (no proven fault — verify before any re-export)
- UNVERIFIED rows — Melanie, Kasumi, Chun-li Summer, Town square lot (no original),
  WH Megami, WH Chatur: no named diffuse drop and no rig reduction is proven. For the
  three recovery models, recover the exact source image list first; do not re-export
  on the count drop alone.
- PASS rows — Rahkasa, Jessy, Build-A-Bod, Wolf womens, Wolf werewolf, YeahGal,
  YeahBoy, HTST, OWTBP, Speculum, Fusta, Cum Geometry v3, CandyShop candycorn,
  AnalHook: no re-export needed under this rule.
