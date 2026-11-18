# MOUTH ARCHITECTURE — the template for building Adri's anus orifice

**Study only. No model edits, no PR, no files changed in any repo.**
Date: 2026-11-17 ~18:10–18:40 EST. Workdir: `~/workspace/_adri-organ-id-20261117/mouth-study/`.
Source model: `~/workspace/_mouth-tongue-physics-20261109/work/harness_up/Adri_small.glb`
(14,509,328 B, sha256 `fda4424e70f6…` — **verified match** before parsing).
Repo reads: `mhvnsnt/physics-playground-pwa` via `gh api` only (main branch, 2026-11-17).
Disk at start 67%, at end 67% — nothing large pulled (repo reads ~0.9 MB total, text only).

## 0. COORDINATE CONVENTION — read this first, everything below depends on it

The GLB is **glTF Y-up** (called "three.js space" in the repo):
- **x = left/right, +x = character's LEFT** (proven: `gaze.L` sits at x = +0.0336, `gaze.R` at −0.0336)
- **y = HEIGHT** (feet ≈ 0, head top ≈ 1.80 m)
- **z = DEPTH, +z = FRONT** (face front ≈ +0.11, buttock rear ≈ −0.22)

**Blender (x, y, z) = (GLB x, −GLB z, GLB y)**, i.e. Blender y = depth (rear is +y in Blender),
Blender z = height. Verified two independent ways: `tongue-anchors.json` lists every tongue
bone in both spaces, and `fsmp-tongue.mjs` states `three (x,y,z) = blender (x,z,−y)`.
**All positions in this doc are GLB/three.js coords unless marked "Blender".**

The approved anus spot, re-measured here (deepest-12 pink Torso-3 verts, mean):
**GLB (0.0000, 0.9261, −0.1676) = Blender (0, +0.1676, 0.9261)** — 0.4 mm from the
task figure (0, 0.168, 0.926) Blender. Spot confirmed, no move.

---

## 1. THE MOUTH IN THE SOURCE MODEL — measured from the GLB binary

One mesh `Adri Mesh`, **18 primitives, 731 nodes, 1 skin (`Adri Rig`, 727 joints)**.
Exporter: Khronos glTF Blender I/O v5.2.39. **Zero morph targets on all 18 primitives**
(`targets=0` everywhere, mesh `weights: None`) — **there are no shape keys in this model**.
One animation, `AUTHORED_idle_60`, 2.50 s, 2,183 channels — effectively static (see §2).

### 1.1 The four mouth primitives

| Prim | Material | Verts | Tris | Boundary edges | Boundary loops | Non-manifold |
|---|---|---|---|---|---|---|
| 1 — Face-2 | Face-2 | 1,667 | 3,176 | 162 | 4: outer 76, **mouth hole 34**, eye holes 26 + 26 | 0 |
| 2 — Lips-2 | Lips-2 | 204 | 340 | 68 | 2 × 34 (outer = face seam, inner = cavity seam) | 0 |
| 3 — Teeth-2.002 | Teeth-2.002 | 1,454 | 2,160 | 684 | 32 (one per tooth, 21–27 verts each) | 0 |
| 7 — Mouth-2.002 | Mouth-2.002 | 1,061 | 1,956 | 164 | **1 loop of 164** | 0 |

All four are **open shells, none watertight**. Every material is `doubleSided: true`.

**Is the mouth a REAL HOLE through the face surface? YES.** Face-2 carries a genuine
34-vert hole where the mouth is (loop bbox: x ±0.0284, height 1.5932–1.6259, depth
0.0865–0.1092). It is not a painted slit: the face shell is open there and the Lips
patch covers the opening.

**Is there an inner mouth cavity mesh behind the lips? YES — Mouth-2.002.**
It is a single open shell (1,061 verts), 65.5 mm wide (x ±0.0328) × 37.7 mm tall
(height 1.5935–1.6312) × **86.4 mm deep** (depth 0.0100–0.0964, front rim at the lips
to back wall deep inside the head). It is **open at the back (throat)**: the back wall
region (depth < 0.02) holds only 29 verts spanning 27.2 mm wide × 25.2 mm tall, with
136 tris fully in the back region — the shell ends in a ~27 × 25 mm throat cut at
depth ≈ 0.010, not a closed back. Its single 164-vert boundary loop traces the front
rim (79 verts at depth > 0.08) **and** dives back along the cavity walls to the throat
(51 verts at depth ≤ 0.03) — one loop, front + back, because the shell is one folded
open sheet (rim → palate → throat → floor → rim).

**How do the lips join the face? EXACT shared vertices — 34/34, 0.000 mm.**
- Face-2 mouth-hole loop (34 verts) ↔ Lips-2 outer loop (34 verts): **every vertex
  coincident to 0.000 mm** (nearest-neighbour mean and max both 0.000 mm, both directions).
- Lips-2 inner loop (34 verts) ↔ Mouth-2.002 front rim: **36 of the rim's 79 verts
  coincide exactly (0.000 mm)** — the shared portion is the SIDES of the rim
  (shared verts span height 1.6069–1.6168, 18 above / 18 below the slit line).
  The other 43 rim verts sit 0.01–17.8 mm from any lip-inner vert (median 4.17 mm);
  the farthest are the rim's midline top/bottom extremes (x ≈ 0, heights 1.5936 and
  1.6221, 13.7–17.8 mm away) — **at the midline the cavity rim sits ~10–18 mm BEHIND
  (deeper than) the lip inner edge; the lips overhang the cavity opening there**.
  The cavity rim is more finely tessellated than the lip inner edge (79 vs 34 verts).
- Face-2 ↔ Mouth-2.002 directly: **0 coincident verts** — they never touch; the Lips
  patch is the only bridge.
- Mouth-2.002 ↔ Teeth: 2 coincident verts at 0.1 mm tolerance (21 at 0.5 mm) — the
  teeth sit inside the cavity but are essentially NOT stitched to it.
- Lips-2 ↔ Teeth: 0 coincident verts.
- The cavity loop contains **coincident duplicate vertex pairs** at identical positions
  (e.g. v263/v264, v379/v380, v504/v505 at the midline rim) — the shell is pinched/joined
  there, almost certainly where the tongue region meets the cavity floor (UV/normal-split
  duplicates). Same pattern on Torso-3 at the cleft floor (v4/v5 share one position).
- Control case: the GP patch precedent is the OPPOSITE stitch — GP_Torso-1 shares only
  **31 of 2,267 verts** with Torso-3 (0.1 mm): it floats over the torso, essentially
  unstitched. The mouth's 34/34 exact stitch is the tight joint; the GP's 31/2267 is
  the loose one.

### 1.2 Materials + textures

| Prim | Base texture (diffuse) | Normal texture | Roughness |
|---|---|---|---|
| Face-2 | `Adria Head rgb fixed2` (PNG) | `Bimbofication_Face_B` | 0.604 |
| Lips-2 | `Bimbofication_Face_D` | `Bimbofication_Face_B` | 0.518 |
| Teeth-2.002 | `Mouth_D_2` (2048², mean RGB 182/127/125) | `Mouth_R_2` (2048², mean 17.8 — near-black roughness map) | 0.5 |
| Mouth-2.002 | `Mouth_D_2` (same as teeth) | `Mouth_R_2` (same) | 0.5 |

The cavity and the teeth share one texture pair (`Mouth_D_2` / `Mouth_R_2`).
The lips use the face diffuse (`Bimbofication_Face_D`), not the mouth texture.
No transparency/alpha mode anywhere; all `doubleSided`.

### 1.3 There is NO separate tongue mesh — the tongue is a region of the cavity

No primitive is a tongue. The tongue is **143 verts of Mouth-2.002** (the repo's
`adri-mouth.json` extracts exactly this: `tongue: 143 verts / 250 tris`, with a
per-vert weight list), skinned to the tongue bones. Measured tongue-bone vert sets
inside Mouth-2.002 (weight > 0.01; sets overlap — one vert can carry several tongue
bones):

| Bone | Verts | x (width) | Height | Depth (front +) |
|---|---|---|---|---|
| tongue01 (root) | 85 | ±0.0200 | 1.5956–1.6191 | 0.0228–0.0671 |
| tongue02 | 93 | ±0.0200 | 1.5956–1.6191 | 0.0331–0.0806 |
| tongue03 | 82 | ±0.0194 | 1.5994–1.6191 | 0.0557–0.0882 |
| tongue04 (tip) | 57 | ±0.0171 | 1.6010–1.6164 | 0.0671–0.0890 |

Whole tongue: **40.1 mm wide × ~23.5 mm tall × 66.2 mm long** (depth 0.0228–0.0890).
Bone rest positions (world, bind pose — my hierarchy composition, confirmed EXACTLY
against `tongue-anchors.json`): tongue01 (0, 1.6005, 0.0411), tongue02 (0, 1.6088,
0.0511), tongue03 (0, 1.6110, 0.0636), tongue04 (0, 1.6112, 0.0759); `tongue_root`
(0, 1.6126, 0.0596). Radii from `tongue-anchors.json`: **14.67 / 12.41 / 9.93 /
8.20 mm** (root → tip). The tongue chain hangs off `lowerJaw` (kinematic anchor).

### 1.4 Skin weights — which bones drive the mouth (measured, weight > 0.01)

**Lips-2 (204 verts, 16 influencing joints — the cleanest ring in the model).**
Dominant: lipUpperMiddle 38, lipLowerMiddle 30, lipUpperInner.L/R 19 each,
lipLowerOuter.L/R 19 each, lipLowerInner.L/R 12 each, lipUpperOuter.L/R 11 each,
lipCorner.L/R 7 each. Ranges: lipUpperMiddle 0.01–0.98 (mean 0.47, n=66),
lipLowerMiddle 0.01–0.97 (mean 0.48, n=56), lipCorner.L/R 0.02–0.50 (mean 0.23,
n=53 each), lipUpperInner 0.01–0.73, lipLowerInner 0.01–0.60, lipUpperOuter
0.02–0.55, lipLowerOuter 0.03–0.66. lowerJaw touches only 13 lip verts (0.07–0.29).
**Symmetric L/R to 2 decimals everywhere** (every .L/.R pair has identical counts
and ranges). The lip ring is driven by its own small bones, NOT by the jaw.

**Face-2 (1,667 verts, 70 influencing joints).** Dominant: DEF-spine.007 571,
lowerJaw 90, nose 85, nostril.L/R 73 each. Lip bones reach into the face around the
mouth: lipUpperMiddle 0.01–0.98 (n=48), lipLowerMiddle 0.01–0.97 (n=41), lipCorner
0.02–0.57 (n=41 each), lipBelow 0.01–0.82 (n=65), chin 0.01–1.00 (n=72),
cheekLower 0.01–0.65 (n=63 each), cheekUpper 0.01–0.85 (n=98 each),
belowJaw 0.01–0.55 (n=124), jawClench 0.01–0.55 (n=54 each), lowerJaw 0.01–0.94
(mean 0.44, n=160).

**Mouth-2.002 (1,061 verts, 20 influencing joints).** Dominant: upperTeeth 344,
lowerTeeth 316, DEF-spine.007 159, lowerJaw 80, tongue02 36, tongue01 35, tongue03
28, tongue04 27. Ranges: upperTeeth 0.18–1.00 (mean 0.96, n=358), lowerTeeth
0.01–1.00 (mean 0.90, n=345), lowerJaw 0.07–1.00 (mean 0.58, n=140), tongue01
0.01–1.00 (mean 0.39, n=85), tongue02 0.01–0.80 (n=93), tongue03 0.01–0.78 (n=82),
tongue04 0.02–1.00 (mean 0.50, n=57). The cavity walls are held by the teeth/jaw/
spine bones; only the tongue patch itself is tongue-weighted.

**Teeth-2.002 (1,454 verts, 2 influencing joints — the purest weighting in the model).**
upperTeeth: 720 verts at exactly 1.00. lowerTeeth: 734 verts at exactly 1.00.
No blending, no falloff. (Cross-check: `adri-mouth.json` extracts teeth_upper_bind
720 verts / 1,064 tris and teeth_lower 734 verts / 1,096 tris — exact match.)

**Bone heads sit OFF the surface.** E.g. lipCorner bone heads (from `cheek-grid.json`
anchors) are at (±0.0334, 1.6134, 0.0786) while the mesh lip corners are at
(±0.0284, 1.6086, 0.0865) — the bone is ~5 mm lateral, ~5 mm higher, ~8 mm deeper
than the mesh corner. lipUpperMiddle bone (0.0001, 1.6209, 0.0989), lipLowerMiddle
(0.0001, 1.6036, 0.0929), lowerJaw pivot (−0.0001, 1.6392, 0.0014 — up/back near
the jaw joint, as it should be). **Bone rest positions are control points, not
surface points** — the mirror-spec must place new bones the same way (near the rim,
not on it).

---

## 2. HOW THE MOUTH OPENS / CLOSES / STRETCHES

**By bones only. No morphs, no animation in the model.**
- No shape keys (§1 header). The single animation `AUTHORED_idle_60` (2.5 s, 2,183
  channels, 2 keys per channel) is **static**: max rotation deviation over the whole
  clip is **0.000°–0.035°** for lowerJaw, all lip bones, all tongue bones, Rectum,
  Colon, DEF-spine, DEF-thigh.L/R, head, neck, teeth — translations exactly 0.000 mm.
  The GLB contains **no mouth open/close motion at all**.
- The mouth opens when the animator rotates **lowerJaw** (pivot at (−0.0001, 1.6392,
  0.0014), rest rotation 1.9696 rad per the W10 report). The lower teeth (734 verts @
  1.00 lowerTeeth) and the lower cavity wall ride the jaw; the upper teeth stay with
  the skull. The lips are spread by the **lip bones** (lipCorner.L/R, lipUpper/Lower
  Inner/Outer/Middle, lipBelow) — they are NOT jaw-driven (only 13/204 lip verts
  carry any lowerJaw weight).
- The W10 proof opens the jaw over frames 240–251 (12 frames @ 24 fps = 0.5 s) and
  drives the tongue forward/lateral (tongue03 peak [4.55, −0.85, 4.16] mm at f264).
  The jaw-open code **adds the open angle to the rest rotation** (an earlier version
  overwrote it and tore the lower face apart — W10 report, honest limits).
- **No measured open range exists in the model or the repo.** The jaw open ANGLE used
  in the W10 proof is not stated in the report and the proof harness is not a shipped
  file — **I could not determine it**. What IS measured is the rest (closed) geometry
  below, and the lever arm: pivot → lower-lip centre ≈ 98 mm, so a 10° jaw rotation
  drops the lower lip ≈ 17 mm (computed estimate from measured positions, not a
  measured motion).

### 2.1 Measured rest geometry (closed mouth)

- **Lips-2: 56.8 mm wide** (x ±0.0284) **× 32.7 mm tall** (height 1.5932–1.6259)
  **× 28.1 mm deep** (depth 0.0813–0.1094). Corners at (±0.0284, 1.6086, 0.0865).
- **Slit (mouth opening) at rest ≈ 0 mm — the mouth is closed.** Bone-weighted
  measurement: at centerline (|x| < 4 mm) the lowest upper-lip vert is y = 1.6112
  and the highest lower-lip vert is y = 1.6101 → **+1.11 mm gap** (one vertex
  spacing — effectively touching). Off-centre the lips OVERLAP: −2.97 mm at
  |x| 4–12 mm, −4.19 mm at 12–20 mm, −4.43 mm at 20–28 mm (upper-lip bottom edge
  sits BELOW the lower-lip top edge — pressed together, like a real closed mouth).
  (An earlier naive height-gap read gave 5.45 mm — that was mesh sparsity in the
  unsplit lip verts, corrected by the bone-weighted split above.)
- **Teeth: closed bite, interlocked.** Upper row (bone) height 1.6084–1.6280, lower
  row 1.6002–1.6215 — the rows overlap vertically by 13.0 mm because they are curved
  and staggered in depth: front (depth 0.085–0.095) overlap 3.29 mm, mid
  (0.06–0.085) 6.77 mm, back (0.03–0.06) 6.38 mm. The median-height split meets at
  y = 1.6138 with a 0.06 mm gap. Either way: **no open gap — the bite is shut**.
- **Cavity: 65.5 mm wide × 37.7 mm tall × 86.4 mm deep** (§1.1). Teeth sit inside
  it (teeth depth 0.0347–0.0942, height 1.6002–1.6280); the tongue occupies the
  floor (depth 0.0228–0.0890).

---

## 3. THE LANDED MOUTH / CHEEK / TONGUE PHYSICS — what the anus must mirror

All paths are `docs/build-a-bitch/...` in `mhvnsnt/physics-playground-pwa` (main,
read via `gh api` 2026-11-17). Two layers, one system, no duplication (W10 report):
**FSMP = the bone-chain layer; XPBD = the skin/tongue layer; SquishyFX = fat jiggle.**
Coordinate spaces differ per asset — **FSMP XML, cheek-grid.json and
tongue-anchors.json `three` are three.js Y-up; `adri-mouth.json`,
`adri-tongue-tet.json`, `adri-tongue-surface.json` and the teeth-SDF probes are
Blender Z-up** (three (x,y,z) = blender (x,z,−y)).

### 3.1 W7 — cheek infra (PR #206): the lattice pattern + the honest gap

- **FEBio offline FEM bake (BLOCKED, did not run).** Model `adri-cheek.feb`: tet mesh
  from Adri's own topology (1 midpoint subdivision — refinement, never decimation),
  1,205 subdiv verts, 2,180 tris, **12,472 tet4 (6,236 skin + 6,236 fat)**. Skin
  1.2 mm Ogden (c1=110,000 Pa, m1=9, k=c1×10); fat 2.8 mm Ogden (c1 = calibration
  variable, m1=23). Finger: rigid solid ball r=7 mm, press 3 mm then lateral drag
  0–15 mm over 48 steps, sliding-elastic contact, fric 0.8. **Solve fails at step 1**
  (Skyline solver, 1 tet inverts; CG-solid got past step 1 then NaN'd at step 2).
  **No pull curves, no calibrated fat c1, no fitted Verlet params exist.** Preset
  `face_cheek_R` stays PROVISIONAL.
- **Verlet replay** (`cheek-tent-verlet.mjs`): per-vertex spring-damper + neighbour
  coupling + volume compensation + raised rim ring, fitted from the (missing) FEBio
  curves. Proof (328-vert patch): tent peaks f210 4.30 / f300 4.32 / f371 5.67 /
  f390 5.72 mm — **own-eyes verdict: does NOT read at view size, NOT DONE** (source
  lateral tent at f210 is ~13 mm of drag). The GN Blender bake reached 13.88 mm at
  f390 but is film-only.
- Pattern to mirror: **offline FEM bake → lightweight runtime replay** (the ZivaRT
  pattern). The anus has no FEBio bake yet — that is a build-lane job, not a study gap.

### 3.2 W8/W9 — XPBD core (PR #209): the tongue tet mesh + the contact rules

- **`xpbd-core.mjs`**: `XPBDWorld(positions, invMass, radius)`; `step(dt, substeps=10,
  iterations=1)` — default **10 substeps @ 60 Hz (dt = 1/600 s)**; distance edges +
  tet volume constraints (Stable Neo-Hookean), SDF contact in `signed` and `closest`
  (exact closest-point) modes, position-level Coulomb friction, vertex-ball
  self-collision with spatial hash, **shape-memory anchors** (`setAnchor(i, k)` —
  particle pulled toward rest with stiffness k). `SDFGrid(verts, tris, spacing=0.003,
  padding=0.006)`.
- **Tongue tet** (`adri-tongue-tet.json`, `xpbd-tongue.mjs`): **1,130 nodes / 4,530
  tets**, 3 mm voxels, 6-tet Kuhn split, convex hull of the 143-vert tongue surface
  patch + voxel fill. **Volume 30.5 cm³** (voxel fill; the signed-sum hull volume
  111.5 cm³ is documented BROKEN — mixed winding). `surface_snap`: per-node nearest
  surface vert + distance, **max snap 13.04 mm**. Rendered surface
  (`adri-tongue-surface.json`): 1,130 nodes / 4,356 tris — the voxel tet surface,
  faceted by construction.
- **Drive** (`driveTongue`, `xpbd-tongue.mjs`): channels `txTongueCurl` (0.5),
  `txTongueLateral` (−0.42 = full reach), `txTongueRoll` (−0.13 = 0.3 × lateral),
  peristaltic sway 0.2 @ 0.36 Hz. Mechanism: **fibre activations = rest-length
  shortening** — curl = dorsal longitudinal shorten (tip rises); **lateral =
  UNILATERAL LONGITUDINAL shortening** (one side pulls the tip sideways like a beam
  bent by shortening one edge — the earlier transverse mechanism only narrowed one
  side and the volume constraint turned it into forward elongation; measured free tip
  travel 2.93 mm, i.e. the DRIVE was the limiter). **GAIN 0.20, SLEW 0.02/frame**,
  rest-length scale clamped **[0.55, 1.15]**. Solver for the tongue: **8 substeps,
  2 iterations, particle radius 1.5 mm, zero gravity, self-collision on, 1-ring
  exclusion**. Root pin: nodes within **6 mm of the most-posterior plane** get
  invMass = 0 (the tongue hangs from its root; tip free).
- **Teeth contact** (`buildMouthSDFs`): teeth SDF at **3 mm spacing, 6 mm padding**;
  lower teeth stored **jaw-local** and transformed by `lowerJaw_matrix_local` per
  jaw pose (rebuild ~400 ms one-time, ~50 ms for the mouth box). Contact order per
  substep, twice: self-collision → capsule solvers → SDF contacts.
- **Lip contact** (`buildLipCapsules`): **NOT an SDF — a 4-capsule analytic chain**
  (2 per half: left → front-most → right), **radius 2.5 mm, friction μ = 0.15**,
  endpoints driven by the lip bone heads (lipLowerMiddle / lipCorner.L/R,
  lipUpperMiddle / lipUpperInner.L/R). Reason, measured: the lip is a thin open
  sheet (~2–4 mm); a normal-signed SDF flips sign across it and traps particles
  (min lip SDF −11.66 mm, volume drift +61.9% with SDF lips vs 6.9% without). A
  capsule chain is double-sided by construction and cannot trap. **Per-frame lip
  SDF rebuild is deferred to Phase 3+.**
- **Teeth SDF trap, fixed the same way**: signed SDF calls the region below/behind
  the lower teeth "inside" (a node stuck at d = −8 mm) → teeth contact is **exact
  closest-point (`mode 'closest'`)**, push direction always away from the nearest
  surface, from either side. A tooth row is a surface, not a solid.
- **Friction, fixed twice**: persistent anchors glue (tip travel −0.19 mm/60f) →
  **prev-based (per-substep) anchors**, clamp = Macklin correction form (remove AT
  MOST μ·penScale of tangential displacement per call; penScale = first-call pen of
  the substep). Capsule anchors clear only when genuinely clear (d > r + 2 mm).
- **Results** (f244 worst-case recreation): min clearance −0.00 mm after solve,
  worst during −0.17 mm, tip lateral travel −7.91 mm while in contact, volume drift
  1.16%, all 143 rendered tongue verts finite. SDF vs Blender probes: median abs
  err 0.20 mm, p90 0.99 mm, max 4.93 mm (5/120 sign flips at tooth gaps — parity
  ambiguity, documented).
- **Skin layer** (`xpbd-skin.mjs`): vertex-ball radii (Blender rule), link-pair
  filtering, analytic capsule contact + advected friction anchors; projects skin
  verts out of the Rapier 0.21.0 capsules (lane 12, PR #198; three-mesh-bvh depth
  is the arbiter for radii). Arm-capsule press test: 42 mm in, deepest penetration
  0.00 mm, centre skin deflects 47.5 mm.

### 3.3 W10 — FSMP bone chains (PR #210, GPL-3.0, port of Faster HDT-SMP)

- **Architecture**: custom constraint network over Bullet rigid bodies via Ammo.js —
  **one btRigidBody per physics bone**, cone-twist / generic-6DoF / custom stiff-spring
  constraints, per-vertex/per-triangle colliders. **No btSoftBody.** Modules:
  `fsmp.mjs` (core) + `fsmp-xml.mjs` (reader) + `fsmp-frame.mjs` (frames) +
  `fsmp-spring.mjs` (stiff-spring force) + `fsmp-collision.mjs` (HDT collision) +
  `fsmp-naturalis.mjs` + `fsmp-cbpc.mjs` + `fsmp-tongue.mjs`. Runtime hook
  `lab/core/fsmp.js`: `attach(THREE, skinnedMesh, options)` → handle `{ sys, step(dt),
  poke(bone, dir, forceN), drive(boneName, pos), getVirtualBonePose(name), dispose() }`.
- **XML** (`adri-fsmp.xml`): **52 bones, 158 constraints, 0 warnings** — 48 generic
  6DoF + 110 stiff-spring. Every bone field explicit (missing any throws — no Bullet
  defaults are invented). Bone-default: mass 0.5, inertia 20, damping 0.65, friction
  0.2, restitution 0, gravity-factor 1, margin-multiplier 0.2.
- **Cheek lattice — the pattern the anus stretch layer must copy.** **38 virtual
  bones, 5 cols × 4 rows per cheek, parented to `head`** (rest poses head-local in
  `cheek-grid.json`; world pose = head world × head-local rest). 19 per side — the
  inner-top cell is dropped on each side (L missing (0,1), R missing (0,3)).
  Grid: `patchRadiusMm 32`, `lipExcludeMm 12`. Lattice world extents per cheek:
  x 26–68 mm from centreline, height 1.609–1.654, depth 0.047–0.092 (~10–11 mm
  spacing). **Face-2 patch: 61 verts/side, 122 total**, each skinned to its **3
  nearest lattice bones** (weights 0.043–0.889; each lattice bone skins 1–8 verts).
  Per bone: **mass 0.1 kg, inertia 5, gravity-factor 0** (adhered to the skull),
  6DoF **linear ±10 mm, angular ±0.2 rad, linearStiffness 20**, linearDamping 2,
  angular stiffness/damping 0. Neighbour **stiff springs**: min/maxDistanceFactor
  **0.9/1.1, stiffness 50, damping 2, equilibrium 0.5** (110 springs: grid neighbours
  incl. diagonals). Because virtual bones are NOT in the three.js skeleton, the
  cheek mesh is **re-skinned on the CPU each frame** (122 patch verts, W7 pattern);
  `getVirtualBonePose()` exposes the simulated poses. Measured: hook perturbation
  8 mm → lattice peak 7.47 mm, neighbour 0.91 mm, settles 0.52 s; W10 proof cheek
  hook peak 8.58 mm; lipCorner.R dragged with the cheek (8 mm out / 4 mm forward).
- **Tongue chain.** 4 real bones, **0.015 kg each** (~70 g tongue / 4), inertia 1,
  gravity-factor 1, anchored to kinematic `lowerJaw` (mass 0). Generic constraints:
  **translation LOCKED (linear limits 0/0), swing ±0.6 rad, angularStiffness 10**,
  linearDamping 2. Same numbers for the breast chains except mass 0.5 kg and
  angularStiffness 30. **A 6DoF with linear limits 0 eats a central force** — force
  cannot move translation-locked chains; they are moved by **`drive()`** (positional
  drive: sets all three transform stores via `setRigTransform`, zeroes linear and
  angular velocity; the bone springs back via its constraints once the drive stops).
- **Tongue sliding pass** (`fsmp-tongue.mjs`): each tongue bone is a sphere (radii
  14.67/12.41/9.93/8.20 mm) against the **teeth SDF — 120 probes on a 5×6×4 grid,
  10 mm spacing in x/y, ~7.3 mm in z, Blender Z-up, bind-pose only**. Trilinear
  sampling, gradient by finite differences. **Rest-baseline rule: only penetration
  BEYOND the rest contact is corrected** (pen = max(0, sdf_rest − sdf)) — tongue03
  rest sdf **16.39 mm** vs radius 9.9 mm (6.5 mm clearance, no rest overlap). Push-out
  along the gradient via `setRigTransform`; inward normal velocity removed
  (restitution 0); tangential loss at most **μ·vnRemoved (μ = 0.3)** so a resting
  bone slides freely. Limits: SDF bind-pose only (lower teeth move with the jaw;
  proof runs the jaw static), coarse grid (noisy gradient), lips not in the SDF.
  Bench: clip test (teleport into teeth + 0.3 m/s lateral, 30f) ends at sdf 16.41 mm
  (rest 16.39), slide x 20.1 mm; rest drift 60f: 1.66 mm.
  (Note: the W10 proof text quotes a different rest sdf, 23.69 mm — see §5.)
- **HDT collision** (`fsmp-collision.mjs`): per-vertex (4 bones/collider, margin 1.0)
  and per-triangle (12 bones/collider, margin 1.0, penetration 1.0) colliders,
  ColliderTree (max 4 levels), MaxCollisionPairs 6024, cap 512 results per body pair
  (deepest-first). Response is **direct JS positional correction + normal-velocity
  removal** (Ammo exposes no `getNewManifold`, so no manifold injection).
- **CBPC** (`fsmp-cbpc.mjs`, clean-room own-build): **340 rest pairs checked**, worst
  gap 52.5 mm (lBreast vs DEF-upper_arm.L); rest drift with CBPC on (60f): 0.03 mm;
  clip test pushed out to 181.8 mm vs 129.5 mm surface. Correction is once per
  frame (a teleport-to-centre case transiently re-penetrates, min 44.5 mm).
- **Naturalis** (clean-room own-build from the public spec): 0.2 N × 30f poke —
  inward displacement 11.60 mm (off) → 8.04 mm (on, Depth Physics); R patch volume
  loss 2.1% → 0.5% (on, Mesh Pressure). Gains DERIVED-AND-LABELLED (pressureGain 20,
  distortGain 2, depthGain 3).
- **Bench** (600 frames, 52 bones / 158 constraints): load 78.4 ms; stepFrame mean
  12.9 ms/frame, p95 62.4 ms, max 302 ms (noisy shared VM; a 47-bone run measured
  ~2.3 ms/frame). Tests 25/25 pass. Proof video 1280×720 @ 24 fps, 288 frames,
  12.0 s, textured, full figure.

### 3.4 The preset — `squishyfx/presets/adri.json` (schema `squishyfx-native-preset/v1`)

One file, extended additively — **no second schema**. Six SquishyFX jiggle zones:
breasts_L/R (mass 1.0, stiff 0.5, damp 0.55, maxDisp 28 mm, slapAmp 1.0), thighs
(1.2, 0.45, 0.9, 22 mm, 0.8), belly (2.0, 0.22, 0.5, 50 mm, 1.3), **glutes (1.6,
0.3, 0.45, 42 mm, 1.2)** — the existing ass-jiggle driver the anus must ride — and
face_cheek_R (verlet-cheek-tent, PROVISIONAL, W7). Extensions: `fsmp` block (zones
cheek_lattice / breast_chains / tongue_chain + module map), `tongue` block (tet
asset, drive channels, solver, lip capsule radius 2.5 mm / μ 0.15, known gaps),
`collision` block (W9: **14 capsules** — hips DEF-spine→DEF-spine.001 **radius
45.8 mm**, seg 171.3 mm; spine radius 121.3 mm; chest 106.5 mm — all flagged FAT,
three-mesh-bvh depth is the arbiter, do not hand-shrink — plus filter pairs and
XPBD zone params). **No buttock, rectal, anal or sphincter entry exists anywhere
in the preset, the XML, or the collision capsules.**

---

## 4. MIRROR-SPEC — building the anus as a mouth-analog

Conventions: positions GLB/three.js unless marked Blender. **[MEASURED]** = taken from
the GLB or the repo files above. **[DESIGN]** = a value the build lane must set, derived
by analogy from a measured mouth value (the analogy is stated; the number is not a
measurement). The approved spot is GLB (0, 0.9261, −0.1676) — no move.

### (a) The hole — RECOMMENDATION: CUT a hole in Torso-3 and stitch a separate orifice mesh to it (the mouth's own construction)

The mouth's architecture **demands** a hole in the outer shell: Face-2 has a real
34-vert hole and the Lips patch is stitched to it 34/34 at 0.000 mm. There is no way
to have a visible opening without one — seating a ring over the intact dimple floor
would show the dimple floor through the "hole", not the rectal tube. So:

1. **Cut.** Delete the Torso-3 faces inside the rim circle. **[MEASURED]** the cleft
   floor is coarse: local edge lengths 22.2–46.4 mm (mean 33.8 mm, median 32.1 mm,
   faces with centroid < 30 mm from the spot); **zero face centroids within 12 mm
   of the spot, 4 within 15 mm, 8 within 20 mm; zero faces fully inside even
   20 mm**. A **[DESIGN]** rim radius of 10 mm (20 mm diameter, centred on the spot)
   therefore cuts across ~4–8 faces and **every rim vertex will be a NEW interpolated
   vertex** — no existing Torso-3 vert lies on the circle (nearest Torso-3 vert is
   12.1 mm away: v1577/v232, the pair at height 0.915, depth −0.163).
2. **Subdivide, don't just delete.** Split the intersected faces so the cut boundary
   is a closed loop of **[DESIGN]** 34 verts — the exact count of the Face-2 mouth
   hole and both Lips loops — spaced ~1.8 mm apart around the 62.8 mm rim circumference
   (mouth loops: 34 verts around a ~150 mm perimeter, ~4.4 mm spacing; the anus ring
   is smaller, so the same count gives finer spacing — appropriate for a ring that
   must open/close smoothly). New loop verts take **interpolated UVs and interpolated
   skin weights from the face they subdivide** (the mouth's method is exact sharing,
   not approximation — see below).
3. **Stitch exactly.** The orifice mesh's outer loop **shares all 34 rim verts with
   Torso-3, position-identical (0.000 mm)** — the Face-2 ↔ Lips-2 joint (§1.1).
   Do NOT use the GP precedent (31/2,267 shared — a floating patch): an opening that
   must open/close without gapping needs the mouth's joint, not the GP's.
4. **Rejected alternative — seat without cutting** (ring floated over the intact dimple,
   dark disc for a hole): it cannot be a real visible orifice, it contradicts the
   owner's order ("actual hole + depth + sphincter ring + inner rectal surface"),
   and it repeats the exact defect this job fixes (a dimple that reads as flat mesh).
   Recorded so the build lane does not re-litigate it.
5. **What is involved, exactly [MEASURED].** The deepest-12 dimple verts (the approved
   spot's definition): v2132, v802, v1576, v231, v2162, v834, v1577, v232, v1586, v241,
   v810, v2138 — six L/R pairs (x ±0.0013…±0.0193), heights 0.8868–0.9507, depths
   −0.1462…−0.1895. The dimple as a whole is ~64 mm tall × ~39 mm wide. **44 faces
   touch the deepest-12 verts**; 12 faces touch the 2 verts within 20 mm of the spot;
   22 faces touch the 6 verts within 30 mm. The cut itself removes only the ~4–8 faces
   whose centroids fall inside 15–20 mm (listed by the build lane from these counts —
   the exact face list depends on the chosen rim radius and must be enumerated from the
   mesh, not from this study).
6. **Keep the dimple's shape.** The Torso-3 cleft floor around the cut keeps its
   puckered/folded profile (the centerline floor strip, |x| < 5 mm, height 0.89–0.96,
   is 15 verts: v124/v1469, v1577/v232, v841/v2169, v4/v5, v2162/v834, v2138, v839/
   v2167, v808/v809 — note v4/v5 are a UV-seam duplicate pair at one position).
   The ring sits IN the fold, the way the lips sit in the face — not proud of it.

### (b) The sphincter ring — geometry (mirror of Lips-2)

- **Separate mesh, like Lips-2** (204 verts / 340 tris, its own material, its own
  bones). Proposed **[DESIGN]**: **ring mesh, 34 outer verts + 34 inner verts**
  (mirroring the two 34-vert Lips loops), ~68 verts + the fold between them ≈
  **~200 verts / ~340 tris** — the same order as Lips-2, by construction.
  Outer loop = the 34 cut-rim verts shared with Torso-3 (§4a). Inner loop = 34 verts
  at the throat of the ring, shared exactly (0.000 mm) with the rectal tube's front
  rim — mirroring Lips-inner ↔ Mouth-rim (36/79 exact on the sides; the anus should
  do better — 34/34 — because the tube is authored with the ring, not fitted after).
- **Radial folds, like lips.** The lips' inner edge is a folded band 28.1 mm deep
  (front surface → inner edge → cavity lining). The sphincter ring is the same fold
  at small scale: outer surface (skin, Torso-3 material/UVs) → rolled rim → inner
  surface (mucosa, the mouth-cavity material analog — `Mouth_D_2`-style inner texture,
  **[DESIGN]** a rectal-mucosa texture asset, mirroring the cavity sharing the teeth
  texture). Ring band depth **[DESIGN]** ~8–10 mm (the lips' 28.1 mm scaled by the
  orifice's 20 mm diameter vs the mouth's 56.8 mm width ≈ 0.35×).
- **Rest state = closed [MEASURED analog].** The mouth at rest has a ~1.1 mm slit at
  centerline and overlapping lips off-centre (§2.1). The ring at rest is the same: a
  closed slit ~0–1 mm, radial folds pressed together — NOT a visible round hole.
  The visible orifice appears when it opens (see (e)).
- **Attachment.** Outer loop shares Torso-3 verts (exact). The ring's own verts
  between the loops are new. The ring must be `doubleSided: true` like every mouth
  material (the inner surface is visible when open).

### (c) The inner rectal tube — geometry (mirror of Mouth-2.002)

- **Separate open shell, like Mouth-2.002** (1,061 verts / 1,956 tris, 1 boundary
  loop, open at the back). Proposed **[DESIGN]**: tube **~500–1,000 verts**, one
  boundary loop, running from the ring's inner loop **inward (forward, +z in GLB)
  along the Rectum-bone direction to just past the Rectum bone** — straight-line
  distance spot → Rectum bone is **[MEASURED]** 137.8 mm; the tube's modelled length
  **[DESIGN]** ~100 mm (to the Rectum bone, not past it — the mouth cavity is 86.4 mm
  deep for a 56.8 mm mouth; the rectal tube is the same proportion for a 20 mm orifice
  with a longer anatomical run).
- **Shape.** **[DESIGN]** circular/oval cross-section, ~20 mm diameter at the rim
  tapering to ~25–30 mm inside (the mouth cavity narrows from 65.5 mm wide at the
  front to ~27 mm wide at the throat cut — the tube narrows toward its back the same
  way; the rectal lumen is wider than the sphincter, as the mouth is wider than the
  lips' slit). The back end is an open cut (like the mouth's ~27 × 25 mm throat cut),
  NOT a closed cap — it continues conceptually toward Colon.
- **Position [MEASURED anchors].** Rectum bone world (0, 0.9037, −0.0320); Colon bone
  world (0, 0.9156, −0.0187); anus spot GLB (0, 0.9261, −0.1676). The tube axis runs
  from the spot forward and slightly DOWN to Rectum (spot is 22.4 mm above and
  135.6 mm behind the Rectum bone), then up-forward to Colon (11.9 mm above, 13.3 mm
  forward of Rectum). Route the tube through those three measured points.
- **No separate "rectum mesh" exists today [MEASURED]** — Rectum/Colon are bones only
  (§4d). The tube is new geometry, the way the tongue tet is new geometry built from
  the tongue surface patch.

### (d) Weights — which bones drive the orifice/tube verts

**[MEASURED] baseline — the cleft verts the ring must move with.** The 16 nearest
Torso-3 verts to the spot: **DEF-spine 0.72–0.96 + DEF-thigh.L/R 0.04–0.17**
(e.g. nearest pair v1577/v232: DEF-spine 0.81 + DEF-thigh.R/L 0.13; v1586/v241:
DEF-spine 0.72 + thigh 0.17 — the full measured range matches the task's
0.72–1.00 + 0.03–0.17). The SquishyFX **glutes** zone (mass 1.6, stiff 0.3, damp
0.45, maxDisp 42 mm, slapAmp 1.2) already jiggles these verts — the ring must keep
these weights so the existing glute jiggle carries it, exactly as the cleft moves today.

- **Ring outer loop (shared Torso-3 verts):** keep the Torso-3 weights verbatim
  (interpolated from the subdivided faces) — DEF-spine-dominant + thigh falloff.
- **Ring inner loop + fold:** **[DESIGN]** blend from the cleft weights at the outer
  edge to the new sphincter bones at the inner edge (mirror: the lip inner edge is
  lip-bone-weighted while the lip outer edge shares the face's weights — Lips-2
  carries lip-bone weights up to 0.98 while Face-2 around the mouth carries the same
  bones at 0.01–0.98).
- **New sphincter bones [DESIGN — required, none exist].** Mirror the lip bones:
  4 small real bones parented to DEF-spine, positioned AT the rim like the lip bones
  sit at the lips (lipUpperMiddle bone is ~2 mm from the upper-lip mesh; lipCorner
  bones ~5–8 mm off the mesh corners): `sphincterTop`, `sphincterBottom`,
  `sphincterLeft`, `sphincterRight` — heads on the rim circle (radius 10 mm from
  the spot, in the cleft plane), tails pointing outward along the cleft. These are
  the open/close controls (§4e), the way lipCorner/lipUpperMiddle/lipLowerMiddle
  are the mouth controls.
- **Tube:** **[DESIGN]** weight the tube to the EXISTING internal bones — Rectum for
  the deep 2/3, blending to the sphincter bones at the rim end — mirroring the tongue
  (tongue01–04 weights 0.01–1.00 along the tongue, root → tip). The tube's deep end
  is pinned (XPBD root pin, §4e), not weight-driven.
- **[MEASURED] the internal bones already exist and already drive the GP overlay:**
  Rectum (node705, child of DEF-spine) drives **491 GP verts** (339 GP_Torso-1 +
  152 GP_Torso_Back-1); Colon (node704, child of Rectum) drives **135 GP verts**;
  Vagina 1,085; Clitoris 360; labia ~95–200 each. **Zero Torso-3/body verts are
  weighted to Rectum, Colon, Vagina or Clitoris.** The bones are real, in the skin
  (727 joints), and idle-static (0.000° over the idle clip) — but the body mesh
  ignores them. The tube gives them body verts to drive for the first time.
  Rectum bone world (0, 0.9037, −0.0320) is **[MEASURED]** 106.9 mm from the 28-vert
  anus centroid and 137.8 mm from the approved spot — it is a deep internal anchor,
  NOT a rim driver (the same way `tongue_root` sits mid-tongue, not at the lips).
  Do not weight rim verts to Rectum: at 138 mm the leverage is wrong, and the
  mouth never weights lips to the tongue root.

### (e) Physics hooks — FSMP lattice + XPBD tet + preset entries (mirror of tongue/cheek)

**FSMP (`adri-fsmp.xml` + `cheek-grid.json` pattern):**
- New FSMP zone **[DESIGN]** `sphincter_ring`, mirroring `cheek_lattice`: a small
  **virtual-bone lattice parented to DEF-spine** (the pelvis anchor, mirroring the
  cheek lattice's `head` parent) — **[DESIGN]** a ring of 8 virtual bones around the
  rim + 4 along the tube, rest poses DEF-spine-local in a new `anus-grid.json`
  (mirroring `cheek-grid.json`: virtual bone = name/parent/headLocal/world/nVerts;
  patch verts = 3-nearest-bone weights). Per bone, copy the cheek values:
  **mass 0.1 kg, inertia 5, gravity-factor 0** (adhered to the body, mirroring the
  cheek's "adhered to the skull"), 6DoF **linear ±10 mm, angular ±0.2 rad,
  linearStiffness 20**, linearDamping 2. Neighbour stiff springs between adjacent
  ring bones: **min/maxDistanceFactor 0.9/1.1, stiffness 50, damping 2, equilibrium
  0.5** (the cheek lattice's 110 springs, verbatim numbers).
- New FSMP bone entries **[DESIGN]** for the real chain: `Rectum` and `Colon` as
  dynamic bones (mass **[DESIGN]** 0.05 kg each — the rectum is heavier than the
  0.015 kg tongue bones; label DERIVED, not measured), chained
  `DEF-spine (kinematic, mass 0) → Rectum → Colon`, generic constraints mirroring
  the tongue chain: **translation locked, swing ±0.6 rad, angularStiffness 10**,
  linearDamping 2. The 4 sphincter rim bones are kinematic animator controls (mass
  0, like `lowerJaw` and `head`), NOT dynamic FSMP bones.
- The ring/tube mesh follows the lattice by **CPU re-skinning each frame** (the
  cheek pattern — virtual bones are not in the three.js skeleton, so `getVirtualBonePose()`
  + per-frame re-skin; 122 verts for the cheek, ~200 for the ring).
- **Control parameters [DESIGN]**, mirroring the tongue's `tx*` channels and the jaw:
  `txAnusOpen` (0..1) drives the 4 rim bones radially outward from the centreline
  (0 = closed slit ~0–1 mm, mirroring the mouth's rest slit; 1 = **[DESIGN]** ~15–20 mm
  open diameter — no source measurement exists for this; the build lane must confirm
  against the owner's reference); `txAnusStretch` (radial stretch, mirroring the
  cheek hook's 8 mm drag); `txAnusSway` (peristaltic idle wave, mirroring the
  tongue's 0.2 @ 0.36 Hz). The open drive is **positional `drive()`** (lab/core/fsmp.js:
  sets all three transform stores, zeroes velocities — use drive, not poke, for
  translation-locked chains) or animator rotation added to the rim bones' rest
  pose (the jaw pattern: ADD the open angle to the rest rotation, never overwrite it
  — the W10 jaw bug). Slew-limit the open channel like `driveTongue`'s 0.02/frame.

**XPBD (`xpbd-core.mjs` / `xpbd-tongue.mjs` pattern):**
- New tet mesh **[DESIGN]** `adri-rectum-tet.json`, mirroring `adri-tongue-tet.json`:
  **3 mm voxels, 6-tet Kuhn split**, built from the tube surface the way the tongue
  tet is built from the 143-vert tongue patch. Scale guide **[MEASURED]**: tongue tet
  is 1,130 nodes / 4,530 tets for a 30.5 cm³ tongue; the rectal tube (~π·(12 mm)²·
  100 mm ≈ 45 cm³) is the same order — expect roughly **1,000–1,700 nodes /
  4,000–7,000 tets** (estimate, not a measurement). `surface_snap` per node (tongue:
  max snap 13.04 mm — the anus build must report its own max snap; a large max snap
  means the voxel fill missed the surface).
- Solver: copy the tongue's **[MEASURED]** numbers: **8 substeps, 2 iterations,
  particle radius 1.5 mm, zero gravity, self-collision on, 1-ring exclusion**;
  root pin = nodes within **6 mm of the most-posterior (deep) plane** get invMass = 0
  (the tube hangs from its deep end, mirroring the tongue hanging from its root).
- Drive: fibre activations = rest-length shortening, **GAIN 0.20, SLEW 0.02/frame,
  scale clamp [0.55, 1.15]** (the tongue's numbers, verbatim). Sphincter open =
  **circumferential fibre shortening** (the ring's fibres shorten → the ring dilates,
  the inverse of the tongue's lateral bend; the exact fibre field is the build
  lane's derivation, mirroring `driveTongue`'s dorsal/side fields).
- Skinning back: `skinTongue()` analog — each rendered tube/ring vert takes the mean
  position of the sim nodes that snap to it (tongue: 143 surface verts, all finite
  after solve).

**Preset (`squishyfx/presets/adri.json`, same file, additive — no second schema):**
- New block **[DESIGN]** `anus`, mirroring the `tongue` block: tet asset, drive
  channels (`txAnusOpen` / `txAnusStretch` / `txAnusSway`), solver params, the
  cleft capsule chain (see §4g), known gaps. New FSMP zone `sphincter_ring`
  mirroring `cheek_lattice`. The existing **`glutes` zone (mass 1.6, stiff 0.3,
  damp 0.45, maxDisp 42 mm, slapAmp 1.2)** is unchanged — the orifice rides it.

### (f) The UV remap for the black-UV cleft verts

**[MEASURED]** Blue Torso Diffuse is 2048×2048. The 28 ANUS_CORE verts: **16 sample
BLACK (RGB sum < 30), 12 sample skin**. The 16 black verts' raw UVs split into two
mirror strips — left half u ≈ 1.067–1.123 (wrapped 0.067–0.123), right half
u ≈ 1.883–1.925 (wrapped 0.883–0.925), v 0.7267–0.7716 — the extreme left/right
margins of the torso UV layout. The black region around them is 60.4% black pixels
in the sampled window (x 35–2012, y 365–662): it is a mottled unmapped margin, not a
clean rectangle — and the 12 skin core verts sample skin pixels INSIDE the same UV
bbox, so the void is interleaved with painted skin.
**Remap [DESIGN, from measured neighbours]:** shift the 16 black verts' **u toward
the atlas centre (1.5) by ~0.03–0.07 (≈ 60–140 px on the 2048 texture), v unchanged**,
landing in the cheek-skin band measured on the neighbouring buttock surface:
verts v233/v806/v1578/v2136 (|x| 0.05–0.12, height 0.88–0.96, depth < −0.05) have
u 1.144–1.150 (left) / 1.850–1.856 (right), v 0.7621–0.7784, RGB (228–235, 172–182,
137–150). Concretely: left black verts u 1.067–1.123 → ~1.14–1.20; right black verts
u 1.883–1.925 → ~1.80–1.86. The new ring/tube verts take UVs from the same cheek-skin
band (outer ring) and from a mucosa band (inner ring/tube — **[DESIGN]** new texture
region or the mouth-texture analog; the mouth gives the precedent: cavity and teeth
share `Mouth_D_2`, lips use the face diffuse). The remap is a UV-only edit (no
geometry move) and is independent of the cut — do it first, it fixes the brown sac
on its own.

### (g) Containment — how the tube stays inside the shell

Mirror the mouth's four containment layers, in the same order the W8/W9 diagnosis
chain established them:

1. **SDF push-out (mirror of `fsmp-tongue.mjs`).** Bake a **cleft/cheek SDF** from the
   Torso-3 + GP geometry around the anus (mirror: teeth SDF, 120 probes, 5×6×4 grid,
   10 mm spacing, Blender Z-up, bind-pose). The rectal tube bones (Rectum/Colon +
   sphincter lattice) are spheres against it; penetration beyond the rest baseline
   is corrected by push-out along the gradient via `setRigTransform`, inward normal
   velocity removed (restitution 0), tangential loss ≤ **μ·vnRemoved (μ = 0.3)**.
   **Rest-baseline rule is mandatory** (only beyond-rest penetration is corrected —
   the tube rests IN contact with the cleft walls by anatomy, and the pass must never
   shove it off at rest). Gap carried over: the mouth's SDF is bind-pose only and
   coarse (10 mm) — the cleft SDF inherits both limits; a per-pose rebuild is the
   Phase-3+ follow-up (the mouth's `buildMouthSDFs` rebuilds in ~50 ms for the mouth
   box — the same budget applies).
2. **Capsule chain along the cleft (mirror of `buildLipCapsules`).** The cleft is a
   thin open fold like the lips — **do NOT SDF it** (a normal-signed SDF flips sign
   across a thin sheet and traps particles: measured min lip SDF −11.66 mm, volume
   drift +61.9%). Use an analytic capsule chain along the cleft floor line
   (**[DESIGN]** 4 capsules, radius 2.5 mm by analogy to the lip chain, μ = 0.15),
   endpoints driven by the DEF-spine / DEF-thigh bone heads. Double-sided by
   construction, cannot trap.
3. **CBPC spheres (mirror of `fsmp-cbpc.mjs`).** Add buttock-cheek spheres to
   `adri-cbpc.json` (mirror: 340 rest pairs, worst gap 52.5 mm). **Warning
   [MEASURED]: the existing `hips` capsule (DEF-spine→DEF-spine.001, radius 45.8 mm,
   seg 171.3 mm) OVER-COVERS the pelvis — it will swallow the cleft and the tube
   if used as the containment volume. Do not reuse it as-is; fit dedicated cheek
   spheres from the three-mesh-bvh depth (the W8/W9 rule: BVH depth is the arbiter,
   do not hand-shrink).**
4. **XPBD skin projection (mirror of `xpbd-skin.mjs`).** Project the cleft/ring verts
   out of the Rapier capsules with vertex-ball radii + link-pair filtering + advected
   friction anchors (the W9 arm test: 42 mm press → 0.00 mm deepest penetration,
   47.5 mm skin deflection). Contact order per substep, twice: self-collision →
   capsule solvers → SDF contacts (the W8/W9 fix for wedged nodes — a tube node
   wedged between cleft wall and cheek must not be pushed into one by solving the
   other).
5. **What containment is NOT.** The mouth has no "keep the tongue inside" hack — it
   has the four layers above, and the tongue STILL needs the f244 shove / jaw-open
   pose to avoid wedging on a tooth side wall (W8/W9 known gap: without the shove the
   tip wedges on a tooth wall and the drive bends it into the wall). The anus needs
   the same honesty: the spread-open pose (cheeks parted, §4e `txAnusOpen`) is what
   keeps the tube from wedging in the closed cleft — a closed cleft + an open-driving
   tube is the wedge case, and the proof must show it does not wedge.

---

## 5. WHAT I COULD NOT DETERMINE (plainly)

1. **Jaw open angle / mouth open range.** No shape keys, no animation, no driver in
   the shipped code. The W10 proof opens the jaw (frames 240–251) but the angle is
   not in the report and the proof harness is not a shipped file. The mouth's open
   range is therefore NOT a measured number — the anus open diameter (§4e, 15–20 mm)
   is a design choice by analogy, and the build lane must confirm it against the
   owner's reference, not against a mouth measurement that does not exist.
2. **Teeth SDF rest value — two numbers in the repo disagree.** `fsmp-tongue.mjs`
   and the W10 bench say tongue03 rest sdf **16.39 mm** (radius 9.9 mm, 6.5 mm
   clearance); the W10 proof text says rest sdf **23.69 mm** (f264: 15.87 mm). Both
   are quoted as reported; they are probably different probe points (bone centre vs
   proof sample), but I did not resolve which. The anus SDF baseline must be measured
   from its own probes, not copied from either number.
3. **FEBio cheek calibration — blocked, not mine to finish.** The W7 bake never ran
   (step-1 tet inversion; CG-solid NaN at step 2). There are no pull curves and no
   calibrated fat c1. Any anus FEBio bake inherits the same solver risk; the build
   lane should not assume the bake works until it runs.
4. **The anus has no source measurements anywhere.** No rectal/cleft SDF, no CBPC
   spheres for the buttocks, no tet mesh, no per-model rectal mass/stiffness, no
   reference open diameter. Every anus-side number in §4 marked [DESIGN] is an
   analogy from a measured mouth number, not a measurement of the anus. The build
   lane's first act must be the same extraction the mouth lanes did (Blender-headless
   measurement from the real GLB: `gen-tongue.mjs` / `gen-cheek-grid.mjs` pattern).
5. **The W10 proof harness is not in the repo.** `drive()` exists in the shipped
   `lab/core/fsmp.js`, but the jaw-open driver, the finger proxy, and the proof
   choreography live in a harness I did not pull (proof tool, not a shipped file).
   I verified `drive()`'s shipped implementation (§3.3) but not the proof's jaw angle.
6. **Loop-count ±1.** The Face-2 loop sizes are 76/34/26/26 by the closed-walk count
   (162 boundary edges); an earlier open-walk count gave 77/35/27/27 (the walk
   double-counts its start vertex at closure). The 34-vert mouth hole is unaffected
   (34/34 exact stitch verified both ways).
7. **Lip-bone overlap.** 34/204 lip verts carry BOTH upper- and lower-lip bone weights
   (the fold verts) — the upper/lower split is a weighting gradient, not a hard
   boundary. The sphincter ring should expect the same (its fold verts will carry
   both top/bottom bone weights).

---

## 6. MEASUREMENT INDEX (evidence — all in this workdir)

- `parse_mouth_overview.py` / `overview.log` — all 18 prims, 18 materials, 20 images,
  727-joint skin, 1 animation, 0 morph targets.
- `parse_mouth_deep.py` / `deep.log` — boundary/manifold analysis, texture map,
  cross-prim seam coincidence, per-prim skin weights, tongue hunt, Rectum/Colon/
  Vagina/Clitoris bone inventory + vert counts.
- `parse_mouth_deep2.py` / `deep2.log` — correct-axes rest measurements, cavity loop
  trace, seam-gap NN stats, bind-pose world bone positions (hierarchy composition),
  idle-animation rotation ranges (all ≤ 0.035°).
- `parse_mouth_deep3.py` / `deep3.log` — lip slit by bone weights, front-teeth bite,
  cavity-rim non-coincident verts, approved-spot re-measure (deepest-12), nearest-vert
  ring + UVs + weights, black-UV census + remap neighbours.
- `repo/w10/` — W10-REPORT.md, adri-fsmp.xml (75,369 B), fsmp.mjs, fsmp-tongue.mjs,
  fsmp-spring.mjs, fsmp-collision.mjs, tongue-anchors.json, cheek-grid.json
  (pulled via `gh api`, main branch).
- `repo/w8w9/` — W8W9-REPORT.md, adri-mouth.json, adri-tongue-tet.json,
  adri-tongue-surface.json, xpbd-core.mjs, xpbd-tongue.mjs, xpbd-skin.mjs.
- `repo/w7/` — W7-REPORT.md, adri-cheek.feb.meta.json.
- `repo/preset/adri.json` — squishyfx preset (fsmp + tongue + collision + 6 zones).
- `/tmp/fsmp-hook.js` — `lab/core/fsmp.js` (14,511 B, read via API, ephemeral copy
  only — the shipped `drive()` implementation).

## 7. ONE-PARAGRAPH MIRROR-SPEC (for the parent's brief)

The mouth is a real hole (34-vert opening in Face-2) + a separate lip ring (204 verts,
own bones, stitched 34/34 at 0.000 mm) + an open inner cavity shell (1,061 verts,
86.4 mm deep, open at the throat) + a tongue that is a 143-vert region of the cavity
skinned to a 4-bone chain — opened by the jaw bone, closed to a ~1 mm slit at rest,
with NO shape keys and NO animation in the model. Its physics is FSMP bone chains
(cheek lattice: 38 virtual bones, ±10 mm/±0.2 rad, stiff-spring net) + an XPBD tet
tongue (1,130 nodes / 4,530 tets, fibre-drive GAIN 0.20 / SLEW 0.02) + teeth-SDF and
lip-capsule-chain contact (never an SDF for a thin sheet). Mirror it exactly: CUT a
~20 mm hole in the Torso-3 cleft floor at the approved spot (0, 0.9261, −0.1676 GLB),
subdivide ~4–8 faces into a 34-vert rim, stitch a separate 34+34-vert sphincter ring
to it at 0.000 mm, hang a ~100 mm open rectal tube off the ring toward the existing
Rectum bone (0, 0.9037, −0.0320), weight the rim to DEF-spine 0.72–0.96 + thighs
0.04–0.17 (measured) and the tube to Rectum/Colon, drive it with 4 new rim bones +
an FSMP virtual lattice + an XPBD tet tube on the tongue's numbers, remap the 16
black-UV cleft verts ~0.03–0.07 in u toward the cheek-skin band, and contain it with
a cleft SDF (rest-baseline) + a cleft capsule chain + cheek CBPC spheres + XPBD skin
projection. The open diameter (15–20 mm) and the rectal masses are design values —
no source measurement exists for them.
