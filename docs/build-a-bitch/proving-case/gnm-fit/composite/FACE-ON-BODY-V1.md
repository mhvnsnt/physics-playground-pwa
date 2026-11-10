# FACE-ON-BODY V1 — GNM v3 face (corrected key) on the Megami v5 body + Glam Eyelashes 1 v8

Build date: 2026-11-10. Lane: `_face-body-afro-20261110` (Build-A-Bitch / Physique Lab proving case).
Owner order (2026-11-10 ~08:17 CST): BUILD 1 = complete head in one pass; BUILD 2 = full head
attached onto the v5 body in ONE attach; all QA inside the builds, reported with the deliverables.

## What shipped

| Build | File (lane workdir) | Bytes | md5 | sha256 (head) |
|---|---|---|---|---|
| BUILD 1 — head | `head_v3_noafro.glb` | 58,949,764 | `4f757d0cf4ebf7e2f9b11edfe7959ec4` | `026049ffc2a80a09…` |
| BUILD 2 — full body | `megami-angel-v3head-noafro.glb` | 58,974,748 | `b3b9c45d0a77ff9adec37b474e182156` | `0ec8fed5943268a2…` |
| Lash transfer output | `lashes_v8_onbody.glb` | 200,772 | `f5c94de91ebbc685a49b194eb944d18a` | — |

GLBs stay in the lane workdir per this directory's convention (PR #151 landed report + images +
JSON only); hashes above are the readback anchors.

## Inputs of record

- **Body:** `megami-angel-pilot2-v5.glb` (59,095,872 B, sha256 `07d4bacc…`) — tattooed (33/33
  tattoo images byte-identical through v3→v5), stature 1.6088 long-legs AngelBody profile,
  owner-accepted bust. Newest of the line.
- **Face key:** `glb_v5key.glb` (md5 `c8e7a217f71e0681c5e5e342771dde69`) — fit_correct3 face field
  (identical to glb_v3_c3 on prims 10:1/10:5/10:10, 0.00 mm) + fit_correct5 sphere-coherent eye
  reseat (prims 10:8/10:12, resid 0.39–0.52 mm; the pure-transfer defect — eye prims dragged
  mean 9.36/8.43 mm producing red-brown smears — is fixed by this key). Its base positions are
  byte-identical to the v5 body on all 34 prims, so BUILD 2's one attach = this key on THE body.
- **Lashes:** Glam Eyelashes 1 **v8** — PP main asset from PR #169 (merged `04727eaf`),
  on-main md5 `49b06ba9de7b2fa6da8fffae0ed57032`; the exact file fitted here verified md5-identical
  before fitting. v6 lower lashes are owner-frozen ("the lower lashes are perfect") and are
  byte-preserved in v8; v8 fixed v7's thinned inner third (owner-caught).

## Lash transfer — method + the four defects found and fixed

Correspondence = the face key's own alignment (`alignment.json`, A(q) = s·(q·Rᵀ) + t). Body
margins READ OFF the shipped face surface (map resid mean R 1.72 / L 1.03 mm, max 2.78 — the
key's fade/smoothing delta, surfaced honestly). Per-vertex offsets carried station-to-station
in local frames. Four defects were found in the inherited transfer and fixed in
`build_assemble.py` (backups: transfer_report_v1bug/v2/v3frames/v4sections/v6ballflip.json):

1. **Anchor double-application** — the vertex's own alignment-scaled offset was added on top of
   the frame-carried offset (~1.7× stretch: on-body spans 60/59 mm vs authored 35.6/34.9 mm).
   Fix: anchor = read-off body margin point only. Offset-length ratio after: mean 1.0025.
2. **Frame-field surface hopping** — normals sampled from the whole face+eye union flipped up
   to 179.5° between adjacent stations. Superseded by fix 4.
3. **Lowers dragged through the upper margin** — every vertex had been assigned to the upper
   margin by 3D nearness. The v8 asset layout is builder-fixed ([0:2450] R upper, [2450:2658]
   R lower, [2658:5108] L upper, [5108:5316] L lower); each section now transfers through its
   own margin's frames.
4. **Frame orientation (the visible defect)** — skin-normal frames are unusable at the lid
   fold: the read-off margin lands on the eye-assembly shell (prim 8) at mid-eye and the
   nearest skin is the fold's underside on a wound-inward prim (measured body mid-station
   normal y −0.88 vs GNM +0.93; flip tests against the assembly centroid and the mapped ball
   centre both fail — the references sit ~3 mm from / on the margin). **Final construction =
   anatomical frames on both heads** (margin tangent + eye-frame up orthogonalised — the v8
   builder's own convention): mid-station basis agreement GNM↔body t 0.998/0.980, n 1.000/1.000,
   b 0.998/0.980 (R/L).

**QA (final run, `faceonbody_transfer_report.json` in this directory):**
- Root flush, upper roots: **R 332/354 ≤0.15 mm, 354 ≤0.30, 0 >0.60, mean 0.069 mm;
  L 338/348 ≤0.15, 348 ≤0.30, mean 0.064, max 0.19.**
- Direction audit vs the GNM source: on-body uppers up-mean +5.2/+5.5 mm (GNM +5.7/+5.4),
  frac-below-margin 0.14/0.04 (GNM 0.09), fwd-mean +4.1/+2.1 (GNM +2.8/+2.6).
- The inherited ball-clearance QA is **invalid on this body** and is not reported as clearance:
  prims 10:8/12 are Daz eye-assembly ghost shells sitting mean 6.5–7.2 mm off the face surface,
  so "inside" counts measure the shell, not the eyeball. Seat evidence = root flush + renders.

## Proof set (this directory; engine-stage renders, stage2.html)

`faceonbody_head_{faceclose_front, faceclose_q34, front, q34, profile}.png`,
`faceonbody_body_{front, q34, profile, faceclose_front, faceclose_q34}.png` — all 10 eyeballed
by the lane before landing. Reads: lash fan orderly (up-swept, clean wings, fine lower fringe,
inner-third density present) in every close frame; no eye smears; skin continuous
face↔neck↔chest (single bake, image 21); XIV + ankh + shoulder-feather tattoos read on the
head shots; body proportions (long legs, accepted bust) correct; neck junction under the
outfit collar shows no seam at body range.

## Residuals — named, not hidden

1. **Mouth:** lips parted, upper teeth showing/protruding more than the corrected-key c3 read.
   Teeth/lips prims 10:2/10:3 were never covered by the key-resolution audit. Stage = face-key
   stage; fix belongs to a key revision.
2. **Prim 0/1 boundary seam (inherent to glb_v5key):** under AngelFace, prim 0's head band
   (stage-1 field) separates from prim 1's corrected field — visible as a rim line at the
   forehead/side skull and a pale arc under the jaw, worst in the head profile shot. Measured:
   prim 0 is the only prim carrying back-skull verts (153); prim 1 owns the forehead band.
   Present identically in BUILD 1 and BUILD 2; NOT introduced by these merges. Covered by hair
   once the afro lands. Fix = feather stage-1 → corrected field across the 0/1 boundary in a
   future key revision.
3. **Hair — HELD (owner afro scope change, 2026-11-10):** the previously worn afro (pre-fit
   source seated by rigid delta) was owner-REJECTED as an oversized helmet. The refit lane's
   `REFIT-FINAL.glb` (81,362,856 B, sha256 `1c060b4c36bdb4a894ade4ce0e141fd0f4ca455a70e5683ea0324a3221cc639f`)
   has a passed welded-dome gate (growth max 1.962 ≤ 2.0, anchor p95 0.031 mm, inside 0) and a
   reshaped mass (r_max 214.5→161.6 mm), but its scalp-rooted strand re-bake + capsules-in
   collision/movement proof have not landed and no seat convention is stated — so it is NOT
   worn here. These builds ship without final hair; the refit output gets fitted with its
   proof when it lands. (The WH collision numbers for the rejected helmet — settled OFF 11,104
   inside → ON 9,394, deepest free particle 0.0 mm — are recorded for history and are NOT
   claimed for this build.)
4. **Body shots show the v5 body's own stock straight hair** (bun + loose strands, with its
   goggles/floral headband outfit): the stage's visibility pass targeted node names that do
   not own the visible hair mass (it rides material-named outfit meshes). That hair is the
   body of record's saved straight-hair option, not this build's hair — see residual 3.
5. **Eyes:** iris texture on the proof stage is the mosaic placeholder; the in-engine eye pass
   remains owed (pre-existing gap, unchanged by this build).
6. **Comb regularity at extreme crop** is inherited from v8's own strand field (locked asset,
   owner-approved as Glam Eyelashes 1); the transfer preserves it rather than re-combing.

## Stage note

Proofs render on stage2.html = the gnmproof2 gate stage verbatim + a COLOR_0-alpha branch for
the lash material + `frustumCulled = false` on all meshes. (Root cause of an earlier
"featureless egg" proof defect: the Face prim was frustum-culled at close cameras on stale
bounds — a stage defect, not a model defect; the GLBs were verified geometrically correct
independently.)
