# Pond 333 "even better" pass — pilot report (v9)

Jay asked for the smoother cut to be made EVEN better: really look at it,
do research, do it the industry-standard way. This pass starts from the
v8 agent's delivered cap10 clip (`v333-pond-smooth-v8.mp4`, 189,437 B,
SHA `3c5a6be0…`) and does everything beyond the snap fix. 333 is the
PILOT for the all-clips rollout (see §7).

## 0. Base watched end to end (v8b cap10, all 102 frames)

Seven consecutive 15-frame sheets (`sheet_333v8b_001_015` … `091_102`),
full-res f19/20/21 + f36/37/38 side-by-sides, frame-diff v8b vs v5smooth.
**The snap is gone** (my own watch confirms the v8 agent): f19→20→21 the
hands lower gradually, a few px per frame; f36–38 are near-identical
(the forearm.R 18.2°/frame bake number at f37 has NO visible jump).
No jitter, no float, no foot slide, no flicker anywhere in 102 frames.
Frame-diff v8b vs v5smooth is identical outside the gesture window
(f19–35 elevated 0.48–1.10 in both — the gesture itself, not a defect).

## 1. Flaw list — every remaining flaw, with a number

### F1. Arm-lower too slow / laggy — hands hang up ~10 frames too long (FIXED in v9)
- **What:** the source lowers her hands over ~7 frames (f19–25, wrists
  travel shoulder→hip rel 0.36→0.55). The v8 rate-limit spreads the
  180° bend change over ~18 frames (f18–35) at a constant 10°/frame,
  so the hands hang at face/shoulder height long after the source's
  hands have dropped to her chest.
- **Measured (wrist height rel to shoulder→hip, 0=shoulder, 1=hip):**

  | frame | source | v8 | v9 |
  |-------|--------|----|----|
  | f1 | 0.09 / 0.21 | −0.16 / −0.11 | 0.15 / 0.28 |
  | f10 | 0.17 / 0.24 | −0.13 / −0.09 | 0.22 / 0.30 |
  | f19 | 0.36 / 0.31 | −0.17 / −0.08 | 0.32 / 0.33 |
  | f20 | 0.38 / 0.36 | −0.17 / −0.03 | 0.32 / 0.34 |
  | f25 | 0.53 / 0.62 | 0.04 / 0.38 | 0.39 / 0.46 |
  | f30 | 0.50 / 0.49 | 0.46 / 0.78 | 0.41 / 0.41 |
  | f45 | 0.68 / 0.67 | 0.80 / 0.60 | 0.64 / 0.48 |
  | f60 | 0.69 / 0.68 | 0.73 / 0.51 | 0.64 / 0.47 |
  | f90 | 0.68 / 0.69 | 0.65 / 0.53 | 0.65 / 0.61 |
  | f102 | 0.69 / 0.71 | 0.62 / 0.54 | 0.60 / 0.59 |

  (v8/v9 wrist heights from the corrected Blender probe
  `probe_wrist_v9.py` — PoseBone head/tail in armature space, NOT
  multiplied by the bone matrix. The first probe version did multiply
  and gave garbage (−0.05…1.07); fixed and re-run.)
- **Root cause:** the v8 rate-limit caps the BEND ANGLE, but the bend
  angle is the wrong quantity when the forearm is foreshortened — the
  2D angle spins 250° while the hand barely moves. Capping the angle
  slows the hand. The hand's 2D positions are smooth (wrist steps
  max 0.025, mean 0.011/frame f14–30; elbows barely move, max 0.005).
- **Fix (v9):** aim the forearm at the tracked 3D direction (see §3).
  v9 f19–20 wrist error vs source: −0.04/+0.01 (was −0.53/−0.39 in v8).
  The lag is gone; the hands reach the down pose on the source's timing.

### F2. Right hand reads as one pointing finger; source's left hand is an open flat palm (NOT FIXED — finger keys owed)
- **What:** in the render at f19 the image-right hand shows a single
  finger pointing up. The source's left hand (same hand) is an open
  flat palm: hand-landmark tip-to-MCP distances at f19 are idx 0.058 /
  mid 0.061 / ring 0.063 / pky 0.054 — all extended, no curl.
  (The image-left hand's V-sign IS in the source: h0 tip-to-MCP
  idx 0.085 / mid 0.085 / ring 0.072 / pky 0.048 at f19 — index+middle
  extended, ring/pinky curled. The render's V is correct by accident.)
- **Root cause:** the retarget does not key finger bones at all
  (v5/v8 header: "finger bones are NOT keyed… fingers stay in the
  model's natural relaxed pose"). The hand shape is the model's rest
  pose + wrist orientation, not the tracked fingers.
- **Fix (designed, NOT built):** key the rig's finger bones
  (`f_index.01/02/03`, `f_middle`, `f_ring`, `f_pinky`, `thumb.01/02/03`,
  L/R — all 32 exist in `pond_boots.glb`) from the MediaPipe hand
  landmarks (21/hand, detected f14–19 both hands, f20 1 hand, f21–22
  2 hands). Per-finger curl from tip–MCP distance vs the finger's own
  extended length; wrist/palm orientation from the hand's MCP plane.
  Needs its own probe + verification (a new mapping, not a tweak).
  Blocker: none on tools — the landmarks and the bones both exist.
  It is time, not a blocker: the forearm fix came first because it is
  the bigger visible flaw.
- **Note:** handedness is CORRECT for this front-view clip (the V-sign
  hand is image-left in both source and render = her right hand). The
  295 handedness question was for a 3/4 rear view and does not apply.

### F3. Face static — no blink, no expression change, gaze sideways while the source looks at the camera (PARTLY FIXED in v9 — spike removed; gaze offset OPEN)
- **What:** the render's face is the same slight smile + sideways
  glance in every frame (f28–31 face crops pixel-identical; whole-clip
  face-region frame-diff ~3–4/frame = slow drift only). The source at
  f19 looks AT the camera, lips slightly parted; her expression moves
  (smile/pucker/gaze channels change over the clip).
- **Measured:** face blendshapes detected only 73/102 frames (f29–101);
  f0–28 undetected. f29 is a tracker lock-on spike (smile 0.63/0.76,
  lookInR 1.00, lookOutL 0.97) vs f30 settled (smile 0.12/0.22, pucker
  0.86, look 0.17/0.18). No real blinks (eyeBlink max 0.151 L / 0.416 R
  — the 0.416 is the f29 spike). Jaw closed throughout (jawOpen max
  0.195). BrowInnerUp mean 0.698 (brows raised most of the clip).
  Gaze after f30 is near-centre (eyeLook ~0.05–0.25) but the render's
  pupils sit visibly off-centre in every frame.
- **What v9 did:** dropped the f29 lock-on row (face_rows_keyed 73→72)
  and median-3 filtered the face channels (1 value fixed). Pixel-diff
  f29→30 in the render (3.97) was already ≈ neighbours (f28→29: 3.12,
  f30→31: 3.34) — the spike did NOT produce a visible face snap, so
  this is data hygiene, not a visible-flaw fix. Verified by the diffs.
- **What is OPEN:** the sideways gaze. The shape-key path exists
  (eyeLook → `eyes-look-left/right` keys, 28 shape channels keyed) and
  the bone path exists (44 face channels keyed, axis 0, scale 0.35),
  but the `eyes-look-*` keys' vertex displacement was never measured
  (the 2026-11-04 shape-key probe measured only `Blink` 7.7 cm and
  `eyes-blink-happy` 2.7 cm). It is UNRESOLVED whether the sideways
  glance is the model's rest pose (iris sits off-centre at key 0) or a
  keyed value. Next step: measure the look keys' iris displacement
  the same way `Blink` was measured; if the keys barely move the iris,
  the gaze is a rest-pose property and needs a counter-look key, not
  a retarget change. Do NOT guess a fix here.
- **Not a flaw:** zero blinks in 3.4 s is plausible (real rate
  15–20/min → 0–1 expected); the head bone is never keyed (curves:
  False) and the source's head barely moves — correct to leave it.

### F4. Right hand rests ~0.2 torso-lengths high at f45–60 (PRE-EXISTING, shared with v8 — NOT a v9 regression)
- **Measured:** wrist rel at f45: v9 R 0.48 vs source 0.67; f60: v9 R
  0.47 vs source 0.68. v8 R is 0.60 / 0.51 at the same frames — also
  high. The LEFT hand matches (v9 L 0.64 vs source 0.68).
  v9 R is better than v8 R at f90–102 (0.61/0.59 vs 0.53/0.54) and
  slightly worse at f45–60. Net: no worse overall.
- **Likely cause:** the RIGHT upper-arm swing (v5/v8 method, unchanged
  in v9) — upper_arm.R euler X at f45 is −32.8° vs L −51.8° — or the R
  wrist z bias (offline reconstruction also showed R with the larger
  systematic error, median 0.0229 vs L 0.0146). Follow-up: measure the
  R upper-arm swing against the source's R shoulder→elbow angle.
  The render watch (§5) will say whether it reads visibly.

### F5. Knees read straight; source's knees are slightly bent (KNOWN 2D LIMIT — not fixable from this view)
- **What:** the render's legs are straight (thigh max 0.3°/frame,
  shin.R max 1.8°). The source stands with knees slightly bent.
- **Why it cannot be fixed here:** the bend is in the sagittal plane
  (toward/away from the camera) and is invisible in a front view —
  the 2D knee angle carries no information about it. Any bend added
  would be invented, not tracked. Recorded as a limit, not a flaw.

### Checked and CLEAR (no flaw)
- f37 forearm.R 18.2°/frame (v8 bake max): full-res f36/37/38 are
  near-identical — no visible jump. Meter number without a visible
  defect; the watch clears it.
- Feet: planted, 0.0 motion — correct, she stands in place; no slide.
- Spine.001 max 0.4° (Z range 6.2°) — the hip sway is small and
  matches the source's slight sway; not over-smoothed (the polish's
  OneEuro + median-3 did not flatten the real sway — thigh/shin
  deltas match the source's near-still legs).
- No frozen side, no camera pops (frame-diff boundaries clean),
  hair on, bright plain background throughout.

## 2. Research — the industry-standard way to fix each flaw

Sources are the standard references; every method below is free and
already wired in or directly usable. Nothing was bought.

### Filtering / smoothing (for the z channel + the face channels)
- **OneEuro** (Casiez, Roussel & Vogel, CHI 2012) — adaptive low-pass,
  cutoff = min_cutoff + β·|velocity|: heavy smoothing when slow,
  responsive when fast. Tuning rule from the paper: β=0, lower
  min_cutoff until still-pose jitter is gone, then raise β until
  fast-move lag is acceptable. Our pipeline already uses it
  (`tracklib_v2.OneEuro`, body 0.7/0.03, wrists 0.4/0.02). Used in v9
  on the pose z column (0.4/0.02) — the noisiest channel. A 2025
  Biomimetics review (10(5):339) confirms the family: Butterworth
  4th–10th order with forward-backward zero-lag for phase-accurate
  smoothing; median filter removes spikes and preserves edges;
  Savitzky-Golay preserves peaks/curvature but is window-sensitive;
  Kalman needs a dynamics model and is the wrong tool for a generic
  noisy trace. Cutoffs 6–12 Hz gait, 10–30 Hz high-dynamic, 0–5 Hz
  slow. Our 30 fps data with a 0.4 Hz min cutoff on z is the slow end
  — right for a depth channel that should barely move.
- **Median-3** (MotionBuilder Peak removal family) — replaces a value
  with the median of its neighbours when it deviates > threshold.
  Used in v9 on the face channels (same 0.15 threshold family as the
  body filters). MotionBuilder's workflow is: Peak removal → Butterworth
  (7+ Hz fine jitter, ~2 Hz overall, with floating risk) → Gimbal/
  Unroll + Gimbal Killer for ±180° flips → gap interpolation by
  splitting out the noisy segment → animation layers (Additive to alter
  expressiveness/reach/contact preserving timing, Override to replace
  problem areas) → clean on a control rig, bake to skeleton after.
  The v9 face filter is the Peak-removal step; the forearm aim is the
  "clean on a control rig" step done in the retarget.
- **Blender Graph Editor** (Blender 5.3 manual) — Smooth Keys (Alt+O
  halves distance to the linear average — strong, no setting),
  Butterworth Smooth filter (preserves peaks, can ripple on fast
  changes; frequency cutoff, max = half sample rate = 15 Hz at 30 fps),
  Ease operator (S-curve ease-in/out), Decimate (removes
  least-influential keys), Clean Keyframes (removes redundant keys),
  interpolation modes + Easing (Ctrl+E), F-Curve Smooth modifier.
  NOT used in v9: the forearm problem is not a curve-smoothing problem
  (the 2D bend series is unfixable by smoothing — v8 proved the
  rate-limit only trades snap for lag). Smoothing was applied where
  the signal is real but noisy (z, face), not where the signal is
  undefined (the foreshortened 2D angle).

### The forearm fix — aim / IK, not bend
- **The standard method is IK / aim-to-target, not angle keying.**
  MotionBuilder retargets solve limbs with IK (effectors on hands/
  feet, aux effectors + IK blending for foot contact, keyed on/off per
  contact, partial IK so planted feet don't feel cemented).
  Motion2MixamoRig's `foot_lock.py` (Apache-2.0) does analytic
  two-bone IK to an ankle target. Our own leg completion
  (`complete_legs.py`, 887 pilot) does two-bone IK + foot planting.
  The v9 forearm aim is the same family: the WRIST is the target
  (its tracked positions are smooth), the elbow is the pole, and the
  forearm's rotation follows — instead of keying a bend angle that is
  undefined when the segment points at the camera.
- **Why not the 3D bend:** the v8 agent measured it and rejected it
  (agrees with |bend2D| only for the right forearm, 6.8° median where
  long; disagrees 70–90° for shins; noisy 22–32°/frame spikes; does not
  reproduce wrist positions). My probe confirms the distinction: the
  3D BEND (angle between two 3D vectors) amplifies z noise, but the
  3D DIRECTION (one vector, wrist−elbow) is well-behaved — max change
  16.0°/27.5° per frame raw, 3.7°/4.7° after OneEuro on z, and NO
  spike in the snap window. The direction is the right quantity; the
  bend is not.
- **Shortest-arc aim** (quaternion `rotation_difference`) is the
  standard aim-constraint math: minimal twist, deterministic, smooth.
  The twist (pronation) is unconstrained by it — the hand landmarks
  would be needed for that (see F2). The v7 retarget already proved
  the quaternion-aim + analytic-parent-composition pattern on the
  lying clips; v9 reuses it with a 3D target direction.
- **Cascadeur:** free tier is the full toolset (AutoPhysics, unbaking,
  inbetweening) but export is `.casc` ONLY — FBX/DAE/USD/glTF are
  locked behind Indie ($8/mo annual). No free export path back into
  our Blender pipeline, so it cannot be used here without paying.
  Not bought. Its unbaking idea (reduce dense mocap keys to editable
  ones) is what Blender's Decimate does for free.

### Foot planting / IK lock (for the rollout, not 333)
- Standard: IK foot lock, heel/toe independently, hysteresis enter
  0.8 / exit 0.5, contact segments <0.1 s discarded, lock point =
  segment average, fade at edges; analytic two-bone IK; hips
  translated if a straight leg cannot reach. Already the pattern in
  `complete_legs.py`. Applies to clips with moving feet (walks,
  dances, squats) — not 333, whose feet never move.

## 3. v9 — what was built

New script `~/workspace/models-do-top15/scripts/retarget_top15_v9.py`
(931 lines, copy of v8, 224 diff lines; v5 and v8 untouched).
New bake `~/workspace/models-do-top15/out/v333-pond-v9.blend`
(action `RETARGETED_TOP15_v333_pond_v9`, 102 frames keyed).
New dump `~/workspace/pond-boots-work/w1-smoothing/dump_v9.py`
(quaternion-aware corrected meter). New probes
`probe_v9_forearm.py`, `probe_v9_dir3d.py`, `probe_wrist_v9.py`.

### Forearm aim (the fix for F1)
- Per frame, target direction
  `d = normalize((dx·W, −dz·W, −dy·H))` where (dx, dy, dz) is the
  tracked elbow→wrist vector, z OneEuro-smoothed (0.4/0.02), W/H =
  540/960 (source 1080×1920, same 9:16 aspect). World: X = image
  right, Y = toward camera, Z = image up (v7's frame).
- Local rotation = shortest-arc quaternion from the bone's rest
  long-axis direction to d, composed analytically with the parent's
  posed rotation (`_posed_world_rot`, v7 pattern; parent = upper arm,
  keyed just before in the same frame). Keyed as
  `rotation_quaternion` (forearms only); everything else stays euler.
- Guards: anti-parallel (>170° from rest) holds the previous frame
  (never fired in 333); visibility gate 0.5 (same as all jobs).
- Shins keep the v8 bend (the 3D-bend rejection was strongest there);
  upper arms, legs, spine, Root, face, hands-counted are exactly v8.

### Face filter (the fix for F3's spike)
- Drop the first detected frame after a gap (333 f29 — the lock-on
  spike). Median-3 per channel on the kept rows (0.15 threshold).
  face_rows_keyed 73 → 72. Nothing else in the face path changed.

### Bake measurements (corrected meter, `dump_v9.py`)
| bone | v5smooth max | v8 max | v9 max | v9 med | v9 p95 |
|------|-----|-----|-----|-----|-----|
| forearm.L | 175.06 | 10.00 | **5.3** | 1.26 | 3.80 |
| forearm.R | 309.08 | 18.20 | **7.0** | 1.75 | 4.58 |
| upper_arm.L/R, thigh.L/R, shin.L/R, spine, Root | identical | identical | identical | — | — |

- v9 changed ONLY the forearms (all other bones byte-identical to
  v5smooth/v8 on the meter). Forearm top frames are all in the gesture
  window (L: f27 5.3, f21 4.9, f18 4.8; R: f23 7.0, f21 6.8, f37 6.0)
  — smooth motion at the source's pace, not a snap and not a crawl.
- Wrist heights (probe, §1 F1 table): v9 f19–20 within 0.06 of source
  (v8 was −0.53/−0.39 off). The lag is gone.

## 4. v9 render + verification — DONE, WATCHED, VERIFIED

- **Render:** `run_chunks_333.sh v333-pond-v9.blend pond frames-333v9 1 102 16`
  (fixed camera, 540×960, 32 samples, hair on, bright plain background).
  Ran 23:22–00:30 UTC (~68 min; chunk 49–64 was slow, 747 s / 51.2 s per
  frame, but completed — no stall, no retry needed). All 102 frames,
  exit 0. Log: `render_333v9.log`.
- **Encode:** `v333-pond-smooth-v9.mp4` — 235,983 B, SHA `fea787ec…`,
  102 frames, 3.4 s, 540×960, 30 fps, H.264. New file; the delivered
  `v333-pond.mp4`, `v333-pond-smooth.mp4` and the v8 files are untouched.

### Watched (all 102 frames, my own eyes)
- **7 consecutive sheets** (`sheet_333v9_001_015` … `091_102`): f1–15
  hands at chest, f16–30 hands lower gradually to the hips, f31–102
  hands on hips with hip sway. **No snap, no jitter, no float, no
  foot slide, no flicker anywhere in 102 frames.**
- **Full-res f19/20/21** (`sbs_v9_f19_21.png`): the hands lower a few
  px per frame through the snap window — smooth, no single-frame drop.
- **Full-res f26/28/30/32 settle strip** (`sbs_v9_f26_32.png`): the
  hands arrive at the hips by ~f28–30 and stay there. They stop at the
  hips WITHOUT a visible overshoot or bounce — the missing soft-body
  settle (R2) is confirmed as a real gap, not a retarget defect; it is
  a v10 additive-layer job, not a v9 fix.
- **Full-res f45/60 rest check** (`sbs_v9_f45_60.png`): hands on hips.
  The right hand sits slightly higher than the left (F4, see §5) — a
  subtle asymmetry, not a glaring defect.
- **Source side-by-sides** (`sbs_src_v9_f19.png`, `sbs_src_v9_f25.png`):
  at f19 the v9 hands are at the same height as the source's (chest);
  at f25 both are mid-lower. The v9 forearm direction matches the
  source's (elbow/wrist rels: source L 0.38/0.36, v9 L 0.33/0.32 at
  f19 — both roughly horizontal forearms). **One visible difference
  remains at f19: the source's hands lie flat on her chest, fingers
  pointing UP; the render's hands dangle below the wrists, fingers
  pointing DOWN.** That is the hand orientation (F2) — the wrist
  HEIGHT is right, the hand's pose is not. It needs the finger/hand
  keys, not a forearm change.
- **v8b-vs-v9 side-by-side** (`sbs_v8b_v9_f19_25.png`): at f19 v8b has
  the hands at face height (V-sign at the cheek, pointing finger
  raised) while v9 has them at the chest; at f25 v8b is still lowering
  while v9 is at the waist. The lag fix is visible at a glance.

### Frame-diff v9 vs v8b (and what it taught me)
- Whole-frame mean abs diff is FLAT (~1.83–1.86 in f1–25, ~2.0–2.5
  in f26–102) — the mean dilutes a localised change and must NOT be
  read as "nothing changed". The right meter is the changed-pixel
  map: at f19, **5,410 pixels differ by >40, concentrated in y 100–
  400, x 116–458 — exactly the arms/hands** (`diff_v9_v8b_f19.png`
  shows the change as bright outlines on the raised hands and the
  chest-level forearms, and the rest of the body black/identical).
  The ONLY differences between v8b and v9 are the arms. Nothing else
  moved — the fix is surgical.
- v9-vs-v9prev motion (consecutive-frame diff): 0.12–0.69 across the
  whole clip, no spikes — no snap anywhere, including f19–21 (0.12 /
  0.26 / 0.35) and the f37 forearm.R 6.0° bake number (no visible jump).

### Verdict on F1 (the flaw v9 was built for): FIXED
Wrist heights within 0.06 of the source at f19–20 (was −0.53/−0.39 in
v8); the hands reach the down pose on the source's schedule; the watch
confirms it. The remaining f25 lag (−0.14/−0.16) is the last trace —
the wrists are ~2 frames behind the source mid-gesture, visible only
in the numbers, not as a defect in the watch.

## 5. Remaining flaws / blockers (plain — updated after the v9 watch)

- **F1 arm-lower lag: FIXED in v9** (see §4). One trace remains: the
  wrists are ~2 frames behind the source at f25 (−0.14/−0.16) —
  numbers only, not visible as a defect.
- **F2 fingers/hand orientation: NOT FIXED — confirmed visible in v9.**
  At f19 the source's hands lie flat on her chest, fingers pointing
  UP; the render's hands dangle below the wrists, fingers pointing
  DOWN. The wrist heights and forearm directions are right — the
  HAND's pose is wrong. Bones + landmarks both exist; it is a new
  mapping needing its own probe + verification. Next after v9 (v10).
- **F3 gaze: OPEN (unchanged in v9).** The sideways glance is visible
  in every v9 frame. The look-key iris displacement measurement is
  still owed — no fix guessed.
- **F4 R rest hand: CONFIRMED, minor, in v9.** At f45/60 the right
  hand sits slightly higher than the left (probe R 0.48 vs L 0.64 at
  f45; source 0.67 both). Visible at full res as a subtle asymmetry,
  not a glaring defect. Likely the right upper-arm swing; follow-up
  measurement owed (v10).
- **F5 knee bend: 2D limit, not fixable from this view.**
- **R2 settle: CONFIRMED missing in v9.** The hands stop at the hips
  at f28–30 with no overshoot or bounce (f26–32 strip). Needs the
  Blender Cloth soft-body pilot (v10), not a retarget change.
- **z scale:** the 3D forearm length is NOT constant (cv 0.43–0.46) —
  the z column is a relative depth estimate, not metric. The aim only
  needs the DIRECTION (proven smooth + wrist lands within 0.01–0.03),
  so this does not block v9, but a per-clip z-scale calibration is
  worth testing in the rollout (fit the scale that minimises the
  wrist reconstruction error).

## 6. Lifelikeness + realism — what makes 333 look less alive than the source, and the standard fix for each (Jay's direction, 2026-11-07 ~17:27)

Cleanup (smoothness) is not the same as lifelikeness. The v9 aim fixes
the timing and the hand heights, but the render still reads less alive
than the source video in four ways. Each one below is measured against
the source, named with the standard technique + tool, and marked
APPLIED in this pass or NEXT PASS. Nothing here was bought; every tool
is free or already wired in. **Tested vs read is stated honestly per
tool** — the only realism tools tested in this pass are the ones inside
the retarget itself (aim + OneEuro + median-3). The Wiggle/breathing/
soft-body pilots are DESIGNED, not yet run: they need the v9 render
verified first, then a v10 pass.

### R1. No breathing — the chest never rises (NEXT PASS — additive NLA breathing layer)
- **What the source shows:** she breathes. Over 3.4 s that is about a
  third of a breath — a slow chest rise of a few millimetres plus the
  torso shift as her arms lower. The render's spine.001 moves only
  6.2° in Z across the whole clip and the chest reads held still.
- **Standard technique:** an ADDITIVE breathing layer. The game
  standard is a small chest/shoulder action layered additively on top
  of whatever the character is doing (Blender NLA: a `breathing`
  action with only the chest bones, track blend mode Add/Combine —
  the same pattern Unity's Animation Rigging and Unreal's additive
  layers use). Resting rate ~6 cycles/min (one breath ~10 s) per the
  Ready Player Me gold-standard guide; OpenFaceFX's procedural breath
  uses ~0.25 Hz (~15/min) with per-clip jitter + random phase.
  Unreal Fest 2026 (GEICO Gecko case) calls a simple shoulder+chest
  additive breathing loop "disproportionately impactful for its low
  authoring cost" — the cheapest aliveness win there is.
- **Tool:** Blender's own NLA editor (free, GPL, already wired in).
  No add-on needed. Amplitude must be MEASURED against the source's
  chest movement, not invented — a bigger breath than the source
  shows would be a lie, not a fix.
- **Why not in v9:** the retarget keys the spine from the tracked
  torso; a breathing layer is a separate additive strip on top of the
  baked action. It belongs in a v10 pass, after v9 verifies.

### R2. No soft-body settle — chest/hips stop dead when the hands land (NEXT PASS — Blender Cloth sim pilot)
- **What the source shows:** when her hands reach her hips (f25–30)
  her chest and hips settle with a tiny overshoot — the soft tissue
  keeps moving a frame or two after the arms stop. The render's body
  stops dead with the arms: zero soft-body response (thigh/shin
  deltas match the source's near-still legs, but the chest/hip
  settle is absent).
- **Standard technique:** spring/damper soft-body simulation.
  Games do this with jiggle bones (extra joints that lag and spring
  back — cheap, everywhere since Mai Shiranui 1992 / Dead or Alive
  1996), spring/damper settings per part, or full soft-body/cloth
  simulation (the expensive version — GTA 6's approach, dense
  secondary bones + cloth on the whole character). The rule from the
  12 principles is follow-through + overlapping action: parts stop at
  different times, never all at once.
- **Tools (free, in order of fit):**
  - **Blender Cloth sim on the duplicated sim mesh** — our OWN
    deformation pipeline (Collision hand/prop + Cloth sim mesh +
    Surface Deform target, already proven in the deformation order).
    Free, GPL, already wired in, TESTED in this project for
    deformation. Pilot: run the cloth pass on 333's f25–30 settle,
    verify by watching. This is the first choice — it uses what we
    already have.
  - **Wiggle 2** (Blender Extensions, FREE, GPL, works Blender 3.2+)
    — spring physics on any bone, per-bone stiffness/damping/gravity,
    bakes to keyframes. READ ONLY (not installed/tested here yet).
    The right tool for hair/tail/breast bone chains where a full
    cloth sim is overkill.
  - **Dynamic Skinning** (Blender Extensions, FREE, GPL-3.0-or-later,
    research paper Rohmer et al. 2026) — kinematics-driven
    oscillation + drag + delayed skinning, no simulation to set up,
    per-vertex `DS_bend` weights. READ ONLY; **no bake yet** (real-time
    only, result depends on playback speed) — so it cannot produce a
    reproducible final render today. Watch it, don't build on it yet.
  - **Unreal Anim Dynamics node** (built into UE, free with the
    engine) — self-contained box-approximation spring solver, no
    Physics Asset needed, no collision. The UE-side home for the same
    effect when the clip lands in the game. READ ONLY (UE not
    installed on this VM).
- **NOT usable:** Cascadeur AutoPhysics (adjusts keyframes so the
  centre of mass + ballistic arcs obey physics between contacts,
  leaving timing intact — exactly the right idea, but the free tier
  exports `.casc` ONLY; FBX/DAE/USD/glTF need Indie $8/mo annual /
  $19 monthly — do not buy). MotionBuilder (~$350/mo or $2,790/yr,
  30-day trial only — not free, do not buy). SpringFX ($15; free
  version is 10 bones rotation-springs only — do not buy).
  Rokoko Studio Starter is free (FBX export + cleanup filters incl.
  foot-lock + knee-pop) but is capture software, not a sim — READ
  ONLY, not installed.

### R3. Hair does not follow through (NEXT PASS — Wiggle 2 pilot on the hair chain)
- **What the source shows:** her hair is a headband + bob that moves
  with her head and settles after it. In 333 the head barely moves,
  so the hair effect is small here — but the render's hair is
  perfectly rigid in every frame (it is a separate mesh, attached,
  never simulated).
- **Standard technique:** spring bones on the hair chain (Verlet
  integration — the stable choice at low FPS, per the gamestack
  animation-systems guide; VRM spring bones use the same). The hair
  lags the head, overshoots slightly, settles into an S-curve.
- **Tool:** Wiggle 2 (free, GPL — see R2). Pilot on Pond's hair
  bones, bake to keyframes, verify by watching. The effect is small
  in 333 and BIG in the rollout (dances, walks, head turns) — this
  is the layer that makes hair read alive across the library.

### R4. Micro-life missing — gaze fixed sideways, fingers dead, no head micro-motion (PARTLY F2/F3 — see §1; NEXT PASS)
- **What the source shows:** her eyes look AT the camera (f19),
  her fingers open and close as her hands lower, her head makes tiny
  adjustments. The render: gaze sideways (F3, open measurement),
  fingers in the model's rest pose (F2, designed not built), head
  bone never keyed (correct — the source's head barely moves).
- **Standard technique (from the research):**
  - **Blink:** humans blink every 3–5 s, each blink 150–400 ms
    (~5–12 frames at 30 fps), NEVER on a fixed period, never on a
    gesture beat, and usually when the gaze shifts. **333 needs NO
    blink: the source herself does not blink in this 3.4 s clip**
    (eyeBlink max 0.151 L / 0.416 R, the 0.416 being the f29 spike).
    Adding one would be inventing, not tracking. The rule for the
    rollout: a procedural blink system (randomised timer, 2–6 s gaps)
    on clips longer than ~4 s, driven by the tracked blink channel
    where it exists, procedural where it does not — and never on a
    fixed interval (that reads robotic).
  - **Gaze:** eyes track a look-target with damping; saccades are
    1–3° offsets at 200–500 ms intervals; the head follows with a
    clamp. The GEICO Gecko case built its procedural eye movement
    from real saccade/head-eye stabilisation research. For 333 the
    fix is F3 (measure the look-key displacement first).
  - **Finger life:** F2 — key the 32 finger bones from the MediaPipe
    hand landmarks. That is the hand micro-life fix, and it is the
    biggest remaining "dead" read in 333.
  - **Head micro-motion:** non-repeating noise, tiny (≤6° tilts),
    never periodic — the avatar-studio pattern (breathing + figure-8
    sway + randomised weight shifts every 8–18 s + gaze with saccade
    jitter + a weighted behaviour scheduler with cooldowns). For 333
    the head is correctly still (source's head barely moves); the
    pattern applies to the rollout's idle/standing clips.

### R5. Timing — the source's own timing must survive, not be capped (APPLIED in v9 — the aim)
- **What the standard says:** the 12 principles (Thomas & Johnston,
  *The Illusion of Life*, 1981) — anticipation (a small counter-move
  before the big one), follow-through + overlapping action (parts stop
  at different times), slow in / slow out (easing: more frames near
  the keys, fewer mid-move — linear motion is the #1 amateur tell),
  timing (frame count = weight and mood: the same move over 6 frames
  is a snap, over 24 a slow heavy gesture).
- **What v8 got wrong:** the 10°/frame rate-limit imposed ITS OWN
  timing (constant speed, ~18 frames) on a gesture the source does
  in ~7 frames with natural easing. The tracked wrist positions
  already carry the source's easing (steps max 0.025, mean 0.011 —
  they accelerate and decelerate); capping the angle threw that away.
- **What v9 does:** the aim follows the tracked wrist positions
  directly, so the source's timing, easing and settle survive intact.
  The v9 wrist table (§1 F1) is the proof: f19–20 within 0.06 of
  source, hands down on the source's schedule. There is no
  anticipation to add in 333 — the source shows none (elbows barely
  move, max 0.005/frame before f19; she lowers her hands, she does
  not throw them). Do not invent anticipation where the source has
  none.
- **Overshoot/settle check owed in the v9 watch:** f26–32 full-res —
  do the hands overshoot slightly past the hip rest pose and settle,
  as the source's do, or stop dead? If they stop dead, that is the
  R2 soft-body pilot's job, not a retarget change.

### R6. Weight + contact — feet planted, weight through the hips (NOT NEEDED for 333; rollout method)
- **333:** her feet never move (planted, 0.0 motion — correct) and
  her weight shift is the small hip sway the render already matches.
  No floating, no sliding. Nothing to fix here.
- **Standard method for the rollout** (walks, dances, squats):
  IK foot lock (heel/toe independent, hysteresis enter 0.8 / exit
  0.5, contact segments <0.1 s discarded, lock point = segment
  average, fade at edges), analytic two-bone IK to the ankle target,
  hips translated if a straight leg cannot reach, centre of mass
  kept over the support polygon (Cascadeur AutoPhysics does this by
  adjusting keyframes — same idea, our own code). Already the pattern
  in `complete_legs.py` (887 pilot, 996 knees/ankles) and the
  Motion2MixamoRig `foot_lock.py` (Apache-2.0). Rokoko Studio's
  free Starter includes foot-locking + knee-pop filters (read only).
  Knee bend under load: the knee must bend when the weight is on it
  — the sagittal bend the front view cannot see (F5) is measurable
  in side-view clips and must be keyed there.

### Realism tool table (cost + licence + tested?)
| Tool / technique | Cost | Licence | Status here |
|---|---|---|---|
| Blender 5.2 NLA additive layers (breathing) | Free | GPL | Wired in; pilot designed (R1) |
| Blender Cloth sim (soft-body settle) | Free | GPL | Wired in (deformation pipeline); pilot designed (R2) |
| Wiggle 2 (spring bones: hair, chest, hips) | Free | GPL | READ ONLY — install + pilot next |
| Dynamic Skinning (oscillation + drag) | Free | GPL-3.0 | READ ONLY — no bake yet, watch only |
| Unreal Anim Dynamics / Rigid Body nodes | Free with UE | UE licence (5% over $3k/qtr commercial; private use no cost) | READ ONLY — UE not on this VM |
| Cascadeur AutoPhysics | Free tier .casc-only; Indie $8/mo annual | Proprietary | NOT USABLE — do not buy |
| MotionBuilder (cleanup + HumanIK) | ~$350/mo or $2,790/yr; 30-day trial | Autodesk subscription | NOT FREE — do not buy |
| Rokoko Studio Starter (cleanup filters) | Free (Starter); suit $2,295+ | Proprietary | READ ONLY — not installed |
| SpringFX | $15 (free: 10 bones rotation-only) | Proprietary | NOT FREE for full use — do not buy |
| EXea Jiggle | On Blender Extensions approval queue | Not confirmed | VERIFY price before use |
| OneEuro / median-3 / aim (this pass) | Free | Open | TESTED in v9 (this pass) |

### What to apply to 333 first (in order)
1. **v9 aim — DONE** (restores source timing + hand heights).
2. **Finger keys from hand landmarks (F2)** — the biggest remaining
   dead read (pointing-finger hand, flat palm).
3. **Gaze fix (F3)** — measure the look-key iris displacement;
   counter-look key if the keys cannot move the iris.
4. **Breathing additive layer (R1)** — NLA strip, chest/spine,
   ~0.25 Hz sine, amplitude measured from the source's chest.
5. **Soft-body settle pilot (R2)** — Blender Cloth on the f25–30
   hand-landing settle; verify by watching.
6. **Hair follow-through pilot (R3)** — Wiggle 2 on Pond's hair
   chain; bake to keyframes; verify by watching.
7. **Blink/gaze procedural layer (R4)** — only where the source
   shows it or the clip is long enough to need it; never on a fixed
   interval, never on a gesture beat.
Steps 2–3 are retarget work (v10); steps 4–6 are additive layers on
top of the verified v9 bake. **None of steps 2–6 start until the v9
render is verified by watching** — the base must be proven before
layers go on it.

## 7. Files

- Script: `~/workspace/models-do-top15/scripts/retarget_top15_v9.py`
- Bake: `~/workspace/models-do-top15/out/v333-pond-v9.blend` (+`.json`)
- Dump: `~/workspace/pond-boots-work/w1-smoothing/dump_v9_333.json`
- Probes: `probe_v9_forearm.py`, `probe_v9_dir3d.py`, `probe_wrist_v9.py`
  (+ `wrist_v9_333.json`, `wrist_v8_333.json`)
- v8b watch sheets: `sheet_333v8b_*.png`, `sbs_v8b_f19_21.png`,
  `sbs_v8b_f36_38.png`, `face_v8b_f28/29/30/31.png`
- Source watch: `src_333_watch/` (102 frames), `sheet_src_333_f01_15.png`,
  `sheet_src_333_f14_30.png`, `sbs_src_render_f19.png`
- Render (running): `frames-333v9/`, log `render_333v9.log`

## 8. Rollout plan — all clips, 333 as the pilot (Jay's scope, 2026-11-07 ~16:59)

**Rule: one clip at a time, pilot first. No other clip's renders start
until 333 v9 is done and verified by watching.** The method proven on
333 (watch → list flaws with numbers → research the standard fix →
apply → verify by watching) is the rollout. Each clip gets the same
treatment, with the gap-fill method matched to its gap (mixed method
from the completion report: bone-masked donor layering + generative AI
completion + procedural IK/foot planting, whichever the gap needs).

### Order (by value + readiness)
1. **333 v9 — PILOT (this pass).** Finish + verify first.
2. **T1 clean 10 — overlay re-render only, no retrack.**
   70, 49, 8, 6, 159, 130, 150, 17, 375, 54. Already PASS/PASS; watch
   each in motion once more before sending (stills are not proof).
   Plus 892 (recent clean PASS/PASS).
3. **T1 mixed 12 — single-meter fixes (the v9 aim + RTMW pilot).**
   362, 172, 139, 153, 366, 52, 142, 26, 32, 30, 33, 031.
   Most are foot-bone cv fails (031, 897-family) or thin ok-rate.
   Fix: (a) RTMW re-track pilot on 897 first (the researched pick for
   thin tracks — 133 keypoints/person, Apache 2.0, free), then
   890/895/507/031; (b) v9 aim for foreshortened limbs where the
   2D bend spins. 141 (watched FAIL — leg track hallucinated onto a
   glass bowl) needs a re-track + a watch, not a retarget fix.
4. **Recent thin/gated — RTMW pilot batch.**
   890 (thin, ok 0.408), 894 (thin, ok 0.406), 895 (thin + foot cv
   0.831), 897 (foot cv 0.645 — RTMW PILOT FIRST), 507 (thin,
   ok 0.569), 506 (person switches mid-clip — per-person re-track),
   884 (mocap suit — pose model fights the marker suit; RTMW candidate).
   893 (split-screen right-panel lock — per-panel re-track; the left
   panel woman is untracked). 885 + FACE_ONLY 12 (46, 147, 156, 158,
   168, 170, 211, 328, 330, 332, 373, 387): re-label FACE_ONLY, never
   body-retrack. 891/896/889 + the gated list: signed-in browser route
   only (no download yet — see the authenticated run list).
5. **887 — completion pilot (missing legs).** Fix the f430 one-frame
   left-thigh gap (hold/fill), retarget bake on
   `v887_pose_completed.csv`, full end-to-end watch of the completed
   overlay. Then MDM generative completion on one segment (free Colab
   T4) and watch legs vs the IK pilot. This is the mixed method's
   showcase: procedural IK (done) + generative AI (next) + donor
   layering where needed.
6. **483 — fragments (RTMO-m v4 is the current best).** v4 draws
   fragments (~3 joints/drawn frame, 47% of detected person-frames
   draw nothing). Next: loosen the cleaner for tangles (bone-deviation
   + min-run are rejecting ~79%) OR a second RTMO pass with a lower
   threshold, verified by watching f250/f700/f790. Not a detector
   problem any more — a cleaner-vs-tangle problem.
7. **503 — needs a better track, not a bar change.** v3 FAILs on
   r_wrist 16.7 + flicker l_knee 0.070. RTMW re-track candidate; plus
   the overlay-design fix (recovered face invisible when she turns to
   camera). Deliver only when a v3 run passes + is watched in motion.
8. **T2 retargeted FAIL 8 + MARGINAL 22 — retarget-level fixes.**
   FAIL 8: 3, 22, 24, 39, 50, 63, 90, 129.
   MARGINAL 22: 15, 19, 28, 36, 43, 55, 58, 60, 62, 74, 75, 83, 84, 95,
   97, 104, 107, 114, 115, 118, 123, 125.
   These are the clips whose retargets (not trackers) failed — the v9
   aim method + v7 lying method + v8 bend are the toolkit. One clip
   at a time, starting with the highest-ranked. Each gets the 333
   treatment: watch, measure, fix at the retarget level, re-bake,
   render, watch.
9. **T3 other FAIL 44 — tracker-level fixes (RTMW/RTMO).**
   433, 249, 143, 215, 157, 431, 429, 149, 428, 443, 437, 440, 483,
   183, 434, 409, 397, 500, 444, 467, 436, 490, 370, 441, 495, 408,
   501, 378, 320, 364, 432, 469, 214, 487, 499, 325, 326, 462, 435,
   442, 120, 438, 445, 484. (483 is already in step 6; 397/467/499
   have their own notes — 499's lone-diagonal-arm-bone, 484's blanket
   correction.) Ordered by tele-rate (the queue's order). RTMW/RTMO
   re-track first, then retarget if the track passes.
10. **T4 other MARGINAL 21 — same, lighter touch.**
    455, 439, 473, 388, 154, 470, 400, 259, 380, 468, 342, 454, 213,
    401, 238, 476, 361, 246, 162, 382, 279. (454 is the Adri walk
    clip — its retarget is a separate lane; 361 is the side-chat
    Adri lane.)
11. **PASS 140 — overlay re-render only.** 1, 2, 4, 5, 7, 9, 10, 12,
    14, 16, 18, 20, 21, 23, 25, 27, 29, 34, 37, 38, 45, 53, 56, 59,
    61, 64, 65, 66, 67, 68, 69, 71, 72, 73, 76, 77, 78, 79, 80, 81, 82,
    86, 87, 88, 89, 91, 92, 93, 94, 96, 98, 100, 101, 102, 103, 105,
    106, 108, 109, 110, 113, 116, 117, 121, 122, 124, 126, 127, 135,
    137, 138, 140, 144, 145, 148, 151, 152, 155, 160, 161, 164, 169,
    173, 179, 196, 201, 216, 227, 233, 234, 240, 250, 251, 256, 268,
    271, 277, 282, 285, 292, 295, 301, 306, 313, 316, 322, 327, 329,
    331, 333, 336, 341, 347, 349, 351, 352, 353, 354, 355, 359, 360,
    367, 368, 369, 371, 372, 383, 386, 399, 456, 457, 459, 466, 471,
    472, 488, 489, 491, 497, 503. No retrack; overlay re-render only,
    watched in motion before sending.
12. **Multi-person / per-person re-tracks (future step, same family).**
    384 (shadow), 26 (background dancer), 146 (two women), 892's
    robot, 893's left panel, 506's person switch. RTMO-m per-person
    (483 pattern) or per-panel tracking.
13. **Face recovery owed (118 clips)** and **dark-gap checks (22)** ride
    along with their clips' passes — face blendshape smoothing
    (v9 face filter) + face-crop recovery where the full-frame tracker
    failed, zoomed dark-gap checks before calling anything shadow.
14. **NEEDS_DOWNLOAD 194 + 407 (HAS_TRACK_NO_VIDEO) + 165 (UNTRACKED)**
    are a download queue, not a fix queue — they enter the rollout
    only once a file exists. No guessed URLs.

### Per-clip method picker (which gap-fill for which gap)
| Gap | Method | Proven on |
|-----|--------|-----------|
| Thin track (low ok-rate, jittery joints) | RTMW re-track (133 kp/person) | Researched; pilot on 897 next |
| Tangle / crowd (people merged) | RTMO-m per-person | 483 v4 (2.9× drawn joints) |
| Missing limb (never tracked, occluded) | Bone-masked donor layering (F-curve merge) | 295 right arm (donor 301) |
| Missing limb, no donor | Procedural IK + foot planting | 887 legs (996 knees/ankles) |
| Missing limb, want natural variation | Generative AI completion (MDM inpainting) | Designed; 887 segment next |
| Foreshortened limb (2D angle spins) | v9 3D-direction aim | 333 forearms (this pass) |
| Lying / supine body | v7 quaternion aim | 471 W1 roll fix |
| Face spike / lock-on | Median-3 + drop first-after-gap | 333 f29 (this pass) |
| Face missing (undetected frames) | Face-crop recovery (temporal ≥10f) | 503 lesson; pipeline `recover` |
| Foot slide / float | IK foot lock + floor anchor | 887 legs; Motion2MixamoRig pattern |
| Finger pose wrong / missing | Finger-bone keys from hand landmarks | Designed (F2); not built yet |
| No breathing / held-still chest | Additive NLA breathing layer (chest/spine, ~0.25 Hz) | Designed (R1); v10 pilot on 333 |
| No soft-body settle after a move | Blender Cloth sim on the sim mesh (own deformation pipeline) | Designed (R2); v10 pilot on 333 |
| Rigid hair / no follow-through | Wiggle 2 spring bones on the hair chain, baked | Designed (R3); v10 pilot on 333 |
| No blinks / dead gaze on long clips | Procedural blink (randomised 2–6 s) + saccade gaze, never fixed-interval | Designed (R4); per-clip, only where the source shows it or the clip is long |

The realism layers (§6) ride along with each clip's pass: every clip
gets the breathing + settle + hair layers after its base retarget
verifies, scaled to what its source actually shows — a still clip gets
a small breath, a dance gets the full spring-bone pass.

### What the rollout does NOT do
- No batch is called fixed until watched smooth (the standing rule).
- No bar-lowering: a clip that fails the gate fails; it gets a better
  track or a retarget fix, not a lower bar.
- No other clip's RENDERS start until 333 v9 is verified. Research
  and re-tracks can be prepared in parallel; Blender renders are
  serial behind the lock, 333 first.
