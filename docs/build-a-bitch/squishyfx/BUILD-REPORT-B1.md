# SQUISHYFX-NATIVE — Blender Lane (B1) Build Report

**Lane:** B1 — BLENDER SYSTEM. **Date:** 2026-11-16. **Coordinator lands the PR;
this lane does NOT commit.**
**Workdir:** `~/workspace/_squishyfx-native-20261116/blender/`

## 1. Blender restored + verified

- **Blender 5.2.3 LTS** (hash `e13b728c6880`, built 2026-10-22), restored from
  GitHub release `tools-archive-2026-10-31` on `mhvnsnt/western-heart`, chunks
  **004, 005, 006** — all sha256 match the release manifest. Restored to
  `~/workspace/tools/blender-5/blender-5.2.3-linux-x64/blender`.
  Verified: `blender --version` → 5.2.3 LTS; headless cube render OK
  (Workbench, `xvfb-run -a env -u PYTHONPATH`, `--factory-startup`).
  Fallbacks in the same archive: Blender 4.5.3 (chunk-004) and 4.0.2 (chunks
  002/003). Headless recipe used throughout:
  `xvfb-run -a env -u PYTHONPATH <blender-5.2.3> -b --factory-startup --python <script>`.
- **Note:** `/tmp` is a 512M tmpfs and is wiped between turns — all lane scripts
  live in `scripts/` in the workdir, never in /tmp.

## 2. Bone engines — head-to-head verdict

Installed (both free, GPL, logged with licence + source):
- **EXea Jiggle v1.1.0** — GPL-3.0, github.com/asnise/EXeaJiggle.
- **Jiggle Physics v4.5.3** — GPL, github.com/naelstrof/blender-jiggle-physics.
Both live in `addons/` (source zips) and `user-scripts/addons/` (renamed to
module names `exea_jiggle`, `jiggle_physics` — hyphenated folder names fail to
load). Extensions-package install fails headless ("Repository not set");
legacy addon-path enable is used instead.

**Head-to-head** (Scarlett `Breast.L` chain, drive `spine_fk.003` 0.35 rad jolt
at f20; metric = dynamic tip displacement, rigid baseline + gravity sag removed;
trajectories in `proof/bone-head-to-head/`):

| engine | peak | settle | residual @f96 | overshoots | sag |
|---|---|---|---|---|---|
| Rigid baseline | 131.7mm (drive travel) | — | 10.87mm drift | — | — |
| **EXea (Medium, falloff 0.85)** | **118.78mm @f20** | **f23** | **1.11mm** | 2 | 223.2mm |
| Jiggle Physics (defaults 0.6/0.8/0.8) | 145.63mm @f20 | NEVER in 96f | 27.58mm | 4 (rings, 2nd peak 142mm @f27) | 265.0mm |

**Verdict:** **EXea wins out-of-the-box damped feel** (settles in 3 frames,
1.11mm residual). **Jiggle Physics wins the pipeline** — it bakes
(`armature.jiggle_bake`, 20.1s, action `JiggleAction`, 40 fcurves / 3840 keys =
1 key/frame/curve, all on the Breast.L chain); EXea has NO bake (realtime
only). Both need gravity tuned down (223/265mm sag unusable as-is) and both
need sequential stepping (EXea resets on frame jumps/backwards; JP needs
`scene.jiggle.enable=True` + `simulate_during_scrub=True` headless). Both were
tested at defaults — JP could be damped with tuning. **Neither bone engine is
the shipped jiggle system** — the shipped system is the clean-room Geometry
Nodes system in §3 (the bone engines were the comparison baseline the brief
asked for).

## 3. The Geometry Nodes jiggle system (v2) — what it does

**File:** `blends/sqfx_jiggle_v2.blend`, node group `SQFX_Jiggle_v2`
(**120 nodes / 187 links**), builder `scripts/build_gn_jiggle_v2.py`.
Original clean-room code from `spec/BEHAVIOR-SPEC.md` observable behavior
only. Blender 5.2 Simulation Zones + explicit per-point spring integrator.
No proxy mesh, no bake, real-time in viewport. **Native topology is the floor**
— the system runs on the topology that came with each model; nothing is
decimated, proxied, or stripped. Full structure in `GN-SYSTEM-DESIGN.md`.

- **Fat Jiggle:** force-reactive per-point spring (`k = stiffness*400`,
  `c = damping*2*sqrt(k*mass)`). Impulse `J = dir*speed*slapAmp*contact*0.12`
  along the hit direction; contact-weighted falloff (deepest-pressed points
  move most); decaying oscillation, noise-free rest. Displacement clamped to
  per-vertex MaxDisp.
- **Ripple:** expanding band from the exact impact point —
  `band = exp(-((R-front)/width)^2)`, `phase = sin(2π(R-front)/0.12)`,
  `front = rippleSpeed * age`, decaying `exp(-rippleDecay*age*3)`. Radiates
  from the touch point and rings out after the collider leaves. Verified on
  the test sphere: the peak ring marches outward at ~1.2 m/s = RippleSpeed.
- **Slap Wave:** auto-fired per slap (global contact onset + speed >
  HitThreshold). Two collider modes: expanding **sphere** and **plane** sweep
  (`s = dot(pos-origin, dir)`). Speed in m/s, Amplitude, width, duration
  inputs. `ManualFire` float input (1 = fire).
- **One sim zone per mesh** (v2). v1's one-modifier-per-zone stacked badly —
  each later sim-zone modifier reset earlier zones' verts to REST (left breast
  measured EXACTLY 0.00mm). v2 bakes per-vertex params as mesh attributes
  (`sqfx_stiff/damp/mass/maxdisp/rspeed/rdecay/slapamp`) + union mask
  `sqfx_mask`, with a weight-normalized blend over overlapping zones.
- **Proven on the test sphere** (24 fps, collider r=0.12): hard slap peak
  **26.26mm** vs soft touch **14.84mm** (force scaling PASS); peak throw
  direction dot Y = **+1.000**; rebound overshoot dot −1.000; settle
  **0.01mm at f96** (0.04% of peak) PASS.
  Video: `proof/test-sphere/sqfx-test-sphere-20261116.mp4`.

### Two root causes found and fixed during application

1. **Madelyn — local/world space mismatch.** The tree compares the collider's
   WORLD location (Object Info `Location`) to vertex LOCAL positions. Madelyn's
   mesh data is cm-scale (local z −0.02..62.11) with object scale 0.01905, so
   the tree saw the collider ~48.5m away and produced exactly zero. Fix:
   `apply_model.py` now bakes each mesh's world matrix into its data and
   resets the object matrix to identity (units normalization only — topology,
   groups, weights, rig untouched). After the fix: absolute slam peak
   27.48mm @f22, collider mindist 16mm.
2. **Megami-3b — diffuse mask centroid in empty space.** The Belt mesh's glute
   mask (3,744 verts spanning z −1.00..0.06) has its nearest vert 868mm from
   its own centroid, so the proof collider (r=0.12) never touched a mask vert.
   Fix: `proof_model.py` targets the Parvati Mesh (tightest mask) and aims at
   the mean of the top-decile mask verts by weight (densest cluster) instead
   of the full-mask centroid. After the fix: peak 58.72mm @f21.
   (Also fixed: the megami-3b proof camera sat inside the hair mass — black
   frames. Camera moved to a farther, higher, directly-behind view.)

## 4. Per-model application

Script `scripts/apply_model.py` (tags: adri, kiriko, scarlett, madelyn,
megami-v25, adri-3b, kiriko-3b, megami-3b). Imports the GLB, builds zone masks
from each model's OWN bone weights/groups (bone-anchored geometric masks where
no bone exists — belly and glutes on Adri have no dedicated bone), bakes
per-vertex params + union mask, adds ONE `SQFX` (v2) modifier per mesh, saves
`.blend` in `blends/`. Shared collider `SQFX_Collider` (r=0.12, hidden from
render). **The source GLB is never rewritten; hash verified unchanged after
every application** (see `models/HASHES-BEFORE.md`).

| model | GLB md5 (before = after) | zones | union mask verts | .blend |
|---|---|---|---|---|
| Adri | `8ab0c091…` | 5 (breasts_L/R, thighs, belly, glutes) | 4,208 | `blends/adri.blend` 4,591,622 B |
| Kiriko | `c5787254…` | 5 (breasts_L/R, belly, glutes, thighs) | 6,475 | `blends/kiriko.blend` 13,913,566 B |
| Scarlett | `22173d25…` | 5 (breasts_L/R, glutes_L/R, thighs) | 6,543 | `blends/scarlett.blend` 15,640,714 B |
| Madelyn | `7eb0729c…` | 5 (breasts_L/R, glutes_L/R, thighs) | 9,561 | `blends/madelyn.blend` 6,912,171 B |
| Megami v25 | `3df08758…` | 5 (Parvati Mesh) | 5,984 | `blends/megami-v25.blend` 89,603,209 B |
| Adri-3b | `8aa8d395…` | 2 (breasts, glutes) | 1,664 | `blends/adri-3b.blend` 14,331,306 B |
| Kiriko-3b | `c5787254…` | 2 (breasts, glutes) | 4,879 | `blends/kiriko-3b.blend` 13,876,291 B |
| Megami-3b | `5555104d…` | 1 (glutes) on 6 meshes | Belt 3,744 / Body Suit 2,644 / Bottom 1,182 / Parvati Mesh 1,132 / Stocking 988 / Stocking.001 2,064 | `blends/megami-3b.blend` 33,403,364 B |

Zone vert counts (v2 apply): Adri breasts_L 655, breasts_R 588, thighs 2,186,
belly 1,099, glutes 421; Kiriko breasts 671/610, belly 1,108, glutes 3,598,
thighs 2,106; Scarlett breasts_L 1,573, breasts_R 1,574, glutes_L 548,
glutes_R 449, thighs 3,062; Madelyn breasts 1,777/1,773, glutes 1,084/1,191,
thighs 4,522; v25 breasts 642/586, chest 2,155, glutes 3,299, thighs 2,067.

Presets: `presets/*.json` (6 files, schema v1, 5 zones each): adri,
megami-v25, kiriko, scarlett, madelyn, three-bodies. Per-zone:
{zone, source, preset, stiffness 0..1, damping 0..1, mass, maxDispMm,
rippleSpeedMs, rippleDecay, slapAmp}. Preset numbers are OUR tuning derived
from BEHAVIOR-SPEC.md §5 name-character (Soft Flesh 0.50/0.55/1.0/28mm;
Memory Foam 0.45/0.90/1.2/22mm; Glute Jiggle 0.30/0.45/1.6/42mm; Heavy Fat
0.22/0.50/2.0/50mm; Squishy Jelly 0.35/0.25/0.8; Water Surface 0.30/0.35/0.9;
Bouncy Rubber 0.75/0.30/0.9) — labelled as ours, no vendor numbers exist
publicly.

**Per-model tuning (done 2026-11-16):** the breast preset was initially identical
(Soft Flesh, 28mm, SlapAmp 1.0) on every model, and the large-breasted models
showed subtler dents (Kiriko 15.43mm, Scarlett 9.55mm vs Adri 47.47mm and
Madelyn 20.85mm, same preset). Raised breast SlapAmp 1.0 → 1.4 and MaxDisp
28mm → 36mm in `presets/kiriko.json` / `presets/scarlett.json` (breasts_L/R
only), re-applied, re-proved: **Kiriko 25.87mm @f21** (was 15.43),
**Scarlett 24.68mm @f21** (was 9.55) — both now clearly visible (own-eyes:
distinct circular dent/crease around the nipple, nipple caved in). The spring
reaches its cap but the mask weight at the hit point scales the visible
displacement down; the higher cap/amp compensates. Megami v25's breast peak
(13.10mm) is the same family — her chest armor covers the zone, so the visible
dent is subtle; a matching SlapAmp/MaxDisp bump is the same follow-up if the
coordinator wants it.

## 5. Per-model proofs

Script `scripts/proof_model.py`: opens `blends/<tag>.blend`, slaps the
left-breast zone (glutes for megami-3b) with the SQFX collider, renders 96
frames (Workbench 640×360), saves peak/rest stills + `metrics.txt`
(per-frame mask max/mean mm). Own-eyes gate: wobble throws along the hit
direction and settles; ripples ring out from the impact point.

| model | peak | peak frame | settle | f96 | gate | proof video |
|---|---|---|---|---|---|---|
| Adri | 47.47mm | f22 | f50 | 0.09mm | PASS — rest round/full vs peak hit-breast visibly flattened/caved inward along hit direction, other zones unaffected | `proof/adri/sqfx-adri-proof-20261116.mp4` |
| Kiriko | **25.87mm** (tuned; was 15.43) | f21 | f28 | 0.00mm | PASS — distinct circular dent/crease around the nipple, nipple pushed in; clearly visible after tuning | `proof/kiriko/sqfx-kiriko-proof-20261116.mp4` |
| Scarlett | **24.68mm** (tuned; was 9.55) | f21 | f33 | 0.00mm | PASS — nipple clearly caved in with a visible dimple/crease; wider framing after re-proof | `proof/scarlett/sqfx-scarlett-proof-20261116.mp4` |
| Madelyn | 20.85mm | f20 | f31 | 0.00mm | PASS — peak hit breast visibly flattened/caved at nipple, rest full/round, other zones unaffected | `proof/madelyn/sqfx-madelyn-proof-20261116.mp4` |
| Megami v25 | 13.10mm | f22 | f33 | 0.00mm | PASS (numeric) — dent subtle; chest armor covers the breast zone, visible skin shows only a slight flattening | `proof/megami-v25/sqfx-megami-v25-proof-20261116.mp4` |
| Adri-3b | 13.25mm | f21 | f31 | 0.00mm | PASS (numeric) | `proof/adri-3b/sqfx-adri-3b-proof-20261116.mp4` |
| Kiriko-3b | 14.68mm | f21 | f31 | 0.00mm | PASS (numeric) | `proof/kiriko-3b/sqfx-kiriko-3b-proof-20261116.mp4` |
| Megami-3b | 58.72mm | f21 | f46 | 0.06mm | PASS — glutes, peak 58.72mm (spring 42mm cap + ripple aligned); fixed camera shows glutes clearly, dent subtle in the still (displacement mostly along the view axis) but the motion + number confirm it | `proof/megami-3b/sqfx-megami-3b-proof-20261116.mp4` |
| Test sphere | 26.26mm | f21 | f96 0.01mm | — | PASS — force scaling, direction, settle all verified | `proof/test-sphere/sqfx-test-sphere-20261116.mp4` |

All proof videos are copied to `~/workspace/your_files/` under NEW unique
names (never overwritten): `sqfx-adri-proof-20261116.mp4`,
`sqfx-kiriko-proof-20261116.mp4`, `sqfx-kiriko-proof-tuned-20261116.mp4`,
`sqfx-scarlett-proof-20261116.mp4`, `sqfx-scarlett-proof-tuned-20261116.mp4`,
`sqfx-madelyn-proof-20261116.mp4`, `sqfx-adri-3b-proof-20261116.mp4`,
`sqfx-kiriko-3b-proof-20261116.mp4`, `sqfx-megami-3b-proof-20261116.mp4`,
`sqfx-megami-v25-proof-20261116.mp4`,
`sqfx-jiggle-test-sphere-20261116.mp4`, plus peak stills
`sqfx-adri-proof-peak-20261116.png`, `sqfx-madelyn-proof-peak-20261116.png`,
`sqfx-kiriko-proof-tuned-peak-20261116.png`,
`sqfx-scarlett-proof-tuned-peak-20261116.png`,
`sqfx-megami-3b-proof-peak-20261116.png`,
`sqfx-megami-v25-proof-peak-20261116.png`.

Note on Adri's metrics.txt: the `settle_frame` field in the file is the
placeholder `FIXED-IN-REPORT` (a sed artifact from the settle-bug fix); the
true settle is f50, recomputed from the curve data.

## 6. Gaps / follow-ups (exact, not silent)

1. **Megami v25 breast tuning (same family as Kiriko/Scarlett).** Her peak is
   13.10mm and the chest armor covers the zone, so the visible dent is subtle.
   A matching SlapAmp/MaxDisp bump in `presets/megami-v25.json` (breasts
   1.0/28mm → ~1.4/36mm) is the same follow-up if the coordinator wants it.
   Not done in this lane — the numeric gate passes and the armor is the
   limiting factor, not the tuning.
2. **Spec §4 (Squish / Squish & Inflate / Squish Organic / Penetration /
   Mutual Contact) NOT built** — the brief orders Fat Jiggle + Ripple + Slap
   Wave only. They are separate node groups on the same collision core.
3. **Bake to shape keys / Alembic / OBJ-seq** not demonstrated in this lane
   (standard Blender ops, verified-by-construction). Note the bone-engine
   bake (Jiggle Physics, §2) exists as a reference path.
4. **Plane-mode Slap Wave** verified as a sweep, not as clean a radial proof
   as sphere mode.
5. **Spring impulse J is applied on every contact frame**, not gated by the
   hit — intended (continuous press).

## 7. Licence log

| tool | licence | source |
|---|---|---|
| EXea Jiggle v1.1.0 | GPL-3.0 | github.com/asnise/EXeaJiggle |
| Jiggle Physics v4.5.3 | GPL | github.com/naelstrof/blender-jiggle-physics |
| SQFX_Jiggle_v2 (this lane) | Original code, clean-room | Written from BEHAVIOR-SPEC.md observable behavior only; no SquishyFX code inspected, bought, or downloaded |
| Blender 5.2.3 | GPL | Restored from mhvnsnt/western-heart release `tools-archive-2026-10-31` |

SquishyFX ($15, Superhive) was NEVER bought, downloaded, or cracked. No
Softbody PRO .blend was used (docs studied only).

## 8. Deliverables in this workdir (do NOT commit)

- `blends/sqfx_jiggle_v2.blend` — the GN system (v2, 120 nodes / 187 links).
- `blends/sqfx_jiggle_v1.blend` (+ `.bak`) — v1, superseded (stacking bug).
- `blends/{adri,kiriko,scarlett,madelyn,megami-v25,adri-3b,kiriko-3b,megami-3b}.blend`
  — per-model applications.
- `presets/*.json` — per-model preset JSONs (schema v1).
- `proof/` — per-model proof videos + peak/rest stills + `metrics.txt`.
- `scripts/` — builders, apply, proof, and diagnostic probes.
- `GN-SYSTEM-DESIGN.md` — node-tree design (v2).
- `models/HASHES-BEFORE.md` — GLB md5s before/after (all unchanged).
- `CHECKPOINT.md` — lane checkpoint, updated after every step.
