# Pond elbow fix + belly jiggle — verification (2026-11-11)

**Output blend:** `models-do-top15/out/v471-pond-v10-life-elbow.blend`
(26,757,756 B, SHA-256 `dcac63a6132f49a7665df68708ac010e50730dd4ba33c627f81a8d04dc562489`)
**Base:** `v471-pond-v10-life.blend` — untouched (SHA `f03d7074…` re-verified after
every step). **Active action is now `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_elbow`**
(a copy of the v7 action with the arm correction baked in — see §1 for why it is
a copy, not a strip). The original v7 action is preserved in the file
(371 fcurves, fake user set so it survives saves). W1 window f1868–2103, 236 frames.

**Verdict in one line:** the elbow is on the correct side on **all 236 frames,
both arms**, the bend now tracks the source, and the belly jiggles **2.996 mm**
— but the L elbow sits at the low end of the target band and its forearm
leaves the image plane on 81 frames (§1.3, watch item for the re-render).
Pelvic gates, life layers, and integrity all re-measured PASS. The floor
float is a retarget artifact with a known fix (§6) — not fixed in this step,
diagnostic only, as briefed. **Nothing here is proven until the combined
re-render is watched in motion.**

Numbers: `verify_elbow_belly_report.json` (same folder). Scripts:
`build_pond_elbow_belly.py` (correction builder, re-runnable),
`fix_pond_elbow_belly_v2.py` (bake-into-action + slider fix),
`restore_v7_action.py` (v7 datablock restore),
`verify_elbow_belly.py` (this verification).

---

## 1. Elbow — FIXED (correct side, all 236 frames), with two residuals to watch

### 1.1 Root cause (measured, not assumed)

Two separate defects, both in the arm layer (not the torso, not a guard):

- **The v10 pole twist cannot fix the elbow, structurally.** In
  `retarget_top15_v10.py` (~lines 1405–1435) the twist is applied only to the
  forearm bone, about the elbow→wrist direction — the forearm's *own* long
  axis. Rotating a bone about its own long axis moves neither its head (the
  elbow) nor its tail (the wrist); it only rolls the forearm. The FOOT-GROUND
  doc §1.4 prescribes a twist about the **shoulder→wrist** axis; the code
  uses the elbow→wrist axis instead, on the wrong bone.
- **The v9 3D forearm aim swings the forearm out of the image plane.** The
  tracked z channel (wrist_z − elbow_z, median −0.175 L / −0.157 R, ≈ −92 px
  equivalent) is larger than the 2D forearm segment length, so the 3D aim
  swings the forearm 34–56° (median) out of the image plane. The 2D track
  cannot supply the elbow's depth — per FOOT-GROUND §1.4 the pole must come
  from anatomy.

### 1.2 The fix (two steps, arm layer only, no re-bake)

1. **Forearm re-aim:** per frame, the forearm world direction is set to the
   filtered 2D elbow→wrist direction (unwrap + median-3, 0.15 rad — the same
   filter as the retarget script; 236/236 frames tracked both arms, 0 fixes
   needed), i.e. world (sin a, 0, −cos a) with a = atan2(dx, dy). Shortest-arc
   rotation from the current forearm direction — direction only, twist
   preserved.
2. **True pole twist:** with the new wrist W*, the twist angle θ about the
   shoulder→wrist axis SW* is the signed angle from the elbow's current offset
   direction to the pole direction (projected perpendicular to SW*). The **same**
   rotation is applied to **both** the upper arm and the forearm world rotations
   — equal twists keep the wrist fixed (the perpendicular components cancel)
   while moving the elbow around the two-bone circle, and the interior angle
   is preserved. (Proven by vector math in-session: equal twists keep the
   wrist fixed; equal-and-opposite twists do not.)
   Pole (torso frame, per frame): mostly **away from the chest front** (−cf,
   cf = spine.003 local +Z in world, the measured chest-forward axis) with a
   0.5 outward component along the body's left-right axis (toward that arm's
   shoulder). The pole sits ~153° from chest forward. The 0.5/1.0 blend is
   TUNING, not a published number — verified by the resulting angles below.
   Pole twist applied: L −160.8°…+156.2° (median +27.7°), R −36.7°…+145.0°
   (median −27.8°) — large because the L elbow was pointing ~140° away from
   where it belongs.

Local quaternions use the v10 `_aim_quat` formula
(local = rest_local_inv @ parent_world_inv @ desired_world), with one
correction the v10 script's own mapping already implies: the forearm's parent
is the **`Elbow.L/R` helper bone** (0.068 m, child of the upper arm), not the
upper arm itself — its local rotation is read from the pre-correction
evaluation, so the corrected parent is Ru2 @ that local rotation. Quaternion
sign continuity enforced across frames; interpolation LINEAR in the window.

### 1.3 The NLA strip could not deliver the fix (found by probe, then fixed)

The first build wrote the correction as a REPLACE NLA strip (`ElbowFix`,
16 fcurves × 236 keys, influence 1.0, correct slot and frame range). The
verification showed the elbow **unchanged** (L side median 22.3°, interior
74.4° — the pre-fix values) and the motion jerky. A probe proved the cause:
**an NLA strip cannot override the active action for bones the active action
drives.** With the v7 action active, the evaluated arm quaternion was exactly
the v7 value (0.0° difference) at every sampled frame; with the active action
set to None, the same strip applied exactly (0.0° from the correction). The
existing strips (WiggleBake, LifeBreath, JiggleBake_BreastHair) only ever
worked because they touch bones **not** keyed in the v7 action.

Fix (follows the sit-up precedent — the life agent keyed the sit-up correction
directly into the active action's fcurves, not a strip): the correction is
baked into a **copy of the v7 action**
(`…_sharefix_smooth_elbow`, 371 fcurves), which is now the active action.
The copy replaces the 4 arm-bone rotation_quaternion values in the W1 window
only (944 keys replaced per bone, 0 inserted — the v7 arm fcurves already had
a key at every frame in the window). Outside the window the copy is v7-exact
(boundary check below). The ElbowFix strip and action were removed; the build
script remains the reproducible source. **Consequence for future work:** any
script that sets the active action back to the original v7 by name will lose
the elbow fix. The render step must use the `…_elbow` action.

A side effect of the bake: the original v7 action lost its only user when the
copy became active, and Blender dropped the datablock on save. It was
restored from the untouched life blend (`restore_v7_action.py`, 371 fcurves
re-verified) and given a **fake user** so it survives future saves.

### 1.4 Elbow numbers — all 236 frames (evaluated pose, corrected action)

| | L | R |
|---|---|---|
| Side vs chest forward — min / median / max | 91.4° / **130.9°** / 153.2° | 122.7° / **142.8°** / 153.5° |
| Frames on the wrong side (< 90°) | **0** (was 157) | **0** (was 7) |
| Frames outside the 130–170° target band | 112 (mostly just below 130°) | 31 |
| Interior angle — median (source median) | **119.1°** (119.6°) | **68.0°** (76.4°) |
| Interior vs source — median \|diff\|, frames \|diff\| > 30° | 11.8°, **0** | 15.1°, **0** |
| Forearm image-plane dir err vs source 2D — median / p90 | 11.4° / 92.2° | 3.0° / 4.4° |
| Shoulder→wrist image-plane dir err — median / p90 | 8.4° / 15.1° | 9.4° / 31.8° |
| Smoothness — max frame-to-frame change, offset dir / interior | 4.2° / 12.8° | 5.4° / 15.7° |

Before the fix (same measures): L side median ~12° (elbow through the chest),
interior 74.4° (source 119.6°), forearm err 56.3°; R side mostly correct,
interior 93.0° (source 76.4°), forearm err 34.3°.

**Boundary check (correction is window-only):** at f1867 and f2104 the new
action and the original v7 give identical elbow side + interior
(f1867 L 81.3°/86.8°, R 84.0°/145.3°; f2104 L 16.9°/83.4°, R 84.2°/117.8°).
The correction starts and ends exactly at the window edges.

**Residuals (honest, not gate failures — the brief's bars are met):**
- **L side sits at the band floor.** Median 130.9°, 112 frames below 130°
  (27 below 110°, 15 below 100°, none below 90°). The R arm is mostly in
  band (median 142.8°). The L elbow is on the correct side everywhere but
  points slightly more "down" and less "out" than the R elbow. The pole's
  0.5 outward blend could be retuned to lift it, but that would also move
  the R arm (already good) — left as is; the re-render is the arbiter.
- **L forearm leaves the image plane on 81 frames** (err > 30°, up to 99.5°,
  worst at the clip start f1868–1879). The 3D measures on those same frames
  are good (interior matches the source, S→W median 8.4°), so the wrist is
  in the right place and the bend is right — but the elbow's image-plane
  position deviates from the source 2D. Cause: the pole twist necessarily
  moves the forearm out of the image plane (the 2D source cannot specify
  depth), and the L arm's twist geometry amplifies it where the R arm's does
  not. Watch it in the re-render: if the L elbow reads correctly on screen,
  this is a 2D-measure artifact; if it looks wrong, the pole needs retuning.
- **Note on the brief's "~10–36°" bend range:** it does not match the
  measured source interior angle (L 119.6°, R 76.4°), so it must use a
  different bend definition than the interior angle. The check applied here
  is the well-defined one: the corrected interior tracks the source interior
  (median |diff| 11.8° L / 15.1° R, no frame off by more than 30°).

### 1.5 Muscle drivers — the elbow fix un-saturated the bicep

`BicepBulge_L` was saturated at **1.000 constant** in the life build because
the L elbow was always bent past its threshold. It now **varies 0.412–1.000**
(1.0 at f1868/1895/1920/1974/1998, 0.412 at f2050, 0.693 at f2103).
`BicepBulge_R` varies 0.229–1.000. Thigh and glute bulges vary as before
(glutes alternate out of phase 0.0–1.0). The muscle system is intact and now
responds to the corrected elbow.

---

## 2. Belly jiggle — PASS (2.996 mm)

No belly vertex group existed. The belly region is defined by the existing
`BellyInflate` shape key (2,007 moved verts, max 442.6 mm at value 1.0).
New shape key **`BellyJiggle`** = BellyInflate deltas scaled so the max
displacement is **3.0 mm at value 1.0** (scale 0.00678), mirrored to the suit
by nearest-vertex transfer (13 verts within 5 mm — the suit sits off the
body there; the suit is hidden by default, so this only matters for the
clothed shot). Live driver on its value with the thrust clock, same env
ramps as the pelvic/breast jiggle:
`-life_enable·env·cos(2π(frame−1902)/51.7)`.

| Check | Result |
|---|---|
| Driver value at rest / window ends (f1868, f2103) | 0.0 / 0.0 ✓ |
| Driver value at thrust peaks (f1902, 1954, 2005, 2057) | −1.0 / −0.999 / −0.999 / −1.0 ✓ |
| Driver value mid-ramps (f1885, f2090) | 0.475 / 0.655 ✓ (matches the formula) |
| Evaluated-mesh displacement at f1902, driver ON vs muted (stomach, Z < 2.6) | **max 2.996 mm, p90 2.402 mm, median 0.272 mm** (bar 1–4) ✓ |
| Suit key value at f1902 | −1.0 ✓ |

**Two fixes were needed to get a true measurement:**
- **Shape-key clamp:** a shape key's value is clamped to
  [slider_min, slider_max] = [0, 1] by default, so the driver's negative half
  (value −1 at the peaks) was clamped to 0 — the belly only ever moved out,
  never in, and read 0.0 at every peak. Fixed by setting
  `BellyJiggle.slider_min = −1.0` on tsuyu and on the suit.
- **Wiggle non-determinism:** with the Wiggle sim on, evaluating the same
  frame twice gave mesh positions up to **98 mm apart** on chest verts
  (ON-vs-ON-again max 97.7 mm) — a simulation/caching artifact that swamps
  the 3 mm belly signal. The belly measurement is therefore done with the
  Wiggle sim disabled (restored after) and restricted to the stomach
  (mesh Z < 2.6; the noisy chest overlap at Z 2.67–2.88 is excluded). With
  Wiggle off the measurement is deterministic (ON-vs-ON-again max 0.000 mm).
  **This non-determinism is a warning for any future mesh measurement:**
  disable the Wiggle sim first, or the numbers are noise.

---

## 3. Pelvic gates — re-measured, PASS, identical to the followup

| Gate | Rest | f1868 | Bar |
|---|---|---|---|
| Labia midband gap | 0.2615 mm | 0.1154 mm | ≤ 0.5 mm ✓ |
| Anus midband gap | 0.3901 mm | 0.2161 mm | ≤ 0.5 mm ✓ |
| True jiggle (WIG _02 bones, θ = 0.10 rad) | — | **2.499 mm** on all 4 bones | 1–4 mm ✓ |
| Preset open (PussyOpen = 1) — labia | 20.22 mm | — | (followup 20.22) ✓ |
| Preset penetration (AnusGape = 1) — anus | 92.48 mm | — | (followup 92.48) ✓ |

The pelvic fixes survived the elbow + belly work unchanged (same numbers to
4 decimal places as the followup verification). Closed-at-rest default,
fat/hanging shape unchanged.

---

## 4. Life layers — re-checked, intact

- **Sit-up:** torso angle tops 18.7°/21.8°, bottoms 39.9°/43.9° (life report:
  tops 18.7–21.8°, bottoms 39.9–41.8° — the 43.9° is a different bottom frame,
  f2027, not a change). ✓
- **Face keys:** MouthPucker 1,200 verts / 4.472 mm, MouthPress 1,200 / 2.0 mm,
  MouthShrugLower 708 / 3.0 mm, MouthShrugUpper 492 / 3.0 mm — identical to
  the life report. ✓
- **Breast/hair jiggle strip:** `JiggleBake_BreastHair` present, influence
  1.0, REPLACE. Not re-measured (it touches different bones than this change
  and its strip is intact) — but see §7: the strip applies only because the
  breast bones are not keyed in the active action.
- **NLA tracks (all influence 1.0):** WiggleBake (REPLACE), LifeBreath
  (COMBINE), LifeHeartbeat (COMBINE), JiggleBake_BreastHair (REPLACE).
  The ElbowFix track is gone (its correction is baked into the active action).

---

## 5. Integrity

- v7 action `RETARGETED_TOP15_v471_pond_v10_sharefix_smooth`: **371 fcurves,
  untouched** (restored from the life blend after the zero-user purge, fake
  user set). Its arm values are the pre-fix ones — the base is preserved.
- Active action `…_sharefix_smooth_elbow`: **371 fcurves** (same count; only
  the 4 arm-bone values in f1868–2103 differ from v7).
- Shape keys on tsuyu: **86** (was 85; +BellyJiggle).
- Life blend untouched (SHA `f03d7074…` verified before and after).

---

## 6. Floor / bench contact — assessment (diagnostic only, no re-bake)

### 6.1 The numbers (output blend vs the smoothed source CSV)

| | Bake (world Z) | Source (image y, down, 1280 px tall) |
|---|---|---|
| Shoulder-mid range | **1068 mm** total | **39.3 px** total |
| Shoulder, thrust tops (median) | 1.083 m | 579.6 px |
| Shoulder, thrust bottoms (median) | 1.724 m | 595.5 px |
| Shoulder, tops → bottoms shift | **+641 mm** (shoulders rise at the bottoms) | **+16 px** (≈ 43 mm at ~2.7 mm/px) |
| Pelvis, thrust tops (median) | 0.752 m | hip_cy 679.9 px (hips HIGH in the image) |
| Pelvis, thrust bottoms (median) | 1.002 m | hip_cy 723.5 px (hips LOW in the image) |
| Pelvis, tops → bottoms shift | **+250 mm** (pelvis rises at the bottoms) | hips DROP 44 px at the bottoms |
| Chest (spine.005) range | 1180 mm | — |
| Step_W1 top Z / Floor_W1 Z | 0.9199 / −0.2009 | — |

### 6.2 Assessment

**The back bob is a retarget artifact, not in the source.** The source
shoulders move 39 px total (~105 mm) and only ~16 px (~43 mm) between the
thrust tops and bottoms — they stay on the step, as the source frames show
(her upper back stays on the bench through the whole thrust). The bake's
shoulders move **1068 mm** total and **641 mm** between tops and bottoms —
**~10–15× the source**. The bake's pelvis is also **inverted** vs the source:
in the source the hips rise at the thrust tops (hip_cy 680 px) and drop at
the bottoms (724 px) — a real bridge; in the bake the pelvis is 250 mm
*higher* at the bottoms than at the tops.

**Cause — the rotation pivot is wrong.** When the torso sits up at the
bottoms (+25°), the retarget rotates the torso about the pelvis/Root, so the
shoulders (far from the pelvis pivot) swing up ~0.6 m. In the source the
sit-up rotates about the **shoulder contact**: her upper back stays on the
bench (shoulders nearly fixed) while her head and chest rise. The step itself
is already at the right height (Step_W1 top Z 0.9199, placed from independent
probes) — the body just doesn't stay on it, because the shoulders bob
±0.53 m around it (median shoulder Z ~1.4 m, well above the step).

**The flat-floor model is wrong for this clip.** The correct contact model is
per-part, not one level:
- **Shoulders / upper back REST on the step top** (fixed level, from the
  source shoulder median) — they are the pivot, not the pelvis.
- **Feet on the floor** (the planted foot is approximately right already).
- **Pelvis FREE to bridge** (it rises at the tops, drops at the bottoms —
  the source hip_cy proves the direction).

**What it needs (separate step, NOT done here):** a torso re-pivot — redistribute
the torso rotation between the Root tip and the spine bend so the shoulders
stay pinned to the step-top level while the pelvis follows hip_cy. That is a
re-bake-level change to the Root/spine (the v7-exact base would deviate), and
it interacts with the arm correction: the elbow fix is built on the current
torso geometry, so **after a torso re-pivot the arm correction must be
re-run** (the build script `build_pond_elbow_belly.py` is saved and
re-runnable for exactly this). The hip-Z re-bake the life agent mentioned is
part of that same re-pivot job, not a separate hip-only fix — a Root
translation alone cannot satisfy both the shoulders and the feet (it would
sink the planted foot ~0.6 m below the floor at the bottoms).

**Not retried (dead ends, per the brief):** glute cloth sim (Surface Deform
bind > 8 min, `ptcache.bake` fails in background mode, Mask-modifier sim mesh
evaluates to 5,730 verts not 18,727; glutes float so cloth could only sag).

---

## 7. Two measurement-method findings (for future work — do not lose these)

1. **An NLA strip cannot override the active action for bones the active
   action drives** (Blender 5.2, proven by probe §1.3). Every existing strip
   in this project works only because it touches bones the v7 action does
   not key. Any future correction to a v7-keyed bone must be baked into the
   active action (sit-up precedent) or the v7 action must be pushed into the
   NLA stack — never a strip on top of the active action for the same bones.
   *Related caution:* the life verification's breast-jiggle number
   (2.492/2.510 mm) was measured by muting the JiggleBake strip against a
   temp Rest strip. Since the breast bones are not in the v7 action, that
   strip does apply — but any strip-based measurement on a v7-keyed bone
   would read the active action, not the strip.
2. **The evaluated mesh is not deterministic with the Wiggle sim on**
   (ON-vs-ON-again up to 98 mm on chest verts, §2). Disable the Wiggle sim
   (`scene.wiggle_enable` / `arm.wiggle_enable` = False) before any mesh
   measurement, or the numbers are noise. The same applies to the
   re-render: if a render looks inconsistent frame to frame, check the
   Wiggle sim state first.

---

## 8. What the combined re-render must check

- The L elbow on screen through the whole clip: is it on the correct side
  (down/out, not through the chest) at every thrust top and bottom? Does
  the L forearm read correctly despite the 81 frames where its image-plane
  direction deviates from the source 2D (§1.4)?
- The belly jiggle visible in motion (±3 mm at the thrust rhythm) — is it
  visible, and does it read as jiggle rather than breathing?
- The body still floats (shoulders bob ±0.5 m, §6) — already disclosed to
  Jay; the re-render will show it again until the torso re-pivot lands.
- BicepBulge_L varying (it was frozen at 1.0) — visible in the arms.

## 9. Files

- Output blend: `models-do-top15/out/v471-pond-v10-life-elbow.blend`
  (SHA `dcac63a6…`, 26,757,756 B; active action `…_sharefix_smooth_elbow`)
- This report + `verify_elbow_belly_report.json` (full per-frame elbow data,
  belly, pelvic, floor numbers)
- `build_pond_elbow_belly.py` — elbow + belly builder (re-runnable after a
  torso re-pivot)
- `fix_pond_elbow_belly_v2.py` — bake-into-action + slider_min fix
- `restore_v7_action.py` — v7 datablock restore (fake user)
- `verify_elbow_belly.py` — this verification (read-only, no save)
- `build_elbow_belly_report.json`, `fix_elbow_belly_v2_report.json` — build logs
