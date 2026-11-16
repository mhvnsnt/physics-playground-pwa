# TATTOOS ON THE GRAFT — audit of FACE-ON-BODY V2 (2026-11-10)

Base file: `~/workspace/_face-body-v2-20261110/megami-angel-graft-v2.glb`
md5 `9d71bf3b9d6801ea9787021b84f12891` — **unchanged by this lane** (no fixes
were needed; §9 record below).

Owner verdict on the graft (2026-11-10 ~16:04 CST): APPROVED. His next need:
"now we need the tattoos and everything." This lane audited the graft's tattoo
state against the catalogue of record, piece by piece, at texture level and in
engine renders. **Verdict: all 14 catalogue pieces are present in the grafted
file, with the pilot2 builds' placement. Nothing was missing, misplaced or
clipped — including the two chest pieces nearest the head swap.**

Standard (owner order 2026-11-08): Megami gets ALL of Angel Fernandez's
tattoos exactly how/where Angel has them; Megami keeps her own skin colour;
ink black/grey monochrome; never-tattooed areas stay bare. Unreadable wording
was canon-filled from Megami canon and listed for owner approval — that list
is respected below; nothing new was invented.

## 1 · Catalogue of record

T1–T12: `_pilot2-build-20261108/BUILD-REPORT.md` §3–4, the build of record for
`docs/likeness-pilot2/TATTOO-CATALOGUE-2026-11-08.md`. T13–T14: the later
tattoo re-audit, built by `_pilot2-v2-20261108` (`scripts/paint_tattoos.py`,
measured anchors in `work/tattoo_uv.json`). Side convention: her right = −x.

| ID | Placement | Design | Evidence status |
|---|---|---|---|
| T1 | Right thigh, front | 6 butterflies (2 large / 2 med / 2 small), solid black-grey, lighter centres | confirmed |
| T2 | Left thigh, front | 5 butterflies (incl. 1 vertical closed-wing) | confirmed |
| T3 | Left thigh, front-centre | Script "shizuka" | **catalogue mark UNCONFIRMED** — built under the owner's canon-fill order; **owner ruling owed** (canon: win line "Tobira wa, shizuka.") |
| T4 | Left outer thigh, hip→knee | Large feather column | confirmed |
| T5 | Upper back, blade to blade | Feathered wing rows | confirmed |
| T6 | Lower back / hips | Central butterfly motif + feather shading, hip to hip | confirmed |
| T7 | Buttocks + backs of thighs | Dense swirling linework field, continuous with T6 | confirmed |
| T8 | Right upper arm, outer | Feathers above + script, 2 lines: "The shrine was here before you. / It will be here after." | piece confirmed; **wording = DRAFT canon-fill, owner approval owed** |
| T9 | Right upper arm, outer/back | Large feather/wing-line stack, shoulder→mid-arm | confirmed |
| T10 | Right inner forearm | Dark vertical shaded piece, wrist→mid-forearm | confirmed |
| T11 | Left hand, back near wrist | Tiny script "koko" | **canon-fill** (fight-start line "Koko made.", split across hands) |
| T12 | Right hand, back near wrist | Tiny script "made" | **canon-fill** (same line) |
| T13 | LEFT upper chest | Serif numerals "**XIV**" (NOT XIX), 36 × 16 mm glyph box; 3D anchor (0.045, −0.001, 1.048) | confirmed by re-audit |
| T14 | Centre sternum | Ankh-form glyph (ring loop, crossbar, stem, flared base), 13 × 21 mm; anchor (0.000, −0.044, 1.005) | piece confirmed; **motif UNRESOLVED** (built as the measured ankh/anchor form) |

Note: the 2026-11-08 catalogue listed the chest among never-tattooed areas as
then evidenced; the re-audit found T13/T14 there (small, high) and they were
added. Neck and face remain never-tattooed in every record.

## 2 · Audit method (texture level — the decisive chain)

1. All 34 images of the graft GLB were byte-compared against the v5 body GLB:
   **images 0–32 are byte-identical**; the graft only **added** image 33
   (`gnm_glam_bake_v1`, the new head). No body texture was regenerated.
2. The graft's decoded skin textures were then compared pixel-by-pixel
   against every tattoo-bearing texture generation held on disk:
   - **Torso (image 19, `Parvati_Torso`)** is pixel-exact (max |Δ| = 0) the
     pilot2-v2 *painted* set file `Parvati_Torso_skin.png`. Against the
     unpainted base it differs in exactly one region — x 509–592 × y 310–409 —
     the T13/T14 paint zone, and it is pixel-identical to the painted
     `Parvati_Torso_v2.png`. It also equals the ORIGINAL pilot2 GLB's torso
     plus T13/T14 only, so the pilot2 back pieces (T5/T6) carried through.
   - **Leg (image 24)** is pixel-exact `Parvati_Leg_skin.png`; against the
     pilot2 build's painted legs work file the difference is 2.89 % of pixels
     (re-encode noise elsewhere caps at |Δ| 7) — the T1–T4 + T7 ink set.
   - **Arm (image 26)** is pixel-exact `Parvati_Arm_skin.png`; against the
     pilot2 build's painted arms work file, 0.46 % — the T8–T12 ink set
     (T11/T12 are tiny by design).
3. Head/neck: the catalogue records neck and face as **never tattooed**, so
   the head swap lost no ink by construction — the new GNM head is correctly
   bare. The graft's torso prim spans y 0.635–1.148 and the GNM prim starts at
   y 1.148; T13 (y ≈ 1.048) and T14 (y ≈ 1.005) sit **below the join** and far
   below the y = 1.412 neck cut plane — no clipping/distortion exposure.

## 3 · Per-piece audit (texture chain + render read)

Render proof: 13 unclothed frames + 3 zoom crops (§5). "Render-verified"
means I read the piece in a frame myself; the three exceptions are named with
their reason — their presence rests on the texture chain in §2, which is
byte/pixel-level, not inferential.

| ID | In graft | Render-verified | Read |
|---|---|---|---|
| T1 | ✅ | ✅ | 6 butterflies on the right thigh front — 2 large / 2 medium / 2 small, lighter centres (torso-front, thighs-front, hands frames) |
| T2 | ✅ | ✅ | 5 on the left thigh front, incl. the vertical closed-wing (thighs-front) |
| T3 | ✅ | ⚠️ named | Script glyph not separately resolvable in renders — its front-centre spot sits inside the T2 field at this texture resolution; texture chain (§2) carries it |
| T4 | ✅ | ✅ | Dark feather column down the left outer thigh, hip→knee (thigh-left, thighs-front, buttocks-back edge) |
| T5 | ✅ | ✅ | 6 feather shapes in rows across the shoulder blades (torso-back, back-close) |
| T6 | ✅ | ✅ | Dense interlaced motif field across lower back/hips (torso-back, back-close) |
| T7 | ✅ | ✅ | Swirling linework over buttocks and backs of both thighs, continuous with T6 (torso-back, buttocks-back) |
| T8 | ✅ | ✅ | Script readable in the 2× crop: "…shrine was here before you… / …will be here after." (torso-front, crop-arm-script) |
| T9 | ✅ | ✅ | Feather stack on the right upper arm (arm-right) |
| T10 | ✅ | ⚠️ named | The inner forearm faces away from every bind-pose camera (3 attempts incl. below-front); not directly photographed — texture chain carries it |
| T11 | ✅ | ⚠️ named | In the arm texture; at catalogue size (a few tiny letters) it is sub-readable in renders, exactly as in the pilot2 proofs |
| T12 | ✅ | ⚠️ named | Same as T11 |
| T13 | ✅ | ✅ | "XIV" crisp black serif on the LEFT upper chest (neck-head frame + 2× crop) |
| T14 | ✅ | ✅ | Ankh glyph (ring + crossbar + stem) at centre sternum, below XIV (same frames) |

**Bare areas verified bare in renders:** neck, face, stomach, inner thighs,
lower legs, feet. **Neck/head close frame:** no ink lost to the head swap; the
join shows no clipping of T13/T14.

## 4 · Fixes

**None.** Every catalogue piece is present in the grafted file with the
builds-of-record placement. The GLB was not modified (md5 unchanged, §9).

Owner rulings still owed (unchanged, carried from the catalogue — not new
asks from this lane): **T3** (unconfirmed mark, canon-filled "shizuka"),
**T8 wording** (draft canon-fill), **T11/T12 wording** (canon-fill
"koko"/"made"), **T14 motif** (ankh-form as built; the exact real motif is
unresolved in the record).

## 5 · Proof set

Stage: `stage_tattoos.html` (the graft-seat-fix lane's `stage_v21.html` = the
V2 gate stage + `setMatVis`), served from the lane workdir; lighting/material
treatment identical to the V2 proofs. Outfit + stock hair hidden **by
material** (OUTFIT_MATS incl. `Torso-6`; HAIR_MATS) — see §7 for why.

| Frame (proof/) | Shows |
|---|---|
| torso-front | T1, T2, T8, T13/T14 zone, bare stomach |
| chest-close | mid-torso + thigh tops (framing note §7) |
| chest-top | chest from above (T13/T14 read via neck-head + crop instead) |
| neck-head | **T13 "XIV" + T14 ankh**, neck/head bare, join zone |
| torso-back | T5, T6, T7 full |
| back-close | T5 feather barbs + T6 field detail |
| thighs-front | T1 (6), T2 (5), T4 edge |
| thigh-left | T4 column hip→knee |
| buttocks-back | T7 field + T4 tail |
| arm-right | T9 stack + hand (T12 zone) |
| forearm-right / forearm-close | right arm/hand approaches (T10 faces away — §3) |
| hands | T8 script + thigh fields (hands out of frame at this target — §7) |
| extra/crop-chest-xiv-ankh | 2× crop of neck-head: XIV + ankh legible |
| extra/crop-arm-script | 2× crop of torso-front: T8 wording legible |
| extra/crop-thighs | 2× crop of thighs-front |

Owner copies: `~/workspace/your_files/angel-megami-v2-tattoos-<view>-20261110.png`
(13 frames). Machine-readable audit: `audit.json` alongside this report.

## 6 · Noted, not tattoo defects (named for the record, left untouched)

- A **white zigzag line** is painted across the upper chest and down the spine
  in the skin textures, carried from the pilot2 builds. It is not catalogue
  ink. Out of this lane's scope (tattoos only); flagged for whoever owns the
  skin-texture line.
- The **pale tone step at the neck join** (the graft lane's measured
  Δ|9.4| RGB residual) reads in the bare frames. A graft residual, not a
  tattoo defect.
- The stage's lighting gives the skin a heavy gloss sheen; ink reads through
  it in every verified piece.

## 7 · Stage/hiding correction (process note)

The first proof pass rendered **clothed**: the outfit submeshes are anonymous
`geometry-*` objects, so the V2 stage's node-name `setVis` cannot reach them —
and the V2 report's own body frames wear the suit for the same reason (their
"outfit hidden" note is wrong in the frames). The fix, found in the sibling
graft-seat-fix lane, is hiding **by material** (`setMatVis`: OUTFIT_MATS incl.
`Torso-6`, the Full suit skin). Two of my shot framings also missed their
nominal targets (chest-close framed the mid-torso; the hands target framed the
hips) — the frames are kept under their shot names with the reads above taken
from the frames that actually show each piece; no frame is captioned as
showing something it does not.

## 9 · File record

- Audited file: `~/workspace/_face-body-v2-20261110/megami-angel-graft-v2.glb`
  — md5 `9d71bf3b9d6801ea9787021b84f12891` before **and after** this lane
  (unmodified; §4).
- Lane workdir: `~/workspace/_tattoos-graft-v2-20261110/` (CHECKPOINT.md,
  catalogue.md, audit.json, census.py, render_tattoos.py, stage_tattoos.html,
  proof/ + proof/extra/).
