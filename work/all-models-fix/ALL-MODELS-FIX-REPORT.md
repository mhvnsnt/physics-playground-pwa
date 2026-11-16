# All-models fix from original base files — master report (staged only, NOT landed)

Private only. Originals untouched. No pushes by this job — parent lands after proof.
Pond method (template): never fix from a shipped/served GLB — original base blend only
(SmutBase original, or Western Heart intake copy where that is where the original survives).
Keep the model's own rig. Restore parts by name. In the EXPORT copy only, delete exactly
the masked verts where glTF Mask modifiers would otherwise be ignored (Pond rule, recorded
in MEMORY.md: Pond masks all weight 1.0; body foot verts deleted or skin feet showed over
frog feet — that rule is Pond-specific and is NOT applied blindly to other models).

## Audit counts (31 rows: 30 GLBs + Pond)
- PASS: 18 — Rahkasa, Conduit, Melanie, Kasumi, Chun-li Summer, GoldenThumbs, Studio Female,
  Build-A-Bod Female, Wolf womens, Wolf werewolf, YeahGal, YeahBoy, OWTBP, Speculum, Fusta,
  Cum Geometry v3, candycorn, AnalHook.
  Note: `images=0` was NOT auto-flagged — those PASS models have no material images in their
  originals either (flat-colour/vertex style). Recovery models (Conduit/Melanie/Kasumi/Chun-li)
  match their export reports; their unbaked shapekeys and 1024 px texture reduction are
  recorded limitations, not Pond-taxonomy defects.
- ISSUED: 11 — Adri, Kiriko meshopt, Kiriko full, Qhala complete, Daldri, Astra,
  Milking Machine v1.03, Jessy 2.0 (minor), Lae'zel female (clay), Spooki (severe),
  HTST variant2 (minor).
- MISSING-ORIGINAL: 1 — Town square lot (authored in menus-v4-work/, no external base file).
- BLOCKED: 1 in the original audit — Pond. UPDATE from the separate boots job
  (recorded in MEMORY.md 2026-11-04, after this audit): Pond is now FIXED by that job
  using the Pond method — original SmutBase file as-is, original rig 224 bones (NOT the
  shipped 52), black thigh boots with gold trim and green frog feet, dark green hair,
  brown goggles restored, foreign crotch blob removed, Mask handling in the EXPORT copy
  only (masks all weight 1.0, masked body foot verts deleted or skin feet showed over
  frog feet). Staged: pond_boots.glb 11,763,020 B, SHA-256 212050a6… (full hash in
  ~/workspace/pond-boots-work/BOOTS-REPORT.md). NOT landed by this job; parent lands
  after proof. Pond is therefore no longer counted as blocked here — it is fixed-staged
  by the boots job, and this job does not duplicate it.

Full per-model evidence: [audit/AUDIT.md](audit/AUDIT.md), [audit/audit.json](audit/audit.json).

## Western Heart findings (see audit/WH-AUDIT.md)
- WH repo is NOT on disk; only a root-listing snapshot proves roster/ existed.
- WH-intake: Pond, Ryusan, Tobi, Menajerii, Megami, Chatur. Direct SmutBase: Scarlett, Madelyn.
- WH profiles/movesets/bios do NOT exist on disk where models.json points — pointers and
  claims, not data. Do NOT count "698 moves" / "2,079 moves" until real files appear.
- Real WH data on disk: 6 rigs + bone names, meshes/textures actually present, one CMU
  boxing clip in Ryusan/Tobi (CMU135_04_boxing, 0–2.958 s; licence to confirm — CMU licence
  is free for all uses, may not be resold as motion data), and WH-Canonical-22 retarget maps
  (data only) — the correct vehicle for retargeting WH rigs.
- WH texture defects confirmed: Ryusan 0 textures, Menajerii 0 textures (add to ISSUED list
  for WH copies: Ryusan, Menajerii — fix from WH intake/GLB source, not from shipped copies).
- Excluded: any actual Tekken animation/mesh/texture file (commercial lineage), any verbatim
  WH Godot code copied into the web lab (re-implement data only), Pond crotch pieces as features.
- Claim-vs-file gaps: Scarlett models.json "251-bone/17-morph" vs disk file 1,111-bone;
  Madelyn "170-joint/153-morph" vs disk file 522-joint, 0 morphs. Models.json notes are not
  file evidence.

## FIXED (with proof, staged)
### Spooki — FIXED
- Original: SmutBase "Spooki The Busty Ghost Aunt [Hyper Breast Model] (GuacamoleMuffler OC)",
  https://smutba.se/project/b6a58440-7b80-4c28-9cff-7b510cb5c19d (licence not recovered).
- Old GLB: 2,706,916 B, 11 meshes, 1 shared image, NO base-colour texture anywhere.
- Fixed GLB: [spooki/spooki_fixed_idle.glb](spooki/spooki_fixed_idle.glb), 15,234,992 B,
  11 meshes, 24 images, 1 skin (Armature 284 — exact), per-part diffuse as base colour
  (Body, Eyes, Brows, Flame, Hair, Lashes, Panties, Sweater via Fabric colour, Teeth).
  VertexPaint untextured as in the original.
- Proof: [spooki/proof_front.png](spooki/proof_front.png) (Cycles, denoising ON, 128 samples,
  bright plain background, 720×720, 3/4 view — Spooki's arms reach forward along Y, so a
  straight -Y camera looks down her arms; the 3/4 angle is the honest showcase angle.
  Framing lesson recorded: her scale is ~20 units tall, camera distance ~65 needed for
  full body; pale white skin needs a mid-grey plain background or it washes out).
  Motion: DONE — [spooki/spooki_motion.mp4](spooki/spooki_motion.mp4), 21,591 B,
  SHA-256 e00e0bfa401e82e803d22ddebf3b0a74256ed43e3c6ac05a0eda619220878d47,
  31 frames at 24 fps, 720×720, duration 1.291667 s (ffprobe nb_frames=31).
  Loop verified closed: source f_0031 vs f_0001 mean abs diff 0.0099/255, max 1 level
  (denoising noise only); peak/trough frames move 6.95%/9.45% of pixels vs frame 1.
  Motion is a fixed-camera idle, NOT a claimed original clip. Eye-rigid flag RESOLVED
  2026-11-04 (see spooki/FIX-REPORT.md): original eyes are bone-parented to spine.004
  with no armature modifier, and the fixed GLB preserves that parenting (Eye nodes
  parented to joint node spine.004) — original-faithful rigid, not a skin loss, no
  weights invented, no re-export needed. Spooki is therefore DONE on texture, motion,
  and rig-faithfulness (staged, not landed).
- Life: AUTHORED_idle_spooki, 31 frames loop — root bob, torso/chest breathing sway,
  shoulder + hand sway (arms moving, not T-posed — her original pose is arms reaching
  forward, not a T-pose), eyelash blink frames 12–15, jaw subtle. Face: eyebrow/eyelash/jaw
  controls exist in her rig; no shapekeys in the original (none invented).
- Data patch (staged only): [spooki/data-patch.json](spooki/data-patch.json).
- Proposed dest: examples/spooki/Spooki.glb (replaces landed 2,706,916 B file).

## FIXED-IN-PROGRESS / QUEUED (fix scripts ready, Blender sequential after Spooki motion)
- Astra — PARTIALLY FIXED (staged, textures BLOCKED — see [astra/FIX-REPORT.md](astra/FIX-REPORT.md)):
  re-exported from original `sess-3768164200/...foxxo7d_astra...blend` (13,839,497 B):
  23 meshes incl. full outfit/hair/shoes set, skins Armature_Astra 1099 + Carbine S0 15
  + metarig 299 = 1413, body morph targets 241, exactly the 3 original actions (foreign
  TOBI clip dropped) + AUTHORED_idle_astra. TEXTURES NOT FIXED: the 45 original texture
  files are missing on disk (`//textures/` never downloaded; all image datablocks 0×0,
  unpacked) — fixed GLB still has 1 image and renders magenta/black. Next step is a
  parent/browser job to recover the texture set (SmutBase URL not in records, never
  guessed), then a re-export from that copy. Do NOT land the current file as "fixed".
  Life: AUTHORED_idle_astra (31-frame loop, in the GLB); full walk/life set still
  NEEDS-RETARGET. PoseLib frames 1–5 verified pixel-identical — poses, not motion.
- Kiriko (meshopt + full, same defects) — restore Mask + PS Panty Mesh, EyeMoisture-4
  texture (Kiriko_Eyes_B), from original `Kiriko Blacked.blend` (28,463,254 B, rig 246 exact).
  Morph targets: 0 in GLB vs 415/12/12 shapekeys — full shapekey bake is a separate heavy
  export; first fix restores meshes + texture, morph bake recorded as follow-up, not claimed.
  Life: NEEDS-RETARGET (0 original actions; deformation/belly-poke work is separate).
- Qhala complete — morph targets for brows (Cube, 7 shapekeys), lashes (Cube.002, 40),
  Tiny Eye (15) that its AUTHORED life animations target; plus body_glow/head_glow/
  head_eyemask images, from `qhala_FIXED.blend` (116 MB, already material/rig-fixed).
  Life: already has 3 AUTHORED life animations — fix makes the lash/head ones actually drive
  targets instead of empty channels.
- Jessy 2.0 (minor) — restore 2 missing normal maps (CondensationNormal.jpg,
  seamless-human-skin-normal-map) from original `Jessy_v2.blend`. Life: has 4 Esfera_acción
  actions + walk v2 work; arms-fix already ordered separately (T-pose arms in motion).
- Milking Machine v1.03 — restore Handle/Wheel textures from v1.03 original blend.
  Life: prop — handling motion, not face/arms (see PROPS-ENV-AUDIT.md).
- HTST variant2 (minor) — re-export from HTST.blend, dropping foreign Main/GlowEye/
  dildo.001 materials, extra DildoK2Rig.001/.002 rigs, and 3 near-zero clips.
- Daldri — face texture wrong (Makeup map instead of face diffuse), 13 vs 31 original
  images, reduced 31-mesh subset vs 538 original meshes. Fix: re-export from
  Daldri_Final_2.02.blend (108,735,384 B, CC BY-NC-ND 4.0). Life: NEEDS-RETARGET
  (0 original actions; Daldri Pass 2 motion exists Blender-side, not in phone GLB).
- Adri — hair missing (Hair 1 + Hair 2 in working copy, absent in phone GLB).
  BLOCKED for a quiet window: original 355,696,902 B (LARGE-LOAD). Clothing absence is
  the intentional bare-base variant, not counted as a defect for the bare version;
  a clothed original-faithful version is a separate export. Life: has AUTHORED_idle_60
  + walk v2 (arms fix ordered: zombie arms rejected, sexy walk retarget owed).
- Lae'zel female — clay (0 images). BLOCKED for a quiet window: original 675,653,991 B,
  48 actions. Fix: textured export + full clip 1–501 motion (not 1–151 clay excerpt),
  arms moving, jiggle baked — already ordered separately; do not mix clay/textured.
- WH copies Ryusan + Menajerii — 0 textures in WH GLB copies. Fix from WH intake source
  when located (WH repo not on disk); otherwise BLOCKED on WH-repo read / Jay-supplied file.
  Life: Ryusan/Tobi share the CMU boxing clip (licence to confirm); Menajerii NEEDS-RETARGET.

## Life table (all models — no T-pose left as "motion")
- Life present in a file: Adri (AUTHORED_idle_60), Qhala (3 AUTHORED life anims, targets
  being fixed), Jessy (4 actions + walk v2), Melanie (LBF RIGAction), Wolf pair
  (AUTHORED_idle_60), HTST (3 clips, foreign extras to drop), Ryusan/Tobi (CMU boxing clip),
  YeahGal/YeahBoy (AnonRigAction 0–12 frames only — short, not a full life set),
  Astra (AUTHORED_idle_astra, 31-frame loop, in the staged GLB — short idle only,
  full life set still owed).
- NEEDS-RETARGET (no actions in original, plan: CMU open mocap via WH-Canonical-22 map
  for WH rigs / direct retarget for others, arms opposite legs, relaxed elbows, hip sway,
  breathing, blink/gaze where the rig supports it; face motion for WH Mixamo-style rigs
  has no face bones and 0 morph targets, so face life there needs authored shapekeys —
  recorded, not faked): Kiriko, Daldri, Spooki (AUTHORED idle now covers it —
  moved to FIXED above), Pond, Menajerii, Megami, Chatur, Conduit, Kasumi, Chun-li Summer
  (recovery GLBs: 0 actions; shapekeys unbaked — retarget + bake as one job),
  Rahkasa (0 actions), GoldenThumbs/Studio/Build-A-Bod (AUTHORED_step_sway_loop only —
  partial life, full set owed). Astra moved out of this list for short idle only;
  its full walk/life set is still owed.
- T-pose rule applied: T-pose is fine ONLY for a first showcase still. No T-posed file
  is delivered here as alive. Spooki's motion is an authored idle, labelled AUTHORED.

## Props + environments
See [PROPS-ENV-AUDIT.md](PROPS-ENV-AUDIT.md): Toybox 13 = EXPORT-OWED (originals on disk,
no phone GLB yet — not Pond-defective); HTST + Milking as above; other props PASS;
town square lot = authored, no external original; 10 SmutBase environments = BLOCKED
(URLs not recovered, 0 files on disk — parent/browser job needed, never substituted).

## Blockers (exact)
1. Adri + Lae'zel originals are LARGE-LOAD (355 MB / 675 MB) — quiet-window exports owed.
2. Pond boots — separate boots job; WH intake blend boot geometry unverified.
3. WH repo not on disk — Ryusan/Menajerii texture fix + any WH profile/moveset needs an
   authorised WH-repo read or a Jay-supplied file.
4. 10 SmutBase environments — URLs not recovered; browser/download job needed (parent).
5. Kiriko full morph bake (415 shapekeys) — heavy follow-up export, not claimed in first fix.
6. Spooki idle motion video — DONE 2026-11-04 (see Spooki section above); no longer a blocker.
9. Astra textures — BLOCKED 2026-11-04: the 45 original texture files are missing on
   disk (no `//textures/` folder beside the original .blend, no Astra texture file
   anywhere in the workspace). The mesh/rig/action/idle fix is staged, but the file
   must NOT be landed as fixed until the texture set is recovered (parent/browser job;
   SmutBase URL not in records, never guessed) and the export re-run + re-verified.
7. Nothing in this report is landed. Parent lands after proof, per item, with size/SHA
   re-verified against the staged file at push time.
8. Standing rules noted for follow-up (recorded in MEMORY.md during this job, NOT done
   by this model-fix job): research pass every turn, deeper and deeper, data- AND
   research-backed, no hand-tooled prototypes except where no industry-standard feature
   exists; wire up senses/actuators too (phone touch, haptics/vibration, any other free
   sensory/actuator route that fits the PWA) 100%; wire up 100% anything free that helps
   (open-source AND free non-open-source, licence/cost recorded per tool, no paid tools
   bought without Jay). The touch/haptics wiring is PWA app work for the parent, not a
   model-file fix — flagged here, not claimed.
