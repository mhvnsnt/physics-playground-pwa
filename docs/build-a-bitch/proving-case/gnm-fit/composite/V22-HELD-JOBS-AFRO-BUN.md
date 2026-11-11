# V2.2 HELD JOBS — Afro of record seated + bun proof, on base v22

Closes the two jobs HELD from the v21 carryover lane (PR #179) when the owner
flagged the neck-join shelf. Both jobs rebased onto the new base of record:

- **Base:** `megami-angel-graft-v22.glb` — 65,676,016 B,
  md5 `3616981d049db76b813dbbc3688ee4d6`,
  sha256 `97fad633e82054e379becd60423590ec2b0bb59fd93d60871d7e894ebfc1481f`
  (PR #180 neck-join rebuild; md5 re-verified after every runtime restart).
- **Constraint honoured:** the v22 GLB was NOT modified by either job. Hair is
  a separate part seated on it; all geometry work happened part-side or in the
  solver, never in the body file.

---

## JOB A — Afro of record (REFIT-FINAL) seated on v22

**Part:** `megami-hair-angel-afro-REFIT-FINAL.glb`
(sha256 `b671d07e6f4b88a5459c1c9e2db54d12ab26ba4c9d7aa0afad726c0829279789`,
81,362,832 B) — the afro of record per the PR #179 convergence call.
**Solver:** collideMass, WH v3 config verbatim — standoff 3 mm, damp 0.65,
smooth 3 iters λ 0.65, hard projection + guide bisection fallback; guide-strand
sim (1,000 guides / 6,816 strand particles / 1,016,713 mass verts). No
body-scale capsules. No hand edits.
**Collision surface:** the v5 body SDF (`megami-body.sdf.{json,bin}`) — correct
for v22 because the v22 neck was re-profiled TO the v5 neck profile and the
skeleton is byte-identical v5↔v22 (470 joints, IBM bytes identical).

### Fit metrics on v22 (bind pose, vs body SDF)

| Metric | REFIT-FINAL on v22 | Source afro (same instrument) |
|---|---|---|
| Bind inside verts | **0** | 6,432 |
| Min SDF distance | **+7.9 mm** | — (matches WH floor report 7.92) |
| Contact gap (≤30 mm band) | mean 15.22, p50 12.61, p95 28.65 mm | mean 21.0 mm |

Radius about the staying Head bone (mm, mean / max):

| Region | REFIT-FINAL | Source afro |
|---|---|---|
| front | 165.5 / 224.1 | — |
| back | 134.0 / 223.2 | — |
| left | 139.4 / 227.7 | — |
| right | 139.0 / 220.8 | — |
| crown | 171.3 / 227.7 | — |
| low | 135.4 / 214.1 | — |
| mid | 131.4 / 194.9 | — |
| overall max | **227.7** | 267.8 |

REFIT-FINAL is tighter than the source afro in every region on the same
instrument. Front hairline lowest point 1474.4 mm = fringe 48.9 mm below the
eye line — **kept per the owner's fringe ruling** (hair over the eyes is
liked, not a defect; never gated, never cut back).

### OWNER'S HARD GATE — 160f choreography on v22: **PASS, perfect score**

Gate: maxPen ≤ 2 mm AND ≤ 50 inside verts at ANY frame. Result: zero
penetration at every frame.

| Window | Frames | maxInside | maxPen (mm) | maxTouched | maxDisp (mm) | maxHardResidual |
|---|---|---|---|---|---|---|
| settled (f0) | 1 | **0** | **0.0** | 18,570 | 49.6 | 0 |
| turn (f25–65) | 41 | **0** | **0.0** | 53,796 | 89.8 | 0 |
| sway (f115–150) | 36 | **0** | **0.0** | 51,688 | 102.3 | 0 |
| full run (f0–159) | 160 | **0** | **0.0** | 53,796 | 102.3 | 0 |
| final (f159) | 1 | **0** | **0.0** | 18,376 | 49.6 | 0 |

All four measure segments passed first-attempt. Cross-validation: the full-run
maxTouched 53,796 and maxDisp 102.3 mm are EXACTLY the WH v3-on-v5 gate
figures — the v21→v22 base swap is collision-neutral for this part, and the
re-profiled v22 neck did not introduce any contact the solver had to fight.

### Proof (owner copies in `~/workspace/your_files/`)

- Video: `angel-megami-v22-afro-proof-20261110.mp4` — 640×960, 20 fps,
  ffprobe-verified 160 frames, 8.0 s, 1,942,604 B. All 160 frames
  PIL-verified (0 corrupt) before encode.
- Stills at settle f0 / turn-peak f44 / sway-peak f133, three views
  (q34 = the video camera; front cx=0.0, cz=0.84; profile cx=0.84, cz=0.0):
  `angel-megami-v22-afro-{q34,front,profile}-{settle,turnpeak,swaypeak}-20261110.png`.
  Each still pass's printed solver stats match the gate measures exactly
  (f0 touched 18,570 / maxDisp 0.0496 m; f44 53,719 / 0.056 m; f133 50,981 /
  0.0591 m), so the stills show the same simulated states the gate measured.
- Own-eyes read of all 9 stills + video frames: the afro mass rests ON the
  shoulders and chest at settle, follows the head through the turn, and stays
  seated through the sway — no hair inside the neck or shoulders in any frame.
  The v22 neck join reads clean in profile (no shelf, no step).

**Named visual residual (not a gate item):** large flat dark shards are
visible at the afro's lower sides in the proof renders. These are part of the
REFIT-FINAL strand-card geometry itself (present in the part as authored,
visible in the WH v3-era material as well) — they are a *look* property of
the afro of record, not penetration and not a seat defect; the gate numbers
above are the arbiter for seating. Flagged here so it is never mistaken for a
collision failure — or hidden.

**Process incidents (recorded, not hidden):** the box restarted three times
during the proof render (05:31, 07:25, ~09:25 UTC), killing the render driver,
Chromium, and the local stage server each time. The driver's epoch+resume
design banked frames incrementally (61 → 91 → 121 → 151 → 160) and no frame
was ever lost or re-derived. Parallel Chromium passes on this box crash tabs
under memory pressure — all passes were serialized after the first lesson.

---

## JOB B — Bun proof on v22

### Naming discrepancy (brief vs file fact)

The brief stated no `Hair.001` object exists on the graft build. A direct GLB
parse of v22 (identical in v21) shows the opposite: node **`Hair.001` EXISTS**
(mesh 2, 2 prims, materials `25_Material40` / `25_Material41`, real textures
435 KB / 1.29 MB), alongside `AngelHairScalpCap` (mesh 0) and
`AngelHairStraight` (mesh 4). The brief's names came from the three.js stage's
mesh-object naming. All three hair meshes were measured; `Hair.001` is the bun
that renders on this build.

### Seat numbers on v22 (seat-fix instrument family, cross-validated)

The instrument reproduces the recorded v21 and v5 numbers EXACTLY, so the
v21↔v22 comparison is same-instrument.

| Measure | v22 | v21 | v5 |
|---|---|---|---|
| Hair POSITION bytes (meshes 0/2/4, per-prim sha256) | **byte-identical to v21** | — | — |
| Eye-mid (sclera centroid) | 1524.41 mm | 1524.41 mm | — |
| Hairline-to-eye | **38.1 mm** | 38.2 mm | 39.1 mm |
| Hair.001 headline contact mean (n ≈ 14.7k) | 16.30 mm | 15.93 mm | 15.75 mm |
| Hair.001 **seat zone** (y ≥ 1500): contact n / mean / p90 | **9,212 / 17.51 / 27.83** | 9,212 / 17.51 / 27.83 | — |
| Hair.001 nape low zone (y < 1500): contact n / mean | 5,513 / 14.27 | 5,537 / 13.30 | — |
| AngelHairScalpCap contact (n / mean / p90 / frac ≤2 mm) | 121 / 14.15 / 26.05 / 0.149 | identical | — |
| AngelHairStraight contact mean | 18.43 mm | 15.15 mm | — |

**Reading:** the seat zone (scalp/crown, where a bun's seat is judged) is
numerically IDENTICAL on v22 and v21 — same verts, same contacts, same mean,
same p90. The headline mean shift (15.93 → 16.30) is entirely in the nape low
zone, whose verts measure distance to the RE-PROFILED v22 neck surface — the
neck changed under them, the hair did not move. Hairline-to-eye 38.1 mm sits
inside the v5 family (39.1).

**Verdict: the bun seat on v22 = the v21 seat, inside the v5 family. NO
REFIT indicated, none done.**

### File fact discovered (affects any future in-body hair render)

`AngelHairBlack` / `AngelHairBlonde` base textures in the v5, v21 AND v22
GLBs are **1×1 white stub pixels (250 B)** — the in-body AngelHair cap/straight
copies were never textured in this family. They render as white sheets in any
renderer; that is the file's authored state, not a stage bug. (The real
straight hair lives as a separate registered part GLB.) The bun proof stills
therefore show `Hair.001` (real textures) and hide the stub-textured copies;
the all-visible set is preserved in the lane workdir for the record.

### Proof stills (owner copies in `~/workspace/your_files/`)

`angel-megami-v22-bun-{front,q34,profile}-20261110.png` — bun visible, outfit
hidden BY MATERIAL (`setMatVis`, incl. `Torso-6`; `AngelHeadband` also hidden
by material — it loads material-named, so node-name hiding misses it).
Own-eyes: the bun sits seated on the v22 head from all three angles — dark
brown glossy topknot, wisps at the sides, hairline reads natural in profile
and the v22 neck join is clean below it. Named remainder: the pale forehead
band between the bun edge and the brows is the GNM bake's scalp/hair-region
shading panel (a known head-bake residual), NOT seat float — the geometry
stats above are the arbiter.

---

## Method / reproducibility

- Stages: WH v3 afro stage verbatim with exactly two swaps (body → v22 GLB;
  solver import → local copy, md5-identical to WH:
  browser `fbeae2f59f05bfa606e4d0799dc75b98`,
  node `3c8cc443def2a32dfc8e3de919387640`).
- Gate driver: 4 segments × 40f, merged gate JSON in the lane workdir
  (`work/gate-v22-refit.json`); fit JSON `work/fit-refit-on-v22.json`;
  bun JSONs `work/bun-measure-v22.json` + `work/bun-measure-v22-extra.json`.
- Lane: `~/workspace/_v22-held-jobs-20261110/` (CHECKPOINT.md carries the full
  step log, incidents included).
