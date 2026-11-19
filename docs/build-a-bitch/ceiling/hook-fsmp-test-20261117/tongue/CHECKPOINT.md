# TONGUE-COLLISION LANE — CHECKPOINT
Program: HOOK-TEST 2026-11-17 | Lane: tongue+teeth/lips collision only (no render, no PR)
Workdir: ~/workspace/_hook-fsmp-test-20261117/tongue/

## Status
- [x] 2026-11-17 ~06:20 EST — lane started, CHECKPOINT.md created
- [x] Step 1: inputs inventoried (render_data_hook_r4.json 391f@30fps; v3 drivers; W8/W9 + W10 modules; W10 proof measures; Adri GLB)
- [x] Step 2: reconciliation — W8/W9 xpbd-tongue (tet, landed on main) vs W10 fsmp-tongue (bone slide, landed on main, flat path docs/build-a-bitch/ceiling/w10/fsmp-tongue.mjs — NOT /port/; local copy identical). W8 test file read: landed call sequence + exact-clearance metric confirmed.
- [x] Step 3a: Python kinematic eval (v3 driver math replicated from GLB rest; validated rest pos vs tongue-anchors to 0.03mm; sampler verified exact at probe points + tongue03 rest 16.39mm matches fsmp-tongue comment)
- [x] Step 3b: BUGS FOUND+FIXED: (1) jaw transform mixed three/Blender space (jawDrop -1208mm -> sane -21..-41mm); (2) W10 probe SDF is OUT-OF-GRID on 0/158 tongue-out frames (box z 1.600-1.622, tongue drops to z~1.52) — probe pen/collisions INVALID for this clip, flagged sdfValid=false
- [x] Step 3c: EXACT ground truth (closest-point vs real teeth tris + jaw-rotated lip capsules): kinematic tongue DOES clip — LOWER teeth, tongue02, 143/158 frames, worst -12.26mm @ f228; tip never clips (+2.81mm min); upper teeth never binding (44-98mm); lower lip clips min -9.63mm
- [x] Step 3d: ROOT CAUSE decomposed: jaw-only preserves tongue↔lower-teeth distance (invariant); tongueOut alone collapses tongue02 19.6->0.6mm (f314) — TW uses REST parent quat so the jaw-open 30deg rotates the "forward" push 30deg DOWN into the lower teeth. Curl contributes ~nothing. Driver-frame defect, not a solver defect.
- [x] Step 3e: TRUE SURFACE eval (LBS-skinned 143-vert tongue patch, GLB JOINTS_0/WEIGHTS_0; vert match 0.000mm, LBS rest 0.041mm): min surface dist 0.00-0.78mm, 146/158 frames <0.5mm — tongue touches lower teeth throughout
- [x] Step 3f: TRI-TRI intersection (SAT, definitive): 31,092 intersecting tongue/lower-teeth pairs total, 158/158 frames >=1, worst 298 @ f208; ZERO upper. Rest baseline 256 pairs / 60 tris (source anatomy). Clip ADDS beyond rest on 19/158 frames, worst +42 @ f208 (f207-211 cluster); other 139 frames REDUCE overlap vs rest
- [x] Step 4: Node XPBD smoke runs (landed solver, LBS-seeded, jaw-bucketed teeth SDF + lip capsules): v1 no-anchors FAILED (tip retracts 34.55mm, vol drift 13%); v2 anchors k=0.3: f165-169 clear -3.87 -> -0.49mm worst, tip corr <=5.04mm; worst frames f207/208/228/314: -3.66 -> -1.22mm worst (f228), tip corr <=4.30mm. Residual fails -0.2mm acceptance (signed-SDF broadphase misses nodes beside open tooth row). Full 158-frame run SKIPPED by decision: smoke characterizes the solver; Python exact/surface evals are authoritative per-frame. Seed volume finding: v3 pose stretches tet +41% (early) to +178% (peak) — hydrostat violation, needs protrusion drive
- [x] Step 5: tongue_eval.json delivered (158 frames, task schema + authoritative exact/surface/tri-tri fields; probe-SDF fields flagged sdfValid=false; kinematicWouldClip = clip adds intersections beyond rest baseline, 19 frames)
- [x] Step 6: tongue_step.js delivered + VERIFIED through the real landed modules (test_step.mjs): f208 clear -3.50 -> -0.76mm, tip corr 3.87mm; f228 -3.27 -> -1.12mm, tip corr 1.58mm; 143/143 skinned verts finite. Import path fixed to ./w8w9/xpbd-tongue.mjs
- [x] Step 7: TONGUE-REPORT.md delivered + report back to parent — LANE COMPLETE

## Key numbers so far (exact geometry, kinematic v3 tongue)
- Tongue-out frames (tongueOut>0.05): 158, ranges 165-169, 179-187, 207-350. Peak tongueOut 0.912 @ f314; peak curl 1.75 @ f230.
- Worst exact surface penetration: -12.26 mm (tongue02 vs lower teeth @ f228); max exact projection delta 12.26 mm.
- Rest baselines (exact): tongue02 19.63mm clear of lower teeth; tongue04 -0.04mm (grazing at rest = anatomy).
- W10 proof discrepancy: proof f240-251 tongueSdfMm ~23.7 uniform does NOT reproduce from GLB rest (19.53/16.37/8.34) — likely clamped edge reads after 0.15rad jaw-open; "1 collision / 15.87mm" is a 0.52mm rest-relative edge artifact, not a tooth-contact measurement. Flag in report.

## Final numbers (the verdict)
- VERDICT: kinematic tongue does NOT slide with zero interpenetration — touches lower teeth on 158/158 frames, adds intersections beyond rest on 19/158 (worst +42 pairs @ f208). XPBD projection clears ~2/3 (node pen -3.87 -> -0.49..-1.22mm) but residual still fails the -0.2mm acceptance (broadphase gap, fix #3).
- BIGGEST PROJECTION CORRECTION: 12.26mm bone-envelope (DO NOT apply — wrong scale); surface-scale as applied by the step: tip corr max 5.04mm (smooth, no snap).
- ROOT CAUSE: v3 tongueOut TW uses REST parent quat -> jaw-open 30deg rotates the push 30deg DOWN into the lower teeth. Driver-frame defect. Curl contributes ~nothing.
- W10 probe SDF invalid on 158/158 frames (out-of-grid); W10 proof SDF numbers do not reproduce (clamped edge reads, 0.52mm artifact).
- PICK: W8/W9 xpbd-tongue.mjs (tet surface projection, real-teeth SDF, lip capsules, slide friction). W10 fsmp-tongue remains the bone-layer slide after its SDF is fixed.
- MODULE FIXES (reported, not patched): (1) W10 SDF too small -> per-jaw rebuild from real teeth; (2) driveTongue needs protrusion input; (3) 'closest' broadphase must not use signed grid sample; (4) attachTongue needs head-frame option; (5) buildMouthSDFs padding hardcoded 6mm; (6) v3 TW drivers must use current jaw/head frame.

## Artifacts (final)
- tongue_eval.json (125,129 bytes, 158 frames), tongue_step.js (11,640 bytes, verified), TONGUE-REPORT.md (19,739 bytes)
- tongue_eval_raw.json, surface_eval.json, tritri_eval.json, bone_matrices.json, xpbd_smoke2.json, xpbd_worst.json
- eval_tongue.py, eval_surface.py, eval_tritri.py, run_xpbd.mjs, test_step.mjs (reproducers)
- w8w9/ (landed W8/W9 files fetched from main: xpbd-core/tongue/skin.mjs, tests, tet+mouth+probes+report)
## Next step
NONE — lane complete. Report delivered to parent.
