# Foot-ground system — the universal rule, the full stack, the pilot plan

Jay's words, 2026-11-07 ~19:21, on the 333 v9 clip: "her feet need to be
touching the floor... it's not like tracking or tracing the floor and that
needs to be done with every modeling and animation in the world unless you
know they start jumping or flying intentionally they need to be standing on
the floor."

Extended ~19:22: ground contact is WHOLE-BODY, not just feet. Standing =
feet on the floor. Laying down = her body ON the floor — on her back or her
side, whatever the pose is. The body has to rest on something, not hover.

And the stance loop, same night: "right now the stance is getting better.
It's getting more natural. You need to research how to keep improving it.
The industry standard way and keep improving it and show me again."

So this is not a W2 fix and not a 333 fix. It is a PIPELINE-WIDE standard:
a ground-contact layer every retarget and every render goes through, for
every model, every animation, every clip. Floating is a defect everywhere.
Jumping and flying are the explicit exception — airborne state, gravity
arc, landing — and they are the ONLY exception.

This document is Part 1 (research + design). Part 2 (the build) is the v10
retarget + the W2/333 pilot renders, which run when the Blender lock frees
(the feet-end agent holds it now — see §6).

## 0. What "natural stance" means, measured

The loop's direction is fixed by what Jay's eyes already approved: the
stance is getting better and more natural. Each round is judged against
these measurable criteria, not against a feeling:

| Criterion | What it means | How it is measured |
|---|---|---|
| Feet flat + planted | soles fully on the floor/step, no toe-down dangle, no slide | foot angle vs floor (deg), heel slide (px/frame) |
| No float | the lowest contact point touches the floor every grounded frame | float height (heel/back above the floor plane, mm in scene units) |
| Weight over the feet | centre of mass over the support base (between the feet) | hips x relative to the midpoint of the feet (2D) / COM over support polygon (3D) |
| Knees soft, not locked | knees slightly bent in standing, tracking over the toes in a squat | knee angle (deg), knee x vs toe line (side view) |
| Hips level | pelvis not tilted unless the pose tilts it | hip line angle vs horizontal (deg) |
| Elbows natural | elbow points the right way for the pose (see §1.4 — the new defect) | elbow height rel shoulder→hip, forearm direction vs source |

A round is done when the clip is watched end to end in motion and the
numbers above are better than the last round's — not when a meter alone
says so. Jay's eyes are the authority; the numbers are how we prove we
looked.

## 1. Measured baseline — the truth on disk (nothing guessed)

All numbers below were measured from the source tracking CSVs and the
rendered frames on 2026-11-07. Script: `/tmp/measure_foot_baseline.py`,
output `foot-baseline-471.json`. Elbow script: `/tmp/measure_elbow_333.py`,
output `elbow-333-source.json`.

### 1.1 W2 squats — the worst feet (pilot #1)

Source: video 471, window f2344–2589 (deep squat on an aerobic step,
side/three-quarter view). Render: `v471-pond-squats.mp4` (v5 bake).

**What the source actually shows (watched, f2344/f2466/f2589):** she
squats ON TOP of the black aerobic step (~8 risers), both feet FLAT on the
step top in sneakers, knees bent deep and tracking forward over her toes,
hips low, torso leaning forward. Feet flat through the whole window. The
step top IS the floor for this clip; the gym floor is below it.

**What the tracking CSV says about the feet:**
- Foot angle (heel→foot_index vs horizontal): median **149°/152°** (L/R)
  — read against her facing direction (toes point image-left = 180° for
  flat), that is **~31° toe-down from flat**. The source's feet are flat
  (watched), so the 31° is a TRACKING artifact (foot_index landmark
  misplaced on the sneaker / foreshortened side view), not her real feet.
  Lesson: the tracked foot angle cannot be trusted as the foot's pose in
  a side view — the ground layer must OVERRIDE it with "flat on the
  contact plane" when in contact, not key it.
- Heel slide: median 0.004–0.007/frame (small), max 0.27 (one tracking
  jump — a glitch frame, not motion).
- Float above the step top (floor = p95 heel y): median 0.033–0.047
  (normalised, ~35–50 px at 1080p), max 0.13–0.15. Part heel lift at the
  bottom of the squat, part tracking noise — the pilot must separate the
  two by watching, not by trusting the number.
- Knee forward of ankle: median −0.068/−0.076 (knees track forward over
  the toes in the squat — correct direction for her facing).
- Hip height range 0.2195 (the squat depth).

**What the render shows (watched, `v471-pond-w2-v5-frames/frame_2466.png`):**
her whole body floats in grey space — no floor, no step platform at all —
and both feet dangle with the toes pointing down like a ballerina. Two
separate root causes, both in the retarget, neither in the tracking:
1. **The foot bones are NEVER keyed.** The retarget's per-frame job list
   (`retarget_top15_v9.py`, the `pairs` list) covers upperArm, lowerArm,
   upperLeg, lowerLeg — there is NO foot pair. The end-of-frame loop keys
   every mapped bone each frame, so foot.L/foot.R get their REST pose
   keyed 246 times. The feet stay in the model's relaxed rest pose
   (toes down) through the whole clip. The tracked foot angle is never
   used at all.
2. **There is no ground plane anywhere in the pipeline.** Hips height
   comes from pixel `hip_cy` (`retarget_top15_v9.py` lines ~936–939:
   Root location from `hip_cx`/`hip_cy` with no floor anchor). The render
   scene has no floor and no step prop. Float is structural, not a
   one-clip slip.

### 1.2 W1 hip thrusts — the lying case (pilot #2, after W2)

Source: video 471, window f1868–2103 (hip thrust, side view). Render:
`v471-pond-thrusts-smooth-roll.mp4` (v7 bake) + the feet-end clip now
rendering from the same bake (which will float the same way — the ground
fix applies to it after).

**What the source actually shows (watched, `check_1810.jpg`):** she lies
on her back with her shoulders/upper back ON the black aerobic step
(same step as W2), feet FLAT on the gym floor in sneakers, hips bridging
up and down. Contact points: upper back + shoulders on the step top,
feet on the floor. The step is a real prop; the gym floor is dark rubber
mats.

**What the tracking CSV says:**
- Feet flat in the source: foot angle median **3.1°/4.5°** (L/R) — flat.
  (Mean −21° with min −161° = tracking glitch frames; the median is the
  honest number.)
- Feet on the floor: float median 0.005–0.016 (essentially touching).
- Step top vs floor: shoulder (step top) median y 0.4578, foot (floor)
  median y 0.6227 — the step top sits **0.165 (normalised) above the
  floor**. Hip bridge range 0.114.
- So the source gives us BOTH contact levels for free: the floor level
  (feet) and the step-top level (shoulders). The render must place a
  step prop at the step-top level and a floor at the floor level, and
  settle her back onto the step and her feet onto the floor.

**What the render shows:** she floats against grey — no floor, no bench,
no step under her. This was told to Jay honestly at delivery (~12:50)
as "no floor/bench (she floats against grey)". It is the same structural
cause as W2 (no ground plane, no prop, hips from pixel `hip_cy`).

### 1.3 333 standing — feet correct, and the ground layer must keep them that way

Source: video 333, 102 frames, front view, standing in place. Render:
`v333-pond-smooth-v9.mp4` (v9 bake).

- Feet: planted, 0.0 motion — correct. She stands in place; no slide,
  no float in the render. The ground layer's job here is to KEEP the
  feet planted while the v10 work (elbow pole §1.4, fingers, gaze,
  breathing, settle, hair) changes the arms and torso — the Root/hips
  corrections in the ground layer must never lift a planted foot.
- The v9 report's §6 R6 already states the rollout method (IK foot lock
  + floor anchor); this document makes it the pipeline-wide layer.

### 1.4 NEW DEFECT — elbows bend the wrong way (333 v9, defect #1 for v10)

Jay's words, 2026-11-07 ~19:23: "the arm motions are backwards, the
elbows are bending the wrong way." Parent confirmed in render frame 20:
hands at the hips, elbows jut out-back, forearms fold the wrong way.

**Measured — source (from `v333_pose.csv`, script
`/tmp/measure_elbow_333.py`):**
- Elbow interior angle (shoulder–elbow–wrist): the arms are deeply bent
  at f1–18 (L min 27.2° at f4, R min **3.7° at f18** — the right forearm
  folded almost completely shut, the V-sign pose with hands up by the
  face), then open fast as the hands lower: f19 L 103.4° / R 8.7°, f20
  L 147.0° / R 34.9°, f21 L 164.2° / R 64.5°, f24 L 143.1° / R 115.5°,
  settling f25–30 at ~112–121° both arms. Median over the clip: L 82.3°,
  R 58.6°.
- Hinge side (which way the elbow points): the 2D cross-product sign
  FLIPS at f19 on BOTH arms at once (L −1 → +1, R +1 → −1) and stays
  flipped through f30. Both arms flipping on the same frame is the
  signature of a foreshortening crossing, not anatomy: at f18–19 the
  forearms point at the camera, the 2D angle spins, and the sign is
  meaningless there.
- Elbow offset from the shoulder→wrist line: **0.008–0.045** (1–4% of arm
  length) through f19–30. A 27°-bent elbow with a near-zero sideways
  offset means the bend is in the DEPTH plane (toward/away from the
  camera) — the 2D projection carries NO information about which way
  the elbow points in depth. The source cannot tell the retarget where
  the elbow goes. The retarget must supply it from anatomy (see fix).
- Elbow height (rel shoulder→hip, 0 = shoulder, 1 = hip): f19 L 0.35 /
  R 0.52, f20 L 0.35 / R 0.49, settling f25–30 at **L 0.32 / R 0.30** —
  the source's elbows sit LOW, about a third of the way down from
  shoulder to hip (near the waist). Wrists settle at ~0.50–0.54.

**Measured — render (watched, full-res `frames-333v9/frame_0020.png` and
`frame_0030.png`, vs source `src_333_watch/src_0020.png`):**
- Render f20/f30: elbows sit at ~**0.50 rel** (rib/chest level, estimated
  from the frames, ±0.05) vs the source's 0.30–0.35 — about **0.19
  torso-lengths too high**. (Exact render-side elbow positions need a
  Blender probe of the v9 bake — OWED, see §6 — the number above is
  from the images, not the bake.)
- Render hands hang at the SIDES of the hips, edge-on, fingers straight
  down, partly behind the thigh line. Source hands rest on the FRONT of
  the hips, palms in, fingers forward-down, fully visible.
- Render forearms hang DOWN from the high elbows. Source forearms angle
  FORWARD from the low elbows to the hands on the front of the hips.
- The net read: elbows stuck out sideways at chest height, forearms
  dangling beside the body — instead of elbows low at the waist with
  forearms reaching forward onto the hips. That is what "backwards"
  looks like: the hinge is rolled the wrong way.

**Mechanism (verified against the v9 code, not assumed):** v9's forearm
aim solves the forearm's DIRECTION (elbow→wrist, 3D) but leaves the
forearm's TWIST — the rotation about its own long axis, which is what
decides where the elbow points — unconstrained. The v9 report says so
itself (§2: "The twist (pronation) is unconstrained by it"). The aim
uses shortest-arc from the bone's rest direction, so the elbow's
pointing direction is whatever falls out of the rest pose + the parent's
posed rotation — not what the source shows, and not what anatomy wants.
The v9 bake meter never checked elbow hinge direction (only forearm max
degrees per frame), so it slipped past the numbers. Jay's eyes caught
what the meter never measured — a meter gap, now closed by the
elbow-height + forearm-direction checks in §5.

**Fix (v10, defect #1 — ahead of finger keys and gaze):** a POLE
constraint on the elbow. The industry-standard method, in every tool
that does IK arms: an explicit elbow pole target / pole vector that pins
which way the elbow points (Blender IK pole target, UE5 Control Rig pole
vector, Cascadeur elbow pole — see §2.8). Implementation for our
retarget: keep the v9 aim for the forearm DIRECTION (the wrist must stay
on its tracked target), then add a twist correction — a rotation about
the shoulder→wrist axis that rolls the elbow toward the pole direction
(out-back-down for hands-on-hips / hands-in-front poses). A twist about
the shoulder→wrist axis cannot move the wrist, so the v9 wrist accuracy
is preserved; it only decides where the elbow sits. The pole direction
comes from ANATOMY + the pose family (hands in front of the body →
elbows point out-back-down), because §1.4 proves the 2D track cannot
supply it — and the check is the side-by-side watch against the source
frames, not a number from the CSV. The same pole correction applies to
the legs' knees (knees point forward, never backward — the knee pole is
the reason the v7 lying bake and the v5 squat bake keep the knees
sane).

## 2. The full stack — one system, every pose

Layers run in order, inside the retarget (CSV space, before the bake)
and in the render (scene space). Each layer names the standard tool or
pattern it comes from, its licence/cost, and what thin glue we write.
Free only; nothing paid without Jay.

### L0 — Ground plane (per clip, per segment)
- **What:** find the floor. In tracking space: the floor level is the
  95th percentile of heel y over the segment (the lowest the heel ever
  gets = the floor). The published version of this is Sports2D /
  Pose2Sim (BSD 3-Clause, free/open-source — BEST FIT): ground contacts
  are frames where foot horizontal velocity ≈ 0 (default 7 px/s,
  confidence ≥ 0.3); fit a line to those points and the slope/intercept
  gives the floor angle (`ang = −arctan(slope)`) and origin — `floor_angle='auto'`
  does it automatically. For static squat/standing clips use the lowest
  ankle/heel over time as the floor candidate, not only velocity (feet
  barely move horizontally in a squat). Raised surfaces (step tops,
  benches) are found the same way from the contact joints that rest on
  them (shoulders on the step in W1: median shoulder y = step-top level,
  0.165 above the floor in the source). Fallback when no reliable foot
  track exists (e.g. a lying clip where the feet lift): fit the plane
  with RANSAC on the reconstructed scene (the PhySIC method — the plane
  fit is reusable; its SMPL-X body model is licence-blocked for this
  project, the RANSAC idea is not). In render space: a floor plane mesh
  + a prop mesh for each raised surface (step = simple box; bench =
  simple box; floor = plane). Bright, plain — the floor IS the
  background for a grounded clip, not a dark stage.
- **Standard pattern:** UE5 Control Rig foot placement raycasts down
  from the foot to the ground and plants the IK goal on the hit point;
  the "ground" is whatever the ray hits — floor, step, or bench. Our
  version fits the contact level from the tracking instead of raycasting
  (no 3D scene exists at track time), then places the prop at that
  level in the render. Same idea, different order.
- **Tool/licence:** our own glue (thin); the pattern is UE5 Control Rig
  (free with Unreal Engine) / MotionBuilder floor contact (paid, not
  used). Cost: free.
- **Glue:** `ground_plane.py` — per-segment floor + raised-surface levels
  from the pose CSV; writes a `ground.json` (levels + which joints rest
  on which surface) that the retarget and the render both read.

### L1 — Contact detection (contact vs airborne, per foot / per body part)
- **What:** decide, per frame, whether each foot (and, for lying, each
  back contact point) is ON a surface or in the air. Signals: heel/foot
  height above its surface + heel speed (2D). Published thresholds
  (gait literature, see §2.10): heel-strike when sagittal heel velocity
  **< 0.50 m/s** (Ghoussayni et al. 2004, most-cited); Sports2D's
  working default is **7 px/s** horizontal foot velocity with
  confidence ≥ 0.3; toe-off when toe velocity **> 0.50 m/s**, refined
  to **> 0.8× walking speed** (Bonci et al. 2022). Zeni et al. 2008
  (position extrema — highest accuracy in a 2025 comparison of 4,363
  gait cycles) is the cross-check for walking clips; less useful for a
  static squat (no pelvis-relative extrema). Hysteresis — enter contact
  at a lower threshold, exit at a higher one, so tracker jitter does
  not flicker contact on/off — is the published pattern (Smyrnakis et
  al. 2024, timing RMSE 92 ms), but the exact enter/exit values and the
  minimum contact duration are TUNING PARAMETERS for this pipeline, not
  published numbers: starting point enter < 0.5 m/s (or 7 px/s), exit
  > 0.8 m/s, discard contact segments shorter than 0.1 s (3 frames at
  30 fps — a 1-frame touch is a tracking glitch, not a step), all
  labelled as tuned. At 30 fps a contact time is off by up to ±1 frame
  at touchdown and ±1 at toe-off — treat 1-frame differences as noise.
  For static squat/standing clips, use the LOWEST ankle/heel over time
  as well as velocity (feet barely move horizontally in a squat, so a
  velocity-only test misses the contact).
- **Measured calibration (2026-11-07, `ground_plane.py` v2, on the real
  CSVs — this is what the pilot actually uses):** the raw Sports2D
  7 px/s velocity threshold FAILS on noisy MediaPipe 2D tracks —
  median-3-smoothed heel speed is 58–369 px/s even when the foot is
  planted, because the 2D heel landmark SLIDES along the foot as it
  rolls (the landmark is not a stable world point). So the velocity
  test is DEGRADED on these tracks and HEIGHT carries the contact
  signal: contact = height < H_thresh (per-foot floor = p95 of that
  foot's heel y; H_thresh = max(0.02, 3×MAD(heel y))) AND speed <
  V_ENTER (max(7 px/s, 3× smoothed-speed noise floor)). Measured:
  W1 feet in contact 64–70% of frames (heels rise at the top of the
  bridge, max 0.38–0.39 above the floor); W2 feet in contact 73–96%
  (flat on the step through the squat, L heel rolls at the deep
  point). **333: no floor measurable from the source — heels below
  frame (v ~0.25, 0/102 ok), ankle-fallback floor estimate y ≈ 1.07
  (below the frame bottom, waist-up clip); feet held at rest in the
  render, which is correct.** The v10 lock uses height + foot-angle
  (flat vs toe-down) as the primary contact signal, speed only as a
  weak secondary. The W2 "feet point down" defect is a foot-bone
  ORIENTATION problem (tracked foot angle median ~31° toe-down vs
  flat in the source), separate from contact — v10 keys foot.L/R from
  the tracked ankle→heel→toe direction, clamped flat in contact.
- **Standard pattern:** MotionBuilder foot-contact keying (contact on/off
  per foot, keyed on the effector); Rokoko Studio foot-lock filters;
  Sports2D/Pose2Sim (BSD 3-Clause, free/open-source — BEST FIT for the
  floor-line method in L0). Our 887 leg completion already plants
  feet per segment; L1 generalises it to per-frame contact states.
- **Tool/licence:** our own glue; pattern from MotionBuilder (paid, not
  used) + Rokoko Studio Starter (free tier, cleanup filters incl.
  foot-lock — usable directly, see §2.10) + Sports2D/Pose2Sim (BSD
  3-Clause, free). Cost: free.
- **Glue:** part of `retarget_top15_v10.py` (contact state machine) +
  the 903 split agent's floor-contact measurement (same states, shared
  vocabulary: grounded / airborne / landing).

### L2 — Foot lock (planted feet do not move)
- **What:** while a foot is in contact, its ankle target is LOCKED to
  one point — the segment average of the ankle position over the
  contact, at the surface level — and the foot bone is held FLAT
  (heel→toe line parallel to the surface). The knee is re-solved by
  analytic two-bone IK from the tracked hip to the locked ankle (the
  887 `complete_legs.py` solve, reused, not rewritten). The lock fades
  in/out over ~3 frames at the contact edges (no pop when contact starts
  or ends). The tracked foot angle is NEVER keyed while in contact —
  §1.1 proves it is 31° wrong in a side view; flat-on-the-surface is
  the truth, and the source frames are the proof.
- **Standard pattern:** UE5 foot IK lock / Unity Animation Rigging
  Two-Bone IK with foot lock / Motion2MixamoRig `foot_lock.py`
  (Apache-2.0, analytic two-bone IK to an ankle target — the pattern our
  887 pilot already follows). Heel and toe lock independently where the
  data supports it (heel strike → flat → toe-off); one lock point per
  foot where it does not.
- **Tool/licence:** our own glue + the two-bone IK pattern
  (Motion2MixamoRig Apache-2.0; 887 `complete_legs.py` already in
  hand). Cost: free.
- **Glue:** `retarget_top15_v10.py` — foot-lock + two-bone IK leg
  re-solve, replacing the never-keyed foot rest pose.

### L3 — Root / hips correction (the body follows the feet, not the pixels)
- **What:** the Root (hips) height is no longer taken straight from
  pixel `hip_cy`. After L2 locks the feet, the hips are translated so
  the planted feet touch their surface: if a straight leg cannot reach
  the locked ankle, the hips come DOWN (the standard rule — the hips
  follow the feet, and a too-high hips value is tracking noise, not
  motion). Centre of mass stays over the support base: the hips x stays
  between the planted feet (clamped, not invented — the clamp only
  engages when the tracked hips drift outside the feet, which is a
  tracking error in a standing clip).
- **Standard pattern:** the mocap-breakage diagnosis (2026-11-06) already
  named this defect: "hips height from pixel `hip_cy` + no foot
  planting — likely cause of floating-feet/frozen-stance" with the fix
  "floor-anchored height; foot contact + two-bone IK lock". This layer
  IS that fix. Cascadeur AutoPhysics does the same by adjusting
  keyframes so the centre of mass stays over the support polygon
  (free tier exports `.casc` only — not usable here, pattern only).
- **Tool/licence:** our own glue. Cost: free.
- **Glue:** `retarget_top15_v10.py` — hips height from the locked feet,
  not from `hip_cy`.

### L4 — Lying contact (back / side rests on the floor)
- **What:** when the pose discriminator says lying (`stand ≈ 0`, the v5
  `d_norm` rule), the contact surface is the body's BACK (supine) or
  SIDE (side-lying), not the feet. Fit the contact plane to the body's
  lowest points in the pose: back of the head, shoulder blades, pelvis,
  heels — the points that touch the surface in the source. The cleanest
  model for this is Posecode v0.4 (free spec): grounding = "the figure
  is dropped so its lowest point rests on the floor (a bounding-box
  drop), which grounds standing, plank, and the lying/seated poses
  alike"; `ground-lock: back` "holds the pelvis-to-ribcage surface on
  the floor for supine work"; use `ground-lock`, never two `pin`s — for
  a squat/lying pose use `ground-lock: feet` (+ `back` for supine).
  Implement as: detect pose class (standing/supine/side) → select the
  lock set. The detection list for a supine clip comes from Pilates
  bodywork — the anchor points are **feet, sacrum, lower ribs,
  scapulae, base of the skull**; side-lying equivalents: greater
  trochanter (side of pelvis) + side of shoulder + side of foot.
  Settle the Root so the back rests ON the plane (no gap, no
  penetration — the back's lowest point touches, the body does not sink
  through; clamp to plane + a small thickness offset ~0.025 world
  units, kill downward velocity on contact, damp sliding — the Cinevva
  plane-constraint settle). The published whole-body version is IPMAN
  (Max Planck 2023): an inferred pressure heatmap over the body,
  centre of pressure + centre of mass, a stability loss pulling CoM
  toward CoP, and a penetration loss — the design to copy is its loss
  terms (contact reward for back/pelvis vertices near the plane,
  penetration penalty below it, CoM-over-CoP stability). Place the
  surface under her: a floor plane for floor-lying, a bench/step box
  for bench work (W1: the step under her shoulders at the measured
  step-top level, floor under her feet at the floor level — §1.2).
  FIRST decide which one the source clip is: bench hip thrust (upper
  back against the bench, edge just below the shoulder blades as the
  pivot, bench ~knee height / 36 cm in lab studies, feet flat, knees
  ~90°, shoulders–hips–knees a straight line at the top, upper
  back/shoulders stay in contact with the bench throughout — losing
  bench contact = form failure) vs floor glute bridge (supine on the
  mat, back on the floor, hips rise until quads/core/upper body form a
  straight line parallel to the floor). The current render (no
  floor/bench at all, grey void) fails either way. Fix order: (a) add
  the surface mesh (floor plane, or bench box at knee height + floor),
  (b) settle: drop the root until the lowest back/pelvis vertices touch
  the surface (Posecode bounding-box drop), then lock `back`
  (scapulae→sacrum) + `feet` while the pelvis articulates up/down on
  the hip hinge. A contact shadow / grounding cue sells the contact in
  the render (the standard game trick): Blender's floor object as a
  **Shadow Catcher** (receives shadows only) + an **Ambient Occlusion**
  node (users report AO "improves the contact perception… feet feel
  more connected with the ground as by default they seem to float"),
  plus a soft dark contact patch under the back/pelvis/shoulders on the
  floor/bench. A blob shadow must STAY at the ground projection while
  the body rises — never parent it to the jumping body, or the shadow
  rises with the feet. Without any surface, no shadow cue can exist —
  that is why the grey-void render reads as floating even before the
  geometry is checked.
- **Standard pattern:** games never render a lying character without a
  surface + contact shadow; ragdoll / lying poses in UE5 and Unity rest
  the body on the collision floor and the pose is solved against it.
  The method here is the same fit-and-settle as L2, rotated 90°: the
  contact points are the back, the "foot lock" is a "back lock".
- **Tool/licence:** our own glue. Cost: free.
- **Glue:** `retarget_top15_v10.py` (lying-contact branch) +
  `render_clip.py` (floor + bench/step prop placement from
  `ground.json`).

### L5 — Airborne exception (jump / fly — the ONLY exception)
- **What:** when L1 says airborne AND the motion is intentionally a
  jump or flying, the feet come OFF the floor on purpose. The Root
  follows a gravity arc: parabolic takeoff → hang → landing, g = −9.81
  m/s² in scene units. Hang time from jump height: `T = 2·√(2h/g)`;
  height from hang time: `h = g·T²/8`. Worked check: v₀ = 4.5 m/s →
  apex 0.46 s, hang 0.92 s, height 1.03 m; an average person's hang is
  under 1 s (~0.53 s) — a 1.0 s hang needs ~1.2 m of vertical, elite
  only. VALIDATE any tracked jump against this: if the measured hang
  time implies an impossible height, the track (not physics) is wrong.
  Use the parabola to re-time the root, not to invent motion. Games
  cheat gravity (stronger falling than rising, terminal-velocity cap,
  reduced gravity near the apex for hang time — "snappy instead of
  floaty"); for mocap retarget keep the real 9.81 parabola and use the
  game tweaks only if a tracked arc reads floaty. State machine:
  Grounded → Rising → Falling → Landing; landing is detected by contact
  re-engaging just below the feet, with a ~150 ms (≈9-frame at 60 fps,
  ~5-frame at 30 fps) grace period after leaving the ground before
  committing to falling. Jump key poses (animation): Neutral →
  Anticipation (coiled crouch) → Stretch → Jump (mid-air) → Contact →
  Overshoot/recovery (absorb) → Neutral; accelerate up, hang a moment
  at the apex, accelerate down faster; arms arc upward in the air.
  Landing has three phases — anticipation (crouch), action (leap, legs
  extend), reaction (landing, knees bend on contact); too soft reads
  floaty, too hard reads jarring. Takeoff is toe-off (heel lifts first,
  then the toe); landing is heel-then-toe or flat with a 2–3 frame
  settle (knees absorb, hips dip slightly, then recover — the
  follow-through rule). While airborne the feet are posed by the tracked
  angle (they point naturally in the air); the moment L1 re-engages
  contact, L2 locks them again. A clip is NEVER labelled airborne by
  default — the default state is grounded, and airborne needs the motion
  to show it (feet clearly off the floor in the source + a jump/fly in
  the action). If it is not clearly a jump or flying, it is grounded
  and the feet stay down.
- **Standard pattern:** every game's locomotion state machine
  (grounded / airborne / landing); UE5's jump/land states; Cascadeur
  AutoPhysics ballistic arcs between contacts (same idea, our own code).
- **Tool/licence:** our own glue. Cost: free.

### L6 — Squat / jump pose rules (what "right" looks like per pose)
- **Squat:** feet flat on the surface (L2), knees track OVER the toes
  (knee points the same way as the toes, following the foot-angle line
  — feet slightly wider than hip-width at the heels, toes externally
  rotated ~20°; at the bottom the shins viewed from the front are
  vertical/nearly so). CORRECTION — "knees must not pass the toes" is a
  MYTH: in a deep squat most people MUST move the knees anteriorly
  over/past the toes to stay balanced — restricting it shifts load to
  the hip/lumbar spine. The real rule is centre of gravity over the
  MIDDLE of the foot + heels down; the real fault is "knees first"
  (ankles lead, weight shifts to the balls of the feet) — fix is "sit
  back / hips first". So the retarget must NOT clamp knees behind the
  toes; it clamps CoG over mid-foot + heels down instead. Hip hinge
  order: hip bends → knee bends → ankle bends; hips initiate descent,
  knees track outward. Measured validation ranges at maximum deep-squat
  depth (published, PMC/JPTS): ankle dorsiflexion **23.4–25.9°**, hip
  flexion **~124°**, knee flexion **~124–125°**. Depth table (internal
  knee angle, 180° = straight): quarter squat 110–140°, parallel
  60–70°, full/ATG 40–45°; hip flexion quarter 60–80°, parallel
  90–110°, ATG 120–136°; ankle dorsiflexion quarter 5–10°, parallel
  15–20°, ATG 23–26°. (The two sources use different knee-angle
  conventions — flexion-from-straight vs internal angle — do not mix
  them.) Deep squat = posterior thighs meet calves, hips below knees,
  feet flat, heels on the ground. Measured in W2: knees forward of the
  ankles (median −0.068, correct direction), feet flat (watched), hips
  low (range 0.2195). Heel lift in the deep squat = fail unless the
  source itself lifts the heel (insufficient dorsiflexion, <11.5–18.5°,
  is the commonest cause of heel lift).
- **Jump:** toe-off, tuck in the air, land heel-then-toe or flat, knees
  absorb (see L5).
- **Standing / idle:** feet flat, knees soft (never locked straight),
  hips level, weight over the mid-foot, micro-sway only.
- **Lying:** back/side on the surface (L4), feet wherever the pose puts
  them (flat on the floor in W1 — the feet still obey L1/L2 even when
  the body is lying).
- **Tool/licence:** biomechanics + animation reference (pose rules, not
  a tool). Cost: free.

### L7 — Stance naturalness (the loop's checklist)
- Every round after the pilot is judged on the §0 table, plus a
  side-by-side against the source frames. The measured rules behind the
  table: a pose reads stable when the **centre of gravity (CoG)
  projection falls inside the base of support (BoS)** — the polygon
  around the outer edges of both feet (two feet down) or the single
  foot's contact area (one foot down); practical CoG ≈ pelvis/hips.
  Standing adult CoG ≈ **~55% of height, around belly-button height**.
  A relaxed stance is ASYMMETRIC: a weight-bearing leg + a relaxed
  leg, hips slightly closer to/above the weight-bearing foot (that side
  reads "compressed" — hip slightly lower, knee more loaded), the free
  side lighter. Before lifting a foot, the hips shift so the CoG drops
  into the planted foot. Quiet-stance sway is MILLIMETRES: centre-of-
  pressure sway RMS **AP 0.33 cm, ML 0.14 cm** (eyes open), power
  mostly 0.1–10 Hz — so a "live" stand's micro-sway is ~0.3 cm RMS,
  not visible rocking; anything larger reads as shifting weight or
  about to step. Add sway as a tiny additive layer only AFTER the feet
  are locked. On landing: spread the feet slightly for a larger support
  area, bend knees and waist to absorb (Hodgins & Wooten 1995, CMU).
  "Knees soft, not locked" has NO published angle — it is an animator
  rule (slight flexion, never 0°/hyperextended), flagged as such, not a
  measured number.
- The loop is: research the next improvement → apply it → render →
  watch in motion → measure the §0 table → show Jay → research the
  next one. A round that makes the numbers better but reads worse to
  Jay's eyes is a failed round — his eyes are the authority, and the
  numbers exist to prove we looked, not to overrule him.

### L8 — Elbow / knee pole (defect #1, §1.4)
- **What:** an explicit pole target for every hinge joint. Elbows point
  out-back-down when the hands are in front of the body; knees point
  forward, never backward. The pole is a twist correction about the
  shoulder→wrist (or hip→ankle) axis, applied after the v9 aim — the
  wrist/ankle target never moves, only the hinge direction changes.
- **Standard tools:** Blender IK pole target (free, GPL, in the IK
  constraint — pole angle + pole target object); UE5 Control Rig pole
  vector (free with UE); Cascadeur elbow/knee pole (free tier,
  `.casc`-only export — pattern only, not usable here); MotionBuilder
  auxiliary effectors / pole vectors (paid, not used).
- **Tool/licence:** Blender's own IK pole target (free, GPL, already
  wired in) for the render-side check; our own glue for the retarget
  twist correction. Cost: free.
- **Glue:** `retarget_top15_v10.py` — pole twist correction, applied to
  forearms (and shins where the v8 bend leaves the knee direction
  ambiguous).

### L9 — The v10 layers on top (333's remaining list, in order)
From the v9 report §6–§7, defect #1 is now the elbow pole (§1.4/L8).
After it, in order:
1. **Finger keys from hand landmarks (F2)** — key the 32 finger bones
   from the MediaPipe hand landmarks (21/hand, detected f14–19 both
   hands in 333). SOURCED method: per-finger curl from the JOINT ANGLES
   — the angle between consecutive segment vectors (MCP→PIP, PIP→DIP,
   DIP→tip) is the curl for that joint (open-source-hands, MIT, free —
   its pipeline is "finger curl from joint angles" after OneEuro
   smoothing); and bone-aim mapping — orient each bone toward the next
   landmark in its chain (three-mediapipe-rig pattern: thumb CMC/MCP/IP/
   tip, other fingers MCP/PIP/DIP/tip, `syncFinger` + LookAtPoleAxis).
   Palm orientation: palm normal = cross product of (wrist→index-MCP)
   × (wrist→pinky-MCP); palm frame from wrist + index-base + pinky-base.
   CORRECTION: the "tip-to-MCP distance ÷ extended finger length"
   curl formula in the v9 report was NOT confirmed by any fetched
   source — the kits use joint angles for curl and Euclidean tip
   distances only for pinch (thumb-tip ↔ index-tip) and openness. Use
   joint angles; do not present the distance-ratio curl as sourced.
   The render's hand dangles fingers-down at f19; the source's lies
   flat, fingers up on the chest. Biggest remaining "dead" read.
2. **Gaze fix (F3)** — measure first, never guess. Face Landmarker with
   `refine_landmarks=True` gives 478 points: 468 face + 10 iris (5 per
   eye, landmarks 468–477); iris centres are 468 (left) and 473
   (right). Correct gaze = iris offset RELATIVE TO THE EYE CORNERS,
   MINUS HEAD POSE (the 4×4 facial transformation matrix gives head
   rotation) — raw iris position alone also moves when the head moves,
   so it is not gaze by itself. Shortcut already in the tracker: Face
   Landmarker outputs 52 ARKit blendshapes including
   `eyeLookUp/Down/In/OutLeft/Right` (0–1 scores) — these can drive
   eye-look shape keys or eye-bone rotation directly, no iris geometry
   needed. How games do it: look-target + Aim constraint on eye bones
   (Unity Animation Rigging Multi-Aim pattern), head follows with a
   clamped angle (never the "Exorcist" over-rotation), eyes move
   faster/subtler than the head; *The Last of Us Part II* combines
   designer-placed look-at targets + animated eye saccades on top of
   the eye-aim. Saccades (sourced numbers): random small gaze offset
   every **0.25–0.9 s**, magnitude ≈ ±0.05 of the look range; eyes lead
   the head by ~40 ms; a blink often fires on a gaze shift. Fix for
   v10: measure iris-centre offset vs eye corners per frame (the
   "sideways gaze" is unmeasured until this is done); do not guess a
   look direction. The 2026-11-04 shape-key probe measured only `Blink`
   7.7 cm and `eyes-blink-happy` 2.7 cm — the `eyes-look-*` iris
   displacement measurement is still owed.
3. **Breathing additive layer (R1)** — Blender NLA, chest/spine bones
   only. Rate (sourced): normal adult resting rate **12–20 breaths/min**
   (relaxed 12–16); **15/min = 0.25 Hz = one 4 s cycle = 120 frames at
   30 fps** — higher when active/exerted, so measure the source's
   actual rate, don't assume 15. Amplitude: no standard number exists
   — it must be MEASURED from the source video (chest rise in
   pixels/landmarks); any fixed amplitude would be invented. NLA
   method: a `breathing` Action with only chest/spine bones moving,
   pushed to an NLA track above the base action, strip blend set to
   **COMBINE** (for rotations — plain ADD misbehaves on quaternions).
   Same pattern covers blink and idle sway as separate additive strips.
4. **Soft-body settle pilot (R2)** — CORRECTION to the v9 report: for
   the hand-landing overshoot ("hands stop at hips with no overshoot"),
   SPRING BONES on the arm/hand bones are the direct fix, not cloth —
   cloth is for mesh deformation, springs are for bone follow-through.
   Standard principle: follow-through / overlapping action — when the
   body stops, soft parts keep moving briefly, then oscillate and
   settle; achieved by a physics sim baked to keys, or by spring bones
   on the affected bones. Tool: **Wiggle Bones** (see item 5) on the
   arm/hand chain for the f25–30 settle; Blender Cloth sim on the
   duplicated sim mesh (our own deformation pipeline, already proven)
   stays the tool for MESH deformation, and a sim must be baked to
   keys/bones to travel to a game engine.
5. **Hair follow-through pilot (R3)** — **Wiggle Bones** (the maintained
   fork of Wiggle 2, Hans_Xwh) — spring physics on any bone chain
   (hair, chest, cloth bones), per-bone Mass/Stiffness/Damp, collision
   support, pinning; one-click **"Bake Wiggle"** converts visible wiggle
   bones to keyframes, with preroll and loop options; baked keys play
   without the add-on. Versions: original Wiggle 2 (shteeve3d, Blender
   3.2+, free) is STALLED; the maintained fork is for **Blender 5.0+**,
   v1.1.2 (7 Sep 2026). For Blender 5.2 use the fork. Licence/cost:
   **GPL-3.0, free.** Install via Edit › Preferences › Extensions,
   search "Wiggle Bones". Caveat: the fork page itself says "still
   experimental and might not work perfectly." **Dynamic Skinning —
   NOT usable for baked renders:** velocity-driven lag/oscillation/
   settle, GPL-3.0-or-later, free — but its own page states "there is
   no bake yet for a reproducible final render" (real-time only,
   playback-speed dependent). Viewport preview only, not the
   render/export pipeline. Spring Bones (artellblender): free but its
   LICENCE text was not confirmed on any fetched page — check the repo
   LICENSE before wiring it in; bake is fragile (viewport-right /
   render-wrong reports). EXea Jiggle: Blender Extensions listing,
   real-time springs + one-click "Bake to Keyframes"; on the GPL-only
   Extensions platform so expected free, but price/licence not
   separately confirmed. Quick Bone Phys: Superhive listing, price NOT
   verified — do not buy; check first. SpringFX ($15) and Cascadeur
   Indie: already flagged do-not-buy, not re-verified, still not
   approved.
6. **Blink/gaze procedural layer (R4)** — only where the source shows
   it or the clip is long enough; never on a fixed interval, never on a
   gesture beat. Sourced numbers: **12–15 blinks/min** at rest
   (15–20 in some sources), average interval **3–4 s**, natural range
   **2–6 s**; duration **100–150 ms** typical (range 100–400 ms) =
   **3–5 frames closed at 30 fps**, full cycle ~300 ms ≈ 9–10 frames;
   shape is asymmetric (closes fast ~60–70 ms, holds ~25 ms, opens
   slower ~100–110 ms); 18–28% of blinks are doubles ~240 ms apart;
   interval must be RANDOMISED (e.g. 2.2–6.5 s) — fixed-interval
   blinking reads doll-like/robotic; blinks also fire on gaze shifts.
   333 needs NO blink (the source herself doesn't blink in 3.4 s).
7. **Right rest hand (F4)** — ~0.2 high at f45–60, likely the right
   upper-arm swing; measure the R shoulder→elbow angle against the
   source before touching it.
8. **Knee bend (F5)** — 2D limit, not fixable from a front view; fixable
   in side-view clips where the sagittal bend is visible.
- Research detail (tools, licences, costs) for items 1–6: three fresh
  research briefs ran for this document on 2026-11-07 and were folded
  into §2 and §2.10 above, with the corrections they forced (see §6).

### 2.10 — Research table (per source: tool/pattern, how it works, licence/cost, where it fits)

Three parallel research briefs ran for this document on 2026-11-07
(web search + page fetches; nothing bought; all prices checked Nov
2026). Every row below is sourced; the "NOT verified" flags are honest.

**Game engines / foot systems (the 4-step recipe every system converges on:**
detect contact → pin the planted foot → solve the leg to the pin →
match stride to travel so the planted foot doesn't skate horizontally):

| Tool / pattern | How it works (one line) | Licence / cost | Fits our pipeline |
|---|---|---|---|
| UE5 Control Rig / Full Body IK foot placement | Line-trace down from each foot, hit height + surface normal → IK solver plants the foot and rotates the ankle to the normal; pelvis drops to keep both feet down; foot locked in world space during the planted phase; Stride Warping + Distance Matching stop horizontal skate | Free to download/use; 5% royalty on gross revenue above $1M lifetime per product | PATTERN TO COPY — runtime engine, not a Blender tool; the recipe maps directly onto the retarget (detect plant → pin → IK → drop pelvis) |
| UE5 Anim Dynamics | Built-in spring/bone-dynamics (secondary motion — jiggle/sway), not foot planting | Free inside the engine | Secondary motion only |
| Unity Animation Rigging (official package) | Two Bone IK per leg + script raycasts down, sets the target to the hit point, orients to the normal; pelvis height from average foot displacement; IK weight fades when airborne | FREE, included with Unity (Personal free up to $200K revenue) | PATTERN TO COPY — analytic two-bone solver, directly translatable to Blender (raycast = fitted floor plane, target = foot control bone) |
| Final IK — Grounder (RootMotion) | 15+ IK solvers + a Grounder component that raycasts terrain and plants feet (slope adaptation) over existing animation | PAID — $90/seat (Unity Asset Store) | NOT USABLE (Unity-only, paid). Grounder is the reference implementation of "foot placement as a post-process layer over baked animation" — study, don't buy |
| Cascadeur (fulcrum + AutoPhysics) | Manually placed fulcrum (contact) points on keyframes; AutoPhysics enforces balance, ballistic CoM, physical rotation, smooth trajectories; AutoPosing infers the body from a few dragged points; Constrain locks a limb to a point | Free plan $0 forever, non-commercial only, exports .casc ONLY; Indie $19/mo or $96/yr unlocks FBX/DAE/USD/glTF (conflicting reports quote $8/mo annual — verify on cascadeur.com/plans); Pro $49/mo or $396/yr | NOT USABLE in the free tier (no FBX export = can't get motion into Blender). PATTERN TO COPY only: fulcrum + physics pass over baked mocap |
| MotionBuilder HumanIK floor contact | Floor-contact markers on feet/hands/fingers/toes + a floor-contact plane; "Feet Floor Contact" stops feet passing through the floor; aux effectors pin a body part in space; Full Body / Legs Plant constraints lock feet to the floor | PAID — rental-only, ~$2,300/yr (MotionBuilder 2027) | NOT USABLE (far too expensive, standalone DCC). PATTERN TO COPY only: markers + plane + plant constraints |
| Rokoko Studio Starter (cleanup filters) | Locomotion filter adjusts foot-locking keys to correct sliding; Treadmill filter locks the hip for in-place cycles; Knee-pop filter detects/corrects knee-pop; smoothing + drift-fix filters | **Starter $0, free forever, INCLUDES the cleanup filters AND FBX export.** Limits: Vision AI video 30 s/month; live streaming needs Plus ($20/mo); BVH export needs Basic ($10/mo annual) | **USABLE DIRECTLY** — the only tool here whose free tier exports usable files: import our tracked motion (FBX), run Locomotion + Knee-pop filters, export FBX back to Blender. Cleans mocap data; does not replace MediaPipe tracking (30 s/month video limit) |
| Blender Floor constraint (built-in) | Flat plane with a "forbidden side" the owner cannot pass through; Offset lifts the plane for foot thickness; **Sticky** freezes the bone while it touches the floor; Use Rotation tilts the plane. Flat planes only. | FREE (GPL, ships with Blender) | USABLE DIRECTLY — the floor of the pipeline: Floor constraint (Sticky, Offset = sole thickness) on each foot/toe bone, target Z=0 plane. Only *prevents sinking* — it does not pull a floating foot down or hold it still in X/Y; pair with an IK pin |
| Blender IK + Rigify foot roll (built-in) | IK constraint on the shin (chain 2, target = foot control, pole target = knee); Rigify generates IK/FK switching, a foot-roll chain (heel → ball → toe pivots), `foot_ik` / `toe_ik` controls | FREE, bundled with Blender | USABLE DIRECTLY — the core mechanism: retarget writes FK keys; the ground pass keys the `foot_ik` controls (or a plain two-bone IK target) at the planted position during each contact interval |
| Auto-Rig Pro | Full auto-rig + control rig with FBX/glTF export and IK/FK leg controls | PAID — $50 Full / $25 Lite (Superhive) | NOT NEEDED — models already come with their own rigs (own-rig rule); Rigify + built-in IK cover foot planting for free. Do not buy unless a specific export problem forces it |
| Bulletproof Retarget (GitHub) | Free retarget add-on, Blender 5.0+; has a "Floor" toggle that clamps pelvis travel so feet/toes stay above ground level | Free (GitHub) | Worth checking as a ready-made floor clamp; verify against our pipeline before wiring in |
| RetargetKit (Superhive) | "Hold Planted Feet" option keeps a standing foot where the source landed while the knee gives | PAID — price not verified, do not buy without checking | Pattern only |
| Mocap Bone Lock (Blender add-on) | Locks bones over a frame range with fade; Auto mode: Dip Detect (locks on bone Z-position dip, foot-optimised for flat ground) or Velocity Detect; Manual mode via an Empty + Bake; non-destructive NLA workflow | PAID — $12 | Closest off-the-shelf match to the pipeline's foot lock; use as the PATTERN to copy in own code (lock = segment average, fade at edges), not necessarily to buy |
| StraySpark Inbetween (mocap cleanup) | Measures raw capture first (foot skate, feet-in-floor, jitter, planted frames), then one pass: remove spikes, smooth (7.0 Hz), put planted feet on the floor, lock feet (3-frame lock in example), keep feet out of the floor; example CMU clip: foot skate **30.7 → 1.7 cm/s**, jitter 25 → 2 mm, feet-in-floor 87% → 16% of frames | Licence/cost NOT stated in the retrieved page — check before buying | Gives a measurable skate metric (**cm/s**) to gate the pipeline: report skate before/after per clip |
| AI Mocap Studio (Blender add-on) | "Fix Foot Sliding" holds the standing foot where it touched down by correcting root travel, reports how many frames it held | Price NOT verified — do not buy; check first | Warning: root-travel correction is WRONG for travelling clips; use segment-average lock instead |
| Sports2D / Pose2Sim (floor-line method) | Ground contacts = frames where foot horizontal velocity ≈ 0 (7 px/s, confidence ≥ 0.3); fit a line → floor angle `−arctan(slope)` + origin; floor set to Y = 0; `floor_angle='auto'` does it automatically | Free / open-source, BSD 3-Clause | **BEST FIT for L0** — directly reusable; for static squat/standing use lowest ankle/heel as well as velocity |
| PhySIC (single-image human–scene, research) | Fits ground plane with RANSAC on reconstructed scene depth; then optimises the body so contact vertices stay on the surface | Research paper | L0 fallback when no reliable foot track exists (e.g. lying clip where feet lift); heavier, not the default |
| TransPose (supporting-foot method, research) | Estimates foot–ground contact probability per foot from leaf-joint positions; the foot with larger probability is assumed not moving; fuses with root-velocity regression by that probability | Research paper | L1 concept for "which foot is the anchor" when both feet are near the floor |
| Cinevva plane constraint (implemented example) | Flat floor at Y = 0; segment must satisfy `y ≥ floor + clearance` (0.025 world units for thickness); below-floor endpoints rotated onto the sphere–floor intersection; contacting particle has downward velocity removed and sliding damped (γ = 8 s⁻¹) — inelastic contact | Free (blog implementation) | L4 settle algorithm in miniature: clamp to plane + thickness offset, kill downward velocity, damp sliding — per contact region (back, pelvis, heels), not per foot only |
| EgoHDM (research, terrain-aware contact) | Local body-centric elevation map + terrain-aware contact controller so the character physically contacts the map, reducing floating/penetration; explicitly handles non-flat terrain | Research paper | L4 generalisation if the "floor" is later a bench + floor (two heights): use a heightfield, not a single plane |
| Posecode v0.4 (grounding spec) | Grounding = "the figure is dropped so its lowest point rests on the floor (a bounding-box drop)"; `ground-lock: back` holds the pelvis-to-ribcage surface on the floor for supine work; start poses include supine/prone/seated; use `ground-lock`, never two `pin`s | Free spec | The cleanest model for L4: one contact plane + a `back` lock + a `feet` lock, selected by pose class |
| IPMAN (Max Planck 2023, research) | Single-image 3D body with "intuitive physics": inferred pressure heatmap, CoP + CoM; stability loss pulls CoM toward CoP; penetration loss penalises floor penetration; evaluated on MoYo yoga poses | Research paper | L4 design: contact reward for back/pelvis vertices near the plane, penetration penalty below it, CoM-over-CoP stability |

**Pipeline order (synthesis of all three reports):** 1. classify pose per
segment (standing / squat / supine / side-lying / airborne) — contact
set follows the class. 2. Fit the ground plane (Sports2D method;
RANSAC/PhySIC fallback). 3. Detect contacts (0.5 m/s or 7 px/s +
hysteresis; supine: test head-back/scapulae/ribs/sacrum/heels against
the plane). 4. Lock (segment-average lock point, fade at edges,
two-bone IK re-solve; `back` lock for supine). 5. Validate against pose
rules (squat angles + CoG-over-mid-foot; CoG-inside-BoS + mm-scale
sway; bench-vs-floor decision for hip thrusts). 6. Airborne exception
only (parabola check `T = 2√(2h/g)`; landing = contact + knee-flexion
settle). 7. Render grounding (real floor/bench mesh + Shadow Catcher +
AO/contact patch — never a grey void).

**Honest limits of this research:** no published 0.1 s minimum-contact
or hysteresis enter/exit numbers were found (tuning parameters, not
citations); no published "soft knee" angle for relaxed standing was
found; Inbetween and AI Mocap Studio prices were not verified;
MotionBuilder's price was not verified in the retrieved source;
three-mediapipe-rig's licence was not checked (verify before copying
code); Spring Bones (artellblender) licence text not confirmed;
Cascadeur's Indie price has conflicting reports ($19/mo vs $8/mo
annual). The tip-to-MCP-distance finger-curl formula is NOT sourced
(use joint angles instead). The v9 report's "0.8/0.5 hysteresis" and
"foot-lock hysteresis enter 0.8 / exit 0.5" figures are pipeline
tuning, not published thresholds — corrected in L1 above.

## 3. What thin glue we write (and what we reuse, not rebuild)

| Piece | New or reuse | Notes |
|---|---|---|
| `ground_plane.py` (NEW) | New glue | Per-segment floor + raised-surface levels from the pose CSV → `ground.json`. No Blender needed. |
| `retarget_top15_v10.py` (NEW) | Copy of v9 + ground layer + pole | v9 untouched. Adds: contact state machine (L1), foot lock + two-bone IK (L2), Root/hips correction (L3), lying contact (L4), airborne exception (L5), elbow/knee pole twist (L8), finger keys (L9.1). Runs inside Blender only. |
| `complete_legs.py` (REUSE) | Already in hand | Two-bone IK + foot planting, proven on 887 (996 knees/ankles). L2 reuses its solve; L0/L1 generalise its per-segment plant to per-frame contact. |
| `render_clip*.py` (EXTEND) | Extend | Place floor plane + step/bench prop from `ground.json`; contact shadow under the body. Bright plain background stays. |
| `probe_ground.py` (NEW) | New glue | Blender probe: per-frame foot angle vs floor, float height, elbow height rel, knee direction — the §5 meters, from the bake (not from pixels). |
| `measure_foot_baseline.py` (DONE) | Done this pass | Source-side BEFORE numbers: `foot-baseline-471.json`. |
| `measure_elbow_333.py` (DONE) | Done this pass | Source-side elbow numbers: `elbow-333-source.json`. |

No hand-building where a standard tool exists: the IK solve is the
standard two-bone solve (Motion2MixamoRig pattern, Apache-2.0); the pole
is Blender's own IK pole target; the breathing is Blender's own NLA;
the cloth is Blender's own Cloth sim; the hair spring is Wiggle Bones
(the maintained Wiggle 2 fork, free, GPL-3.0).

## 4. Pilot plan — W2 first, then 333, then the library

**Pilot 1 — W2 squats (worst feet).** Retarget v10 on the W2 window
(f2344–2589) with the ground layer on: step-top level from the heel p95,
feet locked flat on the step, knees re-solved by two-bone IK, hips
corrected so the feet touch, step prop + floor in the render. Pass
meters (§5): foot angle 0° ± 5° (was toes-down rest pose), float 0
(was floating in grey), no slide, knees over toes. Watch end to end.
**Pilot 2 — 333 (feet planted + elbow pole).** Retarget v10 on 333 with
the ground layer (feet stay planted) + the elbow pole (defect #1) +
finger keys (L9.1). Pass meters: elbow height rel 0.30–0.35 at f25–30
(was ~0.50), hands on the FRONT of the hips, fingers flat fingers-up
at f19 (was dangling fingers-down). Watch end to end, side by side
with the source.
**Pilot 3 — W1 lying (whole-body contact).** Retarget v10 on the W1
window (f1868–2103) with the lying-contact layer: step prop under her
shoulders at the measured step-top level, floor under her feet, back
settled onto the step. The feet-end clip (same v7 bake, now rendering)
gets the ground fix after — it floats the same way and is NOT done on
this point until the fix lands. Pass meters: back gap 0, feet flat on
the floor, no float. Watch end to end.
**Then the rollout** (v9 report §8 order, with the ground layer as a
gate on every clip): T1 clean 10 + 892 (overlay re-render only, ground
check on each); T1 mixed 12 (RTMW pilot on 897 first, then
890/894/895/507/031 + v9 aim + ground layer); 887 legs (fix f430,
retarget bake on the completed CSV — the ground layer replaces the
hand-plant with the contact state machine); 483 fragments; 503 RTMW
re-track; T2 retarget FAIL 8 + MARGINAL 22; T3 other FAIL 44; T4 other
MARGINAL 21; PASS 140 overlay-only. One clip at a time, each watched in
motion before the next starts. The 903 batting split (Jay's call
~19:22 — just the two batting clips) measures floor-contact state on
its segments under the same vocabulary (grounded / airborne / landing).
**Render rule for every pilot clip (Jay ~19:32, extended ~19:35):
TEXTURED ONLY — never show an untextured (clay/grey) shot unless Jay
asks for it. Clothes OFF by default (they obstruct; texture the clothes
too and save them as named outfit options in a wardrobe system,
reusable across characters — show one shot WITH the clothes as well).
Full body, head to toe, so the blend can be checked.**

## 5. Verification — the meters (before → after, per pilot)

| Meter | Before (measured this pass) | Pass bar (pilot) | How it is measured |
|---|---|---|---|
| Foot angle vs floor | W2 render: toes-down rest pose (foot never keyed); source tracking 31° off (artifact) | 0° ± 5° while in contact | Blender probe on the bake + watch |
| Float height | W2 render: whole body floating, no floor at all; W1 render: floating against grey | 0 (contact point touches the surface every grounded frame) | Blender probe (lowest contact point vs surface plane) + watch |
| Foot slide | W2 source median 0.004–0.007/frame (tracking); render unmeasured (feet never planted) | < 0.002/frame while in contact | Blender probe (ankle x per frame) |
| Elbow height rel | 333 render ~0.50 at f25–30 (from the frames); source 0.30–0.32 | 0.30–0.38 at f25–30 | Blender probe on the bake |
| Forearm direction | 333 render: hangs down beside the body | angles forward onto the front of the hips, matching the source frames | Watch side by side |
| Knee direction | — (not yet measured on a render) | knees point forward, track over toes in squats | Blender probe + watch |
| Hips / COM | hips from pixel `hip_cy`, unanchored | hips follow the locked feet; COM over the support base | Blender probe |
| Finger pose | 333 render: dangling fingers-down at f19 | flat fingers-up on the chest at f19, matching the source | Watch side by side |

Nothing is called fixed until watched smooth — the standing rule. The
meters prove we looked; Jay's eyes decide.

## 6. What is NOT done / blockers (plain)

- **Blender lock HELD.** The feet-end agent (5f1eff36) holds
  `~/workspace/BLENDER-LOCK/` and is rendering the W1 feet-end zoom
  clip (144/236 frames at last check ~01:40 UTC, Blender pid 12037
  alive on `v471-pond-v7smooth.blend`). Part 2 (the v10 bake +
  renders) CANNOT start until it releases the lock. Nothing in this
  document was baked or rendered — it is research + design + measured
  baselines + one tested non-Blender tool (`ground_plane.py`), not a
  finished clip.
- **`retarget_top15_v10.py` is designed, not built/tested.** The design
  (§2–§3) is written; the script itself is the next step once the lock
  frees. It must be syntax-checked, baked on W2, rendered, and watched
  before anything is claimed.
- **`ground_plane.py` (L0+L1) IS built and run.** `~/workspace/pond-boots-work/w1-smoothing/ground_plane.py` (v2) reads a pose
  CSV and writes `ground-471.json` + `ground-333.json` (levels + per-foot
  contact states, calibrated per clip). Results: W1 step top 0.4578,
  floors L 0.6231 / R 0.6397, feet in contact 64–70%; W2 step top =
  floor L 0.7668 / R 0.7362, feet in contact 73–96%; 333 floor est.
  y ≈ 1.07 (ankle fallback, below frame — waist-up clip, feet held at
  rest). Key finding: the 7 px/s velocity threshold fails on noisy 2D
  tracks (smoothed heel speed 58–369 px/s while planted — the heel
  landmark slides as the foot rolls), so HEIGHT carries the contact
  signal and speed is a weak secondary (see L1). The v10 bake reads
  these JSONs; it does not re-derive the levels.
- **Render-side elbow numbers owed.** The render elbow height (~0.50
  rel) is estimated from the viewed frames (±0.05). The exact numbers
  come from a Blender probe of the v9 bake (`probe_ground.py`) — owed,
  needs the lock.
- **Fresh research reports INTEGRATED.** Three parallel research briefs
  ran for this document on 2026-11-07 (game-engine foot systems;
  ground-plane / contact / jump-squat physics + lying contact;
  fingers / gaze / breathing / cloth / hair) and all three completed
  and were folded into §2 (L0–L9) and §2.10 above, with the corrections
  they forced: hysteresis/min-duration are tuning parameters, not
  published numbers (L1); "knees must not pass toes" is a myth — CoG
  over mid-foot is the real rule (L6); finger curl is joint angles, not
  tip-distance ratio (L9.1); the hand-landing settle is spring bones,
  not cloth (L9.4); Wiggle Bones is the maintained fork for Blender 5.2
  and Dynamic Skinning has no bake (L9.5); breathing is an NLA COMBINE
  strip (L9.3). The verified tool/licence/cost table is §2.10. Nothing
  in §2 is guessed: every tool named there is either already wired in
  here or named with its licence/cost from the fetched sources, and
  every "NOT verified" flag is stated where it applies.
- **The 333 v9 clip stands as delivered** (235,983 B, SHA `fea787ec…`)
  with the elbow defect now recorded (§1.4) — it is NOT re-delivered as
  fixed. The fix is v10.
- **The feet-end clip is NOT done on the ground point.** It renders
  from the v7 bake and floats the same way as the delivered W1 clip.
  The ground fix (Pilot 3) applies to it after.

## Files

- This document: `~/workspace/pond-boots-work/w1-smoothing/FOOT-GROUND-SYSTEM.md`
- Baselines: `~/workspace/pond-boots-work/w1-smoothing/foot-baseline-471.json`
  (W2 + W1 source foot/ground numbers), `elbow-333-source.json` (333
  source elbow angles / hinge signs / heights)
- Measurement scripts: `/tmp/measure_foot_baseline.py`,
  `/tmp/measure_elbow_333.py`
- Ground-plane + contact prototype (BUILT + RUN, no Blender needed):
  `~/workspace/pond-boots-work/w1-smoothing/ground_plane.py` (v2),
  `ground-471.json` (W1 step top 0.4578, floors L 0.6231 / R 0.6397,
  contact 64–70%; W2 step-top floor L 0.7668 / R 0.7362, contact
  73–96%), `ground-333.json` (ankle-fallback floor est. y ≈ 1.07,
  below frame — waist-up clip, feet held at rest)
- Sources watched: W2 source frames (`/tmp/w2src/f_1.png` start,
  `f_2.png` mid-squat), W1 source frame
  (`~/workspace/video-mocap/video471/frames/check_1810.jpg`), W2 render
  frame (`~/workspace/models-do-top15/out/v471-pond-w2-v5-frames/frame_2466.png`),
  333 render frames (`frames-333v9/frame_0020.png`, `frame_0030.png`),
  333 source frame (`src_333_watch/src_0020.png`), sheets
  (`sheet_333v9_016_030.png`, `sheet_src_333_f14_30.png`)
- Prior art: `333-EVEN-BETTER-REPORT.md` (§2 research, §6 realism,
  §7–§8 rollout), `~/workspace/video-mocap/complete_legs.py` (887 leg
  IK + planting), `~/workspace/video-mocap/MOCAP-COMPLETION-REPORT-2026-11-07.md`
  (mixed method), `~/workspace/models-do-top15/scripts/retarget_top15_v9.py`
  (current standard; foot jobs missing — §1.1)
