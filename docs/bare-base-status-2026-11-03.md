# Bare-base variants — status, restart #2 (third run overall), 2026-11-03

Working copies only. Originals were never opened for writing in this run; the Qhala original's MD5 was verified unchanged by the earlier fix job (d389801a9aaacb9298822d077ffdec99).

## Qhala — reframe re-run FIRST, done as far as the VM allows
- First clean re-run of reframe_render.py completed: qhala_bare.png, 640x640, 841,609 bytes, SHA-256 bfd4f388384147823334a36d5dfdb81a9f672418e81693ab312591744a624286, 2026-11-03 17:56 UTC. Close framing, figure fills frame width, legs cropped below the knee — that crop is a flaw of the original script's bbox-mean camera centre (0, 0.032, 1.303), not the old far framing.
- Corrected framing (reframe_render_fixed.py, true bbox min/max centre (0, 0.718, 0.886), width 1.695, height 1.797, 1.30 margin) verified in a Workbench preview only: qhala_bare_frame_preview.png, 291,991 bytes, full figure fits. The corrected textured Cycles render was killed twice with exit 137 (OOM) on the 7.7 GB VM while 5 sibling Blender jobs ran (load ~26). It is OWED in a quiet memory window — the Workbench preview is not presented as the textured proof.
- Bare variant verified: qhala_rig 1,463 bones, body 15,439 verts, all weighted, 14 images, 0 missing, brows/lashes/eyes visible, no separate clothing meshes in the file (nothing hidden — the file brings no clothes meshes). Duplicate armature modifiers (body + head, both on, both on qhala_rig) found in the bare variant and REMOVED in the working copy only (see duplicate-fix.json). Tongue14 driver warning still present in the bare variant (it was built from the original; the fixed master removed it).

## Jessy — VERIFIED
- jessy_bare.blend 28,186,428 bytes, Rig.BloodySussy 525 bones, body 12,829 verts all weighted, armature modifier "Esqueleto", pose test worked (upper_arm_fk.L, mean 0.033, max 0.309). Clothes hidden: Jessy.shirt, Jessy.Bra, Jessy.Pants, Jessy.Tennis (rig clothes switch + mask modifiers Pants/Tennis/Bra removed). Hair and both eyes visible. 10 images, 1 known missing: seamless-human-skin-normal-map_550v550.jpg (author's local path, not packed — skin slightly less detailed, already known, not a new break). Proof PNG: jessy_bare.png, 501,788 bytes, fully textured, full figure.

## Kiriko — VERIFIED
- kiriko_bare.blend 28,457,777 bytes, Kiriko_RIGIFY 624 bones, body 20,516 verts all weighted, armature modifier "Armature SkinBinding", pose test worked (upper_arm_fk.L, mean 0.020, max 0.243). Clothes hidden: PS Panty Mesh, Mask. Hair, eyebrows, eyelashes visible. 68 images in the variant file, 0 missing paths (source inspection counted 74 — unused images may have been pruned on save; no broken path was found). Proof PNG: kiriko_bare.png, 271,714 bytes, fully textured, full figure.

## Adri — BLEND VERIFIED, PROOF PNG OWED
- adri_bare.blend 355,690,613 bytes, built from Adrii_v5.2.blend (NOT the body-only phone copy). Adri Rig 727 bones (+ Hair 1 Rig 89, Hair 2 Rig 57 in file), body 20,525 verts all weighted, armature modifier "Armature SkinBinding", pose test worked (upper_arm_fk.L, mean 0.020, max 0.244). Clothes hidden: Bottom, Bottom.001, Bra, Dress, Top, Pantie, Pastie. Hair 1, Hair 2, eyelashes visible. 106 images, 0 missing.
- Proof PNG: OWED. The build's Cycles render was killed with exit 137 (OOM) after the blend was saved, so report.json has render: null. Do NOT claim an Adri bare PNG until a quiet-window render succeeds.

## Files
- ~/workspace/bare-base-work/verify_variants.json (Jessy/Kiriko/Qhala), ~/workspace/bare-base-work/adri/verify.json + pose_test.json + report.json, ~/workspace/bare-base-work/qhala/reframe-2026-11-03.json + duplicate-fix.json.
- No model binaries pushed to any repo. Reports staged here for parent push only.
