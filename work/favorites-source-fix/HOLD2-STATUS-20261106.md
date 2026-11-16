# HOLD-2 STATUS — 2026-11-06 ~04:10 UTC (replacement agent, session ad0e6c1e)

## Focus order (Jay 2026-11-05 ~21:28): Adri first, then Kimiko, then POND. Qhala PARKED.
Qhala v153 clip fully rendered 1,917/1,917 frames on disk, unencoded. Do NOT do Qhala phases.

## DONE
- Phases 1-4 COMPLETE (HOLD2-PHASES14-DONE, 2026-11-06 ~02:05 UTC):
  inventories (Kiriko 870 joints, Adri 727+89+57), exports verified vs originals,
  Adri 301 baked (523f, 47 face channels, action RETARGETED_TOP15_v301_adri).
- Adri_phone.glb VERIFIED GOOD (129,039,208 B): 8 meshes all skinned, 3 skins,
  32 images, morphs 136. Kiriko_phone.glb VERIFIED GOOD (134,085,044 B):
  6 meshes, 2 skins (246 Genesis + 624 Rigify), 31/31 PBR materials, 23 images
  (DAZ-group -> Principled converter + eyelashes RGBA fix).
- ROOT CAUSE FOUND + FIXED: Adri_motion.glb body was FROZEN because the
  retarget keys rotation_euler fcurves but Daz rig bones are QUATERNION/YZX
  mode in the work blend — euler fcurves on such bones are DEAD (matrix never
  changes). Fix in exports/motion_proof.py: fix_rotation_modes() sets XYZ on
  every bone the action keys (also fixes iter_action_fcurves channelbag(slot)
  — fcurve count now reports 213, was 0). VERIFIED in the real GLB:
  Adri_motion.glb (122,815,804 B, 03:21 UTC) DEF rotation {523 keys: 10,
  2 keys: 64}, 25 varying; DEF-upper_arm.L 523 keys, first/mid/last all differ.
  Face bones were ALSO misinterpreted (YZX) in the old GLB — fixed too.
- Adri 301 proof stills re-rendered WITH the fix (still_front.png 03:28,
  still_34.png 03:34, frame 400, bright, textured) + 5 front motion frames
  (398-402). Proof Blender OOM-killed rc=137 at 03:46:37 (5/48 frames; 0 back;
  no mp4). Resume scripts ready (tools/resume_adri301.py + run_resume_301.sh).
- Face close-up scripts ready (tools/face_closeup_400.py + run_face_closeup.sh)
  — validates face_axis 1 / scale 0.35 at frame 400 (browInnerUp peak 0.7203).

## DEFECTS FOUND (do not present v1 walks as finished)
- Adri 301: left forearm PINNED (21.2 deg/frame jumps, tail median 0.0) +
  right thigh jumpy (20.3 deg/frame) — atan2 wraparound + clamp, same family
  as Kiriko v151. v2 re-bake (unwrap + lean 0.5/0.5) owed.
- Adri 301: TWIST, not swing — upper_arm motion is on local Y (the bone's
  long/twist axis). Side-chat diagnosis + v151 agent both confirm: Kiriko
  v151 has NO twist defect (all motion on axis 2, the swing axis); "Adri's
  twist is Adri-specific (her map/axes)". Adri needs a MAP/AXIS diagnosis;
  v2 unwrap+lean alone does NOT fix her twist. A full pipeline fix
  (drive swing/flexion) is owed before any retarget clip is presented as
  the source motion. Adri 301 also has NO jiggle (rigid walk).
- Adri 454 face-test still FAILED (FACETEST-FAIL 03:48:38): Cycles V1/V2/V3
  segfault 139 AND Workbench still exit 139 — v454-adri.blend crashes Blender
  on ANY render (blend-specific; cube probe OK). Face-axis validation must
  use the 301 close-up instead (script ready).

## KIRIKO — 5b DEFERRED, correctly
- v151 v2 re-bake DONE (v151-kiriko-v2.blend, 03:56) and VALIDATED by the
  v151 fix agent: amplitudes match source EXACTLY; spot frames f1/f21/f55
  show the phone hand up by her face, free arm swinging, lean natural.
  Jiggle bake next (jiggle_report.json 04:05), then back-view render.
  My 5b must use the v2 clip + jiggle bake, NOT the old v151 Jay rejected.
  The v151 agent holds the Blender lock continuously (marker since 03:52).

## SLOT / QUEUE (as of 04:10 UTC)
- v151 agent holds BLENDER-LOCK (manual claim, active). Pond-333 waiter
  queued (since 03:30). Side-chat 361-375 lane ran one Blender WITHOUT the
  lock (pid 17729, finished) — queue violation, noted, not mine to kill.
- My face close-up + any 301 resume wait behind the v151 pipeline.

## NEXT (parent sequences)
1. Face close-up (quick) when a slot gap appears.
2. Adri 301 v2 re-bake (retarget_top15_v2.py) + Adri map/axis twist
   diagnosis -> then full proof render ONCE (resume script or full
   motion_proof on the new bake). Do NOT render the v1 walk further.
3. Kiriko 5b on the v2 clip + jiggle bake (coordinate with v151 agent).
4. Wire select/world to the fixed files (Adri first) once a proof video
   is watched + the clip measured alive (arm-angle meter).
5. Pond phases after Kiriko (focus order Adri -> Kimiko -> Pond).
