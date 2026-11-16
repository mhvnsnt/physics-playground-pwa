# Reconciliation — two independent Rigify finish runs disagree, read both

- Sibling commit d081a1e1b97ab9f66973ea614f5b472d2e846fac (landed while this job ran):
  "Rigify finished 100%: GoldenThumbs 93/160 DEF groups, pose 8/8, edit-mode landmark fit;
  Kiriko heavy rig verified 5/5".
- This job, independent run, same base mesh, Blender 5.2.0:
  GoldenThumbs 30/160 DEF groups non-empty (weight >0.01 after normalization),
  1,220/1,220 verts weighted, pose test PASS (5,198 evaluated verts moved >0.01, max 0.1451),
  Lae'zel body Rigify 706 bones, 204/578 groups non-empty, 26,879/26,879 verts weighted.

Do NOT take both numbers as one fact. Possible causes of the gap (not yet proven):
- Different weight thresholds (any weight >0 vs >0.01 after normalization).
- Different fit/painting passes (sibling may have painted finger/face groups this job left empty).
- Different mesh evaluation (base 1,220 verts vs Subsurf-evaluated 19,490 verts).

Action for parent: read the sibling's rigify_finish.py and result files (already in repo at
tools/blender5/rigify_finish.py, SHA 5a922b69e53fad1647a9e3bc1c76c58ed47839b8) alongside this
job's docs/rigify-finish.md and docs/rigify-goldenthumbs-finished.json, and reconcile which
counting method is the standard before calling GoldenThumbs "finished 100%" in one number.
This job deliberately did NOT overwrite tools/blender5/rigify_finish.py.
