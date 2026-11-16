# V2.1 CARRYOVER — tattoo re-audit + afro gate + bun (held) + neck-join measurements

Base of record: `~/workspace/_graft-seat-fix-20261110/build/megami-angel-graft-v21.glb`
— 65,676,016 B, md5 `56aa1d9af153880c91626de986573d99` (verified at lane start and again
after a mid-lane restore, see Incidents). Supersedes the v2 graft GLB as the build base.
Method of record for the head itself: FACE-ON-BODY-V21-SEAT-FIX.md (PP PR #176/#178).

**Status of this report's jobs:** Job 1 (tattoo re-audit) is COMPLETE. Job 2's collision
gate is COMPLETE with a perfect score and the convergence call is made below; its proof
render was HELD mid-step by the neck-join order (see Hold record) and is not a deliverable
here. Job 3 (bun) is HELD — measured numbers only, no proof stills rendered. A fourth
section records the neck-join measurements that sized the V2.2 neck-join rebuild.

## JOB 1 — Tattoo re-audit on v2.1: CARRY UNCHANGED (COMPLETE)

(a) Byte-compare: all 34 embedded images, v21 vs v2, are **byte-identical** — including
image 19 (`Parvati_Torso`, the painted set carrying T13/T14) and image 33 (GNM glam bake).
v2.1 touched only head geometry above the neck ring; no texture byte moved.

(b) Unclothed renders on v21 (outfit hidden **by material** via the tattoo lane's
`setMatVis` stage fix, incl. `Torso-6` — the outfit's submeshes are anonymous
geometry objects that node-name hiding cannot reach):

- `angel-megami-v21-tattoos-torso-front-20261110.png` — full visible set reads:
  T1/T2 thigh butterflies, T8 right-arm script, chest pieces in frame.
- Chest zoom crop (`v21-chest-crop.png` in the lane workdir): **T13 "XIV"** legible on
  the left upper chest; **T14 ankh-form glyph** legible at centre sternum — identical
  read to v2. (The tattoo-lane stage's `chest-close` framing lands on the abdomen —
  a pre-existing script framing quirk, identical in v2; the chest was verified via
  torso-front + crop instead.)

(c) **REPORT LINE: tattoos carry unchanged onto v2.1, all 14 pieces (T1–T14).**
Job 1 is base-independent of the neck-join question and stands regardless of the V2.2 fix.

## JOB 2 — Afro seating on v2.1 (original source afro): GATE COMPLETE, PROOF HELD

Source afro: `_hair-fit-20261109/glb/megami-hair-angel-afro.glb`, 81,320,784 B,
sha256 `96ac9898…` — the ORIGINAL, unreshaped source, seated on the v2.1 graft head.
Pipeline = the WH refit lane's winning v3 method, verbatim config: guide-strand sim
(1,000 guides / 6,516 particles, AMD TressFX model) + `collideMass` in the deform path
(per-frame SDF projection of the deformed mass → temporal damping 0.65 → spatial
smoothing 3 iters λ 0.65 → hard projection + guide bisection fallback), standoff 3 mm.
No body-scale capsules (proven strand-killers in the refit lane's measurements).
No hand edits. Fringe over the eyes **kept** per the owner's ruling (2026-11-10
~17:13 CST) — it is not a defect and is never listed as one.

### Fit — the honest read: the source mass is helmet-proportioned

Measured at bind (IBM-skinned composed state = stage bind state, + the v4 seat shift),
mass = 1,016,713 verts, radius about the staying Head bone (0, 1.48023, −0.00245):

| region | mean r (mm) | max r (mm) |
|---|---|---|
| front | 189.9 | 264.2 |
| back | 172.0 | 259.2 |
| left | 179.1 | 267.8 |
| right | 178.2 | 261.7 |
| crown | 197.1 | 267.8 |
| low | 182.4 | 227.4 |
| mid | 168.3 | 222.5 |

- Bind inside vs body SDF: **6,432 verts, min SDF −92.2 mm** (the v1 collision lane's
  own bind record was 6,433 — instrument cross-validated).
- Cap-to-head contact gap (verts within 30 mm outside the SDF): mean **21.0 mm**,
  p50 23.6, p95 29.5 — the cap does **not** hug the head. That is the helmet signature
  the owner rejected in the worn v1 afro, and it is a property of the source mass's
  shape, not of the seat: the seat itself is the measured v4 delta.
- Front hairline lowest point sits 16 mm **below** the eye line — the fringe. Kept.
- Contrast, same instrument family (WH refit lane): the reshaped REFIT-FINAL mass has
  r_max 161.6 mm after its dome was rebuilt on the real hairline track. The source
  mass was never reshaped; collideMass corrects positions per frame (collision), it
  does not reshape the rest form (fit).
  (Evidence: lane workdir `work/fit-source-afro.json`.)

### Collision gate — 160-frame choreography (settle / head-turn 0.55 rad / torso sway)

Owner standard: penetration is not supposed to happen at all. HARD GATE:
maxPen ≤ 2 mm AND ≤ 50 inside verts at ANY frame.

| window | frames | max inside | maxPen | mean inside |
|---|---|---|---|---|
| settled (f0) | 1 | 0 | 0.0 mm | 0 |
| head-turn (f25–65) | 41 | 0 | 0.0 mm | 0 |
| torso sway (f115–150) | 36 | 0 | 0.0 mm | 0 |
| full run (f0–159) | 160 | **0** | **0.0 mm** | 0 |
| final frame (f159) | 1 | 0 | 0.0 mm | 0 |

**GATE: PASS — perfect score.** Max inside at any frame 0 (bar ≤ 50), maxPen 0.0 mm
(bar ≤ 2 mm), 0 of 160 frames with penetration, collideMass hard residual 0 at every
frame. Largest per-frame correction load: 27,060 verts touched at the sway peak;
largest single displacement 124.8 mm (turn window) — the correction the unshaped
source mass needs at the shoulders, applied by the solver, not by hand.
(Full per-frame record: lane workdir `work/measures-v21-seg{0,40,80,120}.json`,
merged summary `work/gate-v21-source-afro.json`; coverage asserted frames 0–159.)

Settled-state node evidence (the v3 lane's own smoke test retargeted to this bake +
source GLB): BIND inside 6,433 / maxPen 92.3 mm → guide-collision-only settled inside
9,407 / maxPen 105.6 mm → **+ collideMass: inside 0, maxPen 0, hardResidual 0**
(tris>50mm 108, vs 106 pre-collision — the worst edge, 134.5 mm, is pre-existing in
the raw deform: the source afro's own long edges, not a collision artifact).

### Convergence (owner rule: one afro of record — first past the gate wins)

Both treatments now hold a perfect gate score — but they did not get there at the
same time, and they do not fit the same:

- **WH refit lane (REFIT-FINAL, sha256 `b671d07e…`) passed FIRST** — 2026-11-11
  ~00:20 UTC, 0 inside / 0.0 mm / 0 of 160 frames (its `work/gate-v3.json`). Under the
  owner's rule (whichever passes the zero-penetration shoulder gate first wins),
  **REFIT-FINAL + the v3 collideMass solver is the afro of record.**
- This lane's candidate (original source on v2.1) passed second (~02:16 UTC) with the
  identical score — and loses on fit regardless: its rest mass is unshaped
  (r_max 267.8 mm, contact-gap mean 21.0 mm — the helmet proportions the owner
  rejected on 2026-11-10), where REFIT-FINAL's mass was rebuilt on the real hairline
  track (r_max 161.6 mm). collideMass fixes penetration; it does not reshape a
  helmet into a fit.
- What this lane's run proves: the collision method is **part-independent** — the
  same solver config takes even the unreshaped source mass from 6,432 bind-inside /
  9,407 settled-inside verts to zero penetration across the full choreography. The
  losing treatment is adopted-away per the rule; no second afro ships.

### Proof — HELD, not delivered

The afro proof render (160-frame video + stills) was stopped at **19 of 160 frames**
(f000–f018) by the parent's neck-join hold (see Hold record). Those partial frames are
**not a deliverable and are not presented as proof.** The deliverable for Job 2 is the
gate record above plus the settled-state node evidence.

## JOB 3 — Bun on v2.1: HELD — numbers only, no independent float measured

Job 3 was held under the same neck-join order before its proof stills were rendered
(one earlier render attempt timed out under box load; no stills exist). What stands is
the measurement, re-confirmed on the v2.1 head from the seat-fix lane's post-fix
measurement (`v21-hair-float-postfix.json`, re-read for this report) — the graft never
moved the bun: its world verts are byte-identical between the v5 body and the graft.

| part | contact verts | contact mean (mm) | p90 (mm) | within 2 mm |
|---|---|---|---|---|
| Hair.001 (bun mass, seat-fix measurement naming) | 14,749 | 15.93 | 27.06 | 2.3% |
| AngelHairScalpCap | 121 | 14.15 | 26.05 | 14.9% |
| AngelHairStraight | 112 | 15.15 | 26.91 | 5.4% |

Front hairline lowest point: y = 1562.48 mm; hairline above eye line 38.2 mm on v2.1
vs 39.1 mm on v5's own head (and the v5-family contact mean is 15.75 mm vs v2.1's
15.93 mm). On the oversize v2 head the bun sat *closer* than on v5's own head; on the
corrected v2.1 proportions its seat statistics land inside the v5 family — **no
independent bun float is measured on v2.1.** The float the owner saw was the v2 head's
own oversize proportions (crown +4.22 mm), which the seat fix already corrected at the
head, not the hair. This is stated as held-with-numbers, **not** as a completed refit:
no refit was run and no proof stills were rendered.

**Follow-up note:** on this build the bun is realised as the **AngelHairStraight
meshes** (the v21 stage's object listing shows `AngelHairScalpCap` +
`AngelHairStraightMesh(_1)`; there is no `Hair.001` object on the graft build — that
name in the table above is the seat-fix measurement's naming). Any future bun work on
this build targets the AngelHairStraight meshes.

## NECK-JOIN MEASUREMENTS — v21 GLB as-is

Measured after the owner flagged a neck-join defect on the v21 graft (annotated
rig-overlay front, 2026-11-10 ~20:40 CST): a wide horizontal "shelf" / collar-disc at
the neck's bottom edge, with the torso neck-column sitting below it and the head side
not visibly connecting down to the body side. Instrument: triangle–plane cross-section
contours, world-bind, stage morph defaults (AngelFace=1, AngelBody=1); axis = Neck bone
(x,z); cut plane y = 1412 mm. Graft mesh 8: prim 0 = body, prim 7 = grafted head.
v5 mesh 10: prim 0 = torso (spans the neck), prim 1 = face (starts at y=1437.3 — v5's
neck at the plane is continuous torso-prim surface; there is no separate v5 head ring
at the plane). Evidence: lane workdir `work/neck-join-v21.json` +
`work/neck-join-supp.json`.

**(a) At the weld (y=1412).** Graft head ring (490 verts, exact): r_mean 41.47 /
r_min 33.72 / r_max 54.19 mm; width 106.54 × 42.56 mm. Body contour at same height:
r_mean 44.19 / r_max 61.11; width 115.21 × 77.81. Body at cut−10: r_mean 49.72 /
r_max 79.07, width 150.08 × 83.42 (shoulders entering). Body at cut−20: r_mean 61.13 /
r_max 104.43, width 199.87 × 92.60. → At the plane itself the head ring is **NOT
radially wider than the body** (r_mean −2.7 mm); matched-angle gap head-ring vs
body@cut−2mm: head wider in 15/37 bins, max +2.86 mm (θ=−95°, her right side),
+1.78/+1.71 at front centre; mean gap −0.40 mm. The step at the front centre: head
front r_max 38.17 vs body front at plane 35.50 = 2.67 mm ledge, resolved by cut−5
(body front 38.83).

**(b) Ring vs the ring it replaced (v5 continuous neck section at y=1412):**
r_mean 43.86 / r_max 60.84, width 114.70 × 78.68. Graft head ring deltas: r_mean −2.39,
r_max −6.65, width_x −8.16, **width_z −36.12 mm**. The graft's bottom ring is narrower
overall and drastically SHALLOWER front-to-back — a flat wide ellipse (106.5 × 42.6)
where the original neck section is a deep round section (114.7 × 78.7). That flat disc
IS the owner's "collar-disc."

**(c) Vertical extent of the shelf:** two parts. (i) The flat-disc shape is confined
to the head's bottom ~2–5 mm (head width_z: 42.5 @plane → 47.1 @+2 → 81.0 @+5).
(ii) Above it, the grafted head's neck segment stays wider than v5's neck at the same
heights for ~25 mm up: neck-component width_x graft vs v5 = 127.1 vs 100.8 @+5,
128.4 vs 89.6 @+10, 119.1 vs 80.6 @+15, 88.0 vs 69.4 @+25; side r_max excess
+13.4 / +22.7 / +26.6 / +15.4 mm at the same heights. Below the plane the body front
catches the head front within 5 mm and the body sides are already wider at −2 mm —
the ledge does NOT extend down the body; the shelf is the head-side segment (disc +
~25 mm flared neck) sitting on the column.

**(d) Attribution — graft-introduced, head-side dominant.**

- Head mesh's own widening: from its ring (side r_max 53.98) the head flares
  laterally/backward to side r_max 69.8 @+10 and back r_max 60.3 @+10, while its FRONT
  recedes (front r_max 31.1 @+10 vs v5's 36.3) — a wide, back-heavy neck section, vs
  v5's rounder neck (width_z 72–79 mm through the whole zone; graft head width_z only
  42.5–47.1 in its bottom 2 mm).
- Body side: contributes ~nothing — v21's body contour at the plane matches v5's torso
  to r_mean 0.33 / r_max 0.27 mm (untouched v5 geometry), and v5's own surface flows
  across the plane with a step of only r_mean +2.05 mm / front +0.73 mm (±2 mm
  slices). The trapezius widening below the plane (width_x 115→137 by −20, neck
  component) is v5's own anatomy, identical in the original build.
- v5 ORIGINAL: NO shelf — its section morphs smoothly (width_x 137 @−20 → 114.7 @0 →
  89.6 @+10 → 69.4 @+25; width_z 72–93 throughout; front r_max 36–45 throughout). The
  discontinuity exists only where the graft head's flat disc + flared neck meets the
  body column.

These numbers sized the V2.2 neck-join rebuild (own lane,
`~/workspace/_graft-neck-fix-20261110/`): the disc is ~36 mm too shallow in z; the head
neck is ~23–27 mm too wide per side at +10/+15; v5's neck section at the plane is the
target profile. No fix was attempted in this lane.

## HOLD RECORD

- 2026-11-11 ~02:40 UTC — parent order on the owner-flagged neck-join defect: afro +
  bun work held mid-step. State at hold: Job 2 gate COMPLETE (perfect score, above);
  afro render stopped at 19/160 frames (f000–f018 on disk in the lane workdir,
  resumable by existence-check; no frames deleted); bun stills not started. Job 1 was
  already COMPLETE and base-independent, and stands.

## Incidents (recorded, not hidden)

- Mid-lane, the disk-stage sweep stored the v21 GLB to PP release
  `megami-facebody-20261110` (pull-back verified) and cleared the local file while
  this lane was using it — the same pattern that hit the WH v3 lane at 23:23 UTC.
  Job 1's renders predate the clear and stand. The GLB was restored from the release
  and re-verified (65,676,016 B, md5 `56aa1d9af153880c91626de986573d99`).
- The measures driver's first three segment attempts timed out at 600 s: the segment
  runner hardcoded the WH lane's stage directory, so the v21 stage page 404'd and
  `__ready` never set. Fixed (STAGE_DIR parameterised); probe then loaded READY in
  ~48 s with frame 0 at 0 inside / 0.0 mm.
- A transient per-user disk-quota error (EDQUOT) was hit once and self-cleared;
  disk 119–120 G / 150 G throughout.
