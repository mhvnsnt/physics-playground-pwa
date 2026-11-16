# Pond 471 W1 — Smoothing + Yaw Fix (pilot for the fix-all-mocaps rollout)

**Status: DONE + VERIFIED — pilot method proven. New mp4 ready for the parent to show Jay.**
**Flagged video (delivered, NOT overwritten):** `~/workspace/models-do-top15/out/v471-pond-thrusts-v3.mp4`
(469,621 B, 540×960, 30 fps, 236 frames, 7.87 s; delivered to Jay 2026-11-06 ~23:46 — untouched,
still 469,621 B, Nov 7 05:42.)
**New file:** `~/workspace/models-do-top15/out/v471-pond-thrusts-smooth.mp4` — **484,462 B, H.264
540×960, 30 fps, 236 frames, 7.87 s, SHA256 `27219db5c659f5a8b3b9466540df0ab0240b08ac3c93621be69718b673e8b8a2`**
**Work dir:** `~/workspace/pond-boots-work/w1-smoothing/`
**Bake:** `~/workspace/models-do-top15/out/v471-pond-v5smooth.blend` (+ `-yaw45` copy, see §4)
**Rule:** report to parent only. Nothing delivered to Jay until verified by watching in motion.

---

## 1. Diagnosis — what Jay's eyes caught that the old metrics missed

Jay watched the delivered v3 and said it is glitchy/jumpy in between parts, like she is
malfunctioning. The old verification (global frame-diff median 1.11 / max 3.13, "motion
smooth") missed it because the glitches are LOCAL (one arm) and the diff is dominated by
whole-body thrust motion.

### Root cause (measured, not guessed)

**The v3 bake keys raw, unsmoothed MediaPipe tracking through a visibility gate that
HOLDS a stale pose for 50–90 frames, then SNAPS in one frame when tracking briefly
recovers.** The gate (retarget v3, per-frame loop): a limb segment is keyed ONLY when
both endpoints have visibility ≥ 0.5; otherwise the bone holds its previous key — and
every frame gets a `keyframe_insert` of whatever value the bone currently has, so the
stale value is keyed at every frame of the hold.

### The worst glitch — left forearm teleports

| Frame (Blender) | What happens | Size |
|---|---|---|
| f1868–1930 (62 f) | forearm.L HELD at −84.38° (l_elbow visibility median 0.12) | frozen |
| f1941 | forearm.L SNAPS +76° to −8.57° | **76° in 1 frame** |
| f1985 | swings to −166.16° | — |
| f1985–2040 (55 f) | forearm.L HELD again | frozen |
| f2041 (render f174) | forearm.L SNAPS +160° to −5.98° | **160° in 1 frame — the single worst frame in the clip** |

Left upper arm: holds 28.19° for 62 frames, snaps +16° at f1941, +37° at f2041.
Per-frame bone-rotation deltas in the v3 bake (correct `rotation_difference` meter — see
§1.1): forearm.L max **160.2°** (f2041), 75.8° (f1941); upper_arm.L max **37.0°** (f2041).

### The source is wild where the gate opens

W1-window source limb-angle jitter (°/frame, wrapped deltas):

| Joint | raw median | raw p95 | raw max |
|---|---|---|---|
| L forearm | 6.79 | 36.17 | **124.5** (source f1969, visibility 0.07 — pure tracking noise) |
| L upperArm | 3.35 | 15.67 | 53.64 |
| R forearm | 1.84 | 8.64 | 23.69 |
| R upperArm | 2.18 | 13.85 | 22.28 |
| L/R thigh | ~1.0 | 6.7–10.7 | 12.3–14.7 |
| L/R shin | ~2.2 | 11.4–13.2 | 19.9–21.9 |

l_elbow visibility < 0.5 in **186/236** W1 frames (median 0.12); l_wrist < 0.5 in 165/236
(median 0.26). No detection dropouts (detected=1 all 236 W1 frames); only 6 exact-repeat
pairs in torso_lean — the holds are from the gate, not the tracker. Right arm: keyed raw,
no smoothing (median 1.7–1.9°/frame, p95 11–14°). Legs: thigh euler Z whips
−52° → −135° → −63° → −26° → −119° across the window (partly real thrust motion, partly
tracking noise). Root/torso: max 4.1°/frame at thrust peaks (real fast motion, unfiltered
small jitter riding on it). The retarget's median-3 SWING/BEND filters (0.15 rad /
~8.6° threshold) only fixed ~2% of frames (e.g. lowerArm_L 51/2634 in the v3 bake log) —
far too weak, and they run only over visible frames, so nothing smooths across a hold
boundary.

### Why the old metrics missed it

Global frame-diff median 1.11 / max 3.13 looks smooth because the glitches are local.
Diff heatmaps caught it: pair f117→f118 = 13,169 changed px (thrust peak, whole head/hair
+ torso red); f173→f174 = 7,599 px (the 160° forearm snap — hair/head + left arm red);
f73→f74 = 2,957 px. Contact sheets f60–74 and f113–127 watched: the left arm/forearm
teleports between consecutive frames. **Lesson recorded: global frame-diff alone is NOT
enough — per-bone deltas + diff heatmaps + watching consecutive frames are required.**

### 1.1 Meter correction found during this work (important)

The first bake-dump script read the QUATERNION F-curves first and reported thigh/shin/
spine as "0.0 motion" — WRONG. Two separate traps:
1. The bones use `rotation_euler`; the quaternion curves are dead leftovers — read euler.
2. The delta code built `Vector(quaternion)` to take dot products — `Vector()` drops the
   4th component, so any pure-Z rotation (thighs: euler (0,0,Z)) measured 0.0 even from
   correct euler values (thigh.L Z really swings −52° → −124°).
Fixed meter: `Quaternion.rotation_difference()` on euler-converted quaternions.
Corrected v3 bake deltas: thigh.L max 13.5°, thigh.R 11.4°, shin.L 17.8°, shin.R 15.0°
(all were "0.0" under the broken meter). `bake_compare_fixed.json` holds the corrected
v3-vs-v5smooth table. **Any earlier "0.0 motion" reading from that dump script is suspect
— re-measure with `rotation_difference` before trusting it.**

---

## 2. Fix — standard tools only (no hand-built smoother)

### What was used, with licence/cost

| Tool | What it does here | Licence / cost |
|---|---|---|
| **OneEuro filter** (Casiez, Roussel & Vogel, CHI 2012) — the mocap pipeline's own `tracklib_v2.OneEuro` | Adaptive low-pass on the source joint x,y trajectories: fast real thrust motion passes through, high-frequency tracking jitter is damped | Published standard filter, already wired into the v3 mocap pipeline; free |
| **NumPy `interp`** (linear interpolation) | Gap-fills limb joint x,y across low-visibility frames between bracketing good frames, within each scene segment only | NumPy, BSD-3, free |
| **Blender 5.2.0 Graph Editor / F-curve evaluation** (read-only verification) | Measuring the bake's per-frame bone deltas | Blender, GPL, free |
| **MediaPipe Tasks API 1.2.0** (source tracking — already done, not re-run) | The original pose tracking the CSVs came from | Apache 2.0, free |
| **ffmpeg 8.1.2** | Frame extraction, diff heatmaps, contact sheets, encode | GPL/LGPL, free |

**Top-tools check (Jay's 09:15 order):** no GitHub/archive.org pull changed this fix's
approach, because the standard tool for this job was already wired in — the OneEuro
filter IS the recognised standard for noisy tracked trajectories (it is what the v3
mocap pipeline uses for the same reason), and the gap-fill is one standard-library call.
Considered and rejected with measured reasons: Blender's own Graph Editor Smooth
(post-bake F-curve smoothing — would smooth across hold boundaries but also flatten the
real thrust peaks, and cannot fix the gate holds since the holds are already baked in as
keyed values); scipy Savitzky-Golay / Butterworth (`scipy.signal`, BSD — fixed-window
filters that would lag or attenuate the fast thrust peaks); a paid cleanup app such as
MotionBuilder (not free — excluded by Jay's rule). The preprocessing script is thin glue
around those standard pieces: read CSV → gap-fill → OneEuro → recompute derived columns
with the tracker's own formulas. Original CSV untouched.

### The preprocessing (`w1-smoothing/smooth_pose_471.py`)

1. **Gap-fill** limb joint x,y across low-visibility frames (v < 0.5) by LINEAR
   interpolation (`numpy.interp`) between bracketing good frames, WITHIN each scene
   segment only — cuts [1490, 1801, 1867, 2103, 2342, 2589, 2647, 2837, 2926] reset
   (W1 source f1867–2102 is exactly one segment, no cut inside).
2. **Mark gap-filled frames v = 0.5** (estimated, not tracked) so the retarget's gate +
   precompute include them and key the interpolated trajectory instead of holding then
   snapping.
3. **OneEuro-smooth x,y per joint per segment** using the project's own `tracklib_v2.OneEuro`
   with pipeline params (body min_cutoff 0.7 / beta 0.03; wrists + finger tips 0.4 / 0.02 —
   harder), resetting at cuts. OneEuro is adaptive so fast real thrust motion passes
   through while high-frequency jitter is damped.
4. **Recompute derived columns** (hip_cx/cy, sh_cx/cy, torso_lean_deg, hip_width,
   shoulder_width, sh_hip_dy) from the smoothed positions using the tracker's own formulas.

Fill counts (whole 3615-frame clip): l_elbow 725, l_wrist 898, r_wrist 945, fingers ~1000
each, l_knee 31, r_knee 52, l_ankle 32, r_ankle 151, 6 frames for most joints (the 6
detected==0 frames).

### Smoothing results (W1 window, source limb-angle jitter °/frame)

| Joint | raw max → smooth max | raw p95 → smooth p95 | raw median → smooth median |
|---|---|---|---|
| L forearm | 124.5 → **8.61** | 36.17 → 5.57 | 6.79 → 1.38 |
| L upperArm | 53.64 → **3.82** | 15.67 → 2.94 | 3.35 → 0.87 |
| R forearm | 23.69 → **4.50** | 8.64 → 3.82 | 1.84 → 1.14 |
| R upperArm | 22.28 → 11.49 | 13.85 → 8.19 | 2.18 → 2.32 |
| L thigh | 14.67 → 8.02 | 10.7 → 6.29 | 1.0 → 0.93 |
| R thigh | 12.28 → 5.56 | 6.7 → 4.43 | 1.14 → 0.90 |
| L shin | 21.92 → 9.06 | 13.15 → 7.6 | 2.24 → 1.46 |
| R shin | 19.88 → 8.80 | 11.39 → 6.99 | 2.18 → 1.34 |

R upperArm is still the noisiest (max 11.49, at a thrust peak — likely real fast motion).
Output: `w1-smoothing/v471_pose_smooth.csv` + `smooth_stats.json`.

### Re-bake — v5smooth (DONE, exit 0)

Command: Blender 5.2.0 `-b pond_boots_work.blend --python retarget_top15_v5.py -- --model pond
--pose w1-smoothing/v471_pose_smooth.csv --face video471/v471_face_blendshapes.csv --hands
video471/v471_hands.csv --mapping face-tongue-wiring/mappings/pond.json --hide
"suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx" --face-axis 0 --shape-map
models-do-top15/scripts/shape_maps/pond.json --action RETARGETED_TOP15_v471_pond_v5smooth
--out-blend out/v471-pond-v5smooth.blend --out-json out/v471-pond-v5smooth.json`.
Log: `w1-smoothing/bake_v5smooth.log`. 3615 frames keyed, exit 0.

### Bake verification — v5smooth vs v3 (corrected meter, per-frame bone-rotation deltas, °)

| Bone | v3 max / med / p95 | v5smooth max / med / p95 | Worst v3 frame → v5smooth |
|---|---|---|---|
| forearm.L | 160.2 / 0.00 / 14.14 | **11.5 / 1.78 / 8.58** | f2041 160.2° snap GONE (f2040→2041 euler −24.3° → −20.7°, 3.6°); f1941 75.8° snap GONE |
| upper_arm.L | 37.0 / 0.00 / 5.06 | **4.3 / 1.23 / 3.54** | f2041 37.0° snap GONE |
| forearm.R | 28.7 / 1.88 / 14.53 | 15.2 / 1.38 / 9.56 | tops at f1986–1992 (thrust peak) + f2090–2092 (end-of-set transition) — real fast motion, spread over consecutive frames, not 1-frame snaps |
| upper_arm.R | 19.0 / 1.74 / 11.29 | 10.6 / 1.58 / 7.43 | same peak/transition frames |
| thigh.L | 13.5 / 1.87 / 11.01 | 7.6 / 1.49 / 5.95 | |
| thigh.R | 11.4 / 2.00 / 6.57 | 5.2 / 1.36 / 4.02 | |
| shin.L | 17.8 / 1.66 / 9.56 | 6.4 / 0.74 / 4.26 | |
| shin.R | 15.0 / 1.37 / 7.30 | 5.9 / 0.57 / 3.84 | |
| Root | 4.1 / 0.60 / 2.80 | 1.5 / 0.60 / 1.20 | thrust peaks, real motion |
| spine.001 | 1.4 / 0.21 / 0.82 | 0.4 / 0.19 / 0.37 | |

Every bone's max per-frame delta dropped. The two catastrophic snaps (160° + 76°
forearm.L, 37° upper_arm.L) are gone. Remaining maxima (10–15° on the right arm) sit at
the thrust peak and the end-of-set transition — the render watch (owed) confirms whether
they read as fast motion or residual jitter. 708 keys per bone in the window (236 frames
× 3 euler components — every frame keyed, no holds). Full table:
`w1-smoothing/bake_compare_fixed.json`; per-bone dump `bake_v5smooth_deltas.json`.

---

## 3. Orientation — YAW, measured (Jay's 09:17 note)

Jay: "her body need to be rotated on her yaw I think, or is it roll, either way what
would make her facing more towards the direction she's kicking her legs in, u see she
doing it about to the side when it's kind of a parallel to the ground upward and forward
exercise."

### Measurement (not a guess)

- **Delivered v3 render, mid-thrust frame f1985** (`frames-v3/f0118.png`): she lies
  diagonally, head upper-left, feet lower-right, belly facing the camera — a flat
  side-on read. Her body lies in the Y≈0 plane (measured in Blender: foot.L
  (−0.34, −0.04, 0.95), thigh.L (−1.65, −0.04, 1.28) — all Y ≈ 0), head at the −X end,
  feet at the +X end. Her knees point along +X (screen right), 90° away from the camera
  direction — so the thrust reads as purely sideways (hips up-down in the frame), with
  no forward component toward the viewer.
- **Source video, same moment f1985** (`src_w1/src_0002.png`): the source camera films
  her from a 3/4 FRONT angle — her feet/knees are big in the foreground (near the
  camera), her head is smaller (far), her face/chest/belly face the camera, her knees
  drive up-and-toward the viewer. The 2D retarget flattened that 3/4 view into a flat
  side view, because 2D tracking carries no depth.
- **Yaw vs roll, decided by measurement:** ROLL (rotate about her long spine axis)
  would tip her belly to the side — she would be lying on her side, wrong for a hip
  thrust (her belly DOES face the camera already in the render). YAW (rotate about the
  vertical world-Z axis) turns her head/feet direction while her belly stays up — that
  is the rotation that puts her feet toward the camera and her front toward the
  direction her legs kick. **It is YAW, as the parent read it.**
- **Direction + amount:** feet toward the camera (−Y) and head away (+Y), belly turned
  toward her right side (the source camera sits on her front-right). Measured bone
  positions after the yaw (Blender f1985): foot.L (−0.27, +0.21, 0.95), foot.R
  (−0.43, +0.41, 0.54), thigh.L (−1.19, +1.14, 1.28), thigh.R (−1.39, +1.34, 0.81) —
  feet nearest the camera (smallest Y), thighs further, head farthest — matching the
  source's depth layout (feet foreground, head background). **Yaw = −45° about world Z.**
  (Sign check: her body lies on the −X side of the origin, so −45° swings the feet
  toward −Y/camera; +45° would have put her head nearest — the opposite of the source.)
  45° is the natural 3/4 view the source camera had; her torso lean is untouched
  (spine 67.6° from vertical, same as v4/v5 — Jay did not flag the lean).

### How the yaw was applied

Whole-body yaw at the **armature-object level**: `armature.rotation_euler = (0, 0, −45°)`
in a copy of the verified bake, `v471-pond-v5smooth-yaw45.blend` (15,012,465 B). Applied
to the Root F-curves instead would have meant composing a constant yaw with the Root's
keyed tip rotation in the bone's local space (they do not commute cleanly); the object
rotation IS a world-Z yaw by definition, rigid, belly stays up, and `render_clip_v2.py`
does not touch the armature object rotation (verified by reading the script — it sets
sun/lights/camera/masks/textures/IK mutes only). The camera is recomputed from the
rotated bbox, so framing auto-corrects. Script: `w1-smoothing/make_yaw45.py`.

### Probe frame (seen before committing to the full render)

Single frame f1985 rendered from the yaw blend (`w1-smoothing/yaw_probe/frame_1985.png`,
18 s): she now reads in 3/4 — face visible in 3/4 looking toward the camera, chest/belly
facing toward camera-right (toward her feet/kick direction), knees driving up-and-toward
the viewer-right, feet lower-right receding, head upper-left nearer. The thrust reads
up-and-forward, not sideways. Her left arm (the teleported one in v3) is raised
naturally with the hand open — no snap. Camera: cam_location (−1.53, −8.76, 1.17),
cam_dist 10.25 (v3 was 13.34 — tighter framing, she fills the frame). **Yaw verified
good on the probe frame; full render launched on that basis.**

---

## 4. Re-render — DONE + VERIFIED (2026-11-07 ~16:37)

- Blend: `v471-pond-v5smooth-yaw45.blend` (smoothed v5 bake + −45° yaw)
- Recipe: `render_clip_v2.py`, fixed camera `--cam-start 1868 --cam-end 2103
  --frame-max-extent`, 540×960, 32 samples, bright plain background, anatomy keyframed —
  same as delivered v3, plus smoothing + yaw.
- Driver: `models-do-top15/scripts/run_chunks_471w1smooth.sh` (16-frame chunks, resumes
  by frame existence). Frames dir: `models-do-top15/out/v471-pond-w1smooth-frames/`
  (236 frames, Blender f1868–2103). Log: `w1-smoothing/render_w1smooth.log`.
- **Render: 236/236 frames, zero failed chunks, zero retries, no reaper kill.**
  15:26–16:33 (~67 min, ~4 min/chunk, ~15 s/frame).
- **Encoded (NEW file, delivered v3 untouched):**
  `models-do-top15/out/v471-pond-thrusts-smooth.mp4` — H.264, 540×960, 30 fps,
  236 frames, 7.87 s, **484,462 B**, SHA256
  `27219db5c659f5a8b3b9466540df0ab0240b08ac3c93621be69718b673e8b8a2`
  (ffprobe-verified; mp4 frame 120 vs its source PNG frame_1987: mean abs diff **0.944** —
  compression noise only).

### Verification — watched in motion, all checks pass

- **Frame-diff over 235 consecutive pairs (new render): median 0.870, mean 0.850,
  p95 1.417, max 1.644** (v3: median 1.114, mean 1.242, p95 2.585, max 3.125 — max
  HALVED). **Camera does not jump:** boundary mean 0.890 vs non-boundary 0.847;
  boundary max 1.295 < non-boundary max 1.644. 50 near-frozen pairs (v3: 35) — the
  thrust turning points (top/bottom of each thrust where she holds briefly), not stuck
  frames; the motion reads continuously in the watched sheets.
- **Old glitch pairs, by the numbers:** render f73→74 (Bl f1940→1941, the 76° snap):
  **1.26**; f117→118 (thrust peak): **1.21**; f173→174 (Bl f2040→2041, the 160° snap):
  **1.38** — all inside normal motion (overall max 1.644). In v3 the f173→174 pair was
  7,599 changed px in the heatmap.
- **Watched 75 consecutive frames (5 sheets × 15):** early Blender f1868–1882;
  f1934–1948 (old f1941 snap); f1978–1992 (thrust peak f1985); f2034–2048 (old f2041
  snap); late f2089–2103 (end-of-set leg lift). **No snaps, holds, or teleports
  anywhere.** The left arm stays in a natural bent pose throughout (in v3 it teleported
  straight up at f1941/f2041); the pelvis thrusts smoothly; the end-of-set left-leg
  lift is smooth continuous source motion, not a glitch. Sheets: `sheet_sm_early.png`,
  `sheet_sm_f1941.png`, `sheet_sm_f1985.png`, `sheet_sm_f2041.png`, `sheet_sm_late.png`.
- **Side-by-side with delivered v3 at the same frames** (`side_1941/1985/2041.png`):
  at f1941 and f2041 v3 has her left arm stuck straight up (the snapped pose); the
  smooth version has it bent naturally with the hand open near her head. At f1985 the
  yaw reads clearly: v3 flat side-on, smooth 3/4 with her front toward the viewer-right.
- **Yaw verified in motion:** she thrusts upward-and-forward toward the viewer — face
  and chest toward camera-right, knees driving up-and-toward the viewer, feet toward
  the camera, head away — matching the source camera's 3/4 view. NOT sideways anymore.
- **Anatomy (full-res f1985):** vulva visible, no dark blob, no clothes, nipples
  visible, bright plain background. Full-res smooth f1985 is byte-identical to the yaw
  probe frame (438,657 B) — the full render reproduced the probe exactly.
- **Known limits (same as v3, not defects):** feet point down rather than flat (no
  foot-rotation keying); she floats slightly (no floor/platform modeled); the final
  ~5 frames' left-leg lift is real source motion (transition out of the thrust set).

**Verdict: the glitches are gone and she moves smoothly through the thrusts. The pilot
method is PROVEN — smooth + yaw, watched in motion.**

---

## 5. The other four Pond animations — jumpiness study (measured, no re-render yet)

Method: global frame-diff (mean abs diff, 270×480 grey) over consecutive pairs + snap
ratio (pair diff / median of surrounding 10-frame window) + chunk-boundary split (16-frame
chunks) + watching the worst pairs in consecutive-frame sheets + source limb-angle jitter
+ bake F-curve deltas where the render pointed at a defect. Same lesson as W1 throughout:
global diff underweights local single-limb glitches — a low global number does not clear
a clip, and a high one can be real fast motion.

### 5.1 v295-pond.mp4 — NEEDS TREATMENT FIRST (3 measured defects)

- Frame-diff: median 2.97 / max 13.83, 0 near-frozen. **Chunk-boundary glitch: boundary
  pairs mean 9.95 vs non-boundary 3.13; all 5 boundary pairs (f16, 32, 48, 64, 80) are
  the top-5 diffs (9.6, 9.68, 10.79, 5.83, 13.83).** Watched sheet f14–19: her whole
  body visibly shifts/translates between f16 and f17 — the old render script recomputed
  the camera per chunk (pre-dates the v2 fixed-camera fix). A render-driver artifact,
  separate from the W1 gate/snap problem.
- **Left forearm sign-flip glitch, frames 57–63 (7 frames, ~0.23 s): forearm.L euler X
  flips −68.8° → +68.8° at f57, holds, flips back at f64 — a 137.5°/frame snap in the
  bake, twice.** Watched sheet f56/57/63/64: at f56 her left forearm hangs down by her
  side; at f57–63 it is bent UP/out the wrong way; at f64 it is down again. Visible.
  Same atan2-sign-flip family as the W1 snap (the v2 bake predates the v5 never-unwrap +
  per-bone-sign fixes).
- **Frozen right side + left shin/foot in the delivered bake** (`v295-pond.blend`,
  v2-era): upper_arm.R, forearm.R, thigh.R, shin.R, foot.R, shoulder.R, shin.L, foot.L
  all have 0.0° euler range across the whole clip — they never move. Only the left arm
  (upper_arm.L 95° range, forearm.L 137.5° incl. the flip), left thigh (57.3° Z) and the
  spine (spine.001/003) move. The source explains it: right-side visibility medians are
  r_elbow 0.15, r_wrist 0.23, r_knee 0.23, r_ankle 0.12 — the v2 gate never keys them.
  What reads as "arm swings" in the render is the left arm plus the whole-body lean
  carrying the frozen right arm. (This is the "arms never leave ~80–90° T-pose spread"
  from the Nov 6 breakage diagnosis, now measured per bone.)
- Source jitter (full 92 f): R forearm max 89.46°/frame (p95 52.75), R upperArm max 49.2,
  L shin max 46.1 — the same low-visibility + wild-angle disease as W1, on the other side.
- **Fix order for 295:** the full W1 method — smooth the source (gap-fill + OneEuro),
  re-bake with v5, re-render with the fixed camera. The camera pops + forearm flip are
  definitely fixable that way. Honest limit: the right side is largely unobserved in the
  source (visibility ~0.15), so gap-fill interpolation across long occlusions would be
  estimated motion, not tracked motion — the re-bake must say so, and the frozen-side
  fix is only as good as the bracketing good frames.
- **Frozen right side — completion, not interpolation:** per Jay's motion-completion
  order (2026-11-07 ~10:06–10:14, correction 2), the missing right-side motion is a
  MOTION COMPLETION case, filled by the MIXED method — bone-masked layered donor
  moveset + generative AI motion inpainting (MDM, MIT, free — the practical pick) +
  procedural IK — piloted on 887's legs first
  (`~/workspace/video-mocap/MOCAP-COMPLETION-REPORT-2026-11-07.md`), then rolled out
  here. Do NOT fill a 92-frame occlusion with a straight-line interpolation and call
  it motion. **Rank: 1st of the four.**

### 5.2 v333-pond.mp4 — NO VISIBLE GLITCH; polish candidate (rank 2nd)

- Frame-diff: median 1.30 / max 5.58, 8 near-frozen. **No boundary pattern** (boundary
  mean 1.72 vs non-boundary 1.60). Top diffs f22 (5.58), f31 (5.23), f62 (4.57) — watched
  all three in 6-frame sheets: f20–25 her right hand drops chest→hip in a fast but
  continuous gesture; f29–34 hand moves hip→side, continuous; f60–65 hip sway, smooth.
  All three are real fast gestures, not snaps or holds.
- Source jitter (full 102 f): LOW overall — thighs max 1.3–2.4°/frame, shins max
  4.1–8.5, upper arms max 5.0–6.6, visibility medians 0.66–0.98 everywhere. Exception:
  L forearm max **131.02°**/frame (p95 12.58) and R forearm max 32.09 (p95 12.42) despite
  HIGH wrist visibility (0.93) — single-frame tracking glitches the bake's median-3
  filter apparently ate (nothing visible in the render at those frames).
- **Rank: 2nd.** No defect to fix urgently. The rollout should still run the
  source-smoothing + v5 re-bake as a polish pass (it is a v4 bake from unsmoothed source),
  and a bake F-curve scan is owed to confirm no frozen side (source visibility is high,
  so none is expected). Sheets: `sheet_333_p22/p31/p62.png`.

### 5.3 v471-pond-squats.mp4 (W2) — CLEAN, no treatment needed (rank 3rd, joint-last)

- Frame-diff: median 0.84 / max 2.98, 39 near-frozen. **No boundary pattern** (boundary
  0.98 vs non-boundary 0.92). Top diffs f46 (2.98), f42 (2.66), f40 (2.65) — squat-cycle
  motion. The 39 near-frozen pairs are squat turning points (bottom/top of each squat
  where she holds) plus slow controlled motion, spread across the clip, not clustered at
  boundaries. Parent watched the mid sheet (f2466–2480): she squats, knees deeply bent,
  torso leaning forward ~57°, rises out of the deep squat across the 15 frames. Clean.

### 5.4 v052-pond-front.mp4 — CLEAN, no treatment needed (rank 3rd, joint-last)

- Frame-diff: median 0.48 / max 2.87, 130 near-frozen. **No boundary pattern** (boundary
  0.60 vs non-boundary 0.57). Top diffs f236 (2.87), f237 (2.60) — the end of the dance.
  The 130 near-frozen pairs are the source being a slow swaying dance — the sway reads
  frame to frame; parent watched the f518 sheet (controlled leg-crossing dance step +
  peace sign, smooth). Clean. (The defective full-window `v052-pond.mp4` with the
  3-frame leg splay f586–588 was never delivered and is not part of this ranking.)

### Rollout order (for the parent to decide)

1. **295** — re-bake (smooth source + v5) + re-render (fixed camera). Three measured
   defects, one of them visible (forearm flip f57–63) + camera pops every 16 frames.
2. **333** — polish pass (smooth source + v5 re-bake + re-render) + bake F-curve scan
   first to confirm no frozen side. No visible defect today.
3. **W2 + 052-front** — no treatment. Revisit only if the rollout covers everything
   uniformly; their renders are clean as delivered.
4. **W1 (this pilot)** — the method proof. Once the smooth+yaw render is verified by
   watching, the same method (gap-fill + OneEuro on the source → v5 re-bake → fixed-camera
   re-render → watch in motion) rolls out to the T1/T2/T3 queues and the top-15 retargets.

---

## 6. Files

- `w1-smoothing/smooth_pose_471.py` — preprocessing (gap-fill + OneEuro + derived cols)
- `w1-smoothing/v471_pose_smooth.csv` + `smooth_stats.json` — smoothed source + stats
- `w1-smoothing/dump_v5smooth.py`, `bake_v5smooth_deltas.json` — v5smooth bake dump
  (note: its thigh/shin/spine 0.0s are the broken-meter artifact, §1.1 — use
  `bake_compare_fixed.json` instead)
- `w1-smoothing/bake_compare_fixed.json` — corrected v3-vs-v5smooth per-bone deltas
- `w1-smoothing/make_yaw45.py` — yaw-blend maker (−45° object yaw)
- `w1-smoothing/yaw_probe/frame_1985.png` — probe frame (yaw verified good)
- `w1-smoothing/dump_bake.py`, `bake_deltas.json` — v3 diagnosis dump (thigh 0.0s are the
  broken-meter artifact; forearm/upper-arm numbers valid)
- `w1-smoothing/framediff.json`, `framediff.py` — global frame-diff for all five Pond mp4s
- `w1-smoothing/diffheat.py`, `diff_*.png` — diff heatmaps (W1 glitch frames)
- `w1-smoothing/sheet_w1_*.png` — W1 contact sheets; `sheet_295_*.png`,
  `sheet_333_p22/p31/p62.png` — other-four watch sheets
- `w1-smoothing/src_w1/src_0001–0004.png` — source frames f1867/1985/2041/2102
- `w1-smoothing/render_w1smooth.log` — render driver log
- `models-do-top15/out/v471-pond-v5smooth.blend` / `.json` — smoothed v5 bake
- `models-do-top15/out/v471-pond-v5smooth-yaw45.blend` — same bake + −45° yaw (render src)
- `models-do-top15/scripts/run_chunks_471w1smooth.sh` — W1 smooth render driver
- `models-do-top15/out/v471-pond-w1smooth-frames/` — render frames (236/236, done)
- `models-do-top15/out/v471-pond-thrusts-smooth.mp4` — **484,462 B, SHA 27219db5…,
  DONE + VERIFIED**
- `w1-smoothing/framediff_smooth.json` — new-render frame-diff (median 0.870 / max 1.644)
- `w1-smoothing/sheet_sm_early.png`, `sheet_sm_f1941.png`, `sheet_sm_f1985.png`,
  `sheet_sm_f2041.png`, `sheet_sm_late.png` — verification watch sheets (75 frames)
- `w1-smoothing/side_1941.png`, `side_1985.png`, `side_2041.png` — v3-vs-smooth
  side-by-sides at the three worst v3 frames

## 7. Method statement (for the rollout)

**Proven method (pilot):** study the delivered render frame by frame (viewer + contact
sheets + diff heatmaps) → measure the source CSVs (per-frame limb-angle jitter +
visibility) → measure the bake's F-curves with the CORRECTED meter
(`rotation_difference`, never `Vector(quaternion)`) → fix the SOURCE before retargeting
(linear gap-fill across low-visibility frames within segments + OneEuro adaptive smoothing
with the pipeline's params) → re-bake with the current retarget standard (v5) → apply any
orientation correction as a rigid whole-body yaw at the armature-object level (measured
from the source, never guessed) → re-render with the fixed-camera recipe → verify by
watching in motion (≥45 consecutive frames + the previously-glitchy frames + side-by-side
with the delivered version). **No batch is called fixed until it is watched smooth.**
