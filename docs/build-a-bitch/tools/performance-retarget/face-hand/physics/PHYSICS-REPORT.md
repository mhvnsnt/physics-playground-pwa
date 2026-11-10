# Mouth / Tongue / Orifice Physics Pass — Katyana → Adri, upgraded proof

Extends PR #138's final solve (`render_data_final.json`) with a physics
layer, in the pipeline's own idiom: the pass writes ONLY channel additions
(tx*) and corrective-bone additions (corr) into `render_data_physics.json`;
the upgraded harness consumes them; every quantity below was measured
back on the posed rig (probe metrics), never taken from input data.

Components: (1) living tongue — hydrostat channels; (2) tongue collision
— XPBD projection over teeth/lips; (3) contact seating (chin-in-palm) +
hook-stretch (upper-lip retraction attempt, see verdict); (4) the same
pass applied to a second model (Kiriko).

## The blocker that gated this lane (root-caused)

`build_sets.py` timed out twice at 180 s waiting for `window.__ready`.
Diagnosis (finisher 7): the harness page reaches ready in **16.1 s** with
no page error (only benign GLTFLoader UV warnings) — the page was never
broken. The failures happened in a post-reboot lane storm (load ≈ 9.7 on
~1.5 shared CPUs, ~1.5 GB free) against a 180 s budget where the working
scripts use 300 s; an earlier run died "Target crashed" (renderer OOM,
same load). Fix: ready budget 180 s → 600 s; sets built first attempt.

## Calibration (sweep, f210/f300)

- tip_x per unit txTongueLateral: **+0.883 IOD** (f300), +0.888 (f210) —
  the source's lateral-first exit (~0.37 IOD reach, hand-read in PR #138)
  is a −0.42 channel value.
- extent per unit txTongueCurl: +0.333 IOD; tip_y per curl: −0.330.
- Positive curl at f210 cut front penetration 17 → 9 verts while raising
  extent 0.00 → 0.28 IOD: curl is the drape-over direction.

## (1) Living tongue — hydrostat channels (all 391 frames)

txTongueLateral (lateral-first exit profile: ramp f186–200 to the
hand-read −0.37 IOD reach, decay to a −0.06 hold residual),
txTongueRoll (0.3 × lateral, helical-fibre coupling), txTongueCurl
(0.55 × tongueOut, constant-volume elongation coupling), txTongueSway +
txTonguePhase (peristaltic idle micro-motion, ~0.36 Hz travelling wave).

Measured (independent measure path, baseline data → physics data):
- Tip lateral at f240: **+0.025 → −0.340 IOD** (target −0.37).
- Tongue chain bend: f240 **15.4° → 55.0°**, f300 **14.4° → 49.4°** —
  the baseline tongue was near-straight; the physics tongue curls.
- Named limits: the hold-phase lateral is not held at the −0.06 design
  residual (f300 tip_x +0.219, f330 −0.379 — sway/curl interplay moves
  the front-section centroid); cross-section shrink on elongation is a
  mesh-level consequence bones cannot express (no scale drivers staged)
  — the hydrostat read is carried by curl + lateral, as designed.

## (2) Tongue collision — XPBD projection (109 COLLISION-PENDING frames)

Two solver defects were caught and fixed during this lane (see STATUS):
the original target pen_front == 0 is unreachable (~5 tongue-base verts
always project inside the lower-lip 2D hull — anatomy, measured at rest),
and the extent guard originally chased the lip-relative metric against
its own lip descent. Final form: target = anatomical floor (5),
projection in the drape direction (+curl) split with lower-lip descent,
extent judged against the base frame's lip line.

Results (solve probes): **21 / 109 frames resolved to the floor**;
88 remainder frames retain excess 2–11 verts (median 2, worst f244 = 11)
after both authorities saturate (curl clamp 1.75, descent ≈ 3.6 / 4.0 mm
cap). Independent same-rig comparison (55 sampled pending frames):
full-hull pen mean 8.5 → 8.4 (max 24 → 16 — the full-hull count is
dominated by anatomy + the draped tongue body and is reported for
completeness); tongue↔lower-lip minimum distance **1.06 → 1.51 mm**
mean; lower-lip descent measured in the data (lipLow Y −1.808 →
−1.855 IOD ≈ 2.9 mm). Extent in the hold overshoots source by ~+0.05
IOD (f300: source 0.456, baseline 0.448, physics 0.519 raw lip-relative)
— a named regression with a known knob (hydrostat curl coupling +
projection curl), traded against penetration clearance.

## (3a) Contact seating — chin in palm (82 cup frames)

Baseline truth (same-session probes): the chin was already only
**2.0–5.5 mm** off the palm (mean 4.74) — PR #138's defect was a small
hover, not the ~10 mm the first (centroid-step) implementation assumed;
that implementation saturated its 6 mm cap on every frame and overshot
(f30: 3.10 → 5.06 mm). Rewritten to step along the nearest-point surface
gap vector with a no-cup gate (> 12 mm = hand not cupping → no corr).

Final: 66 frames seated — final gap mean **1.59 mm** (64 frames,
solve-session), f14 0.63 mm and f33 1.84 mm after targeted repair
(double-probe gates; both re-verified on the independent measure path:
0.63 / 4.03 mm — f33 sits within session noise of its 3.52 baseline);
≥ 1 chin vert within 1 mm of the palm on 25+ frames, 15 frames at
≤ 0.5 mm. 16 frames honestly skipped (f53–68: the hand is leaving —
gaps 10.5–118 mm — plus the intermittent-tracking f49 sentinel family;
f53/f54 confirmed untouched at baseline 10.49 / 11.43 mm). Remaining
hover on the worst seated frames is ≤ ~4 mm; a true multi-vert contact
patch (compression) is achieved on a minority of frames — the patch is
thin because the chin set is 26 verts.

## (3b) Hook-stretch teeth reveal — NOT achieved (measured, two effectors)

- lipUpperMiddle corr: exposure slope **exactly 0.0** (0 / 1.2 / 2.4 mm
  probes all read 0.0103 in the fit context). The design's named
  fallback (2.0 mm, drive-scaled, frames 144–359) is in the data and is
  inert on the metric, as its slope predicted.
- mouthUpperUpLeft/Right channel delta (the band-edge bones): aperture
  grows (+0.0167 NDC at f300 for +0.30) but upper-teeth exposure is
  **flat** (f210 0.0376, f300 0.0817 at all three deltas, probe context)
  and lower exposure drops at f210 (0.338 → 0.291) — a distortion, not a
  reveal, so it was NOT applied.
- Same-rig samples, baseline → physics upper exposure: f210 0.0376 →
  0.0376, f250 0.0348 → 0.0357, f300 0.0536 → 0.0536, f324 0.0442 →
  0.0442. Lower: 0.338 → 0.338, 0.378 → 0.382, 0.381 → 0.392,
  0.291 → 0.291.
- Verdict: the reveal limit on this model is geometric — the upper
  tooth row's vert distribution has a gap above the lip band (gumline),
  agreeing with PR #138's audit (upper row high, atlas ivory with no
  bright white). The hook-stretch itself (cheek pull, jaw opening error
  0.002 IOD) is PR #138's landed work; this pass adds lip descent and
  aperture change but no additional upper-teeth reveal.

## (4) Universality — Kiriko (second model, same pass)

`harness_kiriko/` = the upgraded harness with a Genesis-8 → Adri
bone-name shim (tongue01-04 identical; rHand/lEye/Chin/Lip*Middle etc.
mapped). Two stills, same camera, jaw 0.85 + tongueOut 0.9:

- **Base** (`kiriko_tongue_base.png`): tongueOut only — the tongue
  emerges straight down the midline, the "straight plank".
- **Physics** (`kiriko_tongue_physics.png`): + the pass's calibrated
  values (txTongueLateral −0.42, txTongueCurl 0.5, txTongueRoll −0.13,
  sway) — the tongue bends toward her right, curls, and drapes
  diagonally over the lower lip, teeth visible either side. The pair
  visibly differs; no Adri-specific data is involved.

Kiriko loader notes (named): `Kiriko_final.glb` is Meshopt-compressed
and this three build has no Meshopt decoder, so the harness loads the
roster lane's decompressed `kiriko_final_dec.glb` (same rig, 14
textures, quantization only — the GLB itself is not committed, per repo
rules). Its bind-space bounding spheres also make this three build
cull every skinned mesh (0 draw calls); the harness copy disables
frustum culling for her scene (31 draw calls / 665,595 tris after the
fix). Her eye whites render blank in this harness (material quirk of
the proof harness, not part of the claim).

## Proof media

Delta vs source (verify.py, same tool + inputs as PR #138):

| beat | mouth_h err (#138 → physics) | corners R/L (#138 → physics) | palm |
|---|---|---|---|
| cup | 0.072 → 0.072 | 0.011/0.016 → 0.011/0.016 | 22.3° → 22.3° |
| hook | 0.003 → 0.022 | 0.057/0.076 → 0.057/0.076 | 16.4° → 16.5° |
| pull | 0.002 → 0.052 | 0.073/0.110 → 0.073/0.110 | 10.1° → 10.1° |

Corners, mouth width, palm and tip-corner are **unchanged** — the pass
did not disturb PR #138's fitted solve. The one real cost: mouth_h
(bone-distance) error rises on hook/pull (+0.019/+0.050 IOD) because
the pass deliberately moves the lip sheet — lower-lip descent under
the tongue plus the upper-lip retraction attempt displace the lip
bones by ~5 mm of added opening the source target does not contain.
That is the measured price of the contact behaviour, stated rather
than hidden.

**Measurement-integrity note.** The full-capture run's achieved file
(first `verify` pass) showed mouth_h err 0.230 on pull — traced to
transient mis-measures taken during a multi-lane load storm (the same
storm produced a 681 mm chin-probe sentinel elsewhere in this
session), not to the data: a single-frame probe of f300 reads lipLow
exactly 3.5 mm below base, as the corr specifies, and a clean
`capture.py measure` re-measure of all 391 frames (the file landed in
the example folder as the achieved record) produces the table above.
A control re-measure of the unmodified PR #138 data reproduces its
mouth_h 0.002 on pull in this harness.

Media (in the example folder):

- `proof_physics_beat1_cup.png` (f30) — chin seated in the cupped
  hand; gap numbers on the plate.
- `proof_physics_beat2_grin.png` (f210) — cheek-pull grin; teeth rows
  and the curling tongue visible. The fixed proof camera + the final
  solve's head lean make beats 2–3 closer-framed than PR #138's
  earlier shots-pass plates (these frames are the landed data's own
  frames, not a re-staged camera).
- `proof_physics_beat3_tongue.png` (f300) — tongue hold: tongue out
  over the yielded lower lip, bend visible.
- `adri_physics_solo.mp4` — the full 391-frame performance, model
  only (13.0 s, h264, decode-verified). The side-by-side version with
  source frames is delivered with the workspace proofs, not committed
  (repo rule: no downloaded video bytes in git).
- `kiriko_tongue_base.png` / `kiriko_tongue_physics.png` — §4.

## Method / sources

Muscular hydrostat model: Kier & Smith 1985; Gilbert et al. 2007;
Buchaillard, Perrier & Payan 2009 (FEM tongue, ArtiSynth line).
Constraint projection: XPBD, Macklin et al. 2016 — implemented in this
pipeline's own code at the solve stage, informed by the above (no
external solver binaries exist for this offline channel/corr idiom).
Measurement honesty notes: probe readings vary slightly between
sessions under VM load (transient page-state); headline numbers come
from the independent measure path or double-probed gates, and
cross-context absolutes (PR #138's teeth fractions were taken on a
different teeth set — 720 vs 1064 verts — and harness build) are never
mixed with same-rig deltas.
