# Pond 333 polish — report (2026-11-07, agent 8fa72da7)

## Status: POLISH INCOMPLETE — verified by watching. One real defect remains (the f20 forearm snap, root-caused to the v5 retarget). Read before delivering anything to Jay.

- **Delivered `v333-pond.mp4` (223,627 B, SHA eee57bea…, v4 bake) is UNTOUCHED.**
- **New bake:** `~/workspace/models-do-top15/out/v333-pond-v5smooth.blend`,
  action `RETARGETED_TOP15_v333_pond_v5smooth` (frames 1-102).
- **New render — DONE 2026-11-07 ~20:47 (102/102 frames, 0 failed chunks,
  driver exit 0, `render_333smooth.log`):**
  `~/workspace/models-do-top15/out/v333-pond-smooth.mp4` —
  **193,271 B, SHA c8157b0e4e393da823fab470ce3e31314a73a5ff5b024066f3204d9c79196b77,
  H.264 540×960, 30 fps, 102 frames, 3.4 s.**
  Decodes to 102 frames; mp4 f60 vs render PNG f60 mean abs diff 0.998
  (compression noise only).
- Work dir: `~/workspace/pond-boots-work/w1-smoothing/`
  (`measure_src_333.py`, `smooth_pose_333.py`, `v333_pose_smooth.csv`,
  `smooth_stats_333.json`, `src_333/`, `sheet_333_v4_f16_26.png`,
  `sheet_333_src_f16_26.png`, `dump_v5_333.json`, `dump_v4_333.json`,
  `dump_v5smooth_333.json`, `probe_forearm_333.py`,
  `framediff_333v4.json`, `render_333smooth.log`).

## What the pilot study missed: the delivered clip HAS a visible defect

The W1 pilot's study called 333 "no visible glitch" (top frame-diffs
f22/f31/f62 "all real fast gestures"). That was wrong for f20. Measured
side by side against the source video:

- **The defect (visible in the delivered v4 render, frames f19→f20): both
  arms snap from raised (hands up, fingers spread) to hanging at her
  sides in ONE frame.** Sheet `sheet_333_v4_f16_26.png` shows it plainly
  (top row f16–21: arms up at f16–19, down at f20–21).
- **The source video does NOT do this.** Sheet `sheet_333_src_f16_26.png`
  (same frames): her hands stay bent up at chest level through f15–25
  and lower GRADUALLY to her waist. No sudden drop. The snap is a
  tracking/retarget artifact, not her motion.
- Delivered frame-diffs confirm it: the top diffs are 22→23 (5.49),
  21→22 (4.39) — the snap window — alongside 31→32 (5.18) and 62→63
  (4.51), which ARE real fast gestures (watched, kept).

## Root cause (measured, three layers)

1. **Source: foreshortening singularity, not noise.** The forearm points
   at the camera, so the elbow→wrist 2D distance collapses (L: 0.0067
   at f20; median 0.085). The wrist POSITIONS are smooth (x drifts
   0.774→0.804, y 0.469→0.533 steadily), but the atan2 ANGLE swings
   131 deg/frame (L forearm: 56.3 at f19, 131.0 at f20, 43.7 at f21)
   as the wrist crosses the elbow point. Visibility is HIGH throughout
   (wrists 0.93 median, 102/102 frames ≥ 0.5), so gap-fill cannot see it
   and OneEuro cannot fix it (smoothed L forearm max still 121 deg
   with the pipeline 0.4/0.02 wrist params).
2. **OneEuro lag creates a SECOND singularity.** The wrist drifts steadily
   in y; the 0.4/0.02 filter lags ~0.04 in y and parks the smoothed wrist
   ON the elbow (smoothed dist 0.0009 at f27, angle flips 117 deg — a
   defect the raw track does not have). Wrists use 2.0/0.03 here instead
   (lag ~0.012, measured). The elbow's own lag (0.013 in y at f21) also
   rotates the forearm angle up to 24 deg at these short distances.
3. **The v5 retarget re-introduces the snap (THE BLOCKER).** The retarget
   keys the forearm as the BEND = wrap(child − parent), never unwrapped
   (deliberate v2 fix), and seg_angle is atan2(dx, dy). The forearm's 2D
   angle sweeps ~250 deg through the crossing, so the wrapped bend flips
   ~175 deg at bake f20 (forearm.L euler X +101.6 → −73.4 in one frame;
   forearm.R +163.7 → −145.3, read as 309.1 deg by the meter's
   non-canonicalised quaternion angle = a +51 deg step the short way).
   The CSV angles after repair are smooth (L max 62 deg/frame in the
   window, R max 26 deg/frame), but the bake is not. A CSV-level fix
   cannot cure it: any faithful wrist track crosses the wrap in SOME
   atan2 convention. The fix needs a retarget change (unwrap the child
   and parent angles separately before differencing, or a
   foreshortening-aware bend using the z column) — a new retarget
   version with its own design + verification, NOT attempted in this
   polish pass. Unwrapping the bend itself is NOT the fix (v2 proved it
   adds permanent offsets; and keying a 250 deg 2D sweep as a 3D
   rotation would spin the forearm like a propeller — the 2D sweep is
   a projection artifact, not a 250 deg elbow bend).

## What the polish DID fix (measured, bake F-curve scan, corrected meter)

v5 bake → v5smooth bake (Quaternion.rotation_difference(), euler only):

| bone | v5 max | v5smooth max | v5 p95 | v5smooth p95 |
|---|---|---|---|---|
| thigh.L | 1.3 | 0.3 | 0.91 | 0.18 |
| thigh.R | 2.4 | 0.3 | 1.14 | 0.30 |
| shin.L | 4.8 | 0.8 | 2.59 | 0.58 |
| shin.R | 9.0 | 1.8 | 4.85 | 1.14 |
| upper_arm.L | 7.0 | 2.0 | 2.98 | 1.16 |
| upper_arm.R | 5.1 | 1.0 | 2.86 | 0.82 |
| forearm.L | 130.0 | **175.1 (f20)** | 11.41 | 12.18 |
| forearm.R | 311.2 | **309.1 (f20)** | 11.90 | 18.17 |

- **No frozen side: CONFIRMED (the check this polish owed).** Both thighs
  keyed (ranges Z 2.0/4.9 deg), both shins keyed, both upper arms keyed
  (ranges X 14.7/19.2 deg), no 0.0-motion limb except feet (v5 never keys
  foot bones — standard). The v4 and v5 bakes are identical on the limbs
  (v5 only changed Root/spine); the delivered mp4 is the v4 bake.
- Legs, upper arms, spine: 3–10x smoother. Those improvements are real
  and survive in the new bake.
- Forearms: NOT fixed (see blocker above). The L meter reading got worse
  (130 → 175) because the CSV repair moved the wrap to a different frame,
  not because the motion got worse — the snap was always there.

## Source measurements (for the record)

- 102 frames, ONE segment 0–101, no cuts. Visibility: every limb joint
  102/102 frames ≥ 0.5 except heels (0/102 — never visible; v5 doesn't
  key feet) and r_foot (14/102). Gap-fill filled only r_foot (88 frames).
- Source limb-angle jitter (deg/frame): upper arms max 6.6/5.0, thighs
  1.3/2.4, shins 4.1/8.5, forearms L 131.0 (f20) / R 32.1 (f22) — the
  only spike cluster, f16–26, both arms.
- Smoothed CSV (final): L forearm max 62.3 (interp sweep in the window),
  R max 25.9; all other limbs ≤ 2.2 max. Repair windows: L f18–20,
  R f20–22 (0-based); lag-repaired frames L [12,15,16,17,21–25],
  R [19,23–28,36,37].

## Method (what was done, in order)

1. Measured the source CSV (jitter + visibility per joint) and the v4 +
   v5 bakes with the corrected meter (`dump_295_fixed.py`).
2. Watched the delivered v4 frames f16–26 AND the source frames f15–25
   side by side — found the f19→f20 arm snap the pilot study missed.
3. Gap-fill + OneEuro on the source (`smooth_pose_333.py`, adapted from
   `smooth_pose_295.py`): wrists/fingers at 2.0/0.03 (NOT the pipeline
   0.4/0.02 — measured lag defect, see §root cause), body at 0.7/0.03.
4. Foreshortening repair: flag raw unwrapped forearm-angle jumps > 20
   deg/frame, interpolate the RAW unwrapped angle between RAW anchors,
   rebuild the wrist at the RAW distance. Lag repair: frames where the
   smoothed angle disagrees with the raw by > 15 deg (raw well-
   conditioned) get the wrist rebuilt along the RAW angle from the
   smoothed elbow.
5. v5 re-bake (`retarget_top15_v5.py`, same command as the 295 smooth
   bake: face-axis 0, shape-map pond.json, action
   `RETARGETED_TOP15_v333_pond_v5smooth`, 102 frames, stand 1.00).
6. Bake F-curve scan with the corrected meter (table above).
7. Fixed-camera re-render (`run_chunks_333.sh`, 540×960, 32 samples,
   cam-start 1 / cam-end 102) → `v333-pond-smooth.mp4`.
8. Verification: frame-diff before/after + consecutive-frame sheets
   across all 102 frames + full mp4 watch. DONE — see §Verification.

## Orientation check (step 3 of the brief)

No rigid orientation fix was applied. The measurement shows none is
needed: she stands upright facing the camera through the whole clip
(stand median 1.00, torso angle −174 deg = upright, matches the source
front view). No unmeasured rotation was applied — the W1 yaw mistake
was not repeated.

## Verification (DONE 2026-11-07 ~20:50 — render watched, verdict: polish INCOMPLETE)

### Frame-diff before/after (`framediff_333smooth.json`)

- New smooth render: **median 0.267, mean 0.338, max 1.115** (101 diffs).
- Delivered v4: median 1.234, mean 1.543, max 5.495.
- **4.6x median, 4.9x max.** The top diffs are all in the f19–30
  arm-lowering window: 21→22 (1.11), 22→23 (1.11), 29→30 (0.99),
  24→25 (0.98), 23→24 (0.91). Chunk boundaries clean (0.14–0.47, none
  a top diff) — no camera pops.
- Framing is comparable (f45 model height 846 px new vs 833 px v4),
  so the diff drop is genuinely smoother motion, not a framing
  artifact — consistent with the bake deltas (legs/arms/spine 3–10x).
- **The global frame-diff does NOT flag the snap as an outlier:**
  f19→20 is 0.84 — 3.1x the clip median, but inside the elevated
  f19–30 gesture window and not the top diff. Same lesson as the W1
  pilot: global frame-diff misses local glitches. The visual watch
  is the authority.

### Consecutive-frame sheets — all 102 frames watched

Sheets `sheet_333sm_001_015.png` … `sheet_333sm_091_102.png`
(7 sheets, 15 frames each):

- **f1–15:** hands up at face level, fingers spread, hip sway,
  smooth. Hair on, bright plain background, feet on floor.
- **f16–30: THE SNAP IS STILL THERE.** f16–19: hands up (right
  hand index raised at face level, left hand V-sign out at shoulder
  height). **f20: BOTH arms down in ONE frame** — right arm bent
  across her chest, left hand on her hip. Confirmed at full
  resolution (`f19_f20_fullres.png`, left=f19, right=f20). f21–30:
  arms settle to her hips gradually. Exactly what the bake probe
  predicted (forearm.L euler X +101.6 → −73.4 at f20).
- **f31–102:** hands on hips, hip sway, smooth throughout. No
  snaps, no jumps, no flicker, no frozen side. Hair on, bright
  plain background, upright, feet on floor, end of clip clean.

### Verdict

Legs, upper arms and spine are 3–10x smoother, no frozen side, no
camera pops — but **the f19→f20 forearm snap survives in the new
render**, because it lives in the v5 retarget's wrapped bend, not in
the CSV. The polish is INCOMPLETE. Do NOT deliver
`v333-pond-smooth.mp4` to Jay as "fixed".

## What is owed next (parent decision)

1. **The forearm snap needs a retarget-level fix** (see blocker §3).
   Options: (a) a new retarget version with foreshortening-aware bend
   handling (unwrap child/parent separately, or use the z column) —
   design + verification owed; (b) accept the snap as a known limit of
   the 2D retarget for foreshortened limbs. This polish pass does not
   decide it.
2. **Do NOT deliver `v333-pond-smooth.mp4` to Jay as "fixed"** until the
   forearm snap is resolved or the parent explicitly decides to show it
   with the defect disclosed. The legs/arms/spine polish is real, but
   the f20 snap is still in the clip.
3. The 295 agent's donor-arm method does not apply here (both arms are
   tracked; the defect is a retarget wrap, not missing data).
