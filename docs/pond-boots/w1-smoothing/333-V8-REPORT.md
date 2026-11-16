# Pond 333 v8 retarget fix — f19→f20 forearm snap (DONE, parent verification owed)

Retarget-level fix for the snap the smoothing polish could not fix.
New script `retarget_top15_v8.py` (v5 untouched). New bake `v333-pond-v8.blend`.
New render `v333-pond-smooth-v8.mp4` (in progress at time of writing).

## 1. The defect (parent-verified at full resolution)

333 frame 19: both hands up (right at face, left V-sign at shoulder).
Frame 20: BOTH arms down in one frame (right bent across her chest, left on her hip).
The source video lowers the hands gradually over ~11 frames (f15–25).
The v5smooth polish made everything else 3–10x smoother but the snap survived.

## 2. Mechanism — measured, not guessed

Reproduced through the v5 code path (`retarget_top15_v5.py`):
bend jobs key `bend = wrap_pi(child − parent)`, then a median-3 filter
on the WRAPPED values, then keyed value = `LIMB_SIGN × bend`.

- **The median filter misfires at the ±180° wrap.** Forearm.L wrapped bend:
  f17 101.6 → f18 162.9 → f19 −134.8 → f20 −73.4 → f21 −11.7.
  At f18 the median of (101.6, 162.9, −134.8) is 101.6, so 162.9 is
  replaced by 101.6. At f19 the median of (162.9, −134.8, −73.4) is
  −73.4, so −134.8 is replaced by −73.4. Keyed euler X therefore jumps
  +101.6 → −73.4 between Blender frames 19 and 20 = the 175° snap
  (v5smooth bake dump: forearm.L max delta 175.06° at frame 20).
  Forearm.R the same way: filter replaces f19's 170.6 with 145.3, and
  after SIGN −1 the keyed series jumps +163.7 → −145.3 (309° as the
  meter reads it; dump: forearm.R max delta 309.08° at frame 20).
- **The 2D angle sweeps ~250° in 4 frames through a foreshortening
  crossing.** Unwrapped forearm.L bend: f17 101.6 → f18 162.9 → f19
  225.2 → f20 286.6 → f21 348.3 (+61/+62/+61/+62°/frame). The child
  2D length collapses to 0.0067 at f18 (median 0.085) — the forearm
  points at the camera, so the 2D angle is ill-conditioned. The wrist
  POSITIONS are smooth (x 0.78→0.80, y 0.50→0.52). The snap is created
  by the retarget, not the tracking.
- **Unwrapping alone is NOT the fix.** Keying the unwrapped sweep
  would spin the forearm 246° in 4 frames (a propeller): the rendered
  forearm is full-length, so a foreshortened source segment's angle
  sweep becomes a giant arc in the render. The source hand stays
  within 0.03 of the elbow (foreshortened); the rendered hand would
  swing ~120 px around it.
- **The 3D bend (z column) was measured and REJECTED as a substitute**
  (`compare_bend3d_v8.py`, run 2026-11-07): it agrees with |bend2D|
  only for the right forearm (6.8° median where long) and disagrees
  by 70–90° for the shins (the knee's z-offset dominates), and it is
  noisy (22–32°/frame spikes). It does not reproduce the wrist
  positions either. Not used.

## 3. The v8 fix (bend jobs only; everything else is exactly v5)

`~/workspace/models-do-top15/scripts/retarget_top15_v8.py` (48,184 B,
copy of v5, 109 diff lines, all in the bend block + header + clamp):

1. **UNWRAP** the wrapped bend (existing `_unwrap`) so the series is
   continuous across ±180°. A >170° step in the unwrapped series is a
   tracker teleport, not motion — hold the previous value there and log
   it (`BEND_TELEPORT`). This is NOT the v2 unwrap failure: v2 unwrapped
   a bend series with tracker jumps and accumulated a permanent +720°
   offset; the teleport guard stops exactly that.
2. **RATE-LIMIT where foreshortened:** if the child segment's 2D length
   is < 0.5× its clip median, cap the per-frame bend change at
   10°/frame. The cap stays on while the series is behind the raw
   target (catch-up), so a boundary flicker in the length gate cannot
   re-open the snap. This spreads the 250° sweep over ~18 frames.
   A long segment is never rate-limited (its angle is reliable).
   (A 30°/frame cap was tried first and FAILED the visual watch — see
   §4. The cap is set by the HAND's visible displacement, not the
   bend angle.)
3. **MEDIAN-3 filter the unwrapped, rate-limited series** (same 0.15 rad
   threshold as v5) — now safe, because the series is continuous, so
   the filter can no longer misfire at a wrap.
4. Key SIGN × unwrapped bend, clamped to **±20π** (10 turns: runaway
   guard only). The first v8 bake used a ±2π clamp and FROZE both
   forearms + shin.R in the 471 W2 regression window (keyed euler
   pinned at −360.0°): the unwrapped image-plane bend legitimately
   accumulates full turns over a long clip (471 forearm.L reaches
   −941°, 3.2 turns; forearm.R −644°/+864°; shin.R −869°), so a 2π
   clamp pins it. The v2-runaway protection is the BEND_TELEPORT
   guard, not the clamp. (Also fixed during the bake: the child-length
   gate first measured the PARENT segment by a variable mix-up, so the
   rate limit never fired; corrected to the child segment before the
   final bake. And the bake command needs BOTH `--mapping
   face-tongue-wiring/mappings/pond.json` (face bone map, 52 channels)
   AND `--shape-map scripts/shape_maps/pond.json` (shape-key map) —
   passing only the shape map as `--mapping` fails with
   `KeyError: 'mapping'`.)

## 4. Bake measurements (corrected meter: `dump_295_fixed.py`,
`Quaternion.rotation_difference()`, euler only)

### The 30°/frame cap FAILED the visual test (2026-11-07 ~22:21)

The first v8 bake used a 30°/frame rate cap. Its bake meter looked
fixed (forearm.L max 175.06° → 30.00°, forearm.R 309.08° → 25.68°,
everything else identical to v5smooth). It rendered 102/102 frames
(`v333-pond-smooth-v8-cap30.mp4`, 193,590 B, SHA `3865a500…`) — but
watching the full-res frames showed the snap had only MOVED one frame
later, not disappeared: f19 hands up, f20 hands still up, f21 BOTH
arms down across the chest/hip in one frame. A 30° forearm rotation
moves the hand at the end of a full-length forearm too far in one
frame. **The meter improved but the render did not — the meter is not
the proof, the watch is.** The cap was lowered to 10°/frame (the
task's criterion), the bake re-run, and the render re-run. The cap30
mp4 is kept as `v333-pond-smooth-v8-cap30.mp4` as the record of the
failed attempt; it is NOT the deliverable.

**CONFLICT WITH MEMORY.md (flagged for the parent):** a background
researcher verified the cap30 clip's f18–28 window as "arms lower
gradually, no single-frame drop" and that verdict was written into
MEMORY.md. It is WRONG. The full-res side-by-side
`sbs_cap30_f19_21.png` (cap30 f19 / f20 / f21 / v5smooth f20) shows
it plainly: cap30 f20 has both hands up (V-sign + hand at face),
cap30 f21 has both arms down across the chest/hip — a single-frame
drop, the same defect as v5smooth f19→f20, one frame later. The
researcher likely judged from the small sheet thumbnails, where the
jump is harder to see, or from the improved bake meter. The cap30
clip must NOT be delivered as fixed, and the MEMORY entry should be
corrected.

### 333 — v5smooth vs v8 (10°/frame cap, 102 frames)

| bone | v5smooth max | v8 max | v5smooth p95 | v8 p95 | v5smooth med | v8 med |
|------|-----|-----|-----|-----|-----|-----|
| forearm.L | 175.06 | **10.00** | 12.18 | 10.00 | 0.58 | 0.65 |
| forearm.R | 309.08 | **18.20** | 18.17 | 10.00 | 0.38 | 0.40 |
| upper_arm.L/R, thigh.L/R, shin.L/R, spine, Root | identical | identical | identical | identical | identical | identical |

- The snap is gone on the meter: forearm.L max 175.06° → 10.00°
  (the designed 10°/frame rate cap; top frames 17, 20, 23, 25, 26,
  27 — the rate-limited ramp spread over the window). Forearm.R max
  309.08° → 18.20° (at frame 37, outside the snap window — a
  moderate motion to check visually, not a snap; the f19–20 window
  for R is ≤10°/frame).
- Everything else is byte-identical to the v5smooth bake: v8 touched
  ONLY the two forearms.
- Bake log: `BEND_RATELIMIT lowerArm_L: 19/102 frames capped at
  10 deg/frame (median child len 0.0825)`; `lowerArm_R: 11/102`;
  `BEND_FILTER lowerArm_L: 2/102`. No BEND_TELEPORT, no shin rate
  limits.
- Honest cost: the 180° bend change now takes ~18 frames, so the
  hands reach the down pose a few frames later than the source (the
  source lowers over f15–25; v8 over ~f18–35). A smooth slow lower,
  not a snap — the render watch below is the verdict.

### W2 squats regression — v5 vs v8 (Blender f2344–2589)

| bone | v5 max | v8 max | v5 med | v8 med | v5 p95 | v8 p95 |
|------|-----|-----|-----|-----|-----|-----|
| forearm.L | 25.80 | 25.80 | 3.44 | 3.44 | 14.44 | 14.44 |
| forearm.R | 117.86 | 117.86 | 0.00 | 0.00 | 23.26 | 10.00 |
| upper_arm.L | 357.31 | 357.31 | 4.02 | 4.02 | 20.49 | 20.49 |
| upper_arm.R | 122.93 | 122.93 | 0.00 | 0.00 | 15.86 | 15.86 |
| thigh.L/R, shin.L | identical | identical | identical | identical | identical | identical |
| shin.R | 36.27 | 36.27 | 3.68 | 6.22 | 24.05 | 24.94 |
| foot, spine, Root | identical | identical | identical | identical | identical | identical |

- **Regression PASSES (10°/frame cap):** no bone's max delta increased,
  no new snaps. The forearm.R p95 dropped (23.26 → 10.00) — the rate
  limit smoothed it. The small median/p95 shifts on shin.R are the
  rate-limit smoothing. (The large pre-existing max deltas —
  upper_arm.L 357.31°, forearm.R 117.86° — are v5 tracker artifacts
  in the W2 window that v8 preserves exactly; they are not v8
  regressions.)
- v8 471 bake log (10° cap): `BEND_TELEPORT lowerArm_L: 3 frames held`,
  `lowerArm_R: 1 frame held` (the guard catching v2-style tracker
  jumps — it works); rate limits: L 245/2634, R 454/2550,
  shin.L 96/3585, shin.R 130/3457; 3615/3615 frames keyed, same as v5.
- The first v8 471 bake (2π clamp) FAILED this regression outright
  (forearm.L and shin.R frozen at 0.00 max delta in W2, keyed euler
  pinned at −360.0°) — that failure is what found the clamp bug and
  forced the 20π fix. The regression check earned its keep.

## 5. Render + watch — DONE, SNAP FIXED (2026-11-07 ~23:09)

- Render: `run_chunks_333.sh v333-pond-v8.blend pond frames-333v8b
  1 102 16` (fixed camera, 540×960, 32 samples) → 102/102 frames,
  zero failed chunks/retries, ~41 min (23:06–23:09 final chunk;
  chunks 1–6 ran 22:27–23:04). Hair on, bright plain background.
- Encode: `v333-pond-smooth-v8.mp4` — **189,437 B, SHA
  `3c5a6be07cd339ba3e652481b77e720ebb4ee61c95a42dd5edcfaa84ba7cfa98`,
  H.264 540×960, 30 fps, 102f, 3.4 s**. Delivered `v333-pond.mp4`
  and `v333-pond-smooth.mp4` untouched. The 30°-cap attempt is kept
  separately as `v333-pond-smooth-v8-cap30.mp4` (193,590 B, SHA
  `3865a500…`) as the record of the failed attempt.
- Frame-diff (PNG frames): v8b median 0.290 / mean 0.355 / max 1.095
  (f29→30) vs v5smooth median 0.293 / mean 0.363 / max 1.153
  (f22→23). Snap window: f19→20 **0.582** (v5smooth 0.867),
  f20→21 **0.620** (v5smooth 0.293 — v5smooth was already down),
  f21→22 **0.480** (v5smooth 1.140). No spike in the window.
  Saved as `framediff_333v8b.json`.
- **WATCH — all 7 sheets (102/102 frames) + full-res f19–25
  side-by-side (`sbs_v8b_f19_25.png`): THE SNAP IS GONE.** f19 both
  hands up (left V-sign at shoulder, right hand at face); f20 both
  hands still up; f21 right forearm starting down, left V-sign still
  up; f22–f24 the arms come down progressively; f25 both hands down
  at waist/hip. The hands lower GRADUALLY over f19→f25 (6 frames),
  matching the source (which lowers over ~f15–25) — no single-frame
  drop anywhere. f31–45: hands at waist/hip, smooth sway; the f37 R
  forearm motion (18.2° bake delta) is a small hand shift on the
  hip, not a snap. f46–102: hands at waist/hip, hip sway, smooth
  throughout, no jumps, no frozen side, no camera pops, face
  animated, hair on, bright background.
- **mp4 end-to-end check:** decodes to 102 frames; mp4-vs-PNG mean
  abs diff ~1.0–1.1 (compression noise only, consistent — no frame
  corrupted); mp4 frame-diff median 0.342 / max 1.190 (f29→30);
  snap window f19→20 0.607, f20→21 0.673, f21→22 0.551 — flat,
  no spike. The mp4 is faithful to the render.
- Honest limits (unchanged from the polish): the hands reach the
  down pose a few frames later than the source (the 180° bend change
  takes ~18 frames at 10°/frame, so the lower runs f19–25 in the
  render vs f15–25 in the source) — a smooth slow lower, not a
  snap. The f37 R forearm motion (18.2°) is the fastest single-frame
  forearm rotation in the clip; it is a small hand shift, visible
  as a gesture, not a jump. The pre-existing HANDEDNESS question
  (tracked left arm appears image-left; source is a 3/4 rear view)
  is NOT addressed here — it needs a retarget-level decision, not
  a fix in this run. The upper_arm.L ±180° sign flips at f69/f83
  are the known quaternion artifact, invisible in the render.

## Verdict

**FIXED.** The 333 f19→f20 forearm snap is gone at the retarget
level: v8's unwrap + foreshortening-gated 10°/frame rate limit +
median filter produce a continuous bend series, the bake meter
confirms it (forearm.L 175.06° → 10.00°/frame max, forearm.R
309.08° → 18.2°), the W2 standing regression passes, and the
render watch — all 102 frames, full-res snap window, and the full
mp4 — shows the hands lowering gradually with no 1-frame jump.
`v333-pond-smooth-v8.mp4` is the deliverable. The 30°-cap attempt
failed the visual watch and is kept only as a record
(`v333-pond-smooth-v8-cap30.mp4`) — do NOT deliver it as fixed.

## Files

- Script: `~/workspace/models-do-top15/scripts/retarget_top15_v8.py`
  (48,184 B; `_V8_MAX_RATE = math.radians(10.0)`,
  `_V8_BEND_CLAMP = 20 * math.pi`)
- Bakes: `~/workspace/models-do-top15/out/v333-pond-v8.blend`
  (+ `.json`, 10° cap); `~/workspace/models-do-top15/out/v471-pond-v8.blend`
  (+ `.json`, 10° cap, regression bake)
- Deliverable: `~/workspace/models-do-top15/out/v333-pond-smooth-v8.mp4`
  (189,437 B, SHA `3c5a6be0…`)
- Failed attempt (record only):
  `~/workspace/models-do-top15/out/v333-pond-smooth-v8-cap30.mp4`
  (193,590 B, SHA `3865a500…`)
- Measurements: `dump_v8_333.json`, `dump_v8_471w2.json`,
  `framediff_333v8b.json`, `measure_snap_v8.py`, `compare_bend3d_v8.py`
- Frames: `frames-333v8b/` (10° cap, deliverable);
  `frames-333v8/` (30° cap, failed attempt)
- Sheets: `sheet_333v8b_001_015.png` … `sheet_333v8b_091_102.png`,
  `sbs_v8b_f19_25.png`, `sbs_cap30_f19_21.png` (cap30 snap proof)
- Logs: `render_333v8b.log`, `render_333v8.log`,
  `bake471v8b.log` (in /tmp)
- Report: this file (`333-V8-REPORT.md`)

BLENDER-LOCK released 2026-11-07 ~23:10 (dir removed, no Blender
running). The lock frees the queued agents: the W1 feet-end frame
(agent 52674934) and the 333 "even better" pass (agent fcd47622,
scope expanded to all mocap clips — 333 is the pilot, this v8
clip is its starting point).
- Verification owed: consecutive-frame sheets across all 102 frames
  (especially f16–30), full mp4 watch end to end, frame-diff
  before/after (v333-pond-smooth.mp4 vs v333-pond-smooth-v8.mp4).

## Files

- Script: `~/workspace/models-do-top15/scripts/retarget_top15_v8.py`
- 333 bake: `~/workspace/models-do-top15/out/v333-pond-v8.blend` (+`.json`)
- 471 bake: `~/workspace/models-do-top15/out/v471-pond-v8.blend` (+`.json`)
- Measurements: `~/workspace/pond-boots-work/w1-smoothing/dump_v8_333.json`,
  `dump_v8_471w2.json`, `compare_bend3d_v8.py` (+ its output),
  `measure_snap_v8.py`, `/tmp/unw_range.py`, `/tmp/cmp_w2.py`
- Delivered files untouched: `v333-pond.mp4`, `v333-pond-smooth.mp4`,
  `v333-pond-v5smooth.blend`, `v471-pond-v5.blend`.
