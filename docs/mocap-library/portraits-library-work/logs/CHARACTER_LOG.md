# Physique Lab — portraits + pose art log (Blender 5.2.0, Linux VM)

Staging only. NOT pushed to any repo. Rendered from the real model file as-is —
no file regeneration, no substitute character, no AI/generic image.
Background: dark studio grey (0.12, 0.13, 0.16). Lights added only if the file
has none. Hair, texture/colour, eyes, eyebrows, lashes left ON as in the file.
Widget meshes (WGT-*) hidden from render. Ground "Plane" and GZM gizmo meshes
in Adri's file are excluded from CAMERA FRAMING only (they still render);
otherwise a 5.9 m ground plane shrinks the character to a dot.

Render scripts: `../render_portraits.py` (evaluated-bbox fit, Cycles/EEVEE),
`../render_boundbox.py` (bound-box fit, engine selectable; used after Cycles
and EEVEE were both OOM-killed on Kiriko's file on this 7.7 GB VM).

Poses (neutral labels): stand = file's own default pose, card = rest/T-pose
showcase (first showcase only), sit / lean / dance / lie = real bone poses
on the file's own rig (Rigify FK with IK_FK=1, or Rigify driving Daz bones
via COPY constraints for Kiriko). Lie = rig rotated 90° about world Y, body
horizontal, framed from the evaluated (deformed) bbox.

## DONE — full set (card + stand + sit + lean + dance + lie)

### Jessy 2.0 — DONE, verified visually
- Source: `~/workspace/browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend` (27 MB)
- Rig: Rig.BloodySussy (Rigify, 525 bones; deform rig by modifier votes 10)
- Card: T-pose (rest pose), EEVEE 16 samples, 640×640
- Poses: Cycles 16 samples CPU, 640×640, evaluated-bbox camera fit
- Files: cards/jessy_card.png; poses/jessy_stand.png, jessy_sit.png,
  jessy_lean.png, jessy_dance.png, jessy_lie.png
- Note: one creator texture path missing in the download (skin normal map);
  renders still completed. Sit reads from the front as thighs forward,
  shins down; lie is horizontal across the frame.

### Kiriko (original, SultryRenders — NOT the curvy version) — DONE, Workbench
- Source: `~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend`
  (28 MB) + textures/ (169 MB, 0 missing)
- Rig: meshes deform from 'Kiriko' (246 Daz-style bones); those bones COPY
  the Kiriko_RIGIFY DEF bones, so posing MUST go through Kiriko_RIGIFY FK
  (thigh_fk/shin_fk/upper_arm_fk/forearm_fk/spine_fk, IK_FK=1). Direct Daz
  bone rotations do NOT move the mesh — proven by three identical renders
  that were discarded and re-rendered via Rigify.
- Card/stand: file default IS the rest/A-pose, so card and stand are the
  same pose (both kept, honestly labelled).
- Engine: Workbench (flat shading, skin/hair/eye colours visible) for ALL
  six, because Cycles 16 and EEVEE 16 were both OOM-killed (exit 137) on
  this VM for this file, even at 512 px / 8 samples. The earlier textured
  Cycles card still exists at `~/workspace/ui-art-work/cards/kiriko_card.png`
  (1.2 MB, 1080×1080) and at `~/workspace/kiriko-full-here.png` (1.2 MB) —
  use those as the textured showcase alongside this library's Workbench set.
- Files: cards/kiriko_card.png; poses/kiriko_stand.png, kiriko_sit.png,
  kiriko_lean.png, kiriko_dance.png, kiriko_lie.png (lie reframed from the
  evaluated bbox after the first attempt landed in a frame corner).

### Adri (Adrii v5.2) — DONE, Workbench, reframed
- Source: `~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend` (340 MB)
- Rig: Adri Rig (Rigify, 727 bones; Hair 1 Rig 89, Hair 2 Rig 57)
- Engine: Workbench for all six (Cycles/EEVEE not retried after Kiriko OOMs;
  Adri is heavier than Kiriko). First pass was framed on the 5.9 m ground
  Plane and came out tiny; second pass excludes Plane/GZM from framing
  only and fills the frame.
- Files: cards/adri_card.png; poses/adri_stand.png, adri_sit.png,
  adri_lean.png, adri_dance.png, adri_lie.png
- Note: Adri's file default is also the rest/A-pose, so card and stand
  match; sit/lean/dance/lie were verified visually as real poses.
  Adri's six PNGs all report 1,642,183 bytes — that is a Workbench PNG
  size quirk for this scene (near-flat colours), NOT identical images:
  their hashes differ (card 2f0a5525…, sit d4091f61…, lie 8a864675…)
  and card (straight legs), sit (bent legs) and lie (horizontal) were
  each viewed and differ visibly.

## DONE — full set (card + stand + sit + lean + dance + lie) — continued

### Qhala Blender Upgrade 1.1 — DONE, verified visually
- Source: `~/workspace/missing-favorites-work/qhala/Qhala_Upgrade_Version_1.1.blend`
  (117,072,476 bytes; landed during this job by a sibling worker, also at
  `~/workspace/browser_downloads/sess-730209713/...Qhala_Upgrade_Version_1.1_XiMddxB.blend`)
- Rig: qhala_rig (1,463 bones, Rigify-style with bip_ prefix and _l/_r
  suffixes: bip_hip_fk, bip_knee_fk, bip_spine_0_fk, bip_UpperArm_fk;
  IK_FK=1 set on bip_hip_parent and bip_UpperArm_parent both sides).
  First pass used the generic rig path and produced card-identical
  sit/lean/dance files — those were DELETED and re-rendered with the
  bip_ mapping. Card reframed at dist factor 2.1 after the first card
  clipped her feet.
- Engine: Workbench, 640×640, for all six. First-pass lie was already
  horizontal; second-pass lie reframed at 2.1.
- Files: cards/qhala_card.png (265,477 B); poses/qhala_stand.png
  (265,472 B), qhala_sit.png (263,782 B), qhala_lean.png (272,550 B),
  qhala_dance.png (254,056 B), qhala_lie.png (283,130 B).
- Note: sibling's textured Pass 1 (qhala_pass1_cycles.png) and phone GLB
  (qhala_phone.glb, 65 MB) already exist in missing-favorites-work/qhala/
  — this library's set is the Workbench portrait/pose set, not a
  replacement for those.

## DONE — card only (poses queued, not faked)

### Lae'zel (female default) — card DONE, isolated body+hair
- Source: `~/workspace/real-model-demo-v2/_laezel/Lae'zel.blend` (645 MB)
- Card shows ONLY: BG3 Female (body), BG3 Eye Moisture, HAIR_GTY_F_Laezel_Mesh,
  HAIR_GTY_F_Laezel_Accessories_Mesh. The full file also contains 4.9 m
  control-shape meshes (Eyelid/BrowControl/etc.) and clothing meshes that
  blew the first full-file framing out to dist 8.5 and a tiny figure;
  the isolated card fills the frame. Clay (textures missing in the zip,
  as previously recorded) — not textured, honestly labelled.
- Engine: Workbench, 640×640. File: cards/laezel_card.png (235,558 B).
- Poses: queued (BG3 rig posing not attempted in this job).

### Astra — card DONE from her GLB; her .blend renders BLACK on this VM
- GLB source (card): `~/workspace/real-model-demo-v2/astra_animated.glb`
  (29 MB). Engine: Workbench, 640×640. File: cards/astra_card.png
  (272,749 B) — full figure, hood, outfit, weapon, small in frame
  (GLB bounds are large).
- .blend source (FAILED, evidence kept out of the deliverable set):
  `~/workspace/browser_downloads/sess-3768164200/...foxxo7d_astra_gndIjvl.blend`
  (14 MB) renders PURE BLACK (max channel 1/255, measured) in Workbench
  AND Cycles, with forced grey world, forced lights, and compositing off.
  Control test: the identical diagnostic on Jessy's file renders a red
  background correctly, so this is Astra's file, not the script. Likely
  cause: 44/45 texture paths missing (texture pack not downloaded).
  The black stand file was DELETED so it cannot be mistaken for a portrait.
  Next step: download the Astra texture pack (163.85 MB, SmutBase) via a
  parent live-browser delegation, then re-render from the .blend.
- Poses: queued.

### BuildABod Female 1.3 — card DONE
- Source: `~/workspace/real-model-demo-v2/_buildabod/BuildABod_Female_1_3.blend`
  (104 MB). Rig: armature (174 bones; script labelled it "daz" — that label
  is not verified, card mode does not pose, so it does not affect output).
- Engine: Workbench, 640×640. File: cards/buildabod_card.png (73,628 B).
  Base body, T-pose, no hair/clothes in the file. Poses queued.

### GoldenThumbs Feminine Humanoid Base Mesh — card DONE, unrigged
- Source: `~/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend`
  (596 KB). Rig: NONE (0 bones) — confirmed again in this job. No skeletal
  poses are possible until it is rigged; the card is the base mesh as-is
  (headless base — the file's mesh has no head, that is the file, not a
  render error).
- Engine: Workbench, 640×640. File: cards/goldenthumbs_card.png (245,161 B).

### Blender Studio Human Base Meshes, female — card DONE, one mesh isolated
- Source: `~/workspace/real-model-demo-v2/_studio/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend`
  (48 MB, 107 meshes). Card shows ONLY GEO-body_female_realistic plus its
  two eye meshes; the other 104 meshes (male parts, stylised parts, body
  parts) were hidden for this portrait. Base body, no hair/clothes.
- Engine: Workbench, 640×640. File: cards/studio-female_card.png (267,183 B).
  Poses queued (no armature in the bundle).

### Wolf (werewolf version) — card DONE
- Source: `~/workspace/browser_downloads/sess-1454347494/...the_wolf__rig_blender_werewolf_version.glb`
  (34 MB). No deform armature found on GLB import (modifier votes none) —
  poses need rig investigation first, queued.
- Engine: Workbench, 640×640. File: cards/wolf_card.png (308,206 B) —
  T-pose, face/hair/paws visible, grey (GLB materials flat in Workbench).

### Scarlett — card DONE but DISTORTED on Blender GLB import, flagged
- Source: `~/workspace/hold-none-work/src/Scarlett.glb`. Rig on import:
  RIG-SCARLETT (8 modifier votes).
- Engine: Workbench, 640×640. File: cards/scarlett_card.png (274,620 B).
  WARNING: hips/thighs render pinched and distorted in BOTH the reset card
  and the as-is stand render, so this is how the GLB imports into Blender,
  not a posing error by this job. Do NOT use as a clean portrait yet.
  The distorted stand duplicate was DELETED. Next step: rig/import
  investigation for Scarlett's GLB before any pose work.
- Poses: queued behind that investigation.

### Madelyn — card DONE
- Source: `~/workspace/hold-none-work/src/Madelyn.glb`. Rig on import:
  Control Rig (5 modifier votes).
- Engine: Workbench, 640×640. File: cards/madelyn_card.png (255,411 B) —
  T-pose, bunny ears/hair/body correct, small in frame (GLB scale).
  Poses queued.

## FILE NOT ON DISK YET — download in progress, one at a time (temporary status)

Per the no-lazy-label rule, these are NOT finished answers. Verified SmutBase
project URLs below come from the repo's own download queue
(`~/workspace/hold-none-work/url-audit/all-urls-todo.json`, ids 130/
178/179/180/181) — none guessed. SmutBase page text fetch from this
subagent is BLOCKED by policy (browser.open: "Domain smutba.se is blocked
by policy"), and this subagent cannot run live-browser tasks, so the click
to download must be done by a parent/root live-browser delegation, ONE file
at a time, SmutBase never parallel, personal private use only, files never
into a public repo. Next step, in order: Daldri first (Qhala landed during
this job and is now DONE above).

- Qhala Blender Upgrade 1.1 — LANDED DURING THIS JOB, see DONE section above.
  (Queue id 129, URL https://smutba.se/project/4c7cfba9-6c9e-47ac-a450-8bd7cda0a52e/.)
- Daldri 2.0 — URL: https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/
  Creator/licence/size NOT STATED in queue — read from page at download.
  Status: queued after Qhala.
- Conduit — URL: https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/
  Creator/licence/size NOT STATED in queue — read from page at download.
  Status: queued after Daldri.
- Melanie Hazelton — MsLewd, CC BY-NC-ND 4.0, 339.19 MB (queue) — URL:
  https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/
  Status: queued after Conduit.
- Kasumi — Arhoangel / uploader GamePlayerFR, CC BY-NC 4.0, 334.39 MB — URL:
  https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/
  Status: queued after Melanie.
- Chun-li Summer — URL: https://smutba.se/project/dbcad576-a02a-4573-ae7e-6ae8558d6c80/
  (MEMORY: previously page-verified as Chun-li Summer Outfit, lacoux3d,
  Blender 4.4, Chunli_Summer.rar 459.87 MB, CC BY 4.0 — re-check on page.)
  Status: queued after Kasumi.

Once each file lands: verify size on disk → load original as-is → card
(T-pose showcase) → stand/sit/lean/dance/lie → add to this log. A download
alone is not done.

## Also noted (not rendered in this job)
- Lae'zel mode switch (MEMORY 2026-11-03 ~09:57): female file is the
  default; a FUTA variant file (Laezel_FUTA.zip 437.31 MB, Lae'zel FUTA.blend)
  is a switchable mode, reversible, private only. FUTA file NOT found on
  disk in this job's search — it is queued with the same download rule
  (needs its verified URL; none was in the todo entries checked here).
  Only the on-disk female Lae'zel file is rendered here.
