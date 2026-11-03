# Get it all done 100% — Rigify finish + no-regeneration, remaining items

Jay order 2026-11-03 ~06:27 CST, plus update ~06:29: Daz rigs are legally owned (private only, nothing redistributed), and phone live test cannot happen until the deployable build is up — deployable build first, then phone test.

Per-item pass/fail (details in docs/all-done-100/):

1. Phone live test — VIEWPORT SMOKE ONLY, NOT real phone. Served build files present at HEAD, local http.server smoke 200 for Original Viewer / Biomech / models-data. Real phone test is PENDING deployable build, then Jay's step. Important: Kiriko and GoldenThumbs are NOT in live content/models-data.js (local/device-only); Lae'zel's served entry is device-only. A Pages link alone will not load any of the three — phone test needs the build PLUS Jay's device files.

2. Per-character profile confirmation — DRAFT ONLY, NOT Jay-confirmed, NOT auto-applied. Drafts for GoldenThumbs, Lae'zel, Kiriko in docs/all-done-100/profiles/ + docs/all-done-100/all-done-profiles-preview.md, defaults reused from served Lae'zel draft (stiffness 60, damping 1.4, gravity -9.8; XPBD 12 / 0.12 / 0.8). Kiriko jiggle chains left null — not measured, not invented.

3. Pages live URL — NO connector operation exists to enable Pages (40 tools checked, no Pages/site/settings tool). NOT attempted, link NOT guessed. Jay's step: Settings > Pages > Deploy from a branch > main / root > Save, then read the URL GitHub shows there. Pages-ready evidence: index.html at root, sw.js cache physics-playground-v26, Lab.order ending biomech, showcase, originalviewer.

4. Textured Kiriko phone GLB — PASS (local only, NOT pushed). Root cause proven: 0 of 29 materials contain a Principled BSDF node — all surfaces use DAZ group nodes, which the glTF exporter drops. Fix: Principled conversion (no bake, no OOM), unhide Genesis armature in-memory (exporter skips hidden armatures). Result: kiriko_phone_textured.glb 39,333,284 bytes (down 72.1% from 140,996,100 baseline), 30 textures / 14 images, 29 materials, 4 meshes, 1 skin Kiriko 246 joints, 0 morphs, 0 animations. Wrong-rig finding: old baseline's Rigify skin (624 joints) was wrong — vertex groups match Genesis 173/175 vs Rigify 14/175, so Rigify was dropped. Limit: tattoo/decal overlays, _B bump and _S specular maps not carried — conversion, not bake. Phone textures downscaled to 2048 px, originals untouched.

5. Compressed phone GLB — PASS for both, exported AND parsed (Blender re-import, rig + 29 materials + 14 images intact). Meshopt: 27,063,092 B (-31.2%), EXT_meshopt_compression. Draco: 23,326,336 B (-40.7%), KHR_draco_mesh_compression. Fix: first failures were missing libmeshoptimizer.so / libdraco.so.9 — bundled libs live in blender-5.2.0-linux-x64/lib/ and need LD_LIBRARY_PATH set when invoking the binary directly; this likely explains the previous Draco failure. Caveat: compressed GLBs need a decoder in the phone viewer — keep uncompressed textured GLB as fallback. GLB/USD files themselves are local only in ~/workspace/kiriko-phone-local/, NOT in this repo push.

6. Fresh Diffeomorphic import — INSTALL PASS, IMPORT BLOCKED (not faked). Diffeomorphic 5.3.0 installs/enables in Blender 5.2.0, 306 DAZ tools register (Easy Import, Convert to MHX, Convert to Rigify, Import Body Morphs). Ownership blocker removed by Jay's 2026-11-03 confirmation. Remaining blocker: zero .duf/.dsf/.dbz files found in workspace/Downloads/Documents — Kiriko/Adri on disk are already-imported .blend files, not Diffeomorphic input. Needed: a Daz Studio export (.duf + .dbz pair) from an owned Genesis figure, from Jay's own machine (Daz Studio is Windows/Mac only, not on this Linux VM).

7. USD test — PASS as a test, NOT a phone format here. kiriko_phone_textured.usd 19,541,968 B plus external textures/ (~21 MB), ~40 MB total, not a single file. Preserves exact vertex counts on re-import (body 20,516, hair 217,516 — glTF inflates by triangulation/splits), 246-bone armature, 29 materials + 15 images. Drops: textures external, no Draco/meshopt compression, minor vertex-group shifts, stray world HDR copied in, UsdSkel phone skinning untested. Phone deliverable stays glTF (Physique Lab is a glTF/three.js PWA).

8. GoldenThumbs counting — RECONCILED to ONE number: 93/160. Rule: a DEF group counts iff ≥1 vertex has a normalised weight > 0.01 (per-vertex sum 1), matching the served lab's cleanup rule. Re-measured: canonical files 93/93/93 (any/stored/normalised), second run 30/30/30 — zero trace-only groups, so no threshold converts 93↔30. Gap is two different fitting passes: canonical hanging-arm fit spreads verts across 63 more groups; second run wide-arm fit pulled hand verts into DEF-hand (281 vs 96) and spine verts into DEF-spine (132 vs 6). 30/160 retired as "second-run body-only rig". 67 empty canonical groups are finger segments .02/.03, most face detail, tongue, spine.001/.005 — a mesh limit on the 609-poly base, not a rig failure.

9. Wiggle 2 bake in 5.2 — UNBLOCKED by two routes (test chain only, not a real character). 5.2 + original 2.2.4: FAILED, reproduced ('Bone' object has no attribute 'select' at line 666). 5.2 + PR #116 fork file: BAKED (FINISHED), action WiggleAction, baked motion persists. 4.2.3 + original 2.2.4: BAKED (FINISHED), proven fallback. 5.2 + Wiggle Bones 1.1.2: BAKED (FINISHED), property API grouped (pose_bone.wiggle.*), scripts need adapting. Caveat: flat stiff-60/damp-0.4 test recipe is untuned (tip deviated ~1.9 m on a 1.5 m chain) — per-character tuning + user preview still required. Physique Lab Verlet/XPBD labs remain the fallback. Upstream master has NOT merged PR #116 — a fresh master clone still has the bug.

10. Blender Studio female mesh — UNRIGGED candidate only. Bundle human-base-meshes-bundle-v1.4.1.zip: 382 mesh objects / 227 mesh pieces, 0 armatures, 0 shape keys, 0 materials — a parts library, not a complete character. Female realistic body 10,582 verts; female stylized body 12,502 verts. Remaining: assemble female parts, Rigify metarig + skinning, face work, materials.

Still NOT done, with whose step:
- Real phone test: Jay's step, AFTER deployable build is up (plus his device files for Kiriko/GoldenThumbs/Lae'zel).
- Per-character profile confirmation: Jay's confirm/reject taps on the drafts above.
- Pages live URL: Jay's Settings step, then read URL back from GitHub Settings before calling it live.
- Fresh Diffeomorphic import: Jay's step — supply a .duf + .dbz export from an owned Genesis figure from his own machine.
- Textured phone GLB texture bake, morph preservation in phone GLBs: not claimed, owed if wanted.
- Wiggle route choice: Jay/parent choice — PR #116 fork file vs Wiggle Bones 1.1.2 (4.2.3 + original as fallback).
- Blender Studio assembly/rig: remaining work, not attempted beyond inspection.

Research basis: landed animation-and-rigging research (Mixamo/CC0, Daz store, Diffeomorphic MHX/Rigify, retargeting, pose libraries, Blender/Daz/Koikatsu/HS2 workflows). No model files pushed via snapshot in this commit; GLB/USD/phone textures stay local only.
