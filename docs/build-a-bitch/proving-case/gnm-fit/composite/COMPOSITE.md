# COMPOSITE — Angel closest-1:1 pass (v3 fit + glam + glam lashes + afro)

Owner order 2026-11-09 ~18:33 CST: "with the afro and the longer eyelashes
can u get a even better 1:1 of angel like even closer to how she looks?"
(Corrected by the owner: longer EYELASHES — the afro is already long.)

This pass assembles the full composite — all-evidence GNM face (v3) +
PR #145 glam makeup + the PR #149 glam lash set (re-seated, §4) + the
fitted afro — and gates it on the PR #131 matched cameras.

## 1. Gates — two families, never conflated

**PP matched-camera family** (this repo's instrument; `matched_camera_gate_v2.py`
unmodified; same cameras, same references as PR #131). The v2 arm re-run
inside this gate reproduces PR #131's published numbers EXACTLY
(front 2.06 / q34 3.79), so the comparison is clean:

| arm | front mean | q34 +52° mean |
|---|---|---|
| template (no identity) | 2.14 | 3.72 |
| v2 params (PR #131) | 2.06 | **3.79** |
| **v3 params + v3 bake (this pass)** | **1.97** | 3.99 |

Front regions, v2 → v3: oval_jaw 3.08 → **2.83**, lips 2.53 → **2.30**,
eye_L 0.83 → 0.82, eye_R 1.64 → 1.59, brow_L 3.03 → 2.96,
brow_R 2.53 → 2.34, nose 2.21 → 2.18. **Every front region improved;
the brief's two named residuals (jaw, lips) improved most.**

q34 regions, v2 → v3: oval_jaw 7.52 → 8.06, lips 3.76 → 4.26,
eye_L 5.84 → 5.73, eye_R 0.98 → 0.91, brow_L 7.16 → 6.42,
brow_R 0.42 → 0.51, nose 1.73 → 1.68. **The q34 target (beat 3.79) is
MISSED: 3.99.** Cause, measured: the v3 identity is pulled by the added
evidence toward the frontal consensus (the all-evidence identity is
within rms 0.014 of the frontal-only identity — the new frontal frames
barely move it — while it differs from the v2 subset by rms 0.18), and
the single 3/4 frame's corrective pull is diluted. The far-side jaw/lips
cluster is where the dilution lands. Mirrored −52° control fails as
required (25.95 — side confirmed correct).

**Evidence ceiling, confirmed by re-inspection:** all 27 held evidence
frames were re-tracked. 482_f001/f002/f045 returned NO FACE under 15
detector variants; eyeballed, they are back-of-head/body frames — **no
further 3/4 face evidence exists in the held set**. 482_f003 remains the
only 3/4 face frame, and its own landmark solve residual is 4.00 mm
(vs 1.78–2.42 mm frontal). The 3/4 residual is an evidence problem,
exactly as PR #131 diagnosed; closing it needs a true profile or
additional 3/4 frames of her, not more fitting of the same three.

**WH family (shipping body, different instrument):** the owner's 1.39%
front baseline is the WH lane's corr3_a gate on the shipping Megami
body through three.js renders. This pass does not touch that fit or
attach (consumed, not forked, per coordination). The PP numbers above
are the fit-comparison instrument; the WH lane integrates the v3
identity + this composite's assets onto the body as their step.

## 2. The v3 fit — what changed vs v2

`tools/gnm/fit_multiview_v3.mjs` — documented extension of
`fit_multiview.mjs`. The vendored `fitIdentity` solver runs UNMODIFIED
at stock settings (24 leading components, ridge 0.06, depthWeight 0.1,
coefficient limit 3, rigidOnly) for identity-safe frames. Frames with
heavy expression (the 457 sequence is a smiling performance — only
f0002/f0004 are near-neutral) enter through the solver's OWN
`pointWeights` option with weights zeroed except expression-free
anatomical subsets (skull/oval, forehead, nose bridge, eye outlines,
ears — 71 of 473 correspondence points). Combination is the v2
quality-weighted average, w = min(1, (median rms / frame rms)²).

24 frames solved: 10 identity-safe at full weight (rms 1.78–2.89 mm),
13 heavy-expression subset solves (rms 2.31–5.41 mm, weights 0.34–1.0),
482_f003 (rms 4.00 mm, weight 0.62). Neutral control coefficient |c|
4.531 — her raised-brow resting state, matching v1's 4.53.

Bake v3 (`gnm_skin_bake_v3.png`): same rules as v2 — her own source
texture resampled onto GNM UV, reference-ward shift clamped ±6%/channel,
lips excluded entirely (Δ_lips −0.5 = pure resampling). The known v2
tone seam at the side/back of the head persists faintly; it is a
UV-island resampling artifact, unchanged by the added evidence, and is
named here rather than hidden.

## 3. Composite assembly (sheets in this folder)

Arms, same cameras as the gate: reference | bare v3 | v3 + glam makeup
(PR #145 bake + lip plump, consumed unmodified) | v3 + makeup + glam
lashes (v3-seat, §4) | FULL (+ fitted afro, engine stage).

- `composite_sheet_front.png`, `composite_sheet_q34.png` — the 5-arm sheets.
- `comp_*.png` — the individual arms.
- Own-eyes read: the bare and makeup arms track the reference's
  proportions; the glam lips read fuller/redder as built in PR #145;
  the lash band reads bold and winged with the eyes OPEN (§4); the FULL
  arm's afro is the accepted fitted build seated on the GNM head by
  hairline alignment — its interior card construction reads coarse at
  this close diagnostic framing (it resolves at full-body distance on
  the shipping stage), and its final seating belongs to the WH stage
  where the head it was fitted to lives. Reported, not patched, per
  the brief's no-silent-refit rule.

## 4. GLAM LASH SEATING — parent finding, root cause, FIX LANDED

Parent own-eyes finding on PR #149: in the flat diagnostic renders the
eyes read nearly SHUT — the dark band covers the whole opening; in her
reference the eyes are OPEN with the iris visible under the band.

**Verification (this lane):** reproduced on the fitted open eye.
Opaque arm: both eyes read shut. Engine-style alpha-falloff arm: the
subject-right eye opens (aperture-band dark fraction 0.079 → 0.044,
back to the bare eye's 0.043); the subject-left eye stays a dark mass
(0.224 → 0.220 vs bare 0.196).

**Root cause (measured):** the landed band's strands run at constant
lateral position (a flat curtain) from anchors projected below the
eyeball-dome outline. The fitted GNM eyeball protrudes ~3.9 mm in front
of the band's root plane at aperture height; ~950 strand vertices per
eye end up INSIDE the eyeball's volume, and the strand slab crosses the
aperture in front of the iris. No material pass fully rescues a
geometry that intersects the ball — hence the one-eye asymmetry (the
two eyes' strand phases differ).

**The fix (`glam/lashes_glam_v3seat.glb`, builder
`build_lashes_glam_v3.py`):** the same measured spec (band rise 1.05
iris Ø, wing 0.60 eye-widths, solid core 0.55, feathered tips) rebuilt
on the PR #149 builder with (a) the landed curl kept, PLUS a
ball-clearance bow added — forward offset peaking +2.8 mm at mid-arc
(sin^0.7 profile) so strands bow around the ball the way a real strip
lash does, returning to the landed path at the tip (band envelope
unchanged: top 317.2 mm vs landed 318.1 mm); (b) per-vertex COLOR_0
alpha (1.0 root → 0.15 tip) emitted in the GLB so the engine material
pass consumes real falloff data.

**Proof (`lash_reseat_sheet.png` + engine FULL frames):** on the
engine stage with vertexColors + alpha, BOTH eyes read open with the
iris clearly visible under the band, front and 3/4 — matching the
reference's read. In the flat CPU diagnostic the subject-right eye is
fully rescued by the bow alone (dark fraction back to bare level);
the subject-left eye's flat-shader read stays heavier than bare —
a flat-renderer limit of a 7-row opaque-ribbon band, documented here;
the engine material is the shipping read and it is clean.
PR #149's `lashes_glam.glb` remains the registered set of record;
this v3-seat build supersedes its GEOMETRY for composite use and is
handed to the WH lane with this note.

## 5. Files

- `proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json` — v3 identity + expression sets.
- `proving-case/gnm-fit/gnm_skin_bake_v3.png` (+ `.report.json`) — v3 bake.
- `proving-case/gnm-fit/composite/` — this report, gate metrics, sheets, arms, lash proof.
- `proving-case/gnm-fit/glam/lashes_glam_v3seat.glb` (+ build report) — re-seated glam lash set.
- `tools/gnm/fit_multiview_v3.mjs`, `tools/gnm/build_lashes_glam_v3.py` — builders.

## 6. Hand-off to the WH lane

Integrate onto the shipping body: v3 identity params (above), glam
makeup (PR #145, already on main), `lashes_glam_v3seat.glb` (replaces
the PR #149 geometry in the composite; keep COLOR_0 alpha + vertexColors
on in the engine material), fitted afro as-is. The q34 gate on the
shipping stage remains the WH closeout's instrument (their corr3_a
q34 = 2.34 on their stage); the PP q34 miss above is reported against
the PP instrument only.
