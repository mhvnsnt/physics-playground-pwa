# GLAM LASHES — two registered swappable sets (pass 2, 2026-11-09)

Owner verdict on PR #145 (~17:45 CST 2026-11-09): the v1 lashes are right
for the **normal default bare face**, but they are *not long and thick and
glam like her photo reference*. Ruling implemented here: **two registered
lash sets**, swappable like eyes/hair (principle 7). The v1 asset is
untouched and stays the default; the glam set is new geometry built to
measurements taken off her glam reference frames.

## The sets

| | `lashes.glb` — NATURAL (default) | `lashes_glam.glb` — GLAM (pass 2) |
|---|---|---|
| Role | bare-face / everyday default | her presented glam look |
| Visible band reach above the eye opening | 0.40 × central aperture ≈ **0.37 iris Ø** | **1.05 iris Ø** geometry band (see envelope note below) |
| Band | single 3-row ribbon, sparse fringe | **7 clump rows/station**, opaque core through **0.55 iris Ø**, feathered tips (row length jitter 0.86–1.10) |
| Wing | 0.10 eye-widths tail | **0.60 eye-widths** winged tail, rising 0.55 iris Ø |
| Curl | gentle (3 control rows) | forward bow growing with height (0.30 × rise at tips) + 0.8 mm hover off the lid skin |
| Lower | 0.11 × aperture ribbon | same v1 lower geometry, carried in the asset |
| Size | 17,604 B · 600 verts / 784 tris | (see `lash_build_report.json`) |
| Seat | fitted lid margins of the v2 GNM fit, +0.55 mm surface offset | same margin curves, anchored at the **base of the upper lid** (opening rim) |

**Envelope note.** The measured 2.83 iris Ø is the whole glam dark band
(lashes + liner + shadow) measured from the *closed-lid line* of the
downcast reference frames. On the fitted model the eye opening itself is
0.50 iris Ø and the brow sits ~2 iris Ø above the opening, so the band
decomposes as: geometry lashes 1.05 iris Ø above the opening (this
asset) + the glam bake's liner/shadow carrying the remainder up toward
the brow. Building free-standing strands to the full 2.83 was tried
first and reads as strands sprouting to the brow — recorded here so the
number is not mistaken for a strand-length target.

Both assets are standalone toggleable GLBs in this folder; a consumer
picks one. Neither modifies the v2 bake, the makeup layer, or the lip
params.

## Measured spec (glam set) — `lash_metrics_v2.json`

Instrument: pixel column-walk over the held glam reference frames
(video 457 frames f0001/f0002 + detail frames f001/f002, 8 eye instances),
bilinear sampling, dark = gray < skin − 25, face-oval masked, all lengths
normalised by the same frame's iris diameter.

- **Tip reach above the lid line: 2.83 iris Ø median** (inner 2.80 /
  mid 2.83 / outer 2.94; mid range 2.62–3.19).
- **Band density 1.00** — the band is solid dark through the first
  0.5 iris Ø above the lid.
- **Wing: 0.67 eye-widths median** past the outer corner (range
  0.29–0.82; the two low outliers are hair/background occlusion in
  single frames, not a shorter wing).

### Honest limits of the measurement

- The reference frames are **glam-styled with the eyes cast down**: the
  MediaPipe lid landmarks collapse onto the lash line (mean aperture
  0.5–3 px), so aperture-normalised strand stats saturate and were
  discarded; the spec above is the pixel/iris instrument only.
  (The aperture-based run is preserved as `lash_metrics.json` in the
  lane workdir with this caveat.)
- At source resolution the instrument measures the **whole dark band**
  (faux-lash strip + liner + shadow) — the three are woven together and
  cannot be split; see the envelope note for how the build splits it.
- Curl could not be PCA-measured at this resolution (the strand cloud
  reads near-vertical off the lid); the builder's forward bow is a
  modelling choice consistent with that read, labelled as such.
- Model scale anchors: fitted-model aperture 0.118 IOD (= 0.50 iris Ø);
  GNM eyeball iris Ø measured from the material-5 verts = 0.01503 m =
  0.235 IOD; eyeball radius ≈ 9.9 mm.
- **Fit note (root cause of three discarded builds):** the fitted GNM
  eye outline wraps the eyeball — its top landmarks ride up to 7.8 mm
  above the opening on the ball's dome. Any lash frame anchored on the
  raw outline sprouts mid-lid or floats. The shipped builder anchors
  each station at the outline point projected down by the lid's own
  top↔bottom separation (×0.92) onto the opening rim, then runs the
  band in a cylindrical eye frame (up / forward / lateral from the
  corner chord). The v1 natural set shares the outline's seat and
  shows the same mid-lid fringe at close crop, at natural scale — it is
  unchanged per the owner's ruling.

## Proof

`proof/proof_lashes_front.png` — reference | bare | +natural | +glam,
front, matched camera (PR #131/#145 rig).
`proof/proof_lashes_eyes.png` — reference eye crop beside the three
render eye crops at the same projected box.
`proof/proof_lashes_q34_glam.png` — the glam arm at the +52° camera.

Eyeballed before landing: the glam band roots at the opening, reads as a
solid dark strip with a feathered top edge and a striped wing at both
cameras; the natural arm is unchanged v1. At sheet distance the glam
band reads **bolder than the reference's softer gradient** — the flat
diagnostic shader gives the clumps hard dotted edges (a real engine
material with alpha falloff is the closing step, owned by the in-engine
eye pass, PR #131 family). The reference crop in the eyes sheet is a
fixed relative crop of the detail frame (its own landmark sheet belongs
to a different frame), so treat it as a look reference, not a gate.

Known render caveat (PR #131 family, unchanged): the flat diagnostic
shader + GNM eyeball geometry make any lash fringe read cog-like at
extreme close-up; that is the eyeball/shader, not lash placement. The
glam fringe is judged at the sheet's crop distance.

## Tools

- `tools/build_lashes_glam.py` (+ `tools/glam_geom.py` helper) — builder.
- `tools/lash_measure.py` — the aperture instrument (see caveat above).
- `tools/render_glam2.py` — three-arm proof renderer.
