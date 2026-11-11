# FACE-ON-BODY V2.1 — graft seat-height fix + unclothed proof (2026-11-10)

Owner correction (2026-11-10 ~16:05 CST), his words in substance: the grafted head
"looks like you got it up too high"; the V2 proof frames wear the outfit with its
high collar/turtleneck, which hides the neck join — he reads that as concealment,
and he is right that the join was never shown; and his prescribed measurement
method: "turn the [head] and count the pixels that you got the gap, and then move
it the amount of pixels that the gap is."

This lane measured the seat three independent ways (anatomy, bones, and the
owner's pixel method, run literally), reconciled them, fixed exactly what the
measurements indicted — no more, no less — and re-shot the proof the way a seat
proof has to be shot: unclothed, join fully visible, with a rig overlay so the
placement can be judged bone by bone.

**Headline: the head was NOT uniformly too high, and a downward translation
would have been the wrong fix.** The jaw/chin was already seated (chin underside
24.9 mm of visible neck on the graft vs 25.3 mm on the body's own head — a 0.4 mm
difference). What was wrong was proportion: the GNM head, placed by a single
similarity anchored on facial landmarks, sat on the staying skeleton **too tall
and too wide for that skeleton's frame** — crown +4.22 mm high, eye line
+2.93 mm high, inter-ocular distance +3.50 mm wide, eyeball↔eye-bone offsets
4.39/4.58 mm where the body's own head carries 2.69/1.04 mm. That oversize is
what reads as "up too high": a longer crown and a higher eye line over a
correctly seated jaw. Per the owner's Addendum-2 decision order, the fix is a
**measured scale of the head geometry about the bone frame** (pivot at the
staying Head bone), not a translation. After the fix: **crown 1602.12 mm — the
v5 body's own crown, exact**; IOD 42.36 mm = v5; chin underside 1437.74 vs v5
1437.30 (+0.44); eyeball↔eye-bone offsets **1.74/1.63 mm — tighter than v2's
4.39/4.58 and inside the body's own 2.69/1.04 family**. The skeleton is
zero-diff against the v2 file. The GLB changed — §9, flagged for the tattoo lane.

Standing process rule recorded in §7: **proof frames for a join/seat are shot
unclothed or with the join region uncovered; a proof that covers the thing being
proven is not a proof. The V2 set violated this rule** (its visibility pass never
hid the outfit's Top/collar on the engine stage, so every V2 "proof" frame wore
the turtleneck). This report says so plainly, as ordered.

---

## 1. Route decision (owner-directed, unchanged from V2)

The graft method stands (owner-approved 2026-11-10 ~16:04 CST): actual finished
GNM head, cut at the measured neck plane, seated on the staying skeleton, welded,
bound by automatic weight transfer. This lane changes only the head's
**proportion relative to the bone frame**, through the same build pipeline
(stage-1 placement map → weight transfer → assembly → lash append). No hand
editing: the correction is one measured map applied inside the pipeline's own
placement step, and every downstream stage re-ran unmodified.

Fix decision (Addendum 2, decision order applied in sequence):

- (a) Overlay + numbers first — done (§2, §3; overlay sets in this PR).
- (b) The bones sit right and the float is a geometry size/proportion mismatch →
  **measured scale/stretch of head geometry about the bone frame**. ✅ chosen.
- (c) Pure translation — **rejected by the measurements**: the vertical error is
  not uniform (chin ≈ 0, eyes +2.9, crown +4.2). A translation by any single
  amount would have dragged correctly seated anatomy (the jaw) off the bones it
  was bound to, exactly the failure the owner warned against.

## 2. Measurements — three ways, reconciled

All measures on the shipped-file frame (world-bind surface: bind pose +
AngelBody morph at 1.0, which reproduces the file's prim-7 surface to 7.4e-08 m).
Cut plane y = 1412.00 mm throughout. Reference standard: the v5 body of record
(`megami-angel-pilot2-v5.glb`, its own head on its own rig). The staying skeleton
is byte-identical in both files (verified in V2 and re-verified here): Neck
y 1422.23, neck-1 1445.78, Head (0.05, 1480.23, −2.45), lowerJaw y 1491.45,
eye bones (±22.3, 1523.8, ~51.0).

### 2a. Anatomy (graft head vs the body's own head)

| measure | v5 own head | graft v2 | delta |
|---|---|---|---|
| crown y | 1602.12 | 1606.34 | **+4.22 mm** |
| eye-mid y | 1523.34 | 1526.27 | **+2.93 mm** |
| inter-ocular distance | 42.36 | 45.86 | **+3.50 mm** |
| chin underside y (front-slice instrument) | 1437.30 | 1436.90 | **−0.40 mm** |
| visible neck, cut plane → chin underside | 25.30 | 24.90 | −0.40 mm |
| head height, crown − chin underside | 164.82 | 169.44 | +4.62 mm (+2.8%) |
| shoulder top (torso p99) | 1409.39 | 1411.92* | — |

\* the graft's "shoulder top" sample is contaminated by the head's own neck stub,
which descends over the torso neck to the cut plane; the torso itself is the same
body in both files.

**Instrument correction, stated plainly.** This lane's first anatomy pass took
the head mesh's y-minimum as the "menton" and reported the chin 25.30 mm low and
visible neck 0.0 mm. That point (y = 1412.00) is a **back-of-neck ring vertex**,
not the chin — a mis-measurement by this lane, caught and retracted in the
checkpoint before anything was built on it. The correct instrument (front slices
z ∈ [0.02, 0.06], |x| < 0.02, lowest surface point) gives the chin underside
above. The first candidate fix built on the wrong instrument (a 0.848 vertical
squash) was preserved as a rejected candidate and **not shipped**
(`build/graft_stage1_s0848_rejected.npz` in the lane workdir). The raw
`measure_seat.json` still carries the first-pass fields (`menton_y: −25.3`,
`head_height: 29.52`, `neck_visible_cut_to_menton_mm: {graft: 0.0}`); they are
superseded by the chin-underside instrument and by `verify_v21.json`, and are
kept in the file as the honest record of the correction, not as results.

### 2b. Bones (anatomy vs the staying skeleton's frame) — the hard gate

The skeleton-first gate asked: is the head high relative to the **bones**, or
only relative to the body's surface anatomy? Answer: **neither, uniformly — the
head's proportions exceed the bone frame's, at the top and sides only.**

| bone ↔ anatomy | v5 own | graft v2 | read |
|---|---|---|---|
| eyeball − eye bone, L norm | 2.69 | 4.39 | balls sit off their bones |
| eyeball − eye bone, R norm | 1.04 | 4.58 | balls sit off their bones |
| eyeball − eye bone, dy L/R | −1.37 / +0.44 | +2.62 / +2.32 | both high |
| eye-mid − Head bone, dy | +43.11 | +46.04 | +2.93 high |
| crown − Head bone, dy | +121.89 | +126.11 | +4.22 high |
| chin underside − Head bone, dy | −42.93 | −43.33 | jaw in family |

GNM's own head joint, carried through the V2 similarity, lands at
(−13.75 dy, −10.21 dz) from the staying Head bone (norm 17.13 mm): the two rigs'
pivots never coincided, which is expected and harmless — what matters is the
anatomy-to-bone offsets above, and they say the face's upper half rides high and
wide on this skeleton while the jaw sits where the body's own jaw sat.

### 2c. Owner's pixel method, run literally

Identical cameras for both models (front: target (0, 1.47, 0.02), dist 0.62,
fov 55; profile: target (0, 1.5225, 0.030), dist 0.55; viewport 720×1280).
Measured 3D landmarks projected through the same camera math onto the actual
frames; rows counted; px → mm at each landmark's own depth.

| landmark | front Δpx | front Δmm | profile Δpx | profile Δmm | 3D Δmm |
|---|---|---|---|---|---|
| crown | −8.0 | +4.19 | −9.4 | +4.22 | +4.22 |
| eye-mid | −7.3 | +3.47 | −6.6 | +2.93 | +2.93 |
| Neck bone | 0.0 | 0.00 | 0.0 | 0.00 | 0.00 |
| shoulder top p99 | −4.9 | +2.54 | −5.7 | +2.53 | +2.53 |

Pixel-derived mm match the 3D measures to ≤0.5 mm at every landmark, and the
Neck bone projects to the **identical row in both frames** — the rig never
moved; only the head geometry around it was oversize. (The pixel file's menton
row used the superseded y-minimum instrument; the corrected chin-underside
measure is §2a.)

### Reconciliation

Three independent instruments agree: **no uniform vertical offset exists.**
Chin/jaw ≈ 0 (−0.40 mm), eye line +2.93, crown +4.22, width +3.50. The defect is
a proportion mismatch between the placed GNM head and the staying skeleton/body
frame — a similarity anchored on facial landmarks preserved the face's internal
geometry but not the head's fit to this body's neck-and-shoulder frame. The
owner's eye was right (the head read high); the mechanism was oversize, not
seat height.

## 3. Rig overlay proof

Overlay renders (this PR): the staying skeleton's face/neck chain drawn over the
unclothed renders at the same cameras — Neck → neck-1 → Head → eye.L/R,
Head → lowerJaw → tongue01–04, plus upperTeeth, lowerTeeth, ear.L/R markers
(amber) and the brow/lid/lip rig leaves (cyan), with the measured bone↔anatomy
offsets in the HUD. Three sets: **v2 graft pre-fix**, **original v5 (reference
standard)**, **v2.1 post-fix**. Own-eyes read of all three sets: every marker
lands on the anatomy it drives in every view — eye markers dead-centre in the
sockets in both models, Neck marker deep in the neck column in both. The
post-fix set differs from pre-fix exactly where the numbers say it should: the
eye markers sit tighter to the ball centres and the crown sits lower over the
Head bone. HUD line-clipping note: in the v2.1 HUD the crown offset text runs
past the panel's right edge ("+121.89mm vs Head bo…" truncated at the frame
edge); the number itself is in §5 and `verify_v21.json`.

## 4. The correction

Seat map applied in the stage-1 composed space (the pipeline's own placement
step), about the staying Head bone O = (0.05, 1480.23, −2.45) mm:

- **s_y = 0.96655** — crown ratio about the pivot: 121.89 / 126.11 (v5's
  crown-above-Head-bone over the graft's).
- **s_x = s_z = 0.92368** — IOD ratio: 42.36 / 45.86.
- **Blend band:** smoothstep weight w(y) = 0 at the cut plane (y = 1412) rising
  to 1 at y = 1457 (cut + 45 mm). Weld-ring verts are unmoved **by
  construction**; stage-1 self-check after the re-run: crown lands at 1602.12
  exactly; welded-ring max move 0.009 mm (tri-clip float noise).
- The lip-plump offsets (a stage-1 input) were pre-converted against the same
  map — off′ = seat(P + off) − seat(P) — so the construction's plumped positions
  land on the seated surface, not beside it.
- Weight transfer, assembly, and lash append then re-ran **unmodified**; the
  glam lash band positions were carried through the same seat map so the lashes
  follow the re-seated eyeballs.

Skeleton: untouched by construction, and verified zero-diff after (§5).

## 5. Re-verification on the fixed file

**Skeleton zero-diff (v2.1 vs v2):** 487 nodes, node names identical, 470 joints
identical order, inverse-bind-matrix **bytes identical**, all node TRS
identical. The skeleton does not move. Ever.

**Post-fix anatomy (world-bind frame):**

| measure | v5 own | graft v2 | **graft v2.1** |
|---|---|---|---|
| crown y | 1602.12 | 1606.34 | **1602.12 (exact)** |
| chin underside y | 1437.30 | 1436.90 | 1437.74 (+0.44) |
| head height crown−chin | 164.82 | 169.44 | 164.38 |
| eye-mid y | 1523.34 | 1526.27 | 1524.73 (residual +1.39) |
| IOD | 42.31–42.36 | 45.86 | **42.36 (matched)** |
| eyeball↔eye-bone L norm | 2.69 | 4.39 | **1.74** |
| eyeball↔eye-bone R norm | 1.04 | 4.58 | **1.63** |
| eyeball↔eye-bone dy L/R | −1.37/+0.44 | +2.62/+2.32 | +1.07/+0.77 |

**Ring gap — honest correction to V2's "0.000" claim.** V2's ring-weld figure
holds only in the stage-1 composed frame, where its verification sampled both
polylines from the same `ring_radius` function — self-referential. Measured in
the **shipped-file frame** (AngelBody = 1): matched-angle radial gap max
**16.72 mm**; head→body-ring nearest-neighbour max **13.25 mm** / mean
**2.89 mm**. Unchanged by this fix (16.72 / 13.25 / 2.89, both files): the
residual lives in the seated band's radial profile against the body's irregular
ring loop (body ring radius ranges 36.8–61.0 mm), not in seat height. In the
renders this is the join's visible signature: the head's neck stub descends over
the torso neck and terminates in a slight flare at the cut plane — a close
overlap, not a flush blend. Named here as a residual (§8), not hidden, and not
what this lane was briefed to change.

**Lash seat:** lash-band verts to eyeball centre, min 9.67 mm (v2: 10.41) —
the lashes followed the seat map onto the re-seated balls (ball radius ~11 mm);
no lash regression.

**Driven spot-checks (same pose harness as V2's driven tests):**

| check | v2 | v2.1 | read |
|---|---|---|---|
| lowerJaw +25°, mouth band max | 31.09 | 29.59 | in family |
| morph "open height 4", max | 43.92 | 42.28 | in family |
| neck bend fwd 20°, ring gap max bind→posed | 66.41→64.53 | 66.41→64.53 | identical behaviour |
| neck turn 25°, ring gap max bind→posed | 66.41→65.80 | 66.41→65.80 | identical behaviour |
| eyelid bones close 18°, lid band max | 5.23 | 4.02 | scales with the 3.3% shorter head |

(The strict-tolerance ring metric is dominated by the loop-shape mismatch of
§5's ring paragraph, in both files equally — it measures the overlap's shape,
not tearing; posed gaps do not grow under either neck pose.)

## 6. Hair float check (stock straight bun — measure only, per brief)

The bun (`Hair.001`, 25,948 verts) is unskinned in both files; its world verts
are byte-identical between v5 and the graft — the graft never moved it. Contact
zone = hair verts within 30 mm of the head surface.

| | pre-fix graft head | **post-fix v2.1 head** | v5 own head |
|---|---|---|---|
| contact-zone mean | 13.57 mm | **15.93 mm** | 15.75 mm |
| contact-zone p90 | 25.01 | 27.06 | 26.31 |
| contact verts | 16,178 | 14,749 | 8,805 |
| scalp cap contact mean | 13.88 | 14.15 | 25.2 |
| straight strands contact mean | 13.78 | 15.15 | 23.5 |
| hairline front lowest y | 1562.48 | 1562.48 (hair unmoved) | 1562.48 |
| hairline above eye line | 36.2 mm | **38.2 mm** | 39.1 mm |

**Verdict: there is no independent bun float, before or after.** The bun was a
passenger of the head's crown oversize: on the oversize head it sat *closer*
than it sits on the body's own head (more contact verts, lower contact mean);
after the head was re-proportioned, its seat statistics land in the v5 family
(15.93 vs 15.75 mm mean; hairline-to-eye-line 38.2 vs 39.1 mm). No refit was
done or is indicated for the seat; any straight-option refit is a separate
lane's call.

## 7. Proof — unclothed, and the standing process rule

Engine-stage renders of the fixed graft, **no outfit, no collar, no hair** —
front / 3/4 / profile at head-and-shoulders framing + full-body front — plus the
pre-fix graft and v5 bare sets at identical cameras for comparison. All frames
in this PR; owner copies under `~/workspace/your_files/` with new filenames.
(The planned hair-on comparison pass was dropped from the deliverables: on this
stage the Angel straight-hair cards ignore the AngelBody morph and present
untextured without an equipped hair part loaded, so a hair-on frame from this
stage would show a stage artifact, not the bun's seat. The hair-float verdict
rests on the direct geometry measurement in §6, which does not depend on the
stage.)

**Standing process rule (this line, from this lane forward): proof frames for a
join/seat are shot UNCLOTHED or with the join region uncovered — a proof that
covers the thing being proven is not a proof.** The V2 proof set violated this
rule: its visibility pass addressed outfit nodes by name, but on this stage the
outfit loads as material-named objects, so the Top — and its high collar — was
never hidden, and every V2 frame wore the turtleneck over the join it was meant
to prove. The join was in fact visible in the geometry all along (the bare
frames show it plainly); it was the proof that failed to show it. This lane's
stage copy hides by **material** name; the bare frames were verified unclothed
by own-eyes read before use.

**Own-eyes read of the v2.1 frames:**

- *Front:* head proportion reads natural against the shoulders (the pre-fix set
  reads subtly long in the crown by comparison); neck length proportionate; the
  join reads as a horizontal shadow line at the neck base — present, not
  concealed.
- *Profile / 3/4:* the head's neck stub descends over the torso neck and ends in
  a flared skirt at the cut plane — the §5 overlap residual made visible; more
  prominent in profile than front. The head's silhouette above the join is
  clean; jaw line and chin sit at the body's own height.
- *Full body:* head-to-body proportion correct at full framing.
- Eyes remain the known pale/milky placeholder (owed in-engine eye pass, named
  in V2 and unchanged here — not a seat defect).

## 8. Residuals (named, none silent)

1. **Eye-mid residual +1.39 mm** (1524.73 vs v5 1523.34). The seat map's factors
   were set by the crown and IOD ratios; the eye line lands 1.39 mm high of
   v5's. Eyeball↔bone offsets nevertheless improved past v5's own family
   (1.74/1.63 vs 2.69/1.04), so no second correction pass was run — a further
   map tuned to the eye line would trade crown/IOD exactness for it.
2. **File-frame ring overlap** (§5): radial max 16.72 mm / NN max 13.25 mm —
   the band-profile vs irregular-ring-loop residual, visible in profile as the
   stub's flared skirt. Pre-existing in v2, unchanged here; a flush-blend pass
   on the band profile is future work, not claimed here.
3. **Tone at the join** (V2 residual, unchanged): Δ |9.4| RGB units across the
   seam in bind; the bare frames show no visible tone step at view size.
4. **Eyes** are the flat placeholder pending the in-engine eye pass (V2 §10.3).
5. **WH MediaPipe gate re-run** remains blocked in this VM (`libEGL.so.1`
   missing), same as V2 — the gate lane with a working GL stack still owes it.
6. **Hair-over-face is not a defect** (owner ruling 2026-11-10 ~17:13 CST,
   on the afro v2 proof): a fringe hanging over her eyes is liked, not a flaw
   — Powerpuff-Girls-style hair-over-face. The v2 proof README's "fringe
   curtain covers her eyes (worst defect)" label is void and retracted. This
   lane's hair measurement (§6) is limited to the cap-to-head gap and the
   hairline offset; no fringe is recommended cut back. Context (not a lane
   decision): **two afro treatments are in flight** — the WH refit (REFIT-FINAL,
   b671d07e, reshaped, v3 true-collision fix) and the BAB face-body-afro lane
   (original source afro, 96ac9898, seated on the grafted body). They must
   converge on **one afro of record** before either ships; this lane picks
   neither and assumes neither as settled.

## 9. Landing note — the GLB

**⚠️ THE GLB CHANGED. The tattoo lane (running in parallel on the v2 file)
must switch its base to the v2.1 file below.**

- New base: `~/workspace/_graft-seat-fix-20261110/build/megami-angel-graft-v21.glb`
  — **65,676,016 B, md5 `56aa1d9af153880c91626de986573d99`**.
- Superseded base (intact, untouched by this lane):
  `~/workspace/_face-body-v2-20261110/megami-angel-graft-v2.glb` —
  65,925,164 B, md5 `9d71bf3b9d6801ea9787021b84f12891` (re-verified after the
  v2.1 build).
- The GLB itself is not in the repo (the Git Data API route is not sized for
  it); path + md5 recorded here per the V2 §9 pattern.
- **Incident, recorded honestly:** during this lane's build setup, `build/pp/`
  was initially created with hardlinks into the v2 workdir's `pp/`; the
  rejected candidate run's save overwrote `pp/lip_plump_offsets.npz` in place
  through the link, contaminating the v2 workdir copy (max offset 1.516 →
  1.090 mm). Recovery: pristine copies exist in this repo's earlier landings;
  the file was restored **byte-identical** (md5
  `b3bd180ba3d0859ad2b4bbb2ea727acd`, max|offset| 1.516 mm, verified). All
  `build/pp/` inputs are now real copies. The v2 GLB was never touched.
  Lesson recorded in the lane checkpoint: never hardlink inputs a pipeline
  writes; copy.

## Files in this PR

- `FACE-ON-BODY-V21-SEAT-FIX.md` — this report.
- `v21-seat-measure.json` — anatomy/bones/pixel measurements (`measure_seat.json`
  + `pixel_method.json` combined record; see §2a for the superseded first-pass
  fields).
- `v21-verify.json` — post-fix verification: skeleton zero-diff, post-fix
  anatomy, ring gap, lash seat (`verify_v21.json`).
- `v21-driven-spotchecks.json` — driven spot-checks, v2 vs v2.1.
- `v21-hair-float.json` — hair float, pre-fix graft vs v5 (`hair_float.json`).
- `v21-hair-float-postfix.json` — hair float re-measured on the v2.1 head.
- Proof frames: `v21-bare-{front,q34,profile,body}.png`,
  `graft-bare-{front,q34,profile,body}.png` (pre-fix, same cameras),
  `v5-bare-{front,q34,profile,body}.png` (reference standard).
- Rig overlays: `ov-v21-{front,q34,profile}.png`,
  `ov-graft-{front,q34,profile}.png`, `ov-v5-{front,q34,profile}.png`.
