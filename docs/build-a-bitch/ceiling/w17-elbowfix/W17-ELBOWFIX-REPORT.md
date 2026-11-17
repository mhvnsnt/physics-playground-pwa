# W17 elbow fix — Megami v25

Follow-up to PR #223 (W17 knee fix). W17 left one joint failure: v25's elbow
did not bend visually. The knee-fix video's elbow frames f0060/f0063/f0066
were pixel-identical (mean_abs_diff 0.000, 0 px), and W17's own elbow frames
(n=28/29/30) were ALSO pixel-identical — W17's "v25 elbow PASS" was wrong.

## The fix

- **v25 elbow:** `forearm.fk.L` → **`forearm.bend.L`** (axis X, sign +1).
  `forearm.fk.L` moves 0 verts on every axis (rigorous fresh-load probe:
  0/256 BEND, 0/250 TWIST, 0/155 HAND on X+90 and Z+90); its corrective
  keys fire but move no verts. The forearm weights live on
  `forearm.bend.twk.L` under `forearm.bend.L` (253/256 BEND verts on X+90).
- **End bone for the sign probe:** `forearm.twist.L` (descendant of the new
  child, 0.068 m below the pivot; `hand.fk.L` is NOT under `forearm.bend.L`).
  Sign trials: X+90 +0.0487 m (clears the 0.03 m driver floor), X−90
  −0.1406 m, Z±90 ~−0.05 m — auto-detection picked X/+1, matching the
  visual matrix (X+90 = anatomical forward flexion; X−90 = hyperextension;
  Z = lateral swing only).
- **Follower (shoot):** `LeftForeArm` (hand chain, head at the elbow pivot)
  is posed alongside the child so the hand follows the forearm.
  `forearm.bend.L` alone folds the forearm but leaves the hand at the thigh
  on a stretched strand; `LeftForeArm` alone floats the hand disconnected.
  The combo is a clean fold with the hand attached (verified in the matrix
  and in the video).
- `wchild` `forearm.bend.twk.L` + `wparents` [`upper_arm.bend.twk.L`] +
  `parents` [`upper_arm.fk.L`] UNCHANGED.

## Numbers (tools re-run, same driver as W17 / knee fix)

- **Elbow:** child `forearm.bend.L`, axis X, sign +1, sign_end_dy +0.0487 m,
  mixed 97, Tool 1: 2 entries, max resid 0.000358 mm (== W17),
  ramp_no_pop True (max step 0.166). Tool 3: 5 fans, on 1.30% / off 1.30%
  (pre-existing shirt-slice volume failure, identical to W17 — the apex
  slice polygon is dominated by the shirt/armor mesh).
- **Knee — NO REGRESSION:** every field reproduces the knee-fix baseline
  exactly — child `shin.bend.L`, X/+1, sign_end_dy −0.2001 m, mixed 40,
  Tool 1: 4 entries, resid 0.000358 mm, ramp True, slab_front_restored
  7.73 mm, Tool 3: 5 fans, on 276.62% / off 276.60%.
- **jcm.json diff vs the knee-fix baseline:** ONLY the elbow morph names +
  driver_joint (`forearm.fk.L` → `forearm.bend.L`, elbow_45/90).
  **fans.json: byte-identical.**

## Video (proof standard: 1280×720, 24 fps, textures on)

Re-shot with the p2 proof harness + follower support (81 frames: walk 48f,
knee 12f, elbow 9f, hand 12f). Gates: framing walk 2.72→5.47 pass, knee
1.30→3.01 pass, elbow 1.30→2.27 pass; textured 18/27 in all sections;
clean-frame gate removed Full hair + Icosphere.

Frame diffs (0 = rest, mean_abs_diff / px changed):
- **Elbow 0 vs 45°: 0.879 / 31,422 px** (was 0.000 / 0 px). **0 vs 90°:
  1.034 / 32,304 px** (was 0.000 / 0 px). 45 vs 90°: 1.004 / 31,233 px.
- **Knee 0 vs 120°: 1.153 / 48,772 px** (knee-fix: mean 1.12 — matches;
  px count differs by diff threshold, mean is the comparator). Knee still
  bends — no regression.
- Walk f0000 vs f0024: 1.220 / 55,218 px. Hand f0069 vs f0080: 0.161 /
  26,917 px (moves).

Own-eyes on the actual renders (successor lane):
- **Elbow PASS** — f0060 arm straight down, hand at thigh; f0063 forearm
  mid-fold at ~45°, hand at waist; f0066 forearm horizontal across the
  body, gloved hand up at the chest, wrist connected, no floating hand,
  no stretched strand. The 0→45→90 progression reads cleanly.
- **Knee PASS** — f0057 full 120° fold, shin horizontal behind the thigh,
  boot up behind the thigh, foot attached, other leg straight. No black
  patch (v25 has no undie-layer issue).
- **Walk PASS** — full figure head to feet, mid-stride, textures on
  (yellow top, brown leather gear, green leggings, brown boots), no stray
  cubes. Figure is small in frame, as in the knee-fix video.

Video: `~/workspace/your_files/w17-elbowfix-megami-v25-20261117.mp4`
(1280×720, 24 fps, 81 frames, 3.375 s, 202,094 B,
sha256 `9ca3e523e004e7889dc678dc4f21582b473f84bdf8a7df0b8bfa6b421b648561`,
full-decode clean). Elbow stills (rest + 90°) alongside it.

## Residuals (named, not hidden)

1. **Volume gate (pre-existing):** elbow fans on/off 1.30%/1.30%, knee
   276.62%/276.60% — identical to W17. The apex-slice measurement is
   dominated by the shirt/armor mesh, so the fans' effect is invisible to
   it. The fans ARE built (5 each) and the video is the proof.
2. **Elbow segment framing is a joint close-up** (head/legs cropped in that
   segment by the joint camera, as in the knee-fix video) — the walk
   segment is the full-figure shot.
3. **v25 is fix-verification, NOT the Megami proof model** — the served
   Megami is (separate lane, morph repair owed).
4. Hand segment moves (see numbers above); not re-judged here.

## Method note

The previous elbow lane died on a transport failure; the successor resumed
from its checkpoint without re-deriving anything. Its tools run had failed
on an empty GLB argument (launch bug); the re-launch used the explicit
hash-verified GLB path (the canonical squishyfx path is gone — the
afro-v25 copy is byte-identical, md5 `3df08758…`). Both the tools run and
the shoot were memory-gated (2500 MB / 2800 MB thresholds) because other
lanes' Blenders held the box at 0.5–2.8 GB avail; neither run OOM'd.
