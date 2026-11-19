# W5 De-Jitter — Hook v3 Arm/Hand Cleanup (2026-11-17)

Child lane of the HOOK-TEST program. Job: ONLY the arm/hand de-jitter.
No video rendered, no PR — outputs go to the parent lane's workdir.

## Deliverables (this directory)

| file | what | size |
|---|---|---|
| `arm_cleaned.json` | cleaned arm channels, 391 frames, same schema as the input `arm` field (`wrist` / `palm{x,y,z}` / `curls{thumb,index,middle,ring,pinky}`); drop-in replacement: `arm_cleaned["arm"][i]` replaces `frames[i]["arm"]`. Also carries `plant` (180 frames) + `hand_ok` per frame. | 263,133 B |
| `dejitter_metrics.json` | full before/after numbers, stage reports, gate | 34,306 B |
| `run_dejitter.py` | the driver (imports the landed W5 modules as-is from `w5/`) | |
| `world_replica.py` | offline replica of harness `poseArm` wrist-world math (GLB rest FK) | |
| `w5/` | landed W5 modules fetched from main, unmodified | |

## What ran (W5 PIPELINE.md stage order A6 — no skip, no reorder)

0. **POP REPAIR** (`pop_repair.py`, before any filter). Wrist in metres, 25 mm
   threshold: **0 frames flagged, 0 repaired** — the input is already the
   run-3/4 arm repair (65f/7 clusters), so the detector correctly finds
   nothing new. Curls: max |Δcurl| plateau flags at 0.6 rad — **1 frame
   repaired [145,146)**. Palm: direction pops at 8°/frame — 39 frames per
   column flagged (clusters f57–74, f105–116, f143–158, f356–365), Hermite
   bridged + Gram–Schmidt re-orthonormalised. Net palm rotation across the
   arrival cluster f143→158 is **preserved: 28.0° raw → 31.8° cleaned**
   (Hermite keeps the endpoints; the genuine reorientation is not eaten).
1. **GAP REPAIR** (`gapfill.py`, `hand_ok == False` are holes). 35 untrusted
   frames in 2 runs: **[116,141) 25f — REFUSED, not filled** (long gap, per
   pipeline rule; shipped values are the solve's own interpolation,
   `hand_interp=True`); **[354,364) 10f — Hermite bridged** (wrist + curls
   10f, palm 30f = 10f × 3 columns).
2. **FILTER** (`filters.py`, One Euro). Wrist in metres, profile **wrist
   2.0/0.12**; palm as quaternions (sign continuity, renormalised), profile
   **wrist 2.0/0.12**; curls in degrees, profile **finger 2.5/0.15**
   (gentlest). Amplitude retention (range-vector): wrist **0.987**, curls
   **0.996** — real motion survives.
3. **PLANT + IK** (`footlock.py hand_plant` + `retarget_noamp.py` two-bone
   IK). Plant runs derived from the **pre-filter wrist**: `hand_ok` AND
   sustained clip-space wrist speed < 5 mm/frame for ≥ 4 frames, kept only
   where they overlap the hook beat f144–355. **5 runs, 180 frames:
   [165,194), [195,208), [210,287), [288,341), [342,350)** — each pinned to
   its own run-median anchor (pre-filter positions, per the footlock anchor
   rule), 3-frame ramps. Excluded low-speed runs outside the hook beat
   ([3,54), [74,106), [373,385), [386,391)) are rest/idle holds, not cheek
   contact — reported, not planted. Elbow re-solve is the harness's
   `poseArm` two-bone IK at render time; verified offline here with
   `footlock.two_bone_ik` (same math) — see elbow section. No shoulder
   exists in the clip; none was invented.
4. **RETARGET** — AMP-off, primaries only: identity pass-through.
   `retarget_noamp.py` has **no amplification path at all** (verified by
   grep); 0 secondaries generated. No GLB written (no shoulder/elbow in
   the clip to retarget onto).

**Adaptation (documented):** the W5 pipeline takes body-solve JSON / BVH /
GLB; the hook clip's arm data is wrist + palm + curls, not body-solve
JSON. So the stage *functions* were run directly on the wrist/palm/curl
signals (same modules, same order, same thresholds), not via
`cleanup_pipeline.clean()` / `repair_doc()` (which need `refWrist` /
`ua/fa/hd` keys the clip does not carry). The cleaned output keeps the
input schema (391 frames, wrist/palm/curls) so the parent harness drops
it in.

## Before / after — wrist jump (hook beat, jumps f143→144 … f355→356)

| space | before median / p95 / max (mm) | after median / p95 / max (mm) |
|---|---|---|
| **clip-space** (wrist signal, IOD 42.36 mm) | 1.62 / 7.91 / 15.77 | **0.00 / 5.07 / 6.96** |
| **world, harness IOD 67.15 mm** (what the render does) | 2.63 / 12.38 / 28.35 | **1.74 / 8.49 / 14.39** |
| **world, solve IOD 42.36 mm** | 1.82 / 7.81 / 19.22 | **1.19 / 5.47 / 10.61** |

Wrist jerk RMS (clip-space): 102,364 → **20,260 mm/s³ (−80%)**. World
(harness IOD) jerk: 162,223 → **35,737 (−78%)**. Overall clip-space:
median 1.87 → 0.78, p95 10.57 → 6.92, max 20.03 → 14.16 mm.
Gate: world wrist-jump p95 (harness IOD) **8.49 mm ≤ 18 mm — PASS**;
retention 0.987 / 0.996 ≥ 0.90 — PASS.

Palm orientation jerk (deg/s³): x 212,077 → 25,979; y 201,024 → 45,666;
z 182,824 → 26,899. In the plant window: x 54,743 → 14,402;
y 46,777 → 12,439; z 64,678 → 14,005. Finger curl jerk (deg/s³):
thumb 147,819 → 73,196; index 228,248 → 155,057; middle 187,136 →
126,523; ring 193,836 → 127,958; pinky 203,069 → 127,914 (gentler
reduction by design — the finger profile is the gentlest).

Per-stage wrist displacement (clip-space, clean vs raw): pop 0.0 mm (max
~0); gap max 27.3 mm @f356 (the [354,364) bridge); filter max 32.5 mm
@f363 (One Euro shift on the fast tail return, compounding the bridge);
plant max 18.2 mm @f168; total max 36.6 mm @f360. All attributed, no
unexplained moves. Plant-window wrist displacement (world, harness IOD):
median 6.5 / p95 20.9 / max 28.0 mm — the pinning itself.

## Does the pull survive? (fingertip check — the parent's FSMP poke follows the fingertip)

Fingertip world position via FK hand skeleton (Adri hand geometry) +
palm frame, harness IOD, plant window f165–350:

| | raw | cleaned |
|---|---|---|
| p5–p95 range (vector) | 81.1 mm | **79.7 mm** |
| path length in window | 989.0 mm | **466.9 mm** |
| net displacement f165→f350 | 62.8 mm | **57.8 mm** |
| hook-beat jump med / p95 / max | 4.76 / 21.21 / 51.35 | **2.09 / 12.64 / 29.19** |

The motion envelope is intact (range 81→80 mm, net travel 63→58 mm)
while the wandering path is cut by more than half — the pull is live,
the jitter is not. (A draft of this check transposed the palm matrix
and reported 66.6 mm raw range; caught by direct recompute, fixed in
`run_dejitter.py` — the palm columns are the basis vectors, no
transpose. The net-rotation check was unaffected: rotation angle is
transpose-invariant.)

## Elbow anatomy check (owner's rule: elbow folds FORWARD, forearm toward the chest/face)

Offline two-bone IK (`footlock.two_bone_ik`, harness pole
`[-0.30,-0.42,-0.28]`, L1 259.5 / L2 262.6 mm from the GLB rest pose,
shoulder constant — verified drift 0.0000 mm). Forearm-forward
violations: raw 12 frames, cleaned **11 frames, ZERO in the hook beat
f144–355** (raw had one in-beat violation, f158 — fixed by cleaning).
The remaining violations are all in f59–65 and f361–364 — the pole
degeneracy zones below. **Anatomy gate: PASS.** Flexion stays bent
(127–152° raw, 129–150° cleaned; never straight, never flipped).
Elbow frame-to-frame jump: median 4.82 → 3.02, p95 33.0 → 26.4 mm.

**Pole degeneracy — pre-existing, flagged, NOT fixed by this lane:**
where the shoulder→wrist axis is nearly anti-parallel to the pole
(`|perp|` < 0.35: f0–50 idle, f54–63, f359–371), the elbow side is
ill-defined — millimetre wrist changes flip the elbow hundreds of mm.
Raw elbow jumps max 190 mm/frame there; cleaned max 210 mm/frame.
Clean-vs-raw elbow displacement max 418 mm @f362 is the two sides
landing differently inside this degenerate zone, not a cleaning error.
The parent harness will show the elbow swinging at f55–64 and f356–367
regardless of wrist cleaning; fixing it needs a harness pole change
(different pole, or pole blending through the degenerate arc), which is
out of this lane's scope — I did not touch the pole.

An earlier draft of this check also required the elbow to sit BEHIND the
shoulder's frontal plane. That criterion is WRONG for this pose and was
dropped: it fails on 364/391 RAW frames of the v3 data that passed
own-eyes — the pole puts the elbow forward of the shoulder plane by
construction when the hand is at the face (arm folded tight,
d ~130 mm vs 522 mm reach).

## Open mismatches — reported, not papered over

1. **R2 world baseline not reproduced.** My offline `poseArm` replica
   (validated: reproduces a slow full-tree GLB FK exactly, shoulder
   drift 0) gives hook-beat world wrist jump 1.82/7.81/19.22 mm at IOD
   42.36 and 2.63/12.38/28.35 at IOD 67.15. The R2 published baseline
   is 2.98/18.27/26.52. Eight replica variants × five windows, plus
   clamped-wrist and fingertip variants, all failed to reproduce it;
   `solve_hook_r4.py` / `verify_hook_r4.py` are not on disk to compare
   against. Before/after in this report uses ONE consistent method on
   both sides, so the improvement ratio is valid — but **do not claim
   the cleaned clip beats the R2 baseline in absolute terms** until the
   parent reconciles the verify method.
2. **IOD discrepancy.** Solve wrist unit 42.36 mm (parent's clip-space
   conversion; reproduces the parent's clip numbers: median 1.61, max
   14.03) vs GLB eye distance **67.15 mm** (the harness's `__adriIOD`,
   measured from `Adri_small.glb`). The harness renders with 67.15.
   World-space is therefore reported at both IODs, primary = harness
   67.15 (render truth).

## W5 module fix needed?

**None.** No landed module was edited and none needs a patch for this
clip. One watch item, measured, not a fix request:
`pop_repair.detect_direction_pops` has no return-verification (its own
docstring says so) and flagged 39 frames/column including the genuine
hand-arrival reorientation — but the Hermite repair preserved the net
rotation (28.0° → 31.8°), so no harm on this clip.

## Verdict: will the hand still jitter at the cheek?

**No — not in the plant.** The wrist is pinned to measured per-run
anchors mid-plant (clip-space median jump 0.00 in the hook beat), the
fingertip still travels the full pull (58 mm net, 80 mm range) with its
jumps halved, and the elbow folds forward with zero in-beat violations.
What remains is (a) real motion at the run boundaries and the
arrival/departure (p95 5.07 mm clip / 8.49 mm world), (b) residual palm
orientation jitter (jerk down ~75–87% but not zero), and (c) the elbow
swinging in the degenerate zones f55–64 / f356–367, which is a harness
pole problem, not tracker jitter — it will show in the video at the
tail and pre-hook no matter how clean the wrist is.

Note on gates: this lane renders no video (per brief), so the owner's
watch-the-whole-video rule (2026-11-17 ~06:21) applies at the parent's
own-eyes video gate on the hook-FSMP renders, not here. My gate is
numeric + the offline IK/anatomy check above.
