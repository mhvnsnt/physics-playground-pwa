# Mesh + Rig Fix Audit — 2026-11-03 (working draft, numbers filled from audits in this job)

Rule applied throughout: originals come over perfect when downloaded and loaded directly (Jay's correction).
Muse-side handling is what breaks them. Nothing below blames a source file for a Muse export gap.
A "fixed" claim below means a measured check in this job, not a re-statement of an old job.

## Integrity — archives (checked in this job)
- Lae'zel zip: 357,197,367 B, 1 file inside (Lae'zel.blend 675,653,991 B) — zip test OK in prior session, blend opens in Blender 5.2.0.
- Wolf women's zip: zip test OK, no errors in compressed data.
- Kiriko rar (208,638,263 B) and Adri rar (339,853,206 B): originals already extracted and opened as-is in this job's audits; no re-extraction claimed.

## Per-character audit (measured in this job unless marked "prior")

### Adri — PASS (original), phone copy present
- Original: Adrii_v5.2.blend 355,696,902 B. Meshes: Adri Mesh 20,525 verts / 20,346 polys, Hair 1 63,720 / 61,596, Hair 2 86,237 / 84,084, plus Bra/Dress/Top/Bottom/Pantie/Pastie/Necklace, eyelashes 464 verts, GZM helpers. Armatures: Adri Rig 727, Hair 1 Rig 89, Hair 2 Rig 57. Images 106, missing 0. Actions 0 (no real clip — AUTHORED idle only). Shapekeys total 1,464 across meshes.
- NOT broken in original. Phone copy adri_phone.glb 85,331,312 B, 1 skin, 727 joints, 20 images / 36 textures, AUTHORED_idle_60. No fix needed; per-character Wiggle bake still owed (see below).

### Original Kiriko — PASS (original), textured phone copy is the canonical one
- Original: Kiriko Blacked.blend 28,463,254 B. Body 20,516 / 20,330, Hair 153,025 polys / 217,516 verts, Eyebrows 18,680 / 8,406, Eyelashes 464 / 352. Armatures: Genesis Kiriko 246, Rigify Kiriko_RIGIFY 624. Images 74, missing 0. Actions 0. Shapekeys: body 415, brows 12, lashes 12.
- Mask (1,646 polys) and PS Panty (605 polys) are PRESENT in the file, hidden in showcase only — reversible, not deleted. This job re-verified them present.
- Muse break, already fixed in prior work and re-verified here: old phone GLBs were bald / untextured because glTF drops Daz group nodes. Canonical phone copy kiriko_phone_textured.glb 39,333,284 B, 4 meshes, 1 skin 246 joints, 29 materials, 30 textures / 14 images. Old Rigify 624-joint phone GLB (45,569,364 B, 7 images) is superseded, not the showcase.
- Jiggle chains: NULL until measured — not invented in this job. Do not quote Kiriko pectoral/thigh chains as measured.

### Jessy 2.0 — FIXED in this job (1 missing texture)
- Original: Jessy_v2.blend 27,588,506 B. Body 12,829 / 12,844, Hair 2,059 / 2,089, eyes L/R 88 verts each, Bra/Pants/Shirt/Tennis present. Rigify 525 + base 104. Images 10, missing 1 before fix: creator path `//../../../RandomBS/My Art Folder/3D/seamless-human-skin-normal-map_550v550.jpg` (skin normal map on the creator's machine).
- Fix (this job, original untouched): jessy_FIXED.blend (27 MB, in mesh-fix folder) swaps that one Jessy.Skin image-texture node to a generated flat normal (128,128,255) — re-audit: images 10, missing 0. The missing map was a normal map only, not colour skin; the render already completed before, this removes the broken link.
- Skin coverage: body/hair/bra/pants/shirt/tennis/eyes all 100% of verts in a vertex group. Contr.Eye.L/R (32 verts, 0%) are hidden control meshes, not the visible eyes — visible eyes are 100%. Not a missing-eye bug.
- Actions: 7, all 0 frames — no real clip, AUTHORED idle only. Pass 1 render already exists (fullbody-demos/jessy/jessy_pass1.png).

### Lae'zel — PASS (original), phone copy is clay by export, not by original
- Original: Lae'zel.blend 675,653,991 B. Body BG3 Female 23,956 / 25,367, Hair 42,071 / 42,208, hair accessories, eye moisture, underwear meshes hidden (present, not deleted). Rigs: BG3 Female Rig 417, Clothing Rig 117, Hair Rig 46. Images 119, missing 6 (all creator-machine paths for fabric/stocking/displacement patterns, NOT body skin — listed in laezel.json). Actions 48, real clip `BG3 Female Rig.001|Scene` 1–501.
- Correction to older "101 missing" claim: that count was for a local phone copy / different check, not this original blend. This blend: 6 missing, none of them the body texture set.
- Phone copy laezel_real.glb 4,756,452 B, 1 skin, 418 joints, 0 textures on local copy — Muse export gap, do NOT present as textured showcase. Textured showcase needs the original blend with textures linked, not a re-proof of the clay phone copy.
- NEW standing rule noted during this job (MEMORY.md, 2026-11-03 ~09:57, from outside this task): Lae'zel is female by default, with an option to switch to futa mode. FUTA file (Laezel_FUTA.zip 437.31 MB) was NOT found on disk in this job's search — it is not verified downloaded, and is not claimed. Female file remains the default; FUTA switch is owed once that file is verified on disk, private only, reversible.

### GoldenThumbs — PASS (rigged), base only
- Rigged blend 4,108,888 B. Character 1,220 verts / 1,218 polys (mirrored half fixed in prior work: 623→1,220 verts), rig 706 (metarig 159), skin coverage 100%, 93/160 canonical DEF groups with vertices (67 empty face/finger/spine groups have no distinct geometry on this base — counted, not invented as missing).
- No hair/eyes as separate meshes in source — that is the base mesh as supplied, not a Muse deletion. Phone copy 711,760 B, 1 skin 706 joints, AUTHORED_idle_60. No morphs in source.

### Studio Female (realistic) — FIXED in this job (phone copy had lost its rig)
- Rigged blend 13,690,842 B. Body 10,582 / 10,590, eyes 546 verts each, rig 706, coverage 100% (body 99 groups, eyes 2/4 groups), 1 plain material, 0 morphs, 0 actions.
- BROKEN phone copy found: hold-none-work/phone-glbs/studio_female_realistic_phone.glb 1,639,864 B, 0 skins, 0 joints, AUTHORED_idle_60 on an unskinned mesh — a Muse export break, not the original.
- FIX (this job): studio_female_realistic_phone_FIXED.glb = the correct no-homework export 2,959,828 B, re-imported in Blender 5.2.0 and verified: 3 skinned meshes + 1 icosphere, rig 706, skin modifiers on body + both eyes. Backup of the broken file kept as studio_female_realistic_phone_BROKEN_BACKUP.glb. The fixed file must replace the broken phone copy in the phone-GLB folder before it is called live again.

### Build-A-Bod Female — PASS (plain, not broken)
- Original 108,989,536 B. Single mesh G3F 22,008 / 21,556, armature 174, 174 vertex groups, 277 shapekeys, 0 materials, 0 images, 0 actions. Plain (untextured) is the source state, not a Muse strip — phone copy 1,659,664 B, 1 skin 174 joints, AUTHORED_idle_60. No fix invented (no textures to restore from this file).

### Astra — PARTIAL FILE (flagged, not fixed by inventing textures)
- Original blend 13,839,497 B alone, no textures folder beside it. Body Astra 16,188 / 16,334, plus Arm, Bracelet, Earrings, Hair, MouthParts, Eyes, Eyelashes, plus hidden equipment/clothing meshes (present, hidden). Rig 1,099 + Carbine rig 15 + metarig 299. Images 45, missing 44 — all `//textures/...` paths (arms/face/legs/torso diffuse/normal/specular/SSS, carbine, hair, eyes) plus 1 HDR path and 1 render-layer EXR path.
- Phone copies reflect this: astra_phone.glb 0 images / 5 materials (clay/plain), astra_animated.glb 1 image / 9 materials. This is a partial download (blend without its textures folder), NOT a Muse strip. Fix route: re-download the full Astra pack including its textures folder, one at a time, verbatim URL, then re-verify missing = 0. Do NOT present Astra as textured until then.

### Wolf — werewolf PASS, women's PARTIAL (skinless phone copy)
- Werewolf rigged blend 12,231,655 B. WolfWerewolf 44,548 / 49,514, rig 706, images 8, missing 0. Phone copy wolf_werewolf_phone.glb 6,650,388 B, 1 skin 707 joints, AUTHORED_idle_60. PASS.
- Women's original GLB (static Sketchfab export): 24 meshes, 0 skins, 0 animations — that is the export as supplied. Its phone copy wolf_womens_phone.glb 3,342,616 B is likewise 0 skins / 0 joints with an AUTHORED_idle_60 that cannot move an unskinned mesh — flagged as partial/broken, not live.
- Fix attempted in this job, MEASURED AND REJECTED: rigging the women's mesh with the werewolf Rigify rig + automatic weights (wolf_womens_rigged_TEST.blend, 45 MB). Coverage: 638,343 verts total, only 77,399 covered = 12.1%. Small meshes (body parts, accessories) are 100%, but the large meshes (several at exactly 65,532 verts, plus 40,994 / 38,651 / 20,874-vert meshes) are 0% — automatic weights failed on them. The reuse does NOT work and is NOT claimed as fixed. Honest route: a fresh Rigify metarig fit to the women's mesh with manual weight cleanup, or a re-export from the creator's rigged source if available. Until then the women's phone copy stays flagged partial, not live.
- Also fixed in this job's phone folder (local only, not a repo binary push): the broken Studio Female phone copy in hold-none-work/phone-glbs/ was replaced by the verified fixed GLB, with the broken file kept alongside as studio_female_realistic_phone_BROKEN_2026-11-03.glb. Jessy fixed blend kept as held-back/jessy_fixed_2026-11-03.blend.

### Served models (repo examples, GLB header parse in this job)
- Scarlett (served) 20,732,212 B: 1 skin, 1,111 joints, 16 images / 36 textures, 14 materials, 0 animations in served file. Phone copy scarlett_phone.glb 739,108 B, 1 skin 1,111 joints, Action.001. Textures broken on Muse local copies is a copy issue, not the served file — re-verify from repo file before claiming.
- Madelyn (served) 6,826,020 B: 1 skin, 522 joints, 17 images / 22 textures, 1 animation. Phone copy 947,824 B, 1 skin 522 joints. Intermittent SwiftShader render in live-menu demo — app single-canvas proof exists, headless 5-canvas proof does not.
- Pond (served) 7,053,488 B: 9 skins, 52 joints, 5 images / 5 textures, 0 animations. Meshopt-compressed — blank in the 5-canvas headless demo even after decoder wiring; textured render exists in the full-app single-canvas favorites shots. Fix route is single-canvas demo / full app viewer, not a new figure. No new Pond file claimed in this job.
- Ryusan 2,121,260 B: 8 skins, 73 joints, 0 images, 1 animation (CMU135_04_boxing). Tobi 4,119,856 B: 11 skins, 73 joints, 6 images, same boxing clip. Menajerii 13,896,480 B: 1 skin, 52 joints, 0 images, 69 materials — materials without images is the served file's state, flagged as untextured/clay until a textured source is verified, not presented as textured.
- Megami 19,511,148 B: 1 skin, 52 joints, 65 images / 65 textures, 0 animations. Chatur 2,361,776 B: 1 skin, 52 joints, 5 images, 0 animations — the only clean one in earlier local-copy checks, re-confirmed by header parse.

## Rig / pose summary
- Measured bone counts (this job, blend audits): Adri 727+89+57, Kiriko 246+624, Jessy 525+104, Lae'zel 417+117+46, GoldenThumbs 706, Studio 706, BuildABod 174, Astra 1,099+15, Wolf werewolf 706.
- Skin coverage measured (this job): Jessy body/hair/clothing/eyes 100%, GoldenThumbs Character 100%, Studio body/eyes 100%. Ground (GoldenThumbs) and Contr.Eye controls (Jessy) are 0% by design (not skinned body parts).
- Prior pose passes cited, not re-run here: GoldenThumbs 8/8 + IK pass, Kiriko Rigify FK 5/5. A fresh pose pass per character on the fixed files is still owed before a "pose test PASS" claim is made for the fixed copies.
- Wiggle: Wiggle Bones 1.1.2 in Blender 5.2 is the chosen route, proven on a 5-bone test chain only. NO per-character Wiggle bake is claimed in this job. Where a character moves, it is AUTHORED lag/settle keyframes or a real clip, labelled as such.

## Partial files — summary
- CONFIRMED partial/broken and fixed in this job: Studio Female phone copy (rig stripped) — fixed file produced and verified on re-import; Jessy skin normal link — fixed copy produced, missing 0.
- CONFIRMED partial, NOT fixed (needs re-download, not invention): Astra (textures folder missing, 44/45 images missing); Wolf women's phone copy (skinless); Pond headless-demo load (not a file break — app proof exists); Lae'zel phone copy textures (export gap, original is fine).
- NOT verified downloaded (do not present as done): Qhala, Kasumi, Melanie Hazelton, Chun-li Summer, Conduit, Daldri — downloads are the sibling download job's queue, one at a time, SmutBase never parallel; this job did not duplicate them. Lae'zel FUTA file — not found on disk, not verified.
- NO file in this job was presented as 100% while a critical part was still missing. Characters above marked PASS are PASS on original + phone copy, except where a named gap (Wiggle bake, pose re-pass on fixed copies, live-mini re-check) is listed as remaining.
