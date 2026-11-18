# Stream C hybrid retargets — what these files are

Finished 2026-11-17 by the owner-fixes Stream C lane (natural feminine
walks; LAFAN1 female-subject mocap, CC BY-NC-ND 4.0 — internal/proof
only). All 10 retargets passed the absolute-pose gate (worst axial
constant 0.32–1.02 deg, gate <10 deg); gait FFT matches the source on
all 10. Proof videos for the w3s4 / w3s1 / w3s2-tail pairs are on the
release `stream-c-walk3s4-w3s1-20261117`.

- `LAFAN1_walk3_subject1_{Kiriko,Megami}.glb` — ranking #2, [6690,6810] 120f
- `LAFAN1_walk3_subject4_{Kiriko,Megami}.glb` — ranking #1, [330,510] 180f
- `LAFAN1_walk3s2_{Kiriko,Megami}.glb` — walk3 subject 2, full take
- `LAFAN1_walk4s1_{Kiriko,Megami}.glb` — walk4 subject 1 (DEMOTED: arms
  stiff/raised — do not ship as-is; kept for the record)
- `LAFAN1_walk3_subject2_tail_{Kiriko,Megami}.glb` — ranking #3, clean
  tail [3279,3360] 81f
- `src/` — the source-armature GLBs the retargets were built from
  (`_src_q` = quaternion-continuity-fixed variant).

Known residuals (stream-C lane): served Megami shows white/black/brown
texture shards on torso/limbs in both sides of every Megami proof —
pre-existing model property, not the retarget. The two w3s4 v2 videos
were assembled without `-framerate 24` (likely 71f not 72f — proof
unaffected). The release still holds the 4 DEFECTIVE world-frame GLBs;
their disposition is a coordinator/parent decision — this staging does
not touch the release or any served model.
