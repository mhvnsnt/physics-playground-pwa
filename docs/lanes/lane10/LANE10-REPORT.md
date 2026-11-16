# Lane 10 — Partial models: Ann, Rahkasa, Western Heart 8 + Scarlett action decode
Date: 2026-11-03. Blender 5.2.0 LTS, Cycles CPU (Eevee does NOT run on this VM:
EGL_BAD_MATCH, no GPU surface — Eevee renders abort; Cycles is the working renderer).
All renders: bright lighting, plain light-grey background (world 0.92 grey, key/fill/rim
area lights + sun). No dark/moody lighting. Originals untouched; all work from copies in
`lane10-work/audit/` (sources) and `lane10-work/renders/` (outputs). Nothing pushed to
the repo by this lane (docs staged only). Model files never into a public repo.
Live mini in app: NOT proven for any model in this lane (deploy blocked elsewhere);
phone GLBs below are verified to load in Blender, which is not an in-app mini proof.

## Standing treatment applied (Jay 2026-11-03)
- Motion realistic, arms natural/relaxed/opposite legs, never T-pose in motion
  (T-pose is first-showcase still only). No zombie/Frankenstein walk anywhere here.
- Jiggle: NOT baked in these renders. Jiggle tuning is reported as numbers only
  in each model's section and is NEVER auto-applied (Jay confirms first).
- Own rig only. Everything the file came with is attached and recorded; nothing
  dropped silently. Where a file's own material/texture state is defective, it is
  reported as source state, never silently remapped or faked.

## Clip decode verdicts (measured, not assumed)

### Scarlett — Action.001: PLAYABLE partial-body clip (decode ONLY for this lane)
- Source served GLB (`Scarlett.glb`, 20,732,212 B): 0 animations, 1,111-joint skin,
  16 images, 14 materials. The action lives in the phone GLB, not the served GLB.
- Phone GLB (`scarlett_phone.glb`, 739,108 B): Action.001 = 20 GLB channels, all
  rotation, 90 keys each, GLB time 0.0417–3.0083 s. In Blender 5.2 it imports as
  80 fcurves (20 bones × 4 quaternion components), ALL 80 moving, frames 1–72.2.
- Moving bones (20): hips, DEF-spine, DEF-spine.003, DEF-spine.006, DEF-thigh.L/R,
  DEF-shin.L/R, DEF-foot.L/R, DEF-toe.L/R, DEF-upper_arm.L/R, DEF-forearm.L/R,
  DEF-hand.L/R, neck, head. Quaternion component ranges up to ~0.90 (thigh.R).
- Verdict: PLAYABLE clip, partial body (hips/spine/legs/arms/head; NO fingers,
  NO root translation — motion in place). It is NOT a pose block and NOT a prop
  block: every channel genuinely changes over 90 keys. Origin/source of the clip
  is not recorded in the file, so it is labelled FILE-CLIP here, not REAL mocap.
  Library counting and any motion video for Scarlett stay with Lane 2A / parent.
- Phone GLB mesh state (for context): 1 mesh, 19,334 verts, 37,905 polys, 2 images
  (HF_TH_Arms_B, HF_TH_Legs_B), 3 materials — a stripped phone variant, not the
  full served model. Scarlett portrait re-render / import distortion fix: Lane 2A,
  NOT done here.

### Ann — rig_fist: PLAYABLE finger-only clip, NOT a full-body clip
- Source: `Ann_v1.11_Public.blend`, re-verified 45,793,332 B on disk.
- Source blend actions: `Ann_rigAction.004` = 505 fcurves, 0 moving, single frame
  12 — a POSE BLOCK, not counted. `rig_fist` = 360 fcurves, 88 moving, frames
  −10…10, 3 keys per curve, moving bones = 32 finger control bones only
  (index/middle/ring/pinky/thumb, L/R, segments 1–3 + pinky base). Ranges up to
  ~1.07 rad (thumb2). It is a fist open↔close finger transition, 21 frames.
- The showcase's "1455 channels" figure is the PHONE GLB's export expansion, not
  the source: phone GLB `AUTHORED_idle_60` has 1,457 GLB channels; phone
  `rig_fist` imports as 4,850 fcurves, 148 moving, frames 1–10, 40 bones
  (adds middle1_base/ring1_base + deform middle1/ring1) — still fingers only.
  The negative half (−10…0) is dropped by the phone export.
- Verdict: rig_fist is a REAL moving finger gesture clip. Do NOT count it as a
  full-body animation clip. Ann's motion video is therefore AUTHORED full-body
  (see below); rig_fist is reported separately and is not presented as body motion.
- Ann source damage (on open in Blender 5.2): 11 shape keys deleted as invalid
  pointers (KEKey.001, .003, .004, .005, .006, .007, .008, .012, .013, .014, .015).
  Surviving: body mesh 171 shape keys, apron 65. Rig: Ann_rig 485 bones +
  Ann_skselector 14. Body 21,021 verts / 20,636 polys, 86 packed images, 88 materials.
  Ann still render: BLOCKED by OOM (exit 137) in this VM's shared load — retry
  planned from a texture-downscaled working copy (see Still-owed).

### Ryusan / Tobi — CMU135_04_boxing: PARSES NOW, PLAYABLE (re-export check)
- Previous state: "tracks did not parse — UNCOUNTED". Cause found: the animation
  data lives in a meshopt-compressed buffer; parsers without a meshopt decoder
  cannot read it. Blender 5.2 (with its bundled libmeshoptimizer) imports it.
- Ryusan source GLB (2,121,260 B): boxing imports as 730 fcurves, 98 moving
  (94 real rotation curves + 4 scale curves at ~1e-6 noise), 24 moving bones,
  frames 0–71. Tobi source GLB (4,119,856 B): same action, 730 fcurves,
  94 moving, 24 moving bones, frames 0–71.
- Moving bones (both): Hips, Spine, Spine1, Spine2, Neck, Head, Left/Right Arm,
  ForeArm, Hand, HandIndex1, HandThumb1, UpLeg, Leg, Foot, ToeBase. Hips location
  is static (2 keys, range 0) — boxing IN PLACE, no root travel. 72 keys at
  24 fps = 3.0 s (GLB time 0–2.958 s).
- Verdict: COUNTABLE as a playable clip, labelled RETARGETED (CMU mocap name
  embedded in the file; retargeted to each character's own 73-bone rig).
  Re-export round-trip check (Blender import → GLB export → re-parse): PENDING
  (runs after motion renders; results to be appended here, not claimed early).

## Per-model status (bone maps = the model's OWN rig bones)

### Ann — PARTIAL, motion video owed after still retry
- Rig: Ann_rig 485 bones (control-rig family: c_traj root, c_spine_02.x,
  c_head.x, c_arm_fk.l/r, c_thigh_fk.l/r). Bone map file: `bonemaps/ann.json`.
- Phone GLB: `phone/ann_phone.glb` 35,585,184 B (existing, verified load:
  Ann_rig 485, AUTHORED_idle_60 root-bob + rig_fist as above).
- Textures/materials/shape keys: as recorded above; 11 shape keys lost on open.
- Still: OOM-killed (exit 137) under shared-VM load. Next step (script ready,
  `blender_downscale.py`, not yet run): build a working copy with 4096-px
  images pre-scaled to 1024 on disk, then render still + AUTHORED motion from
  that copy. No still or motion video is claimed for Ann yet.
- Jiggle (numbers only, NOT applied): none measured yet; owed with motion.

### Rahkasa — still DONE, motion owed
- Rig: RahkasaRIG 975 bones (Rigify) + RahkasaRIG_Deform 133. Bone map:
  `bonemaps/rahkasa.json` (root, spine_fk.001, head, upper_arm_fk.L/R,
  thigh_fk.L/R). Body 29,215 verts / 29,403 polys, 99 shape keys; hair 10,185
  verts; 7 real packed images + 1 empty 'Render Result'; 4 materials; 0 actions
  in source blend (11,017,893 B, re-verified).
- Phone GLB: `phone/rahkasa_phone.glb` 3,293,976 B (existing, verified load:
  AUTHORED_idle_60, 9,757 fcurves, 3 moving = root-bob only).
- Still: `renders/rahkasa_still/pass1.png` — bright, front, full body. Rest pose
  is the file's own multi-arm spirit pose (4 arms visible — source design, also
  seen in Chatur). Skin is the file's own grey/white spirit texture set.
- Motion: AUTHORED walk-in-place (bonemap above) — PENDING render.

### Madelyn (served) — still DONE, motion + single-canvas proof owed
- Served GLB 6,826,020 B; Control Rig 522 bones, all meshes fully weighted
  (body 40,992 verts, face 4,020, hair 15,901, head 1,992, tongue 1,002).
  17 packed images, 14 materials, 0 shape keys.
- `Control RigAction`: GLB 1,566 channels → Blender 5,220 fcurves, 0 moving,
  single frame 0 — a STATIC control block, NOT a playable clip, NOT counted.
- Still: `renders/madelyn_still/pass1.png` — bright plain background, front,
  T-pose (first-showcase still only). DEFECT FLAG (source state, not lighting):
  body material `body_anthro.001` uses the pure-black `Blank` texture as its
  base-colour texture, so the body renders black while hair/ears render light
  and eyes render. The light pink `_01` texture belongs to the Mouth material,
  not the body — remapping body→_01 would be guessing and was NOT done.
  True skin-textured body is owed via a parent decision on the body material.
- Phone GLB: `phone/madelyn_phone.glb` = served GLB copy, 6,826,020 B.
- Motion: DONE — `renders/madelyn_motion.mp4` (480×480, 3.1 s, 31 frames at
  10 fps, label "Madelyn - AUTHORED walk"). Authored walk-in-place on the
  v3 stretch-bone map (all 7 roles used, none missing); frame 8 viewed and
  verified as a real stride. Two earlier near-static attempts (c_ controls,
  then FK bones) were discarded, not delivered.
- Single-canvas demo proof (Madelyn only, labelled): DONE — the motion
  video itself plus labelled still `renders/madelyn_demo.png`
  ("Madelyn - demo proof"). No other character composited.

### Pond (served) — still + motion owed
- Served GLB 7,053,488 B; WH_Skeleton 52 bones (Mixamo-style list in bone map
  below); meshes fully weighted, total ~306,000 verts (Tsuyu 124,292 alone);
  5 packed images (2048 skin/suit/boots, 1024 face), 9 materials, 0 actions.
- Phone GLB: `phone/pond_phone.glb` = served GLB copy, 7,053,488 B.
- Motion: DONE — `renders/pond_motion.mp4` (480×480, 3.1 s, 31 frames at
  10 fps, label "Pond - AUTHORED walk"). Authored walk-in-place, WH 52-bone
  map (`bonemaps/wh52.json`): all 7 roles used (Hips, Spine1, Head,
  Left/RightArm, Left/RightUpLeg), none missing. Frame 8 viewed: legs
  forward/back, arms opposite — axis X verified.
- Single-canvas demo proof (Pond only, labelled): DONE — the motion video
  itself (one canvas, Pond only) plus labelled still
  `renders/pond_demo.png` ("Pond - demo proof"). No other character composited.

### Ryusan (served) — import-state still DONE (fragmented), boxing motion rendering
- Served GLB 2,121,260 B; rig 73 bones (WH rig + Left/RightBreast bones);
  ~226,000 verts; 2 materials; 0 images, NO UVs on any primitive (GLB
  primitives carry no TEXCOORD_0). DEFECT FLAG (source state): a textured
  Pass 1 is impossible from this file — its still is flat material colour,
  labelled UNTEXTOURED SOURCE STATE, never presented as textured.
- IMPORT DEFECT (Blender 5.2 glTF import): `renders/ryusan_still/pass1.png`
  shows the figure fragmented/misassembled — limbs and fur pieces offset from
  the torso, midsection split. All 9 meshes use the same 'rig' armature
  modifier, so this is not a wrong-armature assignment; it is a bind-pose /
  skin mismatch in the file as Blender imports it. This still is NOT a clean
  Pass 1 and is labelled as an import-state still. Whether the boxing clip
  drives a coherent figure will be judged from the motion frames, not assumed.
- Clip: CMU135_04_boxing, RETARGETED, playable (see decode verdict).
- Phone GLB: `phone/ryusan_phone.glb` = served GLB copy, 2,121,260 B.
- Motion video: DONE — `renders/ryusan_motion.mp4` (480×480, 3.0 s, 36 frames
  sampled every 2nd frame at 12 fps, label "Ryusan - boxing RETARGETED").
  Frame 22 check: boxing pose, clip animates; Blender-import misassembly
  persists (same caveat as Tobi) — honest clip evidence, NOT a clean
  showcase. Clean showcase owed after rig repair.
  Re-export round-trip: PENDING.

### Tobi (served) — import-state still DONE (fragmented), boxing motion rendering
- Served GLB 4,119,856 B; rig 73 bones (same list as Ryusan); ~242,000 verts;
  6 packed images (2048 body/suit/belt, 1024 face, 512 neck), 11 materials.
- IMPORT DEFECT (same as Ryusan): `renders/tobi_still/pass1.png` shows the
  figure misassembled in Blender import — torso pieces offset, arms detached,
  hair/skirt fragments displaced, legs in a crossed mid-pose rather than rest.
  This still is NOT a clean Pass 1. The served GLB may render correctly in a
  game-engine glTF viewer; what is proven here is only that Blender 5.2's
  import of these two 73-bone multi-skin files misassembles them. Fixing the
  bind pose is a separate rig-repair job, not silently done here.
- Clip: CMU135_04_boxing, RETARGETED, playable (see decode verdict).
- Phone GLB: `phone/tobi_phone.glb` = served GLB copy, 4,119,856 B.
- Motion video: DONE — `renders/tobi_motion.mp4` (480×480, 3.0 s, 36 frames
  sampled every 2nd frame at 12 fps, label "Tobi - boxing RETARGETED").
  Frame check: frame 6 vs frame 60 show clearly different boxing poses, so
  the clip genuinely animates the rig. The Blender-import misassembly
  persists through the clip (torso offset, fragments) — the video is honest
  evidence of the clip playing on a misassembled import, NOT a clean
  showcase. Clean showcase owed after rig repair.
  Re-export round-trip: PENDING.

### Menajerii (served) — TEXTURED SOURCE MISSING, queued for parent
- Served GLB 13,896,480 B; WH_Skeleton 52 bones, all meshes fully weighted
  (230,736 verts, 69 materials, 28 meshes, 0 actions).
- Geometry-check still: `renders/menajerii_still/pass1.png` — figure assembles
  COHERENTLY in Blender import (unlike Ryusan/Tobi), white/untextured with
  black speckle artefacts from texture-less materials, plus one small white
  ring floating between the feet (a stray piece in the file, recorded, not
  removed). This still is UNTEXTOURED GEOMETRY CHECK ONLY, not Pass 1.
- Missing-texture list: ALL 69 materials have no image texture; the GLB has
  0 images and its primitives carry NO TEXCOORD_0, so even a found texture
  could not be applied without UVs. Searched workspace docs/repo examples:
  only the 0-image GLB exists on disk; the Western Heart fix-lane note says
  intake textures were being baked with "refresh pending" and no baked file
  was found. No textured source exists on disk.
- Queued for parent handling: supply a textured Menajerii source (or the
  baked WH refresh) before a textured Pass 1 can be made. This lane will NOT
  present a clay/untextured render as textured. Delivered meanwhile: bone
  map (`bonemaps/wh52.json`), phone GLB copy
  (`phone/menajerii_phone.glb` 13,896,480 B), geometry-check still
  (`renders/menajerii_still/pass1.png`), and clearly labelled UNTEXTOURED
  geometry-check motion video (AUTHORED) — DONE:
  `renders/menajerii_motion.mp4` (480×480, 3.1 s, 31 frames at 10 fps,
  labels "Menajerii - AUTHORED geometry check" + "UNTEXTOURED - not Pass 2").
  Frame 8 viewed: real stride. This is geometry check only, NOT Pass 1 and
  NOT Pass 2 textured motion.
- Still owed after parent supplies textures: textured Pass 1 + textured motion.

### Megami (served) — still + motion owed
- Served GLB 19,511,148 B; WH_Skeleton 52 bones, all meshes fully weighted
  (200,257 verts); 65 packed images, 52 materials, 0 actions.
- Still: `renders/megami_still/pass1.png` — coherent figure, bright, front.
  PARTIAL TEXTURE (source state, as the WH note predicted): face, hair and
  skin patches render textured, but most clothing renders white with black
  speckle — clothing textures incomplete in the source file. Not faked.
- Phone GLB: `phone/megami_phone.glb` = served GLB copy, 19,511,148 B.
- Motion: DONE — `renders/megami_motion.mp4` (480×480, 3.1 s, 31 frames at
  10 fps, label "Megami - AUTHORED walk"). WH 52-bone map, all 7 roles
  used, none missing. Frame 8 viewed: real stride, arms opposite.
  (Clothing white/incomplete texture state from the still persists in
  motion — source state, not hidden.)

### Chatur (served) — still DONE, motion owed
- Served GLB 2,361,776 B; WH_Skeleton 52 bones, one body mesh 176,555 verts /
  58,911 polys, fully weighted; 5 packed images (Rahkasa body/head/eyes
  BaseColor + Emission — Chatur shares the Rahkasa texture family, as the
  file itself names them); 3 materials, 0 actions.
- Still: `renders/chatur_still/pass1.png` — bright, front, full body. Two-tone
  grey/white appearance is the file's own Rahkasa spirit texture set (same
  look as Rahkasa's still), not a lighting failure.
- Phone GLB: `phone/chatur_phone.glb` = served GLB copy, 2,361,776 B.
- Motion: DONE — `renders/chatur_motion.mp4` (480×480, 3.1 s, 31 frames at
  10 fps, label "Chatur - AUTHORED walk"). WH 52-bone map, all 7 roles
  used, none missing. Frame 8 viewed: real stride, arms opposite.
  (Frame 17 looks near-rest because that phase is the stride's neutral
  crossing — checked and understood, not a failure.)

## Jiggle tuning — PROPOSED NUMBERS ONLY, NEVER AUTO-APPLIED
These are starting values for Jay to confirm in preview, NOT baked into any
render or GLB in this lane, and NOT measured from the files (no jiggle bake
was run). Basis: standard spring-damper practice — heavier builds get lower
frequency and higher damping so motion settles without wild oscillation;
lighter builds get a slightly higher frequency. Frequency f (Hz) and damping
ratio zeta are the two numbers a spring system needs; lag is given in frames
at 24 fps for reference. Where a rig has no breast/butt bones, jiggle cannot
be bone-driven and would need a soft-body/shape approach instead (noted).
- Ann (Ann_rig Breast.L/R + shape-key breast system): breast f 2.2 Hz,
  zeta 0.35, lag ~3 frames; butt f 2.0 Hz, zeta 0.40. Bones exist; shape keys
  also available. NOT applied.
- Rahkasa (heavy build, extensive breast control bones ORG/DEF-breast.*):
  breast f 1.6 Hz, zeta 0.55, lag ~4 frames; butt f 1.5 Hz, zeta 0.60.
  NOT applied.
- Madelyn (LeftBreast1–3 / RightBreast1–3, Left/RightButtock + Left/RightButt):
  breast f 2.0 Hz, zeta 0.40, lag ~3 frames; butt f 1.9 Hz, zeta 0.45.
  NOT applied.
- Pond (WH 52-bone rig: NO breast/butt bones): bone jiggle not possible on
  this rig as-is; proposed soft-body starting point IF Jay approves that
  route: breast f 2.4 Hz, zeta 0.30. NOT applied, NOT built.
- Ryusan (LeftBreast/RightBreast bones): breast f 2.3 Hz, zeta 0.32,
  lag ~3 frames. NOT applied. (Figure misassembly must be fixed before any
  jiggle bake would be meaningful.)
- Tobi (LeftBreast/RightBreast bones): breast f 2.3 Hz, zeta 0.32,
  lag ~3 frames. NOT applied. (Same misassembly caveat as Ryusan.)
- Menajerii (WH 52-bone rig: NO breast/butt bones): as Pond — bone jiggle
  not possible as-is; soft-body starting point breast f 2.2 Hz, zeta 0.35
  IF approved. NOT applied, NOT built.
- Megami (WH 52-bone rig: NO breast/butt bones): as Pond — soft-body
  starting point breast f 2.2 Hz, zeta 0.35 IF approved. NOT applied.
- Chatur (WH 52-bone rig, heavy-mass build, NO breast/butt bones): as Pond
  but heavier: soft-body starting point breast f 1.7 Hz, zeta 0.55 IF
  approved. NOT applied, NOT built.
- Scarlett: no jiggle numbers proposed here (decode-only scope for this lane).

## Files produced so far (this lane)
- Audits (Blender 5.2, full fcurve/shape-key/mesh/image detail):
  `lane10-work/audit/{ann,ann_phone,rahkasa,rahkasa_phone,madelyn,pond,ryusan,tobi,menajerii,megami,chatur,scarlett_phone}.json`
  plus working copies `lane10-work/audit/*_copy.{blend,glb}` and bone lists
  `lane10-work/audit/{ann,rahkasa}_bones.json`.
- Scripts: `lane10-work/glb_audit.py`, `lane10-work/glb_anim_decode.py`,
  `lane10-work/blender_audit.py`, `lane10-work/blender_render.py` (Cycles),
  `lane10-work/blender_reexport.py`, `lane10-work/make_video.sh`.
- Bone maps: `lane10-work/bonemaps/{ann,rahkasa,madelyn,wh52}.json`.
- Phone GLBs (verified copies): `lane10-work/phone/*.glb`.
- Stills done: `lane10-work/renders/{rahkasa,madelyn,pond,ryusan,tobi,menajerii,megami,chatur}_still/pass1.png`
  (Ryusan/Tobi = fragmented import-state stills; Menajerii = untextured
  geometry check; Madelyn body black-blank material; Megami clothing partial).
- This report: `lane10-work/LANE10-REPORT.md` (to be updated as renders land).

## Motion-render quality checks (viewed frames, not assumed)
- Tobi boxing frame 6 vs frame 60: pose clearly changes (boxing stance
  changes) — clip animates; misassembly persists in every frame.
- Ryusan boxing frame 22: boxing pose (arm forward, stance legs) — clip
  animates; misassembly persists.
- Pond authored frame 8 viewed: legs swing forward/back (axis X CORRECT for
  the WH 52-bone rig), arms asymmetric/opposite, torso sway present, figure
  clearly walking in place, not T-pose, not zombie-stiff. WH-map models
  (Chatur, Megami, Menajerii) proceed on axis X.
- Madelyn CORRECTION (found by viewing frame 16): the first authored render
  drove the `c_` control bones (`c_traj`, `c_spine_02.x`, `c_arm_fk`, …),
  but the GLB import drops the constraints that connect those controls to
  the deform bones, so the mesh barely moved (frame 16 looked like T-pose).
  That near-static render was DISCARDED (frames deleted, not delivered).
  Fixed bonemap v2 (FK bones) ALSO failed: frame 14 again looked like
  T-pose. Weight diagnostic (`weights_madelyn.log`, sums over the Body
  mesh) proved why: `thigh_fk`, `thigh`, `arm_fk`, `arm`, `c_*`, IK bones
  all carry ZERO weight on the Body. The weights live on the stretch
  system: `root.x` 1402, `spine_01.x` 1249, `spine_02.x` 795,
  `leg_stretch.l/r` ~1200, `thigh_stretch.l/r` ~1170,
  `arm_stretch.l/r` ~900, `forearm_stretch.l` 478, `foot.l` 360.
  Face/Hair are weighted to `J_Bip_C_Head` (3621 / 7622).
  Fixed bonemap v3 (`bonemaps/madelyn.json`): root `root.x`, spine
  `spine_02.x`, head `J_Bip_C_Head`, armL `arm_stretch.l`,
  armR `arm_stretch.r`, legL `thigh_stretch.l`, legR `thigh_stretch.r`.
  VERIFIED: frame 8 of the v3 render shows a real stride (legs
  forward/back, arms swinging opposite, torso lean) — axis X correct.
  One stale frame from the killed v2 run (`f0028.png`) was found in the
  folder after the v2 deletion (race: the killed Blender wrote it after
  the delete) and removed before encoding, so the video cannot contain it. (Lesson recorded: for GLB imports, bone maps must be
  proven from weight sums, not from rig-family naming.)
  (Ann keeps the `c_` map: her .blend retains its constraints, so its
  controls genuinely drive the rig — different file state, different map.)
- Rahkasa PROBLEM (found by viewing frame 8): the authored frame looks
  almost identical to the rest still — legs together, arms in the same
  V-sign pose. The Rigify FK keys (`upper_arm_fk`, `thigh_fk`) appear to
  be ignored, most likely because the limbs are in IK mode by default
  (Rigify IK/FK switch) and/or the Body is skinned to the separate
  `RahkasaRIG_Deform` armature rather than the control rig. The
  near-static Rahkasa video, if encoded from these frames, will NOT be
  delivered as motion. Next step after the batch finishes: diagnostic
  (Body modifier target + IK/FK switch properties + DEF constraints),
  then fix (FK mode or IK-target walk) and re-render Rahkasa motion only,
  with its mid-swing frame viewed before acceptance.

## Still owed (plain list, no placeholders claimed as done)
1. Ann still + AUTHORED motion (blocked once by OOM; retry from
   texture-downscaled working copy).
2. Rahkasa / Madelyn / Pond / Megami / Chatur AUTHORED motion videos +
   Madelyn + Pond single-canvas labelled demo proofs.
3. Ryusan / Tobi boxing motion videos + re-export round-trip re-parse results.
4. Menajerii: textured source from parent, then textured Pass 1 + motion;
   interim labelled UNTEXTOURED geometry-check motion only.
5. Jiggle numbers per character (measured, reported, never auto-applied).
6. Live mini in app for all (blocked on deploy elsewhere — not claimed).
7. Library entries: only Ryusan/Tobi boxing (RETARGETED) and Scarlett
   Action.001 (FILE-CLIP, Lane 2A's call) are decode-backed; Ann rig_fist is
   finger-only; Madelyn Control RigAction and Ann Ann_rigAction.004 are NOT clips.
