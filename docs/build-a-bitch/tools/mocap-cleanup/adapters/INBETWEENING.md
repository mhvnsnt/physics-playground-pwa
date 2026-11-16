# Adapter — diffusion inbetweening for long gaps · README pick 8

`gapfill.py` bridges holes up to ~12 frames analytically. Longer holes —
a whole beat occluded, a section the tracker invented — need a model
that knows what human motion between two keyframes looks like.

- **Class pick: BAMDI** (Peng et al. 2025, "Precise Motion
  Inbetweening via Bidirectional Autoregressive Diffusion Models") —
  generates outward from BOTH keyframes so transitions land smoothly
  and keyframe constraints are hit precisely; SOTA on LaFan1 against
  the diffusion inbetweening field (A-MDM, CAMDM, CondMDI line).
  SceneMI (2025) is the scene-aware variant if a gap ever needs set
  geometry respected.
- **Consumes:** the clip's trusted keyframes bracketing the gap
  (poses at gap edges, ± context), the gap length, and the motion
  description's phase line for that range (what SHOULD be happening).
- **Emits:** filled frames in our body-solve schema, labelled
  GENERATED-INBETWEEN in the library per ai-animation honesty rules —
  an inbetweened section is never passed off as tracked.
- **Run contract:** GPU session per the ai-animation runbook; upstream
  inference entry; keyframe error (emitted vs bracketing poses) logged
  with the run.
- **Metric gate:** seam jerk at both gap boundaries must be within
  1.5× the clip's median segment jerk (no velocity step at the join),
  and the fill must respect the description's phase (a shuffling plant
  section may not come back as a stride).
- **Status:** NOT YET RUN in this tree (adapter landed 2026-11-09; the
  proof clip had no long gaps — its longest untrusted run is reported
  in `proof/out/metrics_before_after.json`).
