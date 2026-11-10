# GLAM LASHES — two registered swappable sets (pass 2, 2026-11-09)

> **PLACEMENT FIX — `lashes_glam_v4seat.glb` (2026-11-09, owner verdict
> on PR #151's composite): SUPERSEDES `lashes_glam_v3seat.glb` for
> placement.** The v3 style (rise, density, wing, alpha) was APPROVED
> and is frozen; its SEAT was wrong. Consumers use **v4seat**.
> Eyebrows untouched. Full section at the end of this document;
> numbers in `lash_placement_v4.json`, builder in
> `tools/build_lashes_glam_v4seat.py`, instrument in
> `tools/measure_seat.py`, proof in `proof/proof_lashseat_*.png`.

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

---

## PLACEMENT FIX — v4seat (2026-11-09)

**Owner verdict (2026-11-09 ~20:30 CST) on PR #151's composite 3/4
frame:** the v3seat lash style is better, but the lashes "aren't placed
correctly" — on the far eye the band rode high and forward of the lid
line with white sclera showing between band and eye; front bands sat
heavy over the openings; eyes read shut. Eyebrows were explicitly NOT
part of this defect and are untouched by this pass.

### Method (industry standard, named): lid-margin-conforming placement

The Daz/CC-class conforming-figure seat, computed from the fitted
geometry — no hand offsets anywhere in the chain:

1. **Margin curve** = the fitted GNM head's own 68-landmark eye polygon
   upper arc, Catmull-densified and **projected onto the fitted skin
   mesh** (projection residual: mean 0.34 mm, max 1.24 mm; mesh
   resolution at the eye is 0.33 mm, so the curve is mesh-exact).
2. **Roots** = margin points + 0.55 mm along the local **mesh vertex
   normal** (the same seat convention as the registered v1 set). Root
   span = the corner-to-corner span of the margin itself: **1.015
   eye-widths** on both eyes — roots never run past the corners.
3. **Emergence direction** = the fitted surface's tangent continuation
   at each station (mesh normal rotated about the tangent axis so the
   path leaves the lid tangentially, smoothstep blend over the first
   30 % of the strand) — the strand path is a cubic Bezier between the
   margin normal (root tangent) and the emergence direction (tip
   tangent), arc-length resampled at the ring fractions.
4. **Clearance bow** starts ABOVE the root line: verts still reaching
   the eyeball surface are projected out to ≥ +0.10 mm along the
   surface normal, with the tau>0.5 half lifted along the ball-centre
   ray so the push does not stretch mid-strands down the ball face.

Style is frozen from v3: rise 1.05 iris Ø (root→tip median measured
15.9 mm vs spec 15.8), solid core 0.55 iris Ø, 7 clump rows, row jitter
0.86–1.10, profile inner 0.88 / mid 1.0 / outer 1.10, clump width 1.3×
pitch, curl 0.30, COLOR_0 alpha ramp 1.0→0.15, lowers = v1 geometry
verbatim.

### Diagnosis — the stage that displaced the v3seat roots

`glam_upper`'s **anchor construction in both glam builders**. PR #149
anchored the band on the raw GNM outline landmarks, which ride up the
eyeball dome (never on the lid margin); PR #151's re-seat then pulled
that anchor down by −0.92× the upper/lower outline separation, landing
the root line at the **lower rim's height at the upper outline's
forward position**. Neither build ever projected a root onto the
margin. Measured on v3seat with the validated instrument
(`tools/measure_seat.py`; root gap = position along the aperture
segment margin→lower-rim at the root's own station, pure 3D):

| v3seat | R | L |
|---|---|---|
| root gap below margin, median | **4.49 mm** | **4.54 mm** |
| p90 / max | 7.07 / 7.19 mm | 7.13 / 7.24 mm |
| eyeball verts inside the ball | 23 (min −0.62 mm) | 28 (min −0.65 mm) |

The band hung ~60 % of the 7.5 mm aperture below the margin — that is
the sclera stripe on the 3/4 frame and the blackout curtain on the
front frame. (An earlier 1.3 mm reading from a mis-built 2D instrument
was withdrawn; the instrument was rebuilt in 3D and validated against
known points, tau = 0.000 on the margin, 1.000 on the lower curve.)

### v4seat placement measurements (same instrument)

| v4seat | R | L |
|---|---|---|
| root gap below margin, median | **0.48 mm** | **0.48 mm** |
| p90 / max | 0.69 / 2.19 mm | 0.69 / 2.43 mm |
| forward offset, median | +0.08 mm | +0.11 mm |
| root span | 1.015 ew | 1.014 ew |
| wing tip extent past outer corner | 0.37 ew | 0.45 ew |
| eyeball verts inside (vertex level) | 27 | 16 |
| eyeball clearance, edge-sweep worst | −1.64 mm | −1.34 mm |

Residuals, stated plainly:

- The max root gap (2.2–2.4 mm) sits at the **inner-corner stations**,
  where the margin curve itself dives toward the nose and the fitted
  aperture is deepest; the median along the visible arc is 0.48 mm.
- **Wing tips reach 0.37/0.45 ew past the corner vs the 0.60 ew
  reference spec** (v3seat hit 0.61 by anchoring its wing on the
  dome-riding outline, which put its roots off-margin everywhere).
  On the margin-conforming seat the wing stations leave the lid line
  by design and their strand reach (rise × profile, shortened by the
  rising tangent) lands short of 0.60. Closing this without moving
  the roots needs longer wing strands, i.e. a STYLE change — out of
  scope for a placement-only pass; flagged for an owner call.
- **Eyeball clearance is NOT fully clean at the inner-corner
  stations:** 27 (R) / 16 (L) ring-1 verts at stations 1–2 sit up to
  1.3 mm inside the fitted eyeball component, and the edge sweep
  confirms the crossing is in the edges there, not just vertices.
  Cause: at those stations the fitted margin lies within ~1 mm of the
  ball cap, and any strand leaving the margin crosses the cap before
  the emergence direction lifts it clear; the surface-normal
  projection and the ball are in a near-tangent fight there. These
  verts are hidden inside the ball (invisible in every render — the
  aperture reads clean) but the "zero verts inside" bar is NOT met
  and this section does not claim it. An edge-subdivision fix was
  tried and rejected (mesh exploded to 6,470 verts/eye without
  converging). Next honest route: shorten the first two stations'
  strands or raise their emergence angle — both touch the approved
  style, so they wait for an owner call alongside the wing.
- Two thin stray strand marks show at the inner-upper corners in the
  opaque diagnostic frames (corner-station ribbons seen edge-on);
  they do not appear in the alpha/engine read and do not affect the
  aperture read.

### The two explicit checks (owner clarification, 2026-11-09 ~20:38 CST)

1. **Span check.** ROOT span is corner-to-corner only: 1.015 ew both
   eyes, measured — the band does not run past the corners at the
   roots. The 0.60 ew figure is the WING spec (strand tips past the
   corner), distinct from root span; v4seat wing tips measure
   0.37/0.45 ew (see residuals — short of spec, named, not hidden).
2. **Aperture read.** At the shipped v4 seat the eye opening reads
   **OPEN at sheet distance in the diagnostic (opaque) render itself**
   (`proof/proof_lashseat_front.png`): both irises visible, lash line
   on the lid edge — where v3seat's opaque frame is two solid black
   blocks with the eyes read shut. No stage closes the v4 aperture;
   the shut read in v3 came from the seat (band hanging into the
   opening), and the opaque material only amplifies whatever hangs
   into the opening — at the v4 seat nothing does.

### Proof (own-eyes, close crop, both eyes, both angles)

`proof/proof_lashseat_front.png` (front: v3 opaque / v4 opaque / v4
alpha), `proof/proof_lashseat_q34.png` (3/4 pair),
`proof/proof_lashseat_eyes.png` (eye crops: 3/4 far eye rooted with no
sclera stripe; front eye rooted with iris fully visible). Verdict at
close crop: roots on the lid line at both angles, zero sclera gap
under the band, eyes open. Known minor residuals as listed above.
The owner's eyes remain the final gate.
