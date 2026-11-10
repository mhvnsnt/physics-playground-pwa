# Proof — cleanup stack on a real tracked clip

**Clip:** Adri walk/waddle body solve (`anim2.json`, from the reel study
"How I be walking around the gym on leg day") — 188 frames @ 29.97 fps,
tracked with MediaPipe Pose (heavy) and solved by our retarget stage.
Motion description: `waddle-walk.motion.md`. Chain run:
gap repair → One Euro → foot lock (`cleanup_pipeline.py`), reproduced by
`run_proof.py`. Full tables: `out/metrics_before_after.json`.

## Jerk (RMS, lower = smoother) — before → after

| Signal | Before | After | Change |
|---|---|---|---|
| head facing (yaw/pitch) | 444,452 | 87,270 | **−80.4%** |
| chest facing | 16,764 | 3,789 | −77.4% |
| pelvis facing | 11,509 | 2,528 | −78.0% |
| ankle L | 652 | 103 | **−84.2%** |
| ankle R | 377 | 61 | −83.9% |
| knee L | 35 | 7 | −79.7% |
| knee R | 36 | 8 | −79.2% |
| root | 25 | 6 | −75.9% |
| arm dirs (6) | 11,050–218,169 | 2,335–92,040 | −48% to −80% |

Every measured signal got smoother; the owner's named bones (head,
neck/chest, legs) all land at −77% to −84%. Two design decisions the
numbers forced, both now in the code:

- **Orientation is filtered as quaternions.** Component-wise filtering
  of basis vectors + re-orthogonalisation first measured as making head
  jerk WORSE (+28% under the naive angle metric); scored properly
  (unwrapped yaw/pitch jerk), quaternion filtering is the best head
  result of any method tried (87k vs 109k best filter-only, 444k raw).
- **Filter bake-off (jerk, filter stage only):** One Euro beats
  Savitzky–Golay on ankles (104/61 vs 144/85) and knees (8/8 vs 15/15);
  the smoothing spline barely touches the ankles (652/377 ≈ raw) —
  its noise floor is estimated from the MEDIAN second difference, and
  this jitter lives in the spike tail, not the median. Measured
  negative result; spline stays available, One Euro ships.

## Gap repair

Visibility-gated Hermite bridging filled: ankle L 37 frames, ankle R
23, knee L 41, knee R 82 (knee R's tracker confidence is poor — 44% of
its frames under threshold; the description's "tracker trouble" section
says the same in words). One run was REFUSED: ankle R frames 128–162
(34 frames) exceeds the 12-frame analytic limit and is reported, not
invented — that hole is the diffusion-inbetweener adapter's first job.

## What did NOT improve — stated, not buried

- **Foot skate: 0.0 → 0.035/0.047 m/s.** This source solve derives its
  plants, so planted ankles are exactly stationary in the raw data;
  our filter smears a trace of motion across plant edges and the lock's
  3-frame ramps leave ≤4.7 cm/s residual. The foot lock's value is for
  solves that DON'T lock (raw tracker output skates at 10–50 cm/s);
  on this clip it is a no-harm-except-trace stage, and the knob
  (lock ramp) is documented in `footlock.py`.
- **The clip's opening left foot is an edge hold.** ankL's first ~37
  frames are low-visibility, and the bridge holds the first trusted
  value instead of inventing the entry steps the description logs
  (small L steps f17–29). Visible in `out/fig_traces.png` panel 1 as
  the flat green opening vs the (untrusted) red steps. Holding is the
  honest choice for an edge hole; a diffusion-inbetween pass with the
  description as scaffold is the upgrade path.
- **Ankle lift height compresses.** Body bounce survives (root height
  p5–p95 retention 0.90, sway 0.99) — the waddle reads. But ankle-local
  lift height (p5–p95) retains only 0.26 (L) / 0.56 (R): brief 4–11 cm
  shuffle lifts sit exactly where gap-bridging + filtering bite.
  Named follow-up: per-channel gentler cutoff on ankle height, or
  lift-peak preservation anchored on the description's lift ranges
  (L f36–47, R f54–64/f70–87). Not tuned silently — reported.

## Watch it

`out/proof_before_after.mp4` (raw vs cleaned lower-leg segments, same
frames), `out/fig_traces.png`, `out/fig_jitter_zoom.png` (2 s zoom —
the jitter itself), `out/fig_sticks.png`, `out/cleaned.json`.
