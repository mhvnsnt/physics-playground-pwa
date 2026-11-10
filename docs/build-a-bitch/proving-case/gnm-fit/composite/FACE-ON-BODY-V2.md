# FACE-ON-BODY V2 — the graft (2026-11-10)

**The measured face swap is retired.** Per owner order (2026-11-10 ~11:13 CST), the
displacement-field transfer family — solving a per-vertex displacement field on the
GNM head's skin and sampling it onto the Megami body's different head mesh — is
retired as the method for putting a finished face on a body. Every documented v1
failure was that method's signature, not a bug in any one build: eye prims dragged
9.36/8.43 mm mean by the pure field; prim 0 carrying the stage-1 field against
prim 1+'s corrected field → crown gap + under-jaw pale arc in v1's profile; teeth
prim 10:3 never present in any key → teeth over-protrusion. Route B (native re-fit)
was evaluated in the original brief and rejected by the owner before prototyping:
a re-fit is another measured face swap by another name. **The graft is the standing
method: the finished head's own geometry is cut in at the neck and seated on the
body. There is no field anymore.**

Face of record unchanged: GNM params v3 + `gnm_skin_bake_v3`, glam layer per GLAM.md
§7 (composite bake `gnm_glam_bake_v1.png` + lip plump offsets + Glam Eyelashes 1 v8).

Build of record: `megami-angel-graft-v2.glb`, 65,925,164 B,
md5 `9d71bf3b9d6801ea9787021b84f12891` (workdir `~/workspace/_face-body-v2-20261110/`;
see §9 for why the GLB itself is not in this PR).

---

## 1. Route decision (owner-directed)

- **Route A — GRAFT: executed.** The GNM head (its own mesh, its own parts) replaces
  the body head at a measured neck cut plane, seated onto the body's untouched
  skeleton and bound to the existing bones.
- **Route B — native re-fit: not prototyped, by owner order.** Recorded reason: it
  keeps the cross-mesh correspondence problem (the two heads have different
  topology and proportions — see §2) and merely moves the field solve; the owner
  ruled it the same swap family.
- The retired swap's measured floor at the parts (similarity-mapped GNM vs body
  part centroids, from measure.json): teeth 2.98 mm, lips 1.30 mm, eyes
  4.04 / 4.27 mm. The graft's part placement error is **0.00 mm by construction**
  (the parts are the head's own geometry, verified in §6).

## 2. Measurements (STEP 1 — bones first, then meshes)

**Skeleton first (the frame the head must fit).** v5 body of record
(`megami-angel-pilot2-v5.glb`, 59,095,872 B, sha256 07d4bacc…): 470 joints,
0 animations. Head/neck chain bind positions (mm): Neck (−0.89, 1422.23, −18.30),
neck-1 (−0.11, 1445.78, −5.12), Head (0.05, 1480.23, −2.45), lowerJaw (1491.5, 10.9),
eye.L/R (±22.3, 1523.8, 51.0), plus tongue chain (tongue×5 + ik_tongue×4), gaze
chain, ear, brow×7, cheek, lip×~14, eyelid×16 bones.

**GNM head** (container construction: params v3 + place_eyeballs, head frame, mm):
17,821 verts, one mesh; bbox x [−122.2, 121.9], y [67.5, 402.6], z [−88.5, 146.5];
IOD 63.86 mm; eye centres R (−31.92, 299.59, 112.21), L (31.94, 299.59, 112.21);
joints: neck (−0.08, 133.82, −6.86), head (−0.04, 209.93, 17.56). Vertex groups:
skin 12,466; teeth 1,868; upper_teeth_and_gums 1,440; lower_teeth_and_gums 1,440;
eyeballs 771×2; plus scleras/irises/pupils/eye_sockets/lips/mouth_sock/gums/ears.

**Body head** (v5, composed basis+AngelBody, bind pose): IOD 45.13 mm; eye centres
L (22.58, 1523.65, 55.31), R (−22.55, 1523.62, 54.93) mm. The two heads differ in
proportion, not just scale — this is why any cross-mesh mapping leaves residue.

**Similarity (GNM→body), measured:** anchor Procrustes (eyes/nose/mouth/menton,
weights 2,2,1.5,1,1) s = 0.7338, anchor residuals [2.13, 2.10, 4.58, 6.40, 7.30] mm;
after 30 rounds trimmed ICP on skin exterior: **s = 0.72896**,
t = (0.00114, 1.31589, −0.04274), skin rms 7.50 mm / median 3.05 mm (rms inflated by
GNM back-of-head/ears with no body counterpart; the median is the honest central
value).

**Bones-first seat check:** GNM eyeball centres under the similarity map land at
(∓23.27, 1523.35, 51.73) vs the staying eye bones at (±22.3, 1523.8, 51.0) →
residual ≈ **1.24 mm**. The head seats onto the rig that stayed within ~1.2 mm at
the eyes; nothing about the skeleton had to move.

## 3. Construction

1. **Cut plane: y = 1.412 m** — 10.2 mm below the Neck joint (1.4222), 33.8 mm below
   neck-1. Chosen from measured cross-sections: the body's vertex-slab profiles are
   irregular, while the GNM neck is a clean closed tube only ≥ y 1.405; at 1.412 the
   head boundary radius (33.4–59.7 mm) matches the body ring profile (33.3–59.8 mm).
2. **Body prim 0 clipped at the plane in ATTRIBUTE space** (Sutherland–Hodgman on
   local attributes — exact under LBS/morphs, which are linear in the attributes;
   no body vertex moves). 5,089 → 4,566 verts / 8,664 tris; 107 boundary ring verts.
   The GNM head is clipped at the same plane.
3. **Band conform:** GNM skin verts in the 26 mm band above the cut (1.412→1.438,
   below the jaw underside) snapped radially onto the body neck ring curve
   (automated shrinkwrap-class step): 1,036 verts, mean move 5.02 mm.
4. **Ring weld:** 232 head boundary verts placed exactly on the body's boundary
   ring curve (resampled by polar angle from the torso's own boundary verts) →
   head boundary sits ON the ring curve at **0.000 mm radial deviation**.
5. **Skinning (automatic, no hand-painted weights):** closest point on the composed
   body surface (head prims + prim-0 band above y 1.28; 7,395 source verts /
   12,789 tris), barycentric blend of the hit triangle's JOINTS/WEIGHTS, top-4
   renormalized. Closest-distance stats for head verts: median 1.07 mm / p95 11.49 /
   max 21.36 (max at the back-of-head band where the body head is smaller; weights
   there are Head/neck class, low-risk). Eyeball verts median 0.97 mm.
6. **Local-space storage:** stored local = inverse-LBS of the composed target
   (fixed-point iteration on the true forward map; the file's bind joint matrices
   have ~zero translations — Daz-style, bind offset lives in the vertex positions).
   AngelBody handled by basis anchoring: basis solved against the FULL composed
   target, then split in local space (stored basis = local_full − DB_local; stored
   AngelBody delta = the barycentric-transferred delta converted by the inverse
   blended rotation). AngelFace stored all-zero on the head prims (named no-op —
   the head IS the face). Functional morph channels stored as local deltas via the
   inverse dominant-joint rotation.
7. **Head prim layout in the file:** 7 prims, one per GNM material_id (skin with the
   glam bake; teeth/gums/tongue/scleras/irises/pupils as flat materials at the gate's
   MATERIAL_COLORS), over the render-vertex expansion (18,437 render verts via the
   container's uv_source/uv_triangles; UVs = vertex_uvs verbatim). Each prim carries
   analytic local-space normals (vertex normals of the composed target, un-rotated
   per-vertex by the dominant joint's bind rotation) — see §8 for why.
8. **Glam lashes v8** appended as unskinned node `glam_lashes` (mesh
   `glam_lashes_v8_on_graft`, material `lash_dark` copied verbatim from the locked
   asset) — v8 verts mapped by the same similarity (they are GNM-space authored).
9. **Removed with the old head:** the body's brow mesh (7) and stock-lash mesh (8)
   and their 2 nodes. The GNM head has no separate brow/lash geometry (brows are in
   its bake; lashes are the v8 part) — named loss: the stock brow/lash MESHES.
   Their bones stay and drive the grafted head's brow/lid skin via transferred
   weights. All other meshes byte-identical to v5 (verified: positions / AngelBody
   deltas / joints on the untouched body prims).

## 4. Capability inventory + mapping (owner addendum)

**Source capability (measured from the v5 GLB; `capability_inventory.json`):**
470 joints; 476 morph targets on every body-mesh prim. The Parvati face is
BONE-driven: the face-skin prim responds to NO expression morph (only AngelFace
10.12 mm / AngelBody 274.61 mm max); the lips prim carries the mouth family
(open height 4 = 43.04 mm, ZMouth Open Vertical 34.50, Mouth Assist Open 27.98,
Mouth Open Wide 20.45, AN_Lips ×10 ≤ 4.49, Lip Corner InOut 5.84, Width All 8.43,
ZMouth Open Horizontal 6.74); the teeth prim rides AN_Lips assists ≤ 1.69 mm.
Eyeballs are 100% eye-bone weighted; teeth split across upperTeeth/lowerTeeth
bones; lips on the lip-bone chain; the face skin carries real eyelid-bone weight
(mass ≈ 11% of the prim) — bone-driven blink is LIVE in the source.

**Cross-check limitation (named):** PP PR #104's inventory document was not
locatable in the PP tree. Per the owner refinement, the v5 body of record is the
capability source; PR #104's known gap note (zero eyelid MORPHS) is consistent
with the file — see Blink below.

**Mapping — what drives what on the grafted head:**
- **Bones:** the head is skinned to the STAYING skeleton (§5). Eye bones drive the
  grafted eyeballs; lowerJaw drives the jaw/mouth band; the tongue chain drives the
  grafted tongue; the lip/cheek/brow bone chains drive the corresponding skin via
  transferred weights; eyelid bones drive the grafted lid skin (the source's ~11%
  eyelid weight mass transferred); Neck/neck-1/Head drive the whole head + the join.
- **Morphs:** 20 functional channels transferred as local deltas: AN_LipsG8FV7_01..10
  (idx 0–9), Lip Corner InOut (71), open height 4 (79), Mouth Open Height Assist (80),
  Mouth Open Wide (81), open wide 4 (82), MouthFull Both (86), Mouth Assist Open (98),
  Width All (99), ZMouth Open Horizontal (105), ZMouth Open Vertical (107).
  AngelBody carried as its own delta (basis anchoring, §3.6). AngelFace present but
  all-zero on the head prims (named no-op). All other 454 targets present at zero on
  the head prims, exactly as they are inert on the source's face prim.
- **GNM expression space:** the head's own 383-param expression basis stays intact
  in its source construction (params v3 record unchanged) — additive, nothing the
  Parvati face/neck could do is lost, and nothing of the GNM head's own space was
  spent to buy it.

**Blink:** eyelid BONES drive the lids on the graft (driven test §6: lid band max
5.23 mm under an 18° eyelid-bone pose). There are still **zero eyelid morphs** —
PR #104's gap stands as a morph gap, not a capability gap. Nothing was faked.

## 5. Skeleton integrity (owner refinement — the skeleton is never cut)

Joint names identical (470). Inverse-bind-matrix array byte-identical. Every kept
node's world matrix identical (max diff 0.0). The only skeleton-adjacent change is
the removal of the 2 mesh nodes (brows, stock lashes) and the joint-index remap
that follows from it. **Diffs vs v5: none.** The cut removed only visible head
MESH above the cut plane.

## 6. QA gates

| Gate | Result |
|---|---|
| Head surface in file == graft target | **max 0.0001 mm** (float32), all 19,550 render verts, skinned with the file's default morph weights (AngelFace=1 + AngelBody=1 applied explicitly) |
| Per-part placement (eyes/teeth/lips/tongue) | **0.00 mm by construction**, verified by the surface check above — parts are the head's own geometry; compare the retired swap's floor: teeth 2.98 / lips 1.30 / eyes 4.04–4.27 mm |
| Seam audit — crown / jaw | No prim-field seam exists anymore. Profile proof frame: **no crown gap, no under-jaw pale arc** (the v1 defects) |
| Seam audit — neck join | Head boundary verts ON the body ring curve at 0.000 mm radial deviation. Curve-to-curve Hausdorff at bind: max 7.43 / p95 3.31 / mean 1.69 mm — a vertex-DENSITY artifact (242 head vs 101 torso boundary verts around a ~340 mm circumference), not a radial gap; both boundaries lie on the same curve. Posed (neck bend 20° / turn 25°): max 7.25 / 7.47 mm, mean 1.75 / 1.73 — unchanged under motion, i.e. **no seam tearing** (both sides skinned to the same staying neck bones) |
| Prim-0 clip fidelity | Composed vs clip target max 1.469 mm (cut-vertex delta interpolation class) — named |
| Matched-camera face gate | Source head of record: front **1.97** / 3/4 **3.99** on the PP matched-camera instrument — similarity-invariant, and the grafted surface is that head at 0.0001 mm. The WH MediaPipe gate could NOT be re-run on the stage frames: `gate.py` crashes on this VM (`OSError: libEGL.so.1` missing, also under xvfb-run — the library is absent, not a display issue). **Named instrument gap**, not a silent pass |
| Lash flush + coverage (v8 standard) | (i) Invariance: per-vertex distance-to-head-surface field over all 5,316 v8 verts is IDENTICAL between the original GNM head and the grafted head (max delta 0.0000 mm) — the authored fit carries over exactly under the similarity. (ii) Registry audit re-run on the shipped asset with the lash lane's own instrument reproduces the locked v8 numbers exactly: R upper flush ≤0.15 mm: 144, 0.15–0.30: 39, 0.30–0.60: 6, >0.60: 56 tangential class (n=245 ribbons); L upper 140/43/6/56; lowers in the owner-ruled 0.55–0.60 mm band. (iii) Emergence median 45.01° (spec 45.0°); wing 0.615 ew R / 0.596 ew L (spec 0.60); coverage 63/63/63 strands per third per eye, inner total length 64% R / 68% L of outer. (iv) Eyeball clearance in body space vs the grafted eyeball verts: non-root min +1.54 mm R / +1.57 mm L (the GNM-space registry figure +3.03/+3.05 mm is against the GNM eyeball surface mesh — both stated with their definitions) |
| Tone at the join | Measured: GNM glam-bake neck band RGB (113.8, 77.1, 59.8), n=1,144 texels, vs body Parvati neck band (105.9, 72.5, 57.8), n=319 — Δ = (+7.9, +4.5, +2.0), \|Δ\| 9.4 RGB units; head slightly lighter/warmer. **Named residual.** In the proof frames no tone step is visible at the join (the outfit collar covers the ring in front/3/4/body views; profile shows continuous tone down the jaw and neck) |

**Driven tests** (numpy LBS harness with hierarchy-propagated bone overrides,
run on the FILE; `driven_tests.json`):

| Control | Measured movement |
|---|---|
| Eye bones yaw ±20° | eyeball verts max 5.27 mm (L) / 5.44 (R), mean ≈ 2.25; 473/771 verts > 1 mm |
| Eye bones pitch ±15° | max 3.97 (L) / 4.09 (R), mean ≈ 1.7 |
| lowerJaw bone +25° | mouth band max 31.09 mm, mean 6.37; 1,666/4,179 verts > 1 mm |
| Morph 'open height 4' @1.0 | skin mouth band max 43.92 mm (source lips-prim value 43.04 — carried); on parts max 5.69 mm |
| Tongue bones (tongue02/03/04 −20° curl) | tongue verts max 11.16 mm; 202/933 > 1 mm |
| Jaw open + tongue chain pose | tongue max 25.73 mm, mean 11.96; 754/933 > 1 mm. (The harness's forward-reach dz readout for this pose was mean −9.25 / max 0.00 mm — the curl took the tip down/back in that axis choice; the articulation magnitude is proven, a forward +Z reach number is NOT claimed) |
| Morph 'Lip Corner InOut' @0.5 / @1.0 | max 2.88 / 5.76 mm (source 5.84 — carried) |
| Morph 'AN_LipsG8FV7_04' @1.0 | max 4.54 mm |
| Eyelid bones +18° | lid band max 5.23 mm; 522/4,103 verts > 1 mm — bone blink drives the grafted lids |
| Neck bend 20° / turn 25° | join continuity unchanged (Hausdorff set above) — no tearing |

## 7. Proof (engine stage, eyeballed frame by frame)

Stage = the v1 stage (three.js, frustumCulled=false), file's default morph weights
applied (AngelFace=1, AngelBody=1). Six frames, all read individually:
front / q34 / profile / face-close front / face-close 3/4 / body-front
(`angel-megami-v2-<view>-20261110.png`, in this PR and in
`~/workspace/your_files/`).

Own-eyes read: the head is whole and reads as the GNM face; the mouth is closed
and seated (no over-protrusion — the teeth are the head's own); the profile is
continuous over the crown and under the jaw; the neck join shows no shelf or step
at proof framing; lashes sit on both eyes in all views. The frames wear the file's
own stock straight hair and the yellow overalls outfit (the outfit is the file's
own nodes; the afro stays OUT of this build per brief — the WH refit lane owns it).

## 8. Defects found in this lane's own build (honest record)

1. **Accessor index-count bug** (first assembled file): the index accessor count
   was written as the triangle count instead of the index count; three.js drew
   garbage triangles and the head rendered as a net/nothing. Fixed in the builder
   (`acc_idx` ravels before counting); the pre-fix file was never landed. Final
   file verified: zero prims with index count not divisible by 3.
2. **Missing normals on the head prims** (second assembled file): head prims were
   written without a NORMAL attribute on the theory that three.js computes them.
   It does compute them — from the UNMORPHED positions, while positions are
   morphed on the GPU — so under the file's default morph weights the head shaded
   as flat white facets. Fixed: analytic local-space normals written on all 7 head
   prims (§3.7); rebuilt and re-verified (surface still 0.0001 mm).
3. **World/local frame mix in the first basis split:** the world-frame AngelBody
   delta was subtracted from the local basis (off by the full ~265 mm stature
   offset). Fixed by solving against the full composed target and splitting in
   local space; round-trip asserts (0.0000 mm) now live in the transfer step.
4. A mangled fan-triangulation line in the prim-0 clip (dropped during an edit) —
   restored; the clip is proper Sutherland–Hodgman.
5. `driven_tests.json`'s neck entries carry a broken readout (bind_gap_max
   66.4 mm — the instrument compared raw boundary-vert sets under a 1e-4
   y-tolerance and caught non-join verts). Superseded by the ring-curve Hausdorff
   measurement in §6; the 66 mm numbers are not used anywhere in this report.

## 9. Landing note — the GLB

The graft GLB is 65.9 MB. It is **not** in this PR: the Git Data API blob route
used by this lane's helper is not sized for a 66 MB payload, and forcing it would
risk a corrupt landing. The GLB of record lives at
`~/workspace/_face-body-v2-20261110/megami-angel-graft-v2.glb`
(md5 `9d71bf3b9d6801ea9787021b84f12891`) with its full build chain
(`build_graft.py` → `transfer.py` → `assemble.py` → `append_lashes.py`) and all
audit JSONs beside it; this PR carries the report, the six proof frames, and the
audit JSONs. If the parent wants the binary in a release/store, that is a
separate store run — stated plainly rather than silently skipped.

## 10. Residuals (named, none silent)

1. **Tone step at the neck join:** measured Δ |9.4| RGB units (head lighter/
   warmer). Not visible in the proof frames; the measurement stands as the record.
2. **Iris material:** flat MATERIAL_COLORS brown (0.23, 0.13, 0.07) placeholder —
   the in-engine eye pass is still owed (carried from v1).
3. **Stock brow / stock lash meshes removed** with the old head (bones retained
   and driving the grafted skin; brows live in the GNM bake; lashes are the v8
   part). Named loss of two meshes, not of capability.
4. **Eyelid morphs: zero** (source gap, PR #104) — blink is bone-driven on the
   graft; the morph gap is named, not faked.
5. **WH MediaPipe gate not re-run** — VM library gap (`libEGL.so.1` absent);
   gate evidence rests on the PP matched-camera instrument + the 0.0001 mm
   file-surface verification (§6).
6. **Driven-proof frames** (jaw-open / eyes-left / tongue stills from the stage)
   were planned but not produced; the driven QA rests on the numeric harness
   (§6), which runs on the file itself.
7. **Band render verts:** 1,786 of 18,437 render verts (the neck band-conform
   zone) inherit their nearest logical row's skinning/morph data; their positions
   sit on the conformed logical surface (max mapping distance 54.62 mm at the
   band's edge rows). The band is neck, not face; the join audits in §6 cover it.
8. **PR #104 inventory doc not locatable** in the PP tree — cross-check against
   it could not be performed; the v5 GLB was used as the capability source per
   the owner refinement (§4).

## Files in this PR

- `FACE-ON-BODY-V2.md` — this report.
- `angel-megami-v2-{front,q34,profile,faceclose-front,faceclose-q34,body-front}-20261110.png` — the six proof frames.
- `capability_inventory.json`, `driven_tests.json`, `graft_assembly.json`,
  `measure.json` — the audit data behind §§2, 4, 5, 6.
