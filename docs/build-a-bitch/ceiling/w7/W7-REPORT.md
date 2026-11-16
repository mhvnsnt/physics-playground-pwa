# W7 — Cheek-Tent FEM Bake + Verlet Replay (CEILING Phase 3, defect 1)

Owner order: wire the top-level stack 100% into `mhvnsnt/physics-playground-pwa`,
Adri first. Defect 1 is the owner's top proof: the finger hooks the cheek and the
cheek must TENT + STRETCH like the source. v3 (PR #196) nailed corner drag (+8.0 mm)
but the cheek-patch drag saturates and the source's dramatic lateral tent is still
stronger. No blendshape system produces tenting — this is contact physics, not a
53rd blendshape.

## What was pulled in (not built)

| Item | Version / source | Licence | How used |
|---|---|---|---|
| FEBio | v4.13, source build from `febiosoftware/FEBio` (GitHub, MIT) | MIT — confirmed in-repo, line 1 | Offline FEM bake of the cheek patch (Ogden skin+fat, rigid-sphere finger). Precompiled binaries are login-gated at febio.org; source is MIT, so the source was built, not downloaded as a binary. |
| Ziva / ZivaRT | — | DEAD — Unity ended sales/support 2024-04-02; DNEG exclusive perpetual licence; portal/docs terminated 2024-10-02 | Methods reference ONLY (the ZivaRT offline-bake → runtime-replay pattern). No code, no downloads, no cracks. |
| AdonisFX / Houdini | — | Proprietary | Methods reference only. |
| FACS AU 13 / AU 14 | CMU FACS table (FETCH-VERIFIED) | Reference data | The tent is AU 13 (cheek puffer) + AU 14 (dimpler, buccinator) territory; the corrective layer is NAMED by those codes so W2's mapping table can pick it up. |
| SquishyFX `SQFX_Jiggle_v2` | SquishyFX lane's proven GN surface, `~/workspace/_squishyfx-native-20261116/blender/` | Lane-owned (in-repo) | Nested, not rebuilt. The W7 cheek group is the application on top of it. |

## What was built ourselves (and why)

- **Verlet replay module** (`cheek-tent-verlet.mjs`, original code): per-vertex
  spring-damper + neighbour coupling + volume compensation + raised rim ring,
  fitted from the FEBio pull curves. Built ourselves because no free pre-trained
  cheek-tent deformer exists, and the runtime answer has to be a lightweight
  three.js replay (the ZivaRT pattern), not a live FEM solve.
- **FEBio cheek model** (`adri-cheek.feb`): tet-mesh from Adri's OWN topology
  (1 midpoint subdivision of her tris — refinement, never decimation), 1205 subdiv
  verts, 2180 tris, 12472 tet4 (6236 skin + 6236 fat, after the q<0.005 sliver drop
  and the 9-tet degenerate-cluster drop). Skin 1.2 mm Ogden
  (c1=110,000 Pa, m1=9, k=c1×10); fat 2.8 mm Ogden (c1 = calibration variable, m1=23, k=c1×10).
  Rim + fat inner base fixed. Finger: rigid SOLID ball r=7 mm (Delaunay, 320 tets),
  press 3 mm then lateral drag 0–15 mm over 48 steps. Sliding-elastic contact, fric_coeff 0.8,
  tolerance 0.2 mm, auto_penalty. RCM renumbering (bandwidth 1951 → 424 nodes).
- **GN cheek-tent group** (`SQFX_CheekTent_v1`, in `cheek-tent-gn.py`): contact
  push-out + stick drag + raised rim ring + neighbour blur, on top of the nested
  `SQFX_Jiggle_v2`. Baked as additive morphs on the rest pose (the Blender file
  carries no hook performance — no arm/head animation exists in Blender).
- **Preset extension** (`squishyfx/presets/adri.json`): v1 zones verbatim +
  `face_cheek_R` (kind `verlet-cheek-tent`, FACS AU13/AU14 naming).

## Friction decision (DECISION, not measured)

STICK at the hook point while pulling — the source skin travels with the finger
and the corner drag tracks it — with slip allowed as the finger rides up the
cheek (f351–390). FEBio fric_coeff 0.8 and Verlet `stick: 0.85` carry the same
decision. Finger–cheek friction is UNMEASURED; this is decided from the source
frames, not presented as measured.

## Calibration (FEBio fat constant) — BLOCKED, bake did not run

Fat Ogden c1 disagrees ~10x across literature (0.4 kPa vs 1,167 Pa), so the bake
was set up at c1 ∈ {400, 1167, 4000, 12000} Pa with the curve matching the source hook
frames (v3 side-by-side f210/f300 + tracked.json pull) to be picked, own-eyes gated.
**The bake has NOT run**: the FEBio solve fails at step 1 (see "FEBio bake status" below).
No calibrated fat c1, no fitted Verlet params, no pull curves exist yet — the preset
stays PROVISIONAL (lane-10b starting values) and `febio-pull-curves.json` in the PR
payload must be marked as PENDING, not shipped as real curves.

- Calibrated fat c1: **BLOCKED — bake did not run (see below)**
- Calibrated Verlet params (fitVerletParams): **BLOCKED — needs the bake curves**
- Calibration frames: **not recorded — bake did not run**

## FEBio bake status (honest record — the bake is the open item)

FEBio v4.13 (MIT, source-built) is installed and the model parses and initialises.
The solve fails at step 1 under every configuration tried. Root cause, established by
bisection: the Skyline direct solver (no pivoting — the only direct solver in this
no-MKL build; LU takes >5 min per factorisation) amplifies roundoff into µm-scale
spurious Newton updates on an ill-conditioned K (thin tets at the patch's top edge
near the eye + 275× skin/fat stiffness contrast), inverting the thinnest tets.
The contact penalty regularises it (1 stable inversion with contact vs chaotic 8–744
without), but 1 tet still inverts at iteration 1 of step 1. What was tried, in order:
RCM renumbering (bandwidth 1951 → 424); contact tolerance 0.2 m → 0.0002 m;
shell finger → solid Delaunay ball (284 → 9 inversions); winding BFS flip;
q-threshold sliver drops (no drop 10 → q<0.002 2 → q<0.005 2 → q<0.01 9, worse);
tri-drop (2 → 6, worse — reverted); centroid 8-tet split (41, worse — reverted);
bulk modulus k = c1×100 → ×10 → ×3 (41 → 13 → 23 on the centroid mesh; ×10 kept);
|det|<1e-10 degenerate-cluster drop (9 tets; still 1 inversion).
**Live lead:** the `CG-solid` iterative solver (FECGSolidSolver, Hager-Zhang) got PAST
step 1 (no negative Jacobian) but failed at step 2 with "NAN detected" — the step-1
logfile contains NaN positions on finger nodes, i.e. the CG solver corrupts the
prescribed finger DOFs (diagonal preconditioner suspected). A retest with
preconditioner=0 was running at report time. If CG works, the bake runs with it;
if not, the next options are a better-shaped patch surface or shrinking the patch
top away from the eye fold (the bake calibrates fat c1 at f210/f300, not the eye zone).
The FEBio model files (`adri-cheek.feb` + `.meta.json`) ship in the PR; the pull
curves do not exist yet and must not be presented as if they do.

## Numbers — GN bake (Blender, additive morphs on top of v3 corr)

Tent peak (mm) vs the v3 pre-fade shortfall (achieved − target):

| frame | GN tent peak | v3 shortfall | active-set mean mag |
|---|---|---|---|
| f210 | 3.74 | 4.0 | 1.87 (n=5) |
| f300 | 1.94 | 5.9 | 1.58 (n=4) |
| f370 | 10.50 | 12.4 | 4.20 (n=8) |
| f390 | 13.88 | 13.7 | 4.78 (n=17) |

The GN tent runs ALONG the finger path (+Y_hf), complementary to v3 corr's −X_hf
(the patch −X_hf mean stays ~0). Frames f345–365 dip to ~0 (the finger leaves
the drag corridor — recorded honestly). Shape keys `cheekTent_f210/f300/f370`
(value 0.0) in `adri-cheek-tent.blend`.

## Numbers — Verlet replay proof (three.js harness, f150–390, 328-vert patch)

| frame | patch drag (interior mean, hf-X, mm) | tent peak (mm) | activeN | v3 patch (final-file, mm) |
|---|---|---|---|---|
| f210 | 0.03 | 4.30 | 5 | −4.3 |
| f300 | 0.03 | 4.32 | 5 | −6.4 |
| f371 | 0.01 | 5.67 | 10 | −7.7 |
| f390 | 0.11 | 5.72 | 21 | 0.0 (return fade) |

vs the v1 (172-vert) patch: f371 2.24 → 5.67, f390 1.45 → 5.72 — the patch
extension (top Y −25 → −5 mm, just below the eye) worked; f357–369 stay ~0
(finger off the cheek in transit — correct, the skin relaxes). f150 peak 7.83 mm
on 3 verts is an approach-dent quirk, not a tent.
vs the v3 pre-fade shortfalls (f210 4.0 / f300 5.9 / f371 12.4 / f390 13.7):
f210 is COVERED (4.30), f300 is short 1.6, f371 short 6.7, f390 short 8.0 mm.
The tent runs ALONG the finger path, not −X_hf (patch drag ~0.02 mm throughout) —
corr owns the lateral drag, the Verlet tent adds the path-following stretch.

Corner drag stays at v3's +8.0 mm (sc-scaled) by construction — the tent moves
skin, not bones (verified: corner R f210 identical to v3 wide f210).
Proof video: `~/workspace/your_files/adri-cheek-tent-w7-sbs-20261116.mp4`
(1620×960, [SOURCE | v3 | W7], f150–390, 8.03 s); workdir copy
`proof/adri-cheek-tent-w7-sbs.mp4` (+ `proof/adri-cheek-tent-w7.mp4`, W7 only).

Own-eyes verdict (2026-11-16, frames f210 / f371 / f390 of the SBS): **the tent
does NOT read at view size — NOT DONE.** At f210 the source shows the finger
hooking the mouth corner and pulling it dramatically sideways (the cheek tents
far out, the mouth stretches wide); v3 and W7 both show the corner dragged but
the cheek only modestly dented, and W7 is nearly indistinguishable from v3 at
view size. At f371/f390 the source shows the hand cupping the cheek (a press,
not a lateral tent) and again W7 ≈ v3. The measured tent (4.3–5.7 mm peak) is
real but far below the source's lateral tent at f210 (~13 mm of drag). The
acceptance criterion "the lateral tent reads at view size" is NOT met; this is
reported as a remaining gap, not as done.

## Measured findings (so the next lane does not re-derive them)

1. v2's spring NEVER fires on the slow hook finger (0.015 m/s << 0.5 m/s
   HitThreshold) — the sustained tent comes from the contact field, not v2.
2. A direct frame JUMP reads 14.1 mm in the GN sim — v2 hit-trigger artifact
   (finger teleports 20 mm in one sim step). Sequential stepping is the honest
   evaluation.
3. Blender Blur Attribute crushes a concentrated field: weight 0.00 → 7.05 mm,
   0.15 → 3.01, 0.50 → 1.42, 1.00 → 1.39 peak at f210. Chosen weight 0.10.
4. Smoothstep bug: the GN graph computed t², not t²(3−2t). Fixed.
5. The source SquishyFX blend carries a posed rig (armature-on moves the mesh
   ~160 mm mean off bind) — the GN bake runs on the BIND pose with Armature +
   SQFX disabled.
6. v3 baseline re-measured with the calibrate() metric (final-file values):
   corner f210 −3.4 / f300 −5.0 / f371 −4.0 (nailed); patch f210 −4.3 /
   f300 −6.4 / f371 −7.7 / f390 0.0 (return fade). The R2 report's
   −4.0/−5.9/−12.4/−13.7 are pre-fade calibrate-loop values.

## Remaining gaps (exact)

- **FEBio bake BLOCKED (the open item).** The solve fails at step 1 (1 tet inverts
  under the Skyline solver; CG-solid got past step 1 but NaN'd at step 2 — retest
  with preconditioner=0 was running at report time). No pull curves, no calibrated
  fat c1, no fitted Verlet params. The preset stays PROVISIONAL. Do NOT ship
  `febio-pull-curves.json` as real curves until the bake lands.
- **The Verlet tent does NOT read at view size (own-eyes, f210/f371/f390).**
  Measured peaks f210 4.30 / f300 4.32 / f371 5.67 / f390 5.72 mm vs the v3
  pre-fade shortfalls 4.0 / 5.9 / 12.4 / 13.7 mm — f210 covered, f300 short 1.6,
  f371 short 6.7, f390 short 8.0 mm. The source's f210 lateral tent is ~13 mm
  of drag; the Verlet tent adds ~4.3 mm of path-following stretch. Closing the
  gap needs either a stronger stick/drag in the Verlet replay (fit from the
  FEBio curves once the bake lands — the fit is the mechanism that was supposed
  to set the strength) or a larger maxDisp/stick, re-proven by own eyes.
  The GN bake's tent (f390 13.88 mm) is bigger but path-following and film-only.
- Posed-performance GN bake (head + arm animated in Blender) is a follow-up —
  the Blender file carries no hook performance; the bake is on the rest pose.
- The `squishyfx/` directory is NEW on main (this PR creates it) — the
  SquishyFX lane's landing PR must rebase/merge on `squishyfx/presets/adri.json`.

## Files in this PR (what actually lands — the bake is blocked, see above)

- `docs/build-a-bitch/ceiling/w7/cheek-tent-verlet.mjs`
- `docs/build-a-bitch/ceiling/w7/cheek-tent-verlet.test.mjs`
- `docs/build-a-bitch/ceiling/w7/adri-cheek.feb` (+ `.meta.json`) — the fat400
  instance (fat c1 = 400 Pa, the R1 low value); the other three bake variants
  (c1 = 1167 / 4000 / 12000 Pa) live in the lane workdir for the bake run.
  The model is UNCALIBRATED — calibration is pending the bake.
- `docs/build-a-bitch/ceiling/w7/cheek-tent-gn.py`
- `docs/build-a-bitch/ceiling/w7/W7-REPORT.md` (this file)
- `docs/build-a-bitch/squishyfx/presets/adri.json`
- NOT in this PR: `febio-pull-curves.json` (does not exist yet — the bake is
  blocked; it lands in a follow-up PR once the bake runs and the fat c1 is
  calibrated). It is NOT shipped as error entries or as placeholder curves.
