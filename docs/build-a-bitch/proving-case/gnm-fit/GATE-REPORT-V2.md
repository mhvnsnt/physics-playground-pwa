# Gate report v2 — Angel → Megami face, accuracy pass 2

**Date:** 2026-11-09. **Trigger:** owner verdict on the PR #127 fit —
"keep making it even more accurate using industry standard stuff; get
the skin complexion, eyes, texture, lip, skin tone variations and
gradients correct; get the eyes and face as close and accurate as
possible — then show me again."

**What this pass changed (wiring, not knob-tuning):**
1. **Multi-view identity** — the identity solve now consumes f0002 +
   f0004 (front) **and** the 482 3/4 frame as a second identity view
   (`fit_multiview.mjs`; the vendored fitter's per-frame similarity
   alignment absorbs each frame's pose). Solver settings untouched.
   Expression sets kept separate as deltas vs the neutral control,
   exactly as v1.
2. **Textured bake** — Megami's own Daz Parvati texture set, extracted
   from the shipped GLB on main (`examples/megami/Megami.glb`, PR #104,
   git blob `d0739ae7aa3863dbeaea77c955f777ed76bc0e2c`), transferred
   onto the GNM UV layout by closest-point resampling
   (`bake_texture.py`). Her tones are the base and win (Principles
   1–2); the only reference-ward shift is a measured per-region gain
   clamped to ±6% per channel, lips excluded entirely.
3. **Eyes** — eyeballs placed at the fitted geometry's measured eye
   positions (per-side residual translation, offsets reported below);
   iris colour = the owner-picked Angel brown, sampled from the hero
   set's iris texture at her own iris UVs; sclera/teeth colours
   sampled from her own eye/mouth maps.
4. **Re-gate on textured renders** (`matched_camera_gate_v2.py`) —
   same cameras, same references, same gate math as v1 (imported, not
   re-implemented). Three arms, each with its own bake: **on_v2**
   (multi-view), **on_v1** (v1 frontal-only params), **off**
   (template).

## Gate results — textured renders (pass bar ≤ 3.0% mean)

### Front camera (reference f0002)

| arm | mean | max | oval_jaw | lips | eye_L | eye_R | brow_L | brow_R | nose |
|---|---|---|---|---|---|---|---|---|---|
| **on_v2** | **2.06** | 4.82 | 3.08 | 2.53 | **0.83** | 1.64 | 3.03 | 2.53 | 2.21 |
| on_v1 | **1.93** | 5.41 | 2.72 | 2.32 | 0.81 | 1.62 | 3.19 | 2.23 | 2.26 |
| off (template) | 2.14 | 6.31 | 3.21 | 2.43 | 0.87 | 1.73 | 3.07 | 2.99 | 2.35 |

Front: **PASS** for both fitted arms. Context: v1's untextured gate
read fitted 2.17 / template 2.28. Texturing helped every arm slightly.
Note honestly: on the front camera the v1 params (1.93) edge out v2
(2.06) — the multi-view average moved the identity slightly off the
frontal optimum (combined vs frontal-only coefficients: max |Δc|
0.8249, RMS Δ 0.1249). The eyes are the best-fitting regions on the
front view (0.83 / 1.64).

### 3/4 camera, +52° (reference 482_f003 — the matching side)

| arm | mean | max | oval_jaw | lips | eye_L (far) | eye_R (near) | brow_L (far) | brow_R | nose |
|---|---|---|---|---|---|---|---|---|---|
| **on_v2** | **3.79** | 16.02 | 7.52 | 3.76 | 5.84 | 0.98 | 7.16 | 0.42 | 1.73 |
| on_v1 | 4.09 | 17.08 | 8.20 | 4.16 | 6.14 | 1.11 | 7.21 | 0.87 | 1.86 |
| off (template) | 3.72 | 15.98 | 8.17 | 3.18 | 5.12 | 1.12 | 7.60 | 0.48 | 2.17 |

3/4: **FAIL** (bar 3.0) — improved from v1's untextured fitted 4.04,
and v2 beats the v1 params (4.09), but the textured **template**
(3.72) still sits marginally ahead of the fitted v2 (3.79). The
residual pattern is concentrated on the far side and the silhouette:
oval_jaw 7.52, brow_L 7.16, eye_L 5.84. The near side is excellent
(eye_R 0.98, brow_R 0.42, nose 1.73 — all better than template).

Mirrored −52° camera (control — must fail, and does): on_v2 24.89,
on_v1 24.88, off 25.84. Side correctness confirmed, as in v1.

### Was the v1 3/4 failure a clay-render artifact?

Only partly. Untextured → textured for the fitted arm: mean
4.04 → 3.79; brow_L 8.95 → 7.16; eye_L 6.30 → 5.84; oval_jaw
8.93 → 7.52. Texture removed roughly a fifth of the far-side error;
the rest is real profile geometry the identity evidence hasn't
pinned down. The added 3/4 view was also the weakest evidence in the
solve: its own landmark residual after fitting is 4.00 mm, against
2.42 (f0002) and 1.78 (f0004) for the frontal frames — a single
3/4 view at landmarker quality does not constrain the profile the
way the diagnosis hoped. Per-view agreement with the combined
vector is correspondingly loosest for the 482 frame (max |Δc|
1.6497, RMS 0.2497, vs ~0.15 RMS for the frontal frames).

## Eyes

- **Placement (measured):** the identity basis carries the eyeballs
  with the sockets almost exactly. Residual translations applied in
  the render copies — on_v2: left (+0.43, +0.05, −0.34) mm, right
  (−0.32, +0.03, −0.24) mm; on_v1: left (+0.67, +0.10, −0.47),
  right (−0.53, +0.08, −0.37); template 0 by construction.
- **Colours (sampled, sRGB 0–255):** iris (owner-picked Angel brown,
  hero texture at her iris UVs) **(49.5, 27.8, 11.8)**; sclera (her
  eye map, anterior cap of the ball) (125.5, 91.0, 82.7); teeth (her
  mouth map mean) (191.1, 156.9, 151.0).
- **Eye-region gate residuals:** front eye_L 0.83 / eye_R 1.64 (v2) —
  the best regions on the face. 3/4 near eye_R 0.98; far eye_L 5.84
  remains part of the far-side residual cluster above.
- **Rejected route, with evidence:** sampling the hero iris texture
  through GNM's own iris UV window ([0.309, 0.691]²) was rendered and
  rejected — the Daz map's layout does not match GNM's iris
  parameterisation and produces a gold-ring artifact
  (`iris_uv_window_test.png`, bottom = textured, top = the shipped
  flat colour). The flat Angel-brown stands.
- **Visual caveat:** under this flat diagnostic shader the GNM iris
  disc shows a cog-like rim and reads small against the aperture.
  That is the GNM eyeball mesh + single-colour shading, not a
  placement error (placement is measured sub-millimetre and the
  outline gate reads ≤1.64 front). An in-engine eye pass (real iris
  texture on the engine's eye geometry) is the place to close it;
  this pass did not rescale eyeball geometry, which the fitter's
  component model assumes.

## Texture bake — verification (Principle 2: variation preserved)

Alignment of her surface into GNM space (weighted Procrustes on
sphere-fit eyeball centres, nose tip, mouth centre, menton — the
debug record is in `bake_texture.py`'s comments; her eye-cluster
vertex mean sits ~7 mm in front of the ball centre and her chin pad
is not the lowest midline vertex, both caught and fixed): Procrustes
mean anchor residual 3.33 mm; trimmed ICP surface RMS 2.03 mm;
final anchor residuals ≤ 7.7 mm (chin — her lower face is genuinely
~4–7% shorter than GNM's at equal scale; eye→nose scale ratio 1.389
vs inter-eye 1.384). Per-vertex transfer distance mean 4.36 mm.

Per-region tone means (sRGB 0–255), v2 bake
(full record: `gnm_skin_bake_v2.report.json`):

| region | her texture (source) | bake | Δ (bake − source) | photo f0004 |
|---|---|---|---|---|
| forehead | 129.7 / 91.2 / 75.4 | 137.0 / 96.2 / 79.4 | +7.3 / +5.0 / +4.0 | 204.2 / 158.1 / 122.1 |
| cheek_L | 110.1 / 75.2 / 61.0 | 116.1 / 79.1 / 64.1 | +6.0 / +3.9 / +3.1 | — |
| cheek_R | 109.1 / 73.8 / 59.5 | 115.2 / 77.7 / 62.5 | +6.1 / +4.0 / +3.1 | — |
| cheek (photo, both) | — | — | — | 175.2 / 127.2 / 99.7 |
| chin | 111.5 / 76.1 / 61.9 | 117.6 / 80.0 / 65.1 | +6.2 / +4.0 / +3.2 | 134.8 / 101.7 / 83.3 |
| nose | 108.7 / 73.2 / 61.1 | 114.7 / 77.1 / 64.2 | +6.0 / +3.9 / +3.1 | 183.4 / 131.0 / 105.8 |
| lips | 105.3 / 68.2 / 56.8 | 104.8 / 67.7 / 56.3 | **−0.5 / −0.5 / −0.5** | — |

Read: each region's bake mean tracks **its own** source mean — the
forehead-to-cheek-to-lip gradient in her texture survives intact
(129.7 → 110.1 → 105.3 in source; 137.0 → 116.1 → 104.8 in bake).
The uniform Δ ≈ +6 on skin regions is exactly the applied
complexion gain and nothing else; lips, pinned to gain 1.0, verify
at Δ −0.5 (pure resampling error). The same pattern holds in the
v1 and template arm bakes (reports landed alongside).

**Complexion shift, reported as numbers (Principle 1):** the
reference photo reads far brighter than her albedo — implied
photo/texture gains 1.21 (chin) to 1.80 (nose). That gap is the
source video's lighting, not her skin; closing it would be a
repaint. Applied: the pre-registered ±6% clamp, i.e. **1.06 per
channel in every region** — a light-touch level lift, with her
texture's own values and variation untouched underneath.

**Bake construction note (caught by the Δ table, fixed, re-verified):**
GNM's non-skin part UVs are local parameterisations that overlap the
skin atlas (the iris island sits on top of the lip/nose UVs; measured
overlap up to 95%). The first bakes painted all materials into one
image and the verification table exposed it (forehead reading
near-white from sclera texels, lips reading as iris brown). The
shipped bake is **skin-triangles only**; the renderer flat-shades
non-skin materials from her own maps' sampled colours (above).

**Cosmetic limits visible in the 3/4 proof sheet:** (a) a tone seam
on the side/back of the head where closest-point transfer falls back
from her face prim to her torso map — the face front (everything the
gate scores) is her face map throughout; (b) the neck/chest reads
warmer — that is her torso map's own grading; (c) a faint horizontal
band at the lip island boundary in texture space (visible in the
sample strip), not apparent at render scale.

## Proof files

- `proof_sheet2_front.png` / `proof_sheet2_q34.png` — reference |
  v2 multi-view | v1 frontal | template, labelled, height 640.
- `proof_eyes_front.png` — eye close-up, reference | v2.
- `skin_tone_sample_strip.png` — her texture vs bake vs photo
  patches per region with patch means (her cheek mole survives the
  transfer in the same spot — see cheek_L row).
- `gate2_*.png` — the nine gate renders.
- `gnm_skin_bake_v2.png` + report — the shipped bake.
- `angel-fernandez-gnm-params-v2.json` — multi-view identity +
  expression sets (deltas vs neutral control |c| 4.9376, RMS
  2.82 mm; smile_full Δ 6.692, smile_upper_lip Δ 6.566,
  three_quarter Δ 8.068, head yaw −53° as tracked).

## Verdict

Texturing + eyes + tone work landed and verified; geometry improved
modestly and unevenly. Front: PASS (2.06, v2) with the v1 params a
hair better frontally (1.93). 3/4: still FAIL at 3.79, template
3.72 — the multi-view pass helped the fitted arm (4.04 → 3.79, and
beats v1 params' 4.09) but did not overtake the template on the
profile view. The remaining 3/4 error is a profile-evidence problem,
not a texture problem: the one 3/4 frame is the noisiest solve in
the set. Next evidence that would actually move it: a true profile
or additional 3/4 frames of the subject at landmarker quality, or a
denser identity solve — not more gain from the same three frames.
