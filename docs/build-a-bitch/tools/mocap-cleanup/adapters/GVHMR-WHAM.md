# Adapter — world-grounded re-tracking: GVHMR / WHAM · README pick 5

Some clips should not be cleaned — they should be RE-TRACKED. Per-frame
camera-space trackers (our MediaPipe solves) put camera shake and depth
guesses straight into the skeleton; that is the head/leg jumping the
owner sees. World-grounded trackers estimate the person in world
coordinates with camera motion factored out.

- **Primary: GVHMR** (Shen et al., SIGGRAPH Asia 2024) —
  https://github.com/zju3dv/GVHMR — gravity-view world-grounded human
  motion recovery; strong foot-contact behaviour, current SOTA line
  (WATCH, Pacific Graphics 2026, is its successor to watch).
- **Alternate: WHAM** (Shin et al., CVPR 2024) —
  https://github.com/yohanshin/WHAM — contact-aware trajectory
  refinement is the reference design our `footlock.py` post-hoc stage
  is modelled on; WHAM itself reports jitter + foot sliding, the same
  metrics our `jitter_metrics.py` computes.
- **Consumes:** the source VIDEO (not a tracked JSON) + camera intrinsics
  estimate per upstream.
- **Emits:** SMPL motion in world coordinates → converted by the
  retarget stage into our body-solve schema, WITH predicted foot-contact
  labels feeding `footlock.py` directly.
- **Run contract:** GPU session per `tools/ai-animation/` Kaggle/Colab
  runbook (named-token auth only — never mint a legacy Kaggle key).
  Upstream demo entry points; output archived beside the clip with the
  run commit recorded.
- **When to route a clip here:** description's "tracker trouble" section
  + metrics agree the track is bad at the SOURCE (whole-body drift,
  depth flips), not just noisy at the edges. Cleaning polishes noise;
  re-tracking replaces a bad solve.
- **Metric gate:** re-tracked clip must beat the original track on
  jerk_rms AND foot_skate on the same frame ranges, or the original
  (cleaned) track stays canonical.
- **Status:** NOT YET RUN in this tree (adapter + routing rule landed
  2026-11-09).
