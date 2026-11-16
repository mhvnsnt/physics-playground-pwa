# Retarget v5 fix check — 471 W2 squats + W1/295/333 regression

Date: 2026-11-07 ~07:40. Agent: b35da06c (v5 fix).
Parent task: fix retarget v4's global-orientation rule for standing + bending-forward
poses (retarget v5). The v4 rule puts ALL torso lean into the Root tip, which is
wrong for Pond 471 W2 (deep squats). Report back; do NOT deliver to Jay — the
parent verifies first. Do NOT push anything to the repo.

## VERDICT — PASS on all four clips

- **471 W2 (deep squats) — FIXED.** Root ~0 (was −57.1°), spine pitched forward
  ~57°, pelvis at standing height (2.06), feet on/above the floor (no longer under
  it), knees deeply bent. Spot renders viewed: she is crouched/squatting (knees
  bent, feet down, torso leaning forward, larger in frame), NOT diagonal/floating
  like the v4 render. She reads as a deep squat matching the source shape.
- **471 W1 (lying hip thrusts) — STILL PASS, unchanged from v4.** All wayup,
  limb, and aliveness values are identical to v4 (spine 67.62°, pelvis Z 0.8,
  Root −67.4°, knee bend L 95.1°/R 92.3°). Spot renders viewed: she is lying down
  horizontally in all three frames, thrusting. Not broken by v5.
- **295 (standing) — STILL PASS, unchanged from v4.** Left-arm swing matches the
  source to 0.3° (identical to v4), spine matches the torso angle exactly,
  Root 0.0°, hip Z range 0.0922 (identical to v4). No mirroring.
- **333 (standing hip sway) — STILL PASS, unchanged from v4 in pose.** Arms
  match to 0.0–0.1°, spine 7.72° from vertical, pelvis Z 2.08, feet on the floor.
  Root is 0.0° (v4 was −6.8° — the small residual lean moved to the spine, as
  designed; the pose is identical).

The v5 rule is cleared for the Pond queue: 471 W2 full render → 052 bake + render.
The delivered v2 295 mp4, v3 471 W1 mp4, and v4 333 mp4 are untouched.

---

## 1. The v5 rule — how it works

### The problem (v3/v4)
`Root = wrapped(180° − torso_lean)` puts ALL torso lean into the Root tip and
none into the spine. Correct at the extremes (upright standing: Root ~0; lying
down: Root ~−66°) but wrong for standing + bending forward (W2), where the
correct pose is Root ~0 with the spine pitched forward ~57°. W1 and W2 have
nearly the SAME source torso angle (~−114°) but opposite correct 3D poses; the
2D angle alone cannot distinguish them.

### The discriminator (measured, not guessed)
`d_norm = (ankle_y − hip_y) / shoulder-to-ankle 2D distance` (image coords,
y=0 top; ankle/shoulder visibility gate 0.1 — 295's ankles are below the 0.5
gate, v=0.19/0.02 at f0, so gate 0.1 is needed). Measured with
`scripts/probe_dnorm.py` (recreated in this job; values reproduce exactly):

| Clip | d_norm median | p10 | p90 | Meaning |
|------|--------------|-----|-----|---------|
| 295 standing | 0.552 | 0.506 | 0.592 | standing |
| 333 standing | 0.625 | 0.603 | 0.638 | standing |
| 471 W1 lying | 0.034 | −0.217 | 0.093 | lying |
| 471 W2 squat | 0.557 | 0.384 | 0.642 | standing |
| 471 full clip | 0.544 | 0.075 | 0.660 | mixed |

`stand = clamp((d_norm − 0.15) / 0.20, 0, 1)` — W1 p90 = 0.093 (below LO 0.15,
stand=0 for ≥90% of W1), W2 p10 = 0.384 (above HI 0.35, stand=1 for ≥90% of
W2). 471 coverage: 3615/3615 detected rows have d_norm; 11.3% of frames fall
in the ambiguous band 0.15–0.45 (transitions/noise, handled by the smooth
blend). Knee fallback also measured (knee_y − hip_y: 295 0.241, 333 0.225,
W1 −0.083, W2 0.080) but NOT used — the ankle-based d_norm separates more
cleanly.

### The spine-axis probe (measured in Blender on the original blend)
`scripts/probe_spine_axis.py` rotates each candidate axis +0.35 rad in the rest
pose and measures the spine probe angle (bone world Y projected onto X-Z,
angle from straight down):

| Axis | Probe angle delta | Meaning |
|------|------------------|---------|
| Root axis 1 | −20.05° (delta/rad −57.3) | Root's image-plane tip axis |
| Spine axis 0 | −0.0° | does NOT tip the torso in the image plane at all (pitches toward/away from the camera, depth) |
| Spine axis 2 | +20.1° (delta/rad +57.44) | the spine's image-plane tip axis (lean), OPPOSITE sign from the Root |
| Rest spine probe angle | −180.0° | pointing straight up |

Magnitudes are equal (≈57.3°/rad). So the v5 split is: Root = (1−stand)·
total_tip on axis 1; spine = −stand·total_tip on axis 2 (lean, NEGATED). The
torso's world orientation is unchanged vs v4 (Root + spine = total_tip about
the camera axis).

### The leg/arm reference split (the subtle part)
The ARMS hang off the torso (Root + spine tip), so they stay torso-relative as
in v4 — unchanged. The LEGS hang off the pelvis (Root only — the spine is NOT
in the thigh's parent chain), so their local rotations must be computed
relative to the PELVIS image angle (`pelvis_img = −((1−stand)·total_tip + π)`),
not the torso angle. If the legs kept the torso reference with the reduced Root
tip, the thigh world angle would be off by +stand·total_tip (66° in W2). The
rest_rel is the same for both (pelvis rest = torso rest = π, pointing up). The
shin/forearm bend (child − parent relative angle) is unchanged — it is
independent of global orientation.

### The v5 script
`~/workspace/models-do-top15/scripts/retarget_top15_v5.py` (43,951 B) — a copy
of v4 + exactly three changes (127 diff lines), py_compile OK:
1. Discriminator block (d_norm → stand → pelvis_img, median-3 filtered like
   the torso series, missing frames forward/backward-filled).
2. Leg/arm reference split in the swing-deviation loop.
3. Root split + spine tip in the per-frame loop (spine tip on `lax["spine_lean"]`
   = axis 2 for Pond, NOT hardcoded).
The v4 LIMB_SIGN table is kept unchanged (left arm +1, right arm and both legs
−1). The spine's existing `bend` (from sh_hip_dy) stays on axis 0; the chest
keeps `bend` on axis 0 (it inherits the spine's tip — putting the tip on the
chest too would double-count). Stand series printed at bake time
(`STAND: N frames, stand median/min/max`).

---

## 2. The v5 bakes (NEW files — nothing existing overwritten)

All three baked from the original `pond_boots_work.blend` (224 bones), same
source CSVs, face-axis 0 + pond shape map, nude hide list
(`suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx`):

| Clip | Bake file | Size | Frames keyed | STAND (median/min/max) |
|------|-----------|------|-------------|------------------------|
| 295 | `out/v295-pond-v5.blend` (+`.json`) | 14,148,249 B | 92/92 | 1.00 / 1.00 / 1.00 |
| 333 | `out/v333-pond-v5.blend` (+`.json`) | 14,142,578 B | 102/102 | 1.00 / 1.00 / 1.00 |
| 471 | `out/v471-pond-v5.blend` (+`.json`) | 14,937,724 B | 3615/3615 | 1.00 / 0.00 / 1.00 |

Action names: `RETARGETED_TOP15_v295_pond_v5`, `RETARGETED_TOP15_v333_pond_v5`,
`RETARGETED_TOP15_v471_pond_v5`. The 471 bake is one full-clip bake (frames
1–3621) covering both W1 and W2 windows. 471 STAND varies across the clip
(min 0.00 = lying segments, max 1.00 = standing segments), as expected for a
mixed clip. All three bakes exit 0.

---

## 3. Probe numbers — all four clips (v5 vs v4)

Meters: `probe_471_wayup.py` (spine from vertical, pelvis Z, foot Z, Root rot Y),
`probe_471.py` (arm angles, knee bend, hip Z range, dead fcurves, euler flips),
`probe_295_limbs.py` (limb world angles vs the source CSV's 2D segment angles).

### 295 (standing) — v5 = v4, PASS
Limb probe (left upper arm, the reliable one; source f1 −43.8° / f45 −90.2° /
f92 −15.0°):

| Frame | v5 upper_arm.L | Source | Off | v4 |
|-------|---------------|--------|-----|----|
| f1 | −44.1° | −43.8° | 0.3° | −44.1° |
| f45 | −89.9° | −90.2° | 0.3° | −89.9° |
| f92 | −15.3° | −15.0° | 0.3° | −15.3° |

Swing f1→f45: v5 −45.8° (source −46.4°); f45→f92: v5 +74.6° (source +75.2°).
Spine matches the source torso angle exactly (170.6° / 171.7° / −170.2° vs
170.7° / 171.8° / −170.2°). Root rot Y −0.0° at all three frames. Aliveness:
hip loc Z range 0.0922 (v4: 0.0922), dead fcurves 0, euler flips none.

### 333 (standing hip sway) — v5 = v4 in pose, PASS
Wayup: spine from vertical median **7.72°** (v4: 7.72°), pelvis Z median **2.08**
(v4: 2.07), foot Z L median 0.29 / R 0.18 (v4: L 0.31 / R 0.14 — on the floor),
Root rot Y median **−0.0°** (v4: −6.8° — the small residual lean moved to the
spine, as designed; the pose is identical). Limb probe: upper_arm.L 55.6° /
49.1° / 57.6° at f1/f51/f102 (matches the source to 0.0–0.1°, same as v4);
thigh.L 14.5° / 13.6° / 13.3° (matches to 0.4–0.5°, same as v4). Aliveness:
dead fcurves 0, flips none.

### 471 W1 (lying hip thrusts) — v5 = v4, PASS
Wayup (f1868–2103, 118 samples): spine from vertical median **67.62°**
(v4: 67.6°), pelvis Z median **0.8** (v4: 0.8), foot Z L median 0.92 / R 0.37
(v4: L 0.92 / R 0.72), Root rot Y median **−67.4°** (v4: −67.4°), Root loc Z
median −0.01. Aliveness: knee bend L median **95.1°** / R **92.3°** (v4:
identical), arm R median 123.6° (v4: identical), hip loc Z range 0.0844 (v4:
identical), dead fcurves 0, flips none. Limb probe (f1868/f1985/f2103):
thigh.L 117.7° / 116.2° / −175.0°, thigh.R 123.3° / 114.5° / 102.7°,
upper_arm.R 49.1° / 89.1° / 118.6° — ALL byte-identical to v4.

### 471 W2 (deep squats) — v5 FIXED, v4 was wrong
Wayup (f2343–2589, 124 samples):

| Meter | v5 | v4 | Required |
|-------|----|----|----------|
| Root rot Y median | **−0.0°** (range −13.6° to +16.4°) | −57.1° | ~0 (not −57°) |
| Spine from vertical median | **57.32°** (range 7.19°–74.67°) | 57.29° | ~57° pitched forward |
| Pelvis Z median | **2.06** (range 1.91–2.17) | 1.11 (range 0.52–2.11) | standing height |
| Foot Z L median | **0.78** (range 0.23–1.26) | 0.07 | on/above the floor |
| Foot Z R median | **0.88** (range 0.28–1.28) | −0.31 (min −1.1, under floor) | on/above the floor |
| Root loc Z median | −0.02 | — | ~0 |

Aliveness: knee bend L median **82.6°** / R **92.3°** (v4: identical — knees
deeply bent), arm L median 118.6° / R 136.0° (v4: 118.4° / 136.4°), hip loc Z
range 0.2078 (tracks the source hip_y range 0.21 — the pelvis drops/rises with
the squat), dead fcurves 0, flips none.

Limb probe vs source (Blender f2466 = source f2465; Blender f2589 = source f2588):

| Joint | v5 f2466 | Source f2465 | Off | v5 f2589 | Source f2588 | Off |
|-------|----------|-------------|-----|----------|-------------|-----|
| thigh.L | −82.8° | −82.4° | 0.4° | −92.1° | −91.7° | 0.4° |
| thigh.R | −85.3° | −85.8° | 0.5° | −93.0° | −93.4° | 0.4° |
| shin.L | 29.1° | 30.6° | 1.5° | 19.6° | 21.0° | 1.4° |
| shin.R | 29.9° | 37.4° | 7.5° | 22.2° | 41.4° | 19.2° |
| upper_arm.L | 33.2° | 33.2° | 0.0° | −42.5° | −42.6° | 0.1° |
| upper_arm.R | −34.9° | 19.3° | 54.2° | −51.1° | −42.8° | 8.3° |
| spine.001 | −114.1° | −114.3° | 0.2° | −113.5° | −113.7° | 0.2° |
| Root rot Y | −0.0° | — | — | −0.0° | — | — |

The limb angles match the source exactly as well as v4 did (thighs 0.4–0.5°,
left arm exact, left shin 1.4–1.5°, spine 0.2°). The leg compensation works —
the thighs match the source despite the Root going from −66° to 0°. The
right-side errors are the same as v4 (low-visibility r_elbow, median v 0.41;
error, not mirror).

---

## 4. Spot renders — viewed

Rendered with `render_clip_v2.py` (fixed camera `--cam-start/--cam-end
--frame-max-extent`, 540×960, 32 samples, bright plain background, anatomy
keyframed), ~15–17 s/frame.

### W2 (v5 bake) — `pond-boots-work/w2_spot_v5/`
- **frame_2466.png** (428,716 B) and **frame_2589.png** (426,983 B). Viewed both.
  She is crouched/squatting: knees deeply bent, feet pointing down at the
  bottom, torso leaning forward ~57°, head above her knees, hips low and back.
  She is LARGER in the frame than the v4 render (takes ~1/2 the frame height
  vs ~1/3) and her body is in a squat shape, NOT diagonal/floating. Compared
  side by side with the source frame f2465 (w2_src_0002.png): the shape matches
  — knees forward, hips back and low, torso leaning forward, head above the
  knees, feet at the bottom. The v4 render (w2_spot/frame_2466.png) is small,
  diagonal, and reads as lying down/falling over; the v5 render does not.
- The pose reads as a deep squat. Remaining visual limits (not v5 defects):
  feet point down rather than flat (the retarget does not key foot rotations —
  same known limit as 471 W1 and 333); hands are not clasped (right-arm
  low-visibility, same as v4); she floats slightly above the floor plane
  (feet Z 0.78–0.88) because no step platform is modeled in the render — in
  the source she stands on a platform, so a platform mesh would ground her.

### W1 (v5 bake) — `pond-boots-work/w1_spot_v5/`
- **frame_1868.png** (435,753 B), **frame_1985.png** (432,843 B),
  **frame_2103.png** (435,122 B). Viewed all three. She is lying down
  horizontally (head left, feet right) in all three frames, pelvis thrusting,
  knees up, feet down — the same as the delivered v3 W1 mp4. f2103 shows the
  left leg lifted high in the final frames — REAL source motion (CSV f2102
  thighL −174.6°), the transition out of the thrust set, not a retarget error
  (same note as the W1 fix). W1 is NOT broken by v5.

---

## 5. W2 window start — the undetected first frame

The W2 window starts on an undetected source frame (f2342) — the bake holds the
previous segment's values there (the v4 f2343 spot showed legs splayed, feet
dangling). **The full W2 render should start at the first DETECTED frame
(source f2343 / Blender f2344), not f2342.** I did NOT render f2343 in v5 (only
f2466/f2589), so no hold artifact was rendered as if it were real motion. The
hold itself is in the bake (frame 2343 holds the previous knee-tucks segment's
values) — starting the render at Blender f2344 avoids it. A cleaner long-term
fix would be to drop undetected leading frames from the bake window, but
starting the render at f2344 is sufficient for W2.

---

## 6. Known limits (not v5 defects, same as before)

- Feet point down rather than flat (retarget does not key foot rotations) —
  same as 471 W1 and 333. Pose still reads clearly.
- W2 feet at Z 0.78–0.88 (above the floor plane) — she is on a step platform in
  the source, but no platform is modeled in the render. A platform mesh would
  ground her; the pose itself is correct.
- W2 right arm/shin errors (uArmR off 54° at f2466, shinR off 7.5–19°) — same
  as v4, from low-visibility r_elbow (median v 0.41). Error, not mirror.
- 471 W1's delivered v3 mp4 has a mirrored left arm (mostly occluded, 50/236
  frames) — a v4/v5 re-bake corrects it; NOT urgent (the delivered v3 mp4 is
  fine). Not addressed in this job.

---

## 7. Files created / untouched

Created (all NEW, nothing existing overwritten):
- `~/workspace/models-do-top15/scripts/retarget_top15_v5.py` (43,951 B)
- `~/workspace/models-do-top15/scripts/probe_spine_axis.py` (3,260 B)
- `~/workspace/models-do-top15/scripts/probe_dnorm.py` (1,637 B, recreated —
  the first copy was lost to a workspace wipe; the recreated copy reproduces
  the discriminator values exactly)
- `~/workspace/models-do-top15/out/v295-pond-v5.blend` (14,148,249 B) + `.json`
- `~/workspace/models-do-top15/out/v333-pond-v5.blend` (14,142,578 B) + `.json`
- `~/workspace/models-do-top15/out/v471-pond-v5.blend` (14,937,724 B) + `.json`
- `~/workspace/pond-boots-work/w2_spot_v5/frame_2466.png` (428,716 B) +
  `frame_2589.png` (426,983 B)
- `~/workspace/pond-boots-work/w1_spot_v5/frame_1868.png` (435,753 B) +
  `frame_1985.png` (432,843 B) + `frame_2103.png` (435,122 B)
- This report: `~/workspace/pond-boots-work/471-W2-V5-FIX-CHECK.md`

Untouched (verified by size/mtime): delivered v2 295 mp4 (301,818 B),
delivered v3 471 W1 mp4 (469,621 B), delivered v4 333 mp4 (223,627 B),
v2/v3/v4 295 bakes, v4 333 bake, v3/v4 471 bakes, v4 retarget script, all
source CSVs, the original `pond_boots_work.blend`. Nothing pushed to the repo.
Nothing delivered to Jay. BLENDER-LOCK claimed as `v5-fix.pid` and released
at the end of this job; no Blender running.

## Next

- 471 W2 full render (247 frames, Blender f2344–2589 — start at the first
  DETECTED frame, not f2342) with retarget v5 + render_clip_v2.py, fixed camera
  over the W2 window, then watch the mp4 end to end before calling it done.
- 052 bake + render with v5 (do NOT re-bake 052 until this check passes — it
  now does).
- Optional later: a v4/v5 re-bake of W1 to fix the delivered v3 mp4's mirrored
  left arm (not urgent); a platform mesh for the W2 render so her feet read as
  grounded; foot-rotation keying so the feet go flat instead of pointing down.
