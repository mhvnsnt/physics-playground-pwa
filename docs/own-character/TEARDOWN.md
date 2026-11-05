# Model-construction teardown — how the collected models are made

Private, staged only. Read-only measurement from original files; originals untouched.
No mesh, texture, rig, or file from any studied model is copied into the pipeline
or the test character. Techniques and construction patterns only.

Sources: the existing all-models audit (`~/workspace/all-models-fix/audit/`) as
baseline, plus the inspect records it cites (Qhala inventory, Daldri inspect,
Adri bare-base inspect, Kiriko inspect) and one fresh read-only Blender inspect
of the Pond intake blend (14 MB) done for this job. Where a number below says
"not verified", it was not measured — it is not guessed.

## Summary table

| Model | Base construction | Body mesh | Rig | Morphs / shape keys | Material pipeline | Clothing layering | Phone GLB result |
|---|---|---|---|---|---|---|---|
| Adri | Daz-style base (Genesis-family body) rebuilt in Blender | Adri Mesh 20,525 verts (bare copy); full file also has Dress 7,213, Top 10,247, Bottom 6,161, Pantie 6,329, Hair 1 63,720, Hair 2 86,237 | Adri Rig 727 + Hair 1 Rig 89 + Hair 2 Rig 57 = 873. Rigify-style layers: DEF 74, MCH 149, ORG 66, driver bones 160, plus named face bones (brow, eyelid, lip, nose, cheek, jaw, teeth) and a tongue chain (tongue01–04 + IK/inverse + root = 18) | Body-shape morph system (Diffeomorphic-style keys, count not verified in the bare inspect — recorded as a gap, not invented) | Per-region materials: separate Torso / Face / Arms / Legs diffuse + bump maps, plus wet/specular/translucency maps; 20 images in staged GLB vs 355 MB original (texture list unverified) | Clothes are separate meshes parented to the same rig (Dress/Top/Bottom/Pantie listed above); bare base is its own mesh, clothes sit over it | FAULT: staged GLB has only Adri Mesh (22,852 verts) and only the 727-bone rig — hair rigs and clothing meshes missing |
| Kiriko (original, SultryRenders) | Daz Genesis 8 Female base, imported via Diffeomorphic | Genesis8Female 20,516 verts; hair 217,516 verts; eyebrows 18,680; eyelashes 464; Mask 1,017 (rigid accessory, no armature modifier); PS Panty 596 | Two armatures: Genesis rig 246 (Daz bone names: hip, pelvis, ThighBend/Twist, Shin, Foot, toes) + Rigify rig 624 (DEF/MCH/ORG + driver bones, face bone system) = 870 | Genesis8Female: 415 keys (Daz FACS-style expression keys, body morphs, joint-correction keys); eyebrows/eyelashes: 12 keys each; PS Panty: 268 keys (pose-correction keys); 1,371 drivers in the file | 32 materials, 74 images in the original: per-region diffuse + normal maps (body, face, arms, legs, hair, eyes, mouth); staged GLB keeps 14 | Clothing/accessory meshes are separate skinned or rigid meshes on the same rigs (panty mesh is skinned; mask is rigid) | FAULT: staged GLB keeps only the 246-bone Genesis rig — the 624-bone Rigify rig, Mask and PS Panty meshes, and most texture variants are missing |
| Qhala | Custom Rigify-style character built in Blender (cobra-themed, incl. tail) | Body 15,439 verts; head 7,709; tongue 840; hand claws 2,700; feet claws 2,700; eyes 387; plus ~410 widget/control-shape meshes (WGT-*) that are rig controls, not body | qhala_rig 1,463 + cobra_girl_metarig 774 = 2,237. Metarig is the Rigify source rig (hidden, hidden in render); qhala_rig is the generated rig with DEF/ORG/MCH layers, FK/IK/tweak chains, a segmented tongue chain (tongue00–14 + hooks/sockets) and a segmented tail chain | Body: 35 keys, organised as named body-shape sliders (overall build, belly, waist, hips, thighs, arms, bust size/shape, correction keys for knee bends); head: 37 keys, organised as named expressions (brow, lids, blink, smile, grin, pucker, frown, cheek, fang, nostril); eyes: 15 keys (iris/pupil shape); claws: 0–2 keys. No actions in the file (motion is authored, not baked in) | 8 materials, 14 images, all packed, all 4096×4096 except mouth (1024) and nails (256): per-part BaseColor + Normal + glow/trim maps (body, head, mouth, nails); plus a 4096×2048 environment HDR used for lighting, not for the body | No separate clothing meshes in the original inventory — the character is carried by the body/head/claw/tongue meshes themselves; the bare base IS the character mesh set | FAULT, texture-only: both rigs and all skinning survive (2,237 bones, 33,354/33,354 verts skinned); GLB drops 3 glow/eyemask images and downsamples 4096 px textures to 2048 px |
| Daldri | Daz-style base rebuilt in Blender, heavy accessory set | Body 23,822 verts; hair pieces in several meshes (largest hair piece 14,109); shirt 3,640; stockings 3,598; gloves 3,258; shoes 2,928; plus straps, aprons and props — 551 objects total | Daldri Rig 1,046 + metarig 174 = 1,220. Main rig is the generated rig; metarig is the hidden source rig (same Rigify pattern as Qhala) | Body: 31 keys (named body-shape and detail keys); hair/stocking meshes carry 0–2 keys each (Basis + one pose key). No actions in the file | 42 materials, 32 images (31 with data + Render Result): Principled BSDF node trees — BaseColor image + Normal Map + roughness + vertex-colour mixing + detail/normal overlays; skin, face, makeup, fabric and hair maps kept as separate roles, not baked into one map | Clothing is a full layer stack of separate meshes, each with its own ARMATURE modifier to the same rig, plus MASK modifiers that hide the body underneath (body carries two Mask modifiers) and SOLIDIFY + SUBSURF on garments; stockings/shoes carry a second armature modifier for a shoe pose key | FAULT: staged GLB drops the 174-bone metarig, uses a makeup map for the face instead of the diffuse face maps, drops several images, and leaves teeth/gums rigid |
| Pond (Tsuyu intake) | Single-rig Blender character, compact | Body (tsuyu) 20,911 verts; suit 12,403; gloves 4,070; boots 3,084; hair 1,224; goggles/belt/mask accessories 142–1,554; plus two author-hidden meshes (not rendered) | One armature, 224 bones, plain bone names (no DEF/MCH/ORG layer split — one rig does deform + control). 20 drivers in the file. No actions | Body: 67 keys; suit: 10 keys; both share the same key set (body-shape + pose keys carried across body and suit together). Accessories: 0 keys | 11 materials, 13 images, all packed (2048×2048 for skin/suit/boots, 1024 face, 512 hair/eyes/goggles): simple Principled trees — BaseColor image + Roughness image per material (suit/boots), BaseColor only for skin/face/hair | Suit, gloves, boots and accessories are separate skinned meshes on the same rig; body and suit both carry MASK modifiers that hide the body where the suit covers it — the export-copy rule from the Pond boots fix (delete exactly the masked verts, because glTF ignores Mask modifiers) comes from this construction | Original shipped GLB was a reduced 52-bone skeleton (wrong rig, wrong boots, missing textures); the staged pond_boots.glb restores the 224-bone rig and all-skinned meshes (29,866/29,866 verts) |

## Construction patterns adopted (technique only)

1. **Bare-skin base first, always.** Every studied model has one base body mesh
   (or a body + head pair) that carries the full rig and the body-shape keys.
   Clothes, hair and accessories are separate meshes on the same rig — never
   baked into the body. The pipeline therefore builds and proves the bare base
   before any clothing layer.
2. **One deform rig + one source/control rig, kept separate.** Qhala and Daldri
   both carry a hidden metarig (source) and a generated rig (deform + control).
   Adri and Kiriko carry a Daz rig plus a Rigify rig. The pipeline keeps the
   same split: a simple, named deform skeleton that ships, and a control rig
   that stays in the working file. Shipping only a reduced skeleton (the Pond
   52-bone mistake, the Kiriko Rigify drop) is a fault, not a shortcut.
3. **Morphs in two families, never one flat list.** Body-shape keys (build,
   waist, hips, bust, limbs, pose corrections) live on the body mesh; face
   expression keys (brow, lids, blink, smile, pucker, frown, cheek) live on
   the head mesh. Daz-style keys arrive as hundreds of small keys with drivers;
   custom characters use fewer, named, hand-checked keys. Either way the two
   families are separate, and drivers (not hand-keyed values per frame) drive
   them.
4. **Materials are role maps, not single textures.** BaseColor + Normal +
   Roughness (+ glow/trim where the character has them) per body region, in
   Principled BSDF trees. Texture resolution is a phone-export decision
   (4096 → 2048 for heroes), never a reason to drop a map: a dropped map is a
   fault (Qhala glow, Daldri face).
5. **Masking is a construction step, not an export accident.** Where a garment
   covers the body, the body carries a Mask modifier (Daldri, Pond) and the
   export copy deletes exactly the masked verts, because glTF ignores Mask
   modifiers. This is done in the export copy only; the working file keeps
   the masks.
6. **Hair is its own rig when it is big.** Adri splits hair into two rigs
   (89 + 57 bones) for two hair meshes (63,720 + 86,237 verts). Small hair
   (Pond: 1,224 verts) rides the main rig. The pipeline sizes the hair rig to
   the hair mesh; it never drops hair bones to save space.
7. **No actions in the file is normal.** Qhala, Daldri and Kiriko ship zero
   actions; motion comes from authored clips, retargets, or live drivers
   applied later. A character file with no actions is not a broken file —
   but a phone file with no motion must never be presented as alive.
8. **Widget/control shapes are not body.** Qhala's ~410 WGT-* meshes are rig
   control shapes. They must never be counted as body meshes, textured, or
   shipped as geometry. The pipeline's export step strips control shapes.

## Gaps (not measured, not guessed)

- Adri: body-shape key count and material node detail were not in the bare
  inspect record, and the 355 MB original was not re-opened in this job
  (memory). Recorded as unverified, not estimated.
- Kiriko: full 415-key list was sampled, not enumerated; driver targets were
  not re-mapped in this job.
- Qhala/Daldri: bone-level hierarchy (which bones parent which) was not
  re-derived; counts and layer patterns above are the measured facts.
- All five: exact topology (quad vs tri counts, edge flow) was not measured
  per mesh beyond vertex/polygon counts; the pipeline therefore specifies
  clean quad topology as a requirement rather than claiming any model's
  exact flow.
