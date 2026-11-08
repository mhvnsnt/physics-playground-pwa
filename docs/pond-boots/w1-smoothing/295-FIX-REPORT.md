# Pond 295 fix — report (2026-11-07, agent d78037e1)

## Deliverable

- **New mp4: `~/workspace/models-do-top15/out/v295-pond-smooth.mp4`**
  - 271,398 B, SHA256 `62a58073b3b7350d5ad736318d42e7fc11764d5200e0f70f6e24177f849ecb9c`
  - H.264, 540x960, 30 fps, 92 frames, 3.067 s
- Delivered `v295-pond.mp4` (301,818 B) **untouched**.
- Bake: `~/workspace/models-do-top15/out/v295-pond-v5smooth.blend`,
  action `RETARGETED_TOP15_v295_pond_v5smooth_donor` (frames 1-92).
- Work dir: `~/workspace/pond-boots-work/w1-smoothing/`
  (`v295_pose_smooth.csv`, `complete_legs_295.py`, `v295_pose_smooth_completed.csv`,
  `v295_completion.json`, `merge_donor_arm_295.py`, `frames-295smooth/`,
  `sheets-295smooth/`, `render_295smooth.log`).

## The three defects — all fixed and watched

### (a) Camera pops — FIXED
Old render (delivered v2): chunk boundaries were the top-5 frame-diffs —
16|17: 9.64 (3.18x median), 32|33: 9.73 (3.21x), 48|49: 10.84 (3.57x),
64|65: 5.89 (1.94x), 80|81: 13.88 (4.58x). Median diff 3.03, max 13.88.
New render (fixed camera, `--cam-start 1 --cam-end 92 --frame-max-extent`,
16-frame chunks, `run_chunks_295smooth.sh`): boundaries 1.38 / 0.99 / 0.59 /
0.63 / 0.51 — at or below the median 0.99, none in the top 5. Max diff 1.91
(was 13.88). All 7 consecutive-frame sheets show identical framing panel
to panel. The new framing is tighter than the delivered render (she fills
more of the frame) — that is the fixed-camera union-bbox framing, steady
throughout.

### (b) Flip in the left arm f57-63 — FIXED (v5 already fixed it; smoothing kept it)
Source wrap was an atan2 artifact, not a real snap. v5 bake measurement
(corrected meter, `dump_295_fixed.py`): forearm.L max frame delta 6.6 deg
(v2 delivered: 137.5 deg snaps at f57/f64), euler X smooth through the
window (f56 -18.9, f57 -23.3, f60 -41.3, f63 -57.9, f64 -60.0). Sheets
f45-59 + f60-74 watched: the left arm rises overhead smoothly and lowers
again, no snap. Left-side smoothing (`v295_pose_smooth.csv`): L forearm
max 24.91 -> 7.22, R forearm 89.46 -> 6.38, L thigh 16.62 -> 3.86 deg/frame.

### (c) Frozen right side — FIXED (legs completed + donor right arm)
**Legs** (`complete_legs_295.py`, adapted from the 887 pilot, `_v >= 0.5`
ok-test): r_knee completed (0 good frames), both ankles completed (below
the frame). Right leg straight down below the median right hip (neutral —
the leg is fully occluded; mirroring the left leg's outward angle would
invent a pose). **Correction caught by measuring against source f45:**
the tracked left thigh angles OUT ~-40 deg (she stands with the left leg
stepped out), so the first fixed-plant-below-hip left ankle would have bent
the standing knee ~68 deg. The left ankle instead EXTENDS the tracked thigh
direction per frame (ankle = knee + unit(knee-hip) * shin). Verification:
knee bend 0.0 deg both legs (median/min/max all 0.0), thigh == shin angles.
Bake: thigh.R now keyed (was 0.0; range Z 16.7 deg, follows hip sway);
shins 0.0 = straight legs, correct (relative bend; they follow the thigh
via parenting). Feet stay at rest — v5 never keys foot bones.
**Right arm — DONOR, real tracked motion, same person.** Video 301
(Miss Anjela, same person as 295): r_shoulder/r_elbow/r_wrist 523/523 good.
Calm window 290-381 (frontal slow posing, right arm hangs at her side,
hand near her thigh): upper-arm range 7.2 deg, elbow-bend range 13.4 deg.
Retargeted the 92-frame slice with v5 (`v301-pond-donor.blend`), then
F-curve-merged shoulder.R / upper_arm.R / forearm.R (276 keys each) into
the 295 action (Blender 5.2 layered Action API — `channelbags[0]`).
Bake: upper_arm.R max 1.0 deg/frame, forearm.R max 2.1 deg/frame (was 0.0
frozen). Sheets show the right arm hanging at her side, hand near her hip,
moving gently — no longer stuck out in a T-pose.

## Verification (watched, not just measured)
- Viewer `analyze` on the full new mp4: **92/92 decoded, verdict PASS, no
  fail reasons.**
- All 7 consecutive-frame sheets watched (all 92 frames, 15 per sheet):
  f0-14 opening, f15-29 (boundary 16|17), f30-44 (boundary 32|33),
  f45-59 + f60-74 (flip window), f75-89, f90-91 ending. No pops, no snaps,
  no flicker, no jumps. Both arms alive, both legs moving, face animated.
- Frame-diff before/after: old median 3.03 / max 13.88 (boundaries = top 5)
  vs new median 0.99 / max 1.91 (boundaries at/below median).

## Honest limits / flags for the parent
- **Donor arm is 301's motion, not 295's.** Her right hand in 295 was on
  the boat rail (down, near her hip); the donor arm hangs at her side with
  the hand near her thigh — a natural match, and it reads correctly in the
  render. Disclosed in the action name (`_donor`) and here, not presented
  as 295's own tracked motion.
- **Handedness question (pre-existing, NOT introduced here):** the tracked
  (left) arm appears on the image-left in BOTH the delivered v2 render and
  this new render. The source is a 3/4 rear view, so from a true front view
  her left should be image-right. This is a property of the v5 retarget's
  limb signs for this rear-view clip, present in the clip Jay already saw.
  Not one of the three defects; needs a retarget-level decision, not a
  fix in this run.
- **upper_arm.L euler +/-180 deg sign flips at f69/f83** (357.9 / 355.3 deg
  meter readings) are the known quaternion sign-flip artifact — invisible
  at integer frames. The rendered sheets show no jump at f69 or f83.
- Feet stay at rest (flat, unarticulated) — v5 standard, visible in the
  full-body framing; the legs move from hips/knees.
- Donor bake `v301-pond-donor.blend` + `v301_pose_donor.csv` kept in
  `out/` / work dir for the record; the donor action was linked into the
  295 blend during the merge (a `v295-pond-v5smooth.blend1` backup exists
  from the save).
