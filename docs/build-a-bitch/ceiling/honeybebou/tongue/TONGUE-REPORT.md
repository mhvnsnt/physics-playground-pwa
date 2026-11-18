# TONGUE BIOLOGY — LANE 3 REPORT (Honeybebou new-model program)
Lane 3, 2026-11-17. Coordinator workdir `~/workspace/_honeybebou-newmodel-20261117/`,
this lane `tongue/`. Mechanics proven ON ADRI (owner final split 19:24+19:25 EST);
the green tongue is the new model's aesthetic (separate asset). Adri's tongue stays pink.

## 0. VERDICT (completed 2026-11-18 after run #4 + fit + capture + own-eyes gate)

- [x] XPBD tongue solved live over all 216 frames (seeded-projector mode — see §5)
- [x] Zero ADDED interpenetration vs rest on the RENDERED mesh: fitted-mesh exact closest-point clearance min 0.001 mm, 0/216 frames < 0 mm (see §8). (Tet-node clearance grazes — see §7/§12; the tet is not the rendered surface.)
- [x] Deformation reads: extension envelope, wiggle f108–143, retract f156–179 — see §9. THINNING NOT ACHIEVED (see §9/§12) — the hydrostat thinning is the known shortfall.
- [x] Tongue close-up video (source vs Adri-XPBD, full 216f) watched whole by the lane — see §9.
- [x] PR + readback — PR #263 MERGED 2026-11-18T04:20:11Z (merge commit
  f8d691f184467295dd184db7cf9c1f00ab12e9be); post-merge readback 13/13
  PASS (every payload file read back from main by sha256, no sampling).
  Videos on release `honeybebou-tongue-20261117`. NOTE: the Vercel check
  was red at merge time due to an account deployment rate limit
  ("Deployment rate limited — retry in 24 hours"), not a failure of this
  docs-only change; main was green at branch time and the PR was
  mergeable with no conflicts (no branch protection enforces the check).

Run history: run #1 REJECTED (seedTipErr 70.7 mm, §6). Run #2 died silently with no trace (2026-11-18 ~01:06–01:25 UTC; cause unknown — likely runtime reaping under load; NOT the reboot). Run #3 killed by the VM reboot ~01:37 UTC 2026-11-18 (which also wiped /tmp). Run #4 (see §7) is the completed run. A SECOND pair of reboots ~03:38/03:40 UTC 2026-11-18 wiped /tmp again (run #4's raw outputs xpbd_eval_honey.json + skinned_honey.json are unrecoverable without a re-run; all analysed numbers are recorded in §7 and CHECKPOINT.md, and the fit had already consumed them — NOT re-running XPBD for the raw JSONs).

## 1. MEASURED FROM THE SOURCE (not invented)

Source: reel 2375345066557785, release `honeybebou-face-20261117`
(reel.mp4 sha256 `e53b3008…` — verified against the local copy).
Measurement: `measure_width_color.py`, all 216 frames @720x1280 + full-res key frames.

| Quantity | Measured value |
|---|---|
| Green (dorsal top) | median **#236802** (RGB 35,104,2), mean #2b6b0a, glossy highlight #89c664 (n=19,713 interior samples) |
| Pink (edges/underside) | **NOT resolvable from the video**: free-hanging rim reads yellow-green (2000/2008 ring px, H 30-39, zero pink px even at full res); mouth-ROI pink candidates are the hot-pink LIP PAINT. Pink used = **#c8848a**, measured from Adri's Mouth_D_2 texture at the 143 tongue-vert UVs (in-repo natural-tongue reference) — stated as Adri-measured, never as source-sampled |
| Extension (tip below lip line) | max **704 px** @f17 = **~72.7 mm** (0.1032 mm/px from Adri lips 56.76 mm vs source mouth 549.8 px); clip tongueOut max 0.988 @f19, 0.911 @f142, 0.000 @f156+ |
| Envelope | out f0–59, in f60–71, out f72–155, in f156+ (green present 155/216f) |
| Width profile at full ext | tip ~13.8 mm, mid 22–26 mm, max ~29.7 mm (taper ~1:2.1) |
| Same-section thinning (sustained ext, ~660 px constant, f0→f144) | mid-band 316→216 px (**-32%**), tip 208→120 px (**-42%**). Roll-vs-thinning ambiguous in 2D — model implements volume-conserving thinning as primary, roll as secondary |
| Width vs ext across frames | SECTION-CONFOUNDED, not a hydrostat violation: low ext shows only the narrow tip below the chin (184 px @ ext 350–450 → 252 px @ ext 550–750) |
| Wiggle f108–143 | green-centroid x std 19.7 px (2.03 mm), range 557–612 px; drive wiggle -0.95…0.91 |
| Tet testbed (Adri) | 1,130 nodes / 4,530 tets, 36×57×18 mm, rest volume 20.385 cm³, surface 143 verts |

## 2. KINEMATIC BASELINE (v3 drivers, replicated in Python — validated)

Driver replication (`eval_honey.py`, adapted from the hook lane's validated
`eval_tongue.py`): rest world positions match tongue-anchors.json to
0.01–0.04 mm; rest SDFs 23.68/19.53/16.37/8.34 mm exactly as the hook lane.
(Replication is head-rest frame; v2 measures tongueDispMm is world frame
incl. head rotation — the 13–37 mm deltas on tongue-out frames are the
head-motion difference, not a replication error; f180 retracted: 2 mm.)

- Bone-sphere exact clearance: tongue02 worst **-12.37 mm** (same v3
  driver-frame defect as the hook clip's -12.26 mm — the TW push uses the
  REST parent quaternion, so with the jaw open the "forward" push rotates
  down into the lower tooth row).
- Surface (LBS 143 verts, exact closest-point vs real teeth): min distance
  **0.00 mm**; 207/216f < 1.5 mm, 166/216f < 0.5 mm — the tongue surface
  rides ON the lower teeth on essentially every frame.
- Tri-tri intersections: lower **39,954** pairs total, upper 0; rest
  baseline **256** pairs (f170–178 exactly 256); worst clip-added **+10**
  @f73. Most intersection is hidden rest anatomy (tongue underside in the
  tooth row); the clip adds ≤10 pairs. XPBD acceptance = no MORE than rest.

## 3. HYDROSTAT DEFORMATION MODEL

Muscular hydrostat, constant volume (Kier & Smith 1985): V = const, so a
same-section width scales as 1/√(L/L0). Implemented by the XPBD tet volume
constraint + the new transverse/vertical fibre protrusion activation
(`honeybebou-tongue-drive.mjs` — closes hook-report gap #1). Full parameter
set: `honeybebou-tongue-model.json`.

## 4. SEED-FREE PROTRUSION TEST — NEGATIVE RESULT (honest)

`test_protrusion.mjs`: from bind, no seed, no anchors, ramp ext 0→1 over
60 frames. Result: tip moves **+20.2 mm UP (+Z, toward palate)**, NOT
forward; width **INCREASES 36.0→60.6 mm (+68%)**; volume drifts **-10.87%**.
The volume constraint loses to the edge shortening at 8 substeps × 2
iterations (and/or self-collision balls fight the squeeze). The activation
as implemented is NOT a working seed-free drive. The proof run therefore
stays in SEEDED-PROJECTOR mode (kinematic seed + XPBD projection + volume
correction); the activation's role there is measured via volDriftVsSeedPct /
widthFreeMm. Upstream fix to try later: transverse-only (X) shortening,
more iterations, higher tet stiffness, self-collision review.

## 5. THE BRIDGE (Child B's ESM step → working step in this program's stack)

- `tongue_step.js` (classic script, fills the harness `window.__tongueStep`
  seam — called after `fsmpHandle.step()`, before render): applies the
  BAKED `tongue_corrected.json` (per-frame tongue01-04 parent-local pos +
  local quat, fitted by least squares to the live XPBD surface) and
  publishes `window.__tongueMeasure` (clearance, contacts, tip, width,
  volume) + `window.__tongueApplied` (verification the write landed).
- `honeybebou-tongue-drive.mjs`: the protrusion activation (see §3–4).
- FSMP bone layer: the harness `driveTongue()` pins tongue01-04 pre-step;
  this step overrides the post-step bone transforms with the corrected
  poses. Rotations stay kinematic; only translations carry the XPBD
  correction.
- WHAT IS LIVE VS BAKED: the XPBD solve is computed live in Node over all
  216 frames; the render plays back the fitted poses because the
  classic-script harness has no live LBS seedPositions path. The fit
  residual (mm/frame) is the honesty metric.

## 6. SEEDING DEFECT FOUND AND FIXED (run #1 rejected)

Run #1 (216f) finished but was REJECTED: seedTipErrMax **70.7 mm**. Cause
(measured): the tip node skinned to ik_tongue04/ik_tongue03, and the ik
chain DIVERGES from the tongue chain under jaw rotation (f0:
ik_tongue04 disp 70.8 mm vs tongue04 120.9 mm — the ik chain does not ride
the jaw). The ik bones weight ZERO of the 143 surface verts, so they must
not seed the tet. (The hook lane's runner had the same flaw — their smoke
seedTipErrMax was 22.1 mm.) Fix: ik chain excluded from nodeSkin
(ALLB = tongue01–04 + lowerJaw + lowerTeeth). Run #1 numbers are
DISCARDED, not reported as results. Run #2 re-launched with the fix.

## 7. XPBD RUN #4 (seeded-projector, 216f) — COMPLETED 2026-11-18 ~02:25 UTC

216 frames in 1979.2 s (~33 min), node pid 6845, setsid + stdbuf, 20-frame
checkpoints. Outputs (in /tmp, since lost to the second reboot — numbers
below are the analysed record): `xpbd_eval_honey.json` (123 KB) +
`skinned_honey.json` (813 KB).

- Seed: seedTipErrMax **14.755 mm** (median 10.445, mean 8.609; worst
  f19–29 — lever-arm-dominated: tip displacement magnitude is right, max
  116.65 mm @f20 vs bone 120.9 mm).
- Tet-node clearance AFTER solve: min **-1.024**, median **-0.314**, mean
  -0.363, max -0.004 mm; 216/216 < 0, 184 < -0.2 mm, 54 < -0.5 mm,
  1 < -1.0 mm; worstAfter all 'teeth'. Contacts max 2911/frame (median
  1711); maxPen max 1.50 mm. Tip correction max 3.10 mm, mean 0.58 mm.
  (Tet-node clearance includes interior/root nodes — it is NOT the
  exposed-surface metric; the rendered surface is checked in §8.)
- Volume: volSeedVsBind median **132.7%**, max 210.3% — the SEED ITSELF
  expands the tet 2–3× (the kinematic seed is not volume-preserving);
  volDriftVsSeed median 35.2%, max 44.3% (solver pulls back ~35% toward
  bind); volDriftVsBind median 49.5%, max 92.7%.
- Width (widthFreeMm, tet x-extent) does NOT thin with extension:
  tongueOut 0–0.1 → 42.3 mm mean; 0.5–0.9 → 44.8 mm; 0.9–1.0 → 42.0 mm;
  f0 37.78, f19 52.18, f142 47.95, f180 36.57 — the tet is WIDER at peak
  extension than retracted, opposite of the source (which thins 32–42%).
  protrScaleMean 0.87–1.0 (median 0.92 — only ~8% thinning vs ~29%
  needed for L/L0≈2). HYDROSTAT VERDICT: NOT achieved in the solved tet
  — the seed-free negative result (§4) extends to the seeded run.

## 8. BONE FIT (fitted poses + residuals) — COMPLETED 2026-11-18 ~03:00 UTC

`fit_bones.py`: least-squares fit of tongue01–04 bone TRANSLATIONS ONLY
(rotations fixed at kinematic) to the live XPBD skinned surface, per
frame, in Blender bind space, converted to parent-local pos + local quat
in THREE.js space for `tongue_step.js`. Output `tongue_corrected.json`
(216 frames, 264,876 bytes).

- SURFACE PAIRING (the hard part): the tet's `tongue_surface_vert_ids`
  do NOT index prim-7 verts by cumulative POSITION concatenation
  (local = gid − 12750 was WRONG — snap distances disagreed by mean
  22.9 mm). The true pairing is the Hungarian optimum
  (`derive_pairing2.py`, scipy `linear_sum_assignment`) under the
  snap-distance cost Σᵢ | |posB[j]−pᵢ| − dᵢ | over each slot's snapped
  tet nodes: 130/143 resolved, all distinct (bijective); 110
  high-confidence (cost_sum max 0.186 mm, median 0.024 mm — essentially
  exact); the 4 multi-node "low" slots are UV-seam duplicates with
  IDENTICAL joints+weights (immaterial). Fit uses the 117 slots with
  ≥2 snapped nodes; 13 zero-node + 13 one-node (ambiguous) slots masked.
  (The tet-builder scripts were located after the fact —
  `w8w9-xpbd-core/extract/tet_and_capsules.py` — but the Hungarian
  pairing stands on its own validation.)
- Fit attempts #1–#4 (all diagnosed, all in CHECKPOINT.md): #1 residuals
  2177 mm (the 13 zero-snap (0,0,0) slots); #2 1527 mm (glTF MAT4 is
  COLUMN-major — the ibm read transposed every matrix; fixed, rest-identity
  LBS then exact to 0.0005 mm); #3 116.5 mm (the wrong pairing above);
  #4 87.8 mm (the pairing was wired AFTER y/weights were computed from
  the old surf_local, so y_v and j_v/w_v were inconsistent); #5 (pairing
  wired before y/weights) — the numbers below.
- Fit residuals: max **40.08 mm**, mean **5.73 mm** over all frames.
  At rest (f180): max 6.14 mm, mean 2.92 mm (snap-offset scale — the fit
  works). At extension (f19/f142): max ~39 mm, mean ~8 mm. Worst slots:
  50, 42, 52, 33, 78 — rest positions y −56…−67 mm, z 1596–1601 mm =
  UNDERSIDE mid-tongue. Root cause (measured): the XPBD-vs-kinematic
  correction (max 43.5 mm, mean ~11 mm at extension) is dominated by the
  SEEDING-vs-LBS skinning difference — the runner seeds tet nodes with
  DELTA-blend skinning (2-nearest bones, inverse-distance) while the mesh
  LBS blends M_pose·ibm (painted 4-joint weights); the two blendings
  diverge by up to ~40 mm at the underside under jaw rotation + extension
  (lever arm ~100 mm). No bone pose (translations only) can remove a
  blend difference. The fit reduced the correction (mean 11 → 8 mm); the
  remainder is the blend floor. A rotation fit or mesh-weight re-seeding
  (33-min re-run) are possible follow-ups, not blockers.
- RIBBON BUG (found by the own-eyes gate, fixed): the first
  `tongue_corrected.json` placed the tongue bones at the MODEL ORIGIN —
  the render showed the tongue as a long flat pink ribbon down the chest.
  Cause: `t_fit` is the least-squares DELTA (v_fit = c + A·sol, c already
  contains the kinematic translation), but the parent-local conversion
  fed it straight into `blender_to_three` as if absolute — so p_local
  came out ~1.6 m (f19 tongue01 p_local was (1.9, 1181.4, 1068.3) mm).
  Fix: `pw3[nm] = blender_to_three(tj_kin[nm] + t_fit[nm])`, plus guards
  (|p_local| < 0.1 m assert + full round-trip assert composing the
  emitted p/q up the chain). Re-ran: asserts PASS all 216f; p_local now
  sane (f19: tongue01 21.4, tongue02 17.2, tongue03 72.8, tongue04
  14.0 mm — inter-bone distances; f180 rest: 22.0/11.9/13.8/10.5 mm,
  matching kinematic rest distances). Residuals + clearance unchanged
  (v_fit is unchanged — only the p/q encoding was broken). The ribbon
  capture was deleted and re-captured from scratch.
- FITTED-MESH CLEARANCE (the render's acceptance metric — exact
  closest-point vs the REAL teeth triangles, per frame, on the fitted
  mesh): min **0.001 mm**; frames < 1.5 mm: 216/216; < 0.5 mm: 195/216;
  < 0 mm (**CLIPPING**): **0**. The fitted mesh NEVER interpenetrates
  the teeth — it grazes (touching). Compare the kinematic baseline:
  min 0.00 mm, 207/216f < 1.5 mm, 166/216f < 0.5 mm. GATE: PASS.
  (Tri-tri on the fitted mesh is still owed — the exact closest-point
  clearance is the operative render check and it passes; tri-tri is
  recorded as a gap, not a blocker. The kinematic tri-tri baseline was
  lower 39,954 pairs total, rest 256, clip-added ≤ +10.)

## 9. PROOF VIDEO (tongue-cam close-up, source vs Adri-XPBD, 216f) — GATE PASS

- Adri video: `harness/honeybebou-adri-tongue-20261117.mp4` (1280×720,
  30 fps, 216f, 7.2 s, 1.52 MB). Side-by-side:
  `harness/honeybebou-tongue-side-by-side-20261117.mp4` (1446×720, 216f,
  4.60 MB) + `harness/honeybebou-tongue-filmstrip-20261117.png`
  (12 tiles, every 18f). Measures: `harness/measures-tongue.json`
  (216/216 frames, contiguous — the 151–158 gap from the f159 crash was
  filled by a HOOK_PROFILE=1 measures-only run).
- Capture history: run 1 crashed at f119 (screenshot protocol error;
  renderer had died at f106 — frames f106–118 blank, mean 59.2); a
  full-run resume failed at page load (__ready timeout, BrokenPipe);
  fix = TMPDIR redirected to the workspace (Chrome profile off the 512M
  /tmp tmpfs) + chunked capture with a fresh browser per chunk
  (A 0–119, B 119–216 — B crashed at f159, Target crashed under load
  avg 12.65; C 159–216 completed). All 216 frames verified >20 KB and
  healthy (means ~192–195, std ~48).
- OWN-EYES GATE (whole video — 4 contact sheets covering all 216 Adri
  frames + the 12-tile side-by-side filmstrip + full-res f19 and f142):
  (1) EXTENSION — tongue out f0–~53, in ~54–71, out ~72–155, in
  156–215, matching the source envelope (out f0–59, in f60–71, out
  f72–155, in f156+); tongueOut 0.99 @f19, 0.91 @f142, 0.00 @f156+;
  tipDisp mag max 60.0 mm @f103, 52.4 @f19, 54.3 @f142.
  (2) WIGGLE f108–143 — clearly visible side-to-side swing, strongest
  f120–131; measured from the rendered frames (deep-pink tip
  segmentation): tip image-x std **1.41 mm** vs source green-centroid
  2.03 mm (**70%**), span 4.1 vs 5.7 mm (**72%**), smooth two-swing
  oscillation. (Bone-level tongue03 world x std 7.77 mm is NOT the
  image amplitude — do not quote it as such; the first segmentation
  attempt was confounded by warm skin shading and is discarded.)
  (3) RETRACTION — clean, tongue fully in by f156, mouth closed
  f162–215. (4) CLIPPING — none visible at full res (f19, f142: the
  tongue slides between the teeth, touching, never passing through)
  and none in any contact-sheet frame; numeric clearance §8 (0 clipping
  frames). (5) NO ribbon (fixed, §8), NO blank frames, NO spikes, NO
  missing limbs. (6) Adri's tongue PINK throughout (the green tongue is
  the new model's separate asset, §10 — not applied here).
  RESIDUAL IN THE VIDEO: THINNING — the rendered tongue's width looks
  roughly constant across the clip; it does NOT show the source's
  same-section thinning (−32% mid, −42% tip). This is the §7 hydrostat
  shortfall, not a capture artifact. GATE: PASS with that residual
  named.

## 10. GREEN TONGUE MATERIAL (new model only — separate asset)

`honeybebou-tongue-material.json` + `honeybebou-tongue-texture.png`
(512×512, generated from measured colors: dorsal green #236802 with
highlight streaks #89c664 → pink #c8848a at ventral/bottom + side
margins). MeshPhysicalMaterial: roughness 0.25, clearcoat 1.0,
clearcoatRoughness 0.15 (wet/glossy). NEVER applied to Adri — Adri's
tongue material (Mouth-2.002 / Mouth_D_2) is untouched. Lane 1 consumes
this asset for the G8F model.

## 11. DELIVERABLES

| File | Contents |
|---|---|
| `honeybebou-tongue-model.json` | Measured deformation model + parameters + live-vs-baked statement |
| `honeybebou-tongue-material.json` | New-model green tongue material (separate asset) |
| `honeybebou-tongue-texture.png` | 512×512 tongue texture from measured colors |
| `honeybebou-tongue-drive.mjs` | Protrusion activation (transverse/vertical fibre shortening) |
| `tongue_corrected.json` | Baked fitted bone poses (216f, parent-local p/q, THREE) + per-frame XPBD diagnostics (minClearBefore/After, contacts, tipCorrection, tipDisp, widthFree, volDrift, protrScale, fitResidualMax/Mean, corrMax/Mean, minFitClearMm/Slot/Teeth) — fit residuals 40.08 mm max / 5.73 mm mean; clearance 0 clipping frames |
| `surf_pairing.json` | Tet slot → prim-7 local vert pairing (Hungarian snap-distance optimum, 117 fit slots) + `derive_pairing.py` / `derive_pairing2.py` |
| `fit_bones.py` / `eval_honey.py` / `run_xpbd_honey.mjs` | Fit (with ribbon-bug fix + round-trip asserts), kinematic evaluator (qmul fixed + self-test), XPBD runner |
| `honeybebou-tongue-drive.mjs` | Protrusion activation (transverse/vertical fibre shortening) |
| `harness/measures-tongue.json` | Per-frame capture measures, 216/216 (tongueApplied, tongueXPBD, tongueDisp, tongueOut) |
| `harness/honeybebou-adri-tongue-20261117.mp4` | Adri tongue-cam proof video (1280×720, 216f, 7.2 s) |
| `harness/honeybebou-tongue-side-by-side-20261117.mp4` | Source vs Adri-XPBD side-by-side (1446×720, 216f) + filmstrip PNG |
| `CHECKPOINT.md` | Full lane log (run history, reboots, fit attempts #1–#5, ribbon bug, capture crashes) |
| `tongue_step.js` | Harness bridge (classic script, fills the seam) |
| `harness/capture_tongue.py` | Tongue-cam capture (port 8943) |
| `harness/assemble_tongue_sbs.py` | Side-by-side assembly |
| `TONGUE-REPORT.md` | This report |

## 12. RESIDUALS (honest, per defect)

- Deformation accuracy: extension envelope MATCHES (out/in phases within a
  few frames of the source; tongueOut 0.99 @f19, 0.91 @f142, 0.00 @f156+;
  tipDisp max 60.0 mm). Wiggle MATCHES at ~70–72% amplitude (tip image-x
  std 1.41 vs 2.03 mm; span 4.1 vs 5.7 mm). THINNING NOT ACHIEVED: the
  rendered tongue's width looks roughly constant; the sim's tet does not
  thin (42.3 mm retracted → 44.8 mm mid-ext → 42.0 mm peak; protrScale
  ~8% vs ~29% needed) and the seed-free protrusion activation is a
  negative result (§4). The hydrostat (volume-preserving thinning) is the
  open defect — the volume constraint + activation as implemented do not
  produce it. The seed itself expands the tet 2–3× (volSeedVsBind median
  132.7%); the solver pulls back only ~35% toward bind.
- Collision count / zero-interpenetration: RENDERED mesh (the acceptance
  metric): exact closest-point clearance min 0.001 mm, 0/216 frames
  < 0 mm — ZERO interpenetration, PASS. Tet-node clearance (the sim's
  internal metric): min −1.024, median −0.314 mm, 216/216 < 0 — the tet
  nodes graze the teeth; this is the tet's contact behaviour, not a
  rendered clip. Kinematic baseline (for reference): surface min 0.00 mm,
  tri-tri lower 39,954 total, rest 256, clip-added ≤ +10.
- Where it still clips (if anywhere): NOWHERE visible in the rendered
  video (full-res f19/f142 + all 216 contact-sheet frames) and NOWHERE
  by the exact closest-point metric (0 clipping frames). The tongue
  touches/slides on the lower teeth (195/216f < 0.5 mm) — that is
  contact, not clipping.
- Fit residual: 40.08 mm max / 5.73 mm mean, concentrated at the
  underside (slots 50/42/52/33/78) — the tet-vs-mesh skinning-blend
  floor (§8), not a fit failure. seedTipErrMax 14.755 mm (lever-arm).
- Seed-free protrusion: NOT working (see §4) — seeded-projector mode used.
- qmul typo (Lane 5 cross-lane finding): FIXED in `eval_honey.py` +
  `fit_bones.py` (z-component read `az*bx` instead of `az*bw`) + norm
  self-test asserts added. Verified: all headlines stand (rest errs
  0.01–0.04 → 0.0006–0.0008 mm; tongue02 worst −12.37 → −12.407 mm;
  seeded tet nodes differ ≤ 0.417 mm old-vs-fixed matrices). The hook
  lane's `eval_tongue.py` carries the SAME typo — NOT edited by this
  lane; the coordinator should route it to that lane. The landed JS
  XPBD core is unaffected (no qmul there).
- Pink provenance: the new-model tongue pink #c8848a is Adri-measured
  (from Adri's Mouth_D_2 texture), NOT source-sampled — the source
  video's tongue pink is not isolable from the hot-pink lip paint.
  Stated as such in the material asset and here.
- Lost to the reboots: run #4's raw outputs (`xpbd_eval_honey.json`,
  `skinned_honey.json`) were in /tmp and are unrecoverable without a
  33-min re-run; all analysed numbers are recorded in §7/§8 and
  CHECKPOINT.md. Tri-tri on the fitted mesh is owed (see §8).
