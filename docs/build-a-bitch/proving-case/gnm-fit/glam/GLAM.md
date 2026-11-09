# GLAM LAYER — Angel Fernandez proving case (Build-A-Bitch, physics-playground-pwa)

Owner trigger (2026-11-09 12:31 CST): *"Maybe the base and eyes are right but makeup
makes them look bigger and prettier and so do the faux lashes, study and research
what I'm saying and talking about and use different examples, and also her lips
need plumping and to be fuller and sexier."*

This is the **glam layer**: a researched, measured makeup/lash/lip system built ON
TOP of the landed GNM face-accuracy pass 2 (PR #131, `angel-fernandez-gnm-params-v2`).
It does not modify the v2 fit, the v2 bake, or any PR #131 file. Everything here is
a separate, toggleable layer the engine (and the Western Heart combined Megami
proof) consumes:

| File | What it is |
|---|---|
| `gnm_glam_bake_v1.png` | Full composite bake: PR #131 v2 skin bake + makeup painted over it (1024²). The v2 bake file itself is untouched. |
| `gnm_glam_makeup_rgba.png` | Makeup-only RGBA overlay (12,441 painted texels) — the toggleable layer on its own. |
| `lashes.glb` | Faux-lash ribbon geometry seated on the fitted lid margins (600 verts / 784 tris, per-vertex shade), toggleable scene layer. |
| `lip-plump-glam-params.json` + `lip_plump_offsets.npz` | Lip plump as data: 755 GNM vertices displaced, capped at the **measured** glam-vs-bare vermilion delta median (see §3). |
| `glam_metrics.json` | Raw measurement output (all classes, per image + aggregates). |
| `proof/` | Proof sheets + the four individual bare/glam renders. |
| `tools/` | `glam_measure.py` lives in the lane workdir; `prep_geometry.py` (lashes + plump + UV map), `paint_makeup.py` (makeup painter), `render_glam.py`, `build_uvpos_skin.py`. |

Labels used throughout: **MEASURED** = read off her media or the fitted model by
the measurement script. **RESEARCH** = published literature. **CONVENTION** =
makeup-artistry practice, no measurement behind it.

---

## 1. The GLAM DELTA table (all values IOD-normalised)

Measured with MediaPipe Face Landmarker over her media: **GLAM_VIDEO457** = full-glam
video frames (n=23), **GLAM_Q34** = glam 3/4 frame (n=1), **LIGHT_GLAM_AFRO** =
light-makeup reference photos (n=4, the bare-side stand-in — see caveats),
**BARE_RENDER** = the PR #131 bare v2 render measured by the same script (n=1),
**BARE_Q34** = bare v2 3/4 render (n=1).

### Eyes — glam media (MEASURED medians)

| Metric (IOD) | GLAM_VIDEO457 R / L | LIGHT_GLAM_AFRO R / L | Read |
|---|---|---|---|
| True aperture height | 0.0441 / 0.0467 | 0.0501 / 0.0468 | The physical opening barely changes — glam does not open the eye, it reframes it. |
| Apparent height (aperture + dark lash band) | 0.1455 / 0.1556 | 0.1063 / 0.1489 | The *presented* eye height is ~3.3× the true aperture in full glam — the dark band does the work. |
| Dark band (liner+lashes), in aperture heights | 2.32 / 2.37 | 1.23 / 2.42 | Full glam carries a dark band ≈2.3 aperture-heights thick above the lash line. |
| Wing extent (× eye width) | 0.75 / 0.75 | 0.75 / 0.75 | Wing length is capped at 0.75 eye-widths in the detector — a ceiling value, treat as ≥ her real wing, not exact. |
| Visible iris fraction | 0.229 / 0.243 | 0.266 / 0.263 | Slightly *less* iris shows in full glam (heavier lid/lash shadow) — bigger-looking ≠ more iris. |
| Brow darkness vs skin (grey levels) | 85.6 / 67.9 | 59.2 / 61.0 | Glam brows are markedly darker against skin than her light-makeup brows. |
| Brow–lid gap | 0.380 / 0.365 | 0.266 / 0.255 | Larger in video 457 (head pitch/framing differs) — do not read as a makeup delta. |

### Eyes — bare v2 render vs glam render (MEASURED on the model)

| Metric (IOD) | BARE_RENDER R / L | What the layer adds |
|---|---|---|
| True aperture height | 0.0421 / 0.0423 | Unchanged by design — geometry of the eye opening is the fit's, not the glam layer's. |
| Apparent height | 0.1349 / 0.1421 | Liner + lash ribbons extend the dark frame upward/outward (proof sheets). |
| Brow darkness vs skin | 64.4 / 46.8 | Brow paint raises this toward the glam-media medians (85.6 / 67.9). |

### Lips (MEASURED medians, IOD)

| Metric | GLAM_VIDEO457 (n=2 closed-lip frames) | LIGHT_GLAM_AFRO (n=4) | Delta (glam − light) |
|---|---|---|---|
| Upper vermilion height | 0.1287 | 0.0831 | **+0.0456** |
| Lower vermilion height | 0.2190 | 0.1733 | **+0.0453** |
| Total vermilion height | 0.3477 | 0.2528 | **+0.0959** |
| Vermilion / mouth width | 0.3840 | 0.3377 | +0.0463 |
| Upper / lower ratio | 0.586 | 0.511 | upper gains proportionally more |

Bare-render lip reads (BARE_RENDER total 0.3834 IOD) are **not** used as the bare
baseline: the landmark lip detector keys on the dark stock-bake lip colour, so the
bare render's "lips" read larger than the light-makeup photos. The honest
bare→glam delta is the photo-to-photo one above (light makeup → full glam).

---

## 2. What the layer applies (and what it deliberately does not)

- **Liner + wing** (MEASURED placement): painted along the fitted lid-margin
  polylines, wing following her measured extent; texel counts R 361 + wing 111,
  L 235 + wing 117.
- **Shadow / brow definition** (MEASURED darkness target): brow zones 1,519 texels
  per side, painted toward the glam-media brow-darkness medians.
- **Faux lashes** (geometry, not paint): ribbon strips built from the fitted lid
  margins in `prep_geometry.py`, exported as `lashes.glb` — a separate toggleable
  mesh, so the engine can switch lashes without touching skin.
- **Lip colour** (MEASURED colour logic): inside the vermilion the painter uses a
  *multiply* blend (0.90, 0.74, 0.78) at alpha 0.88 so the v2 bake's own lip
  shading (cupid's bow, mouth line, lower-lip highlight) survives; only the thin
  **0.7 mm overdraw ring** outside the vermilion gets flat deep colour (sampled
  median lip colour × (0.96, 0.80, 0.84)). Gloss = soft specular band on the
  lower-lip centre (alpha 0.30, 391 texels).
- **Lip plump** (geometry, capped): see §3.
- **Not applied**: any change to eye geometry, iris size, or skin tone. Per
  Principle 1 the model's own tones win — the makeup sits on top, the skin
  underneath is the PR #131 bake, byte for byte.

Paint safety (from `paint_makeup.py`): all placement is by 3D distance to measured
anchor polylines via the UV position map, so painting is seam-safe; texels whose
UV sheet is contested (`spread ≥ 0.0025`) are never painted; a cleanup pass dropped
114 texels in 3 unanchored components (15 found, 12 kept).

## 3. Lip plump — the cap rule

The owner's ask is "fuller", and the build rule is **never fuller than she
presents**. `prep_geometry.py` displaces 755 lip-region vertices (normal-direction
projection 0.8 mm + vertical vermilion expansion, 13 mm falloff):

- Applied gain: upper **+0.008 IOD**, lower **+0.012 IOD**, total **+0.020 IOD**.
- Measured glam-vs-light delta median: total **+0.0959 IOD**.
- **Cap fraction applied: 0.21 of the measured median delta.** Max |offset|
  1.52 mm, mean 0.24 mm.

The applied plump is deliberately a fifth of the measured presentation delta:
the rest of her on-camera fullness is colour/overdraw/gloss (paint, §2), not
geometry. If the owner wants the geometry share raised, the cap in
`lip-plump-glam-params.json` is the single number to change — the measured delta
it is capped against is recorded in the same file.

## 4. Research basis

- **Eye-size illusion (RESEARCH)**: Matsushita, Morikawa & Yamanami, "Measurement
  of eye size illusion caused by eyeliner, mascara, and eye shadow," *Journal of
  Cosmetic Science* 66(3):161–174 (2015), PMID 26454904 — eyeliner and mascara
  each make eyes *perceived* up to ~6% larger (13% in area) but are **not
  additive** (mascara saturates the effect); eye shadow adds ~5% (10% in area).
  Mechanism: Delboeuf-style assimilation — the dark frame is assimilated into the
  eye. This is why the layer spends its budget on the dark band + shadow and
  leaves the eye opening alone.
- **Lip fullness preference (RESEARCH)**: Alais et al., "Distortions of lip size
  bias perceived facial attractiveness," *Proceedings of the Royal Society B*
  (2025), DOI 10.1098/rspb.2025.0202 — female faces rate highest with *slightly*
  expanded lips; over-expansion rates *down*, and preference adapts to exposure
  (the dysmorphia ratchet). Atiyeh et al., *Plastic & Reconstructive Surgery –
  Global Open* (survey n=200) — preferred upper-lip height 20–25% of hemi-lip
  width; upper:lower between 0.618:1 and 1:1; upper > lower reads unaesthetic.
  Her measured glam upper/lower ratio (0.586) sits right at the preferred band's
  edge — the plump's upper gain (+0.008) is kept below the lower (+0.012) so the
  layer does not push the ratio over 1:1 territory. Supports the §3 cap.
- **Tightlining / wing practice (CONVENTION)**: filling the upper lash root and
  extending a thin wing outward is standard artistry for a larger, lifted-looking
  eye; heavy dark lower-waterline liner is the standard counterexample (closes
  the eye). The painter follows the convention where measurement runs out.

## 5. Proof + honest defects (eyeballed by the landing lane, 2026-11-09)

Sheets in `proof/`: `proof_glam_front.png`, `proof_glam_q34.png` (reference glam |
bare v2 | v2 + glam), `proof_glam_eyes.png`, `proof_glam_lips.png` (close-ups),
plus the four full renders.

- Front + 3/4 sheets: layer reads correctly — brows darker/defined, liner + lash
  fringe present, lips fuller and deeper. Head and torso intact.
- **Lash fringe renders jagged** in the flat diagnostic shader — the same
  GNM-eyeball/flat-shading limitation PR #131 documented for the iris cog-rim.
  The ribbons sit on the lid margins (front sheet); closing the look is the
  in-engine eye pass already owed on the WH side, not a glam placement error.
- **Lips close-up**: a faint translucent reddish fringe shows just below the
  lower vermilion in the glam panel — the 0.7 mm overdraw ring + gloss band
  reading through the diagnostic render at close zoom. It is the documented
  overdraw doing its job at sheet distance; at close-up it bands, in the same
  family as the v2 bake's known lip-island boundary banding. Named here, not
  hidden; a feathered-ring repaint is the fix if the owner wants it.
- The reference panels are phone-video frames (motion blur, on-screen captions)
  — they are the measurement source, not a render target.

## 6. Measurement caveats

- `wing_extent_eye_widths` saturates at 0.75 in the detector (all glam classes) —
  a ceiling, not a precise read.
- GLAM lip medians rest on n=2 closed-lip frames of video 457 (most frames are
  open-mouth); treat the lip delta as MEASURED but small-n.
- `dark_band` on the far eye in 3/4 views collapses (GLAM_Q34 R = 0.0) — occlusion,
  not absence of makeup.
- One measurement run in `measure.log` ends in a MediaPipe native-lib load error
  (`libmediapipe.so: undefined symbol: glFenceSync`) — an environment failure on a
  later re-run; `glam_metrics.json` on disk is complete and is what this doc and
  the params file are built from.

## 7. Consumption

The Western Heart combined Megami proof consumes this layer as: composite bake
(or v2 bake + RGBA overlay with the layer toggled), `lashes.glb` as a child mesh,
and `lip_plump_offsets.npz` applied to the GNM-derived head before export —
all three independently switchable, none baked into the base fit.
