# Qhala fixes — working copy only, 2026-11-03 (final)

Original file untouched: Qhala_Upgrade_Version_1.1.blend, MD5 d389801a9aaacb9298822d077ffdec99.
Working copy: qhala_FIXED.blend (same MD5 at copy time, then fixed).

## Render setup (proof first, materials untouched)
- Plain grey background (0.32, 0.32, 0.35), no garden HDR. File had no lights/camera, so added: Qhala_Camera, Key Sun, Rim Sun, Fill area, Front area.
- Cycles, 128 samples, denoising, 720x960, close framing, character fills the frame.
- Proof before material fixes: qhala_pass1_proof_before.png — skin smooth, not speckled. That proved the speckle was render-side.
- Remaining problems visible in that proof: torso centre blown out pink-white by whole-skin glow, skin very glossy (roughness 0.2), neon lines too loud.

## Materials (working copy)
- Body + head glow: Emission Colour now uses a new trim-only picture (glow picture multiplied by the white trim mask — trim covers 6.2% of body UV, 14.5% of head UV, trim-area glow colour is bright yellow-green). Emission Strength now constant 1.0 on that trim-only picture only. Skin itself no longer glows.
- Full glow mode, named plainly: swap the Emission Colour picture back to the original body_glow.png / head_glow.png (both restored into the fixed file, packed, fake-user so they survive) and keep strength 1.0. Showcase mode = trim-only picture.
- Head glow is no longer a copy of head skin in practice: the showcase picture is trim-only, not the skin picture. Original head_glow.png is still in the file for full-glow mode only.
- Head roughness: eyemask Mix link removed. Even roughness 0.4 (was ~0.15-0.2, glossy). Body roughness also 0.2 -> 0.4 (proof render looked plastic at 0.2). Important catch: body roughness is driven by the rig's own slider (Facerig Properties bone, 'Body Roughness', was 0.2), which overrides the material's own number on load. Editing the material alone did NOT stick — the first fixed GLB still had body roughness 0.2 for exactly this reason. Fix: set that rig slider to 0.4 as well, so material number and slider agree, and the evaluated roughness is 0.4. Same driver pattern exists for glow strength (prop 1.0, consistent) and glow trim mask (prop 0.0, now unused since emission strength is constant).
- Mouth normal strength: 5.0 -> 1.0. Body/head stay 1.0.
- Transparency: Blender 5.2 has no OPAQUE blend_method — the real setting is surface_render_method, which only offers DITHERED / BLENDED, and the old HASHED label is DITHERED. With Principled Alpha = 1.0 and no alpha picture linked, the materials render opaque in practice. Cycles ignores that setting entirely. This is reported honestly, not claimed as "set to opaque" via a legacy property that does not change on save.
- Brows/lashes shared 'Material': pure black -> dark purple-grey (0.08, 0.05, 0.10), roughness 0.6, so brows read instead of vanishing into the black head.
- Eyelashes: dead material slots 1-3 removed, only slot 0 remains.
- Eye sockets: 376 head faces with socket_inner black are interior socket faces (their bounds match TinyEye bounds exactly), not surface skin — kept black, correctly.

## Rig (working copy)
- Body and head: duplicate Armature.001 removed, one armature modifier each, both to qhala_rig (1,463 bones).
- Tongue orphan driver removed: tongue14 had NO constraints, yet a driver targeted pose.bones["tongue14"].constraints["Spline IK"].influence — that was the load warning. Real spline IK on MCH-tongue14.ik (chain 15, tongue spline) kept untouched. Fixed file loads with NO warning; original still warns.
- Pose tests (single armature, no double-deform): head rotate moves 5,460/7,709 head verts, max 0.029 m; tongue-master rotate moves 836/840 tongue verts, max 0.065 m; arm IK target move 0.1 m moves 2,082 body verts, max 0.111 m (about the input, not double); leg IK target move 0.1 m moves 1,300 body verts, max 0.165 m. Arm/leg FK bones move nothing — limbs are IK-driven in this rig, that is normal for it, not a break.
- Hidden build rig cobra_girl_metarig (774 bones) kept hidden and untouched.

## Head export + phone copy
- Phone copy: head Subsurf + Shrinkwrap removed for export first, empty groups cleaned (body 35, head 137), pictures downscaled to 2048, eye materials flat fallback (see below). First fixed GLB: 29,445,076 bytes (was 67,346,196), 9 meshes, 10 pictures, skins 1,463 + 774, 0 animations, head warning STILL present, body roughness still 0.2 (driver catch above), plus one stray WGT control mesh slipped in.
- Head warning test, step by step: removing Subsurf + Shrinkwrap did NOT remove the warning, so that was not (only) the cause. Head mesh itself is clean by the numbers: 0 loose verts, 0 zero-area faces, 64 non-manifold edges (mouth/eye openings, normal for a head with openings), 37 shapekeys, custom normals on. Final test also removed both CorrectiveSmooth modifiers from the head in the phone copy only and deleted all WGT control objects — warning still appears (see FINAL STATUS below).
- Eye bake: Blender bake to the Bake Iris / Bake Sclera UVs "succeeded" but produced completely black pictures both times (procedural group is emission-driven, not diffuse, so a diffuse bake is black). Those black bakes were discarded, NOT used. Phone eyes instead use flat colours sampled from the proof render: iris yellow-green (0.65, 0.85, 0.15), sclera off-white (0.95, 0.95, 0.95). Pupil shape is shapekey/geometry-driven in Blender and the iris mesh is a ring, so the black socket behind it still reads as a pupil in the phone file — that is the honest limit, not a baked pupil picture.
- Phone GLB FINAL: qhala_phone_fixed.glb, 29,317,240 bytes (was 67,346,196), header total matches file size. 8 meshes: body 16,976 verts, brows 124, lashes 212, feet claws 2,700, hand claws 2,700, head 6,400 + 1,667 + 460, eyes 386 + 636, tongue 959. 8 materials: body/head roughness 0.4, glow trim-only, mouth roughness 0.4 with normal scale 1 (was 5), brows/lashes dark purple-grey roughness 0.6, socket black, iris flat yellow-green roughness 0.3, sclera flat off-white roughness 0.4. 10 pictures, all at phone size, no eye-mask as shine/metal, no full-glow pictures as emission. Skins: qhala_rig 1,463 joints + metarig 774 joints. Animations: 0 (none claimed). Brows/lashes/eyes are denser than the old phone file because Mirror+Subsurf are applied once in the phone copy; position check proves they are NOT duplicated on top of themselves (only 20/124, 14/212, 26/386, 82/636 position duplicates, which are normal UV seam splits).
- Head warning FINAL STATUS: STILL PRESENT in the export log, even after removing every non-armature modifier from the head in the phone copy (Subsurf, Shrinkwrap, both CorrectiveSmooth). Geometry is NOT broken: head vertex counts are identical to the old phone file (6,400 + 1,667 + 460), body identical too. Exact remaining cause was not isolated; most likely candidates left are the 36 shapekeys + custom normals + 64 non-manifold edges (mouth/eye openings, normal for a head) + vertex colours. Reported honestly, not hidden, not claimed resolved.
- Blender quits with a segfault (exit 139) after the phone export finishes writing the GLB, both times. The file is complete and header-valid before quit, so this is a shutdown crash, not an export failure. Still, the phone file should be opened in a viewer (headed check, main agent's job) before it is called clean.
- VM rebooted mid-task (uptime reset ~17:32): /tmp scripts were lost, the flat-eyes script was recreated in the workspace as phone_eyes_flat.py and the export was re-run cleanly. Original file MD5 unchanged throughout: d389801a9aaacb9298822d077ffdec99.
- Intermediate qhala_PHONE_WORK.blend deleted after final verification, as instructed. Kept: qhala_FIXED.blend, qhala_pass1_fixed.png, qhala_phone_fixed.glb, trim-only glow pictures, scripts, recheck.json.

## Re-check (done, recheck.json saved, run on qhala_FIXED.blend)
- Images: 16, all packed, 4096 in the master (phone copy downscaled to 2048).
- Materials (master): body/head/mouth roughness 0.4, emission strength 1.0 on the trim-only picture only, mouth normal 1.0, body/head normal 1.0, alpha 1.0 with no alpha picture linked. Blend flag still reads HASHED / DITHERED in Blender 5.2 (the old OPAQUE flag does not stick in 5.2) — materials are opaque in practice, but the flag itself was NOT changed, reported honestly. The eye-mask picture and glow-trim picture are still present in the file, but neither feeds roughness or emission any more (roughness and emission are unlinked, constant).
- Modifiers (master): body 1 armature, head 1 armature, duplicate Armature.001 gone. Head master still keeps its Subsurf + Shrinkwrap (removed only in the phone copy).
- UVs: body and head both inside 0-1, 0 outside, all faces smooth (body 16,800/16,800, head 8,328/8,328), every vertex weighted (body 15,439/15,439, head 7,709/7,709).
- Empty groups (master): body 35, head 137 — kept in the master, cleaned only in the phone copy, as the task ordered.
- Tongue orphan drivers: none left. Metarig hidden (hide_render true), untouched. Actions: 0. Lights: 4 (Key Sun, Rim Sun, Fill, Front), camera: 1 (Qhala_Camera).

## Still owed after this fix job (do NOT call Qhala wired)
- Pass 2 motion video (AUTHORED, 0 actions in original)
- Bone map / profile
- Live mini in menu / character select
