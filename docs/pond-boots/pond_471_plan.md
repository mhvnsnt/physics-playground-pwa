# Pond 471 — Jazmen Walker gym workout -> Pond nude

Jay's direct ask (2026-11-05 ~22:41 CST, replying to the 471 gym overlay):
"Let's see this on pond nude."

## Source (verified)
- Reel 644323771692117, Jazmen Walker, JERA Fitness, 3,621f / 120.8s, H.264 720x1280.
- CORRECTED CSVs are the main files: v471_pose.csv (3,621 rows, seg-8 l_shoulder_x
  median 0.989 = her; .pre-swapfix median 0.375 = trainer). NEVER use *.pre-swapfix
  or the 89-row *_fixS8.csv partials (already merged into the main files).
- Coverage: pose 3,615/3,621, face 13/3,621 (near-neutral face, fine), hands 1,439/3,621.
- Segments: 0 step-ups f0-1489, 1 bent-over f1490-1800, 2 transition f1801-1866,
  3 HIP THRUSTS f1867-2102, 4 knee tucks f2103-2341, 5 DEEP SQUATS f2342-2588,
  6 breath-catch f2589-2646, 7 lunges f2647-2836, 8 banter f2837-2925, 9 talk f2926-3620.

## Windows (Blender frames = source + 1)
- W1 HIP THRUSTS first: source f1867-2102 -> Blender 1868-2103 (236f).
- W2 DEEP SQUATS next: source f2342-2588 -> Blender 2343-2589 (247f).
- Rest after (transition/tucks/lunges/talk) only if Jay wants them.

## Bake (one Blender invocation, full 3,621f action, then render windows)
- Script: scripts/retarget_top15_v2.py (copied from kimiko-v151-fix; generic,
  unwrap + lean; Pond map + axes already in it; only Kiriko-specific bits are
  comments + generic constraint muting).
- Source: pond_boots_work.blend (original 224-bone rig, NEVER shipped 52-bone).
- `--model pond --pose video471/v471_pose.csv --face video471/v471_face_blendshapes.csv
  --hands video471/v471_hands.csv --mapping face-tongue-wiring/mappings/pond.json
  --hide "suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"
  --face-axis 0 --shape-map scripts/shape_maps/pond.json
  --action RETARGETED_TOP15_v471_pond
  --out-blend out/v471-pond.blend --out-json out/v471-pond.json`
- Run --bone-check FIRST (Pond map was proven by the 295 v1 bake, re-verify on v2).
- Render: scripts/render_clip.py via run_chunks.sh, 16f chunks, 540x960, 32 samples,
  Cycles, denoise ON, bright plain background. SHOW list for Pond = {tsuyu, Hair}
  (nude base; masks disabled on shown meshes by the render script).
- Encode: ffmpeg 30fps -> out/v471-pond-thrusts.mp4 (W1), out/v471-pond-squats.mp4 (W2).

## Aliveness gate (BEFORE any render is presented)
- scripts/probe_471.py on the baked blend: arm angle from vertical (reject if
  >60 deg for seconds), knee bend range (must actually bend), hip_loc Z range
  (thrusts must show big vertical drive), spine twist vs limb motion, dead
  fcurves, euler flips >170 deg/frame. Known defects must NOT ship: twist-not-swing,
  euler/quaternion dead fcurves. If the bake shows them, diagnose + fix the bake.
- WATCH the render myself before reporting (Jay's 21:30 lesson on v151).

## Queue order (when the slot frees; Kimiko v151 fix holds it now, correct #1)
1. 471 bake + probe + W1 thrust render (Jay's direct fresh ask).
2. 333 bake + render (102f, prepped, ~1-1.5h).
3. 471 W2 squat render.
4. 052 bake + render (2,154f — will need windowing too; decide then).
- Boots GLB landing still waits on: parent headed in-game check + Jay's push-card tap.
