# GLAM LASHES — registered swappable sets; GLAM EYELASHES 1 locked (2026-11-10; locked build v8)

> **DENSITY FIX — `lashes_glam_v8.glb` (2026-11-10): the LOCKED
> Glam Eyelashes 1 build (supersedes v7).** Owner verdict on v7:
> the inner third of the band read thinned out / half-empty.
> Measured cause: strand count was equal per third (63/63/63)
> but inner total strand length was 49% of outer — the canthus
> taper + prof_inner ramp collapsed stations 20–26 to x0.246
> RISE. v8 changes ONLY the distribution (taper 0.72 → 0.38,
> ramp start u 0.60 → 0.62, prof_inner 0.88 → 0.95): inner total
> length 49% → 64% (R) / 68% (L) of outer, outer/centre
> unchanged; curl (45.0° / 27.3–28.0°), flush counts (144/140
> ≤0.15 mm) and wing (0.615/0.596 ew) identical to v7; lowers
> byte-preserved. **The LOCK transfers to v8; v7 is
> superseded-by-v8, reason named in the v8 section at the end of
> this document.** Numbers in `lash_build_report_v8.json` +
> `coverage_v7.json` / `coverage_v8.json`, builder in
> `tools/build_lashes_glam_v8.py`, coverage instrument in
> `tools/measure_coverage.py`, proof in
> `proof/proof_lashseat8_*.png`.

> **UPPER CURL + FLUSH — `lashes_glam_v7.glb` (2026-11-10):
> superseded by v8 (above) — build history.** Owner verdict on v6: lowers perfect (frozen,
> byte-preserved in v7), uppers rebuilt — roots ON the margin
> (0/189 → 144/140 flush per eye, per-strand audited) and the
> owner's curl realised (world emergence 45.0°, back-curve
> 27.3–28.0°). This is the PP curl build, distinct from WH's
> Megami v7. Full section at the end of this document; numbers in
> `lash_build_report_v7.json`, builder in
> `tools/build_lashes_glam_v7.py`, instruments in
> `tools/measure_upper_profile.py` + `tools/audit_perstrand.py`,
> proof in `proof/proof_lashseat7_*.png`.

> **PLACEMENT FIX — `lashes_glam_v4seat.glb` (2026-11-09, owner verdict
> on PR #151's composite): SUPERSEDES `lashes_glam_v3seat.glb` for
> placement.** The v3 style (rise, density, wing, alpha) was APPROVED
> and is frozen; its SEAT was wrong. Consumers use **v4seat**.
> Eyebrows untouched. Full section at the end of this document;
> numbers in `lash_placement_v4.json`, builder in
> `tools/build_lashes_glam_v4seat.py`, instrument in
> `tools/measure_seat.py`, proof in `proof/proof_lashseat_*.png`.

> **LOCK — "GLAM EYELASHES 1" = `lashes_glam_v8.glb`
> (OWNER-APPROVED / LOCKED 2026-11-10 ~08:10 CST; locked build
> updated v7 → v8 the same day on the owner's density verdict —
> v7 superseded-by-v8, see the v8 section).** Owner verdict
> on the v7 build (PR #167), verbatim: *"Way better lock that is
> as the perfect flame eyelashes 1 for all models can use it swap
> on and that it'll fit perfectly to their eye."* Name corrected
> by the owner ~08:15 CST — he meant GLAM: **primary name "Glam
> Eyelashes 1"; accepted alias "Glam Flame"** (his words: *"u can
> say glam flame I guess"*). **Glam Eyelashes 1 is the canonical
> glam lash part for ALL models** —
> a registered swappable part (principle 7), fitted per model to
> that model's OWN eye by the UNIVERSAL FIT PROCEDURE registered
> in `docs/build-a-bitch/PARTS-REGISTRY.md`. Locked asset:
> `lashes_glam_v8.glb`, md5 `49b06ba9de7b2fa6da8fffae0ed57032`.
> Audited spec (shipped geometry, `lash_build_report_v8.json`):
> emergence **45.0°**, back-curve **27.3–28.0°**, wing tip extent
> **0.615 ew (R) / 0.596 ew (L)**, per-third coverage audited
> (inner total strand length 64% (R) / 68% (L) of outer),
> lowers **byte-identical to
> v6** (owner-ruled perfect). **v1–v7 (incl. v3seat / v4seat /
> v5seat) are superseded history — do NOT fit them to any model
> going forward.** The geometry is authored ONCE (this asset);
> the fit is re-derived per model from that model's own margin —
> never a global transform from another head. Eyebrows untouched.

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

---

## PLACEMENT v5 (v5seat) — surface-frame strand field, wing to spec

**Supersedes v4seat for placement.** The owner rejected the v4seat
proof on sight (2026-11-10). The v4 seat metric was real (roots on
the margin), but the v4 STRAND FIELD was built in a frontal eye
frame and its proof was rendered on the flat CPU diagnostic
rasterizer. Both are replaced here. Asset:
`glam/lashes_glam_v5seat.glb` (5,200 verts / 4,312 tris, same
emission structure as v3/v4; style numbers frozen — rise 1.05 iris
Ø, 7 clump rows, alpha 1.0→0.15, lowers = v1 geometry verbatim;
eyebrows untouched). Builder: `glam/tools/build_lashes_glam_v5seat.py`;
metrics: `glam/lash_placement_v5.json` (same instrument as
`lash_placement_v4.json`); build report:
`glam/lash_build_report_v5seat.json`.

### What was wrong with v4 — named causes, measured

Reproduced first on the engine stage (the composite lane's
three.js renderer — double-sided, COLOR_0 alpha honoured; the CPU
rasterizer is banned for proof: it culls back faces and fragments
alpha strands into dots, which manufactured part of the v4 read):

1. **Dotted spikes / bars over the iris (v4 front + 3/4 crops).**
   v4's emergence direction was computed by rotating the mesh
   normal +90° about the margin-tangent cross axis, which yields
   MINUS the tangent: strands ran laterally along the lid instead
   of up off it, with unstable sign per station (measured tip−root
   vectors alternate +15/−12 mm along the lid). Lying at +0.1 mm
   ball clearance they read as bars across the iris. Second cause:
   v4 offset its 7 clump rows along the up-surface axis instead of
   along the lid (v3/PR #149 offset along the corner axis), so
   coverage collapsed to one ~0.22 mm ribbon per 1.15 mm pitch —
   the measured solid-density spec (1.00 through 0.55 iris Ø) was
   violated by construction.
2. **Dangling dotted trail below the far eye.** The trail was the
   WING: wing anchors extended along the margin tangent at the
   outer corner, but that tangent points inner-and-UP (the margin
   rises toward mid-lid), so outward extension marched diagonally
   DOWN the cheek (root y 0.2969 → 0.2844 over stations 27–34),
   one disconnected ribbon per station.
3. **Forward-jutting tuft at 3/4.** Straight-line reach in a
   frontal eye frame; nothing followed the skull's curvature, and
   inner-station tips carried up to +10 mm forward components.

### The v5 construction (all steps measured)

- **Seat (unchanged from v4, re-verified):** roots on the fitted
  lid-margin curve (Catmull-densified landmark polygon projected
  onto the fitted skin mesh), offset +0.55 mm along the ORIENTED
  surface normal. Roots are PINNED: no clearance pass may move a
  ring-0 vertex (an early v5 build let clearance shift the seat —
  root forward gap ballooned to +1.61 mm median; pinning restored
  it, see metrics).
- **Normal orientation:** the fitted GNM lid flap is wound
  inward — its raw vertex normals point DOWN into the eyeball
  (measured (0.14, −0.93, −0.34) at a mid-lid anchor). All normals
  are oriented against the eyeball centre before use. v4 used the
  raw normals.
- **Strand field in the head's local surface frame:** each
  strand's heading lives in its root's (surface-up, oriented
  normal) plane — emerging normal-dominant, rotating toward
  surface-up while blending toward the station's OWN brow-curve
  point (per-station targets; bending every station at the brow
  mean dragged inner stations forward). Rows are offset along the
  margin tangent again (solid coverage restored). An anatomical
  invariant is enforced on the heading field: upper-lash headings
  never tilt downward (the local frame degenerates at the canthus
  wrap — raw headings there plunged +12 mm forward / −11 mm down
  across the eye, measured). Inner-limb stations taper in reach
  (×0.28 at the canthus — inner lashes are the shortest) and their
  bend target blends toward straight up (the inner brow sits
  forward at the glabella; aiming there produced the forward
  needle strands in early v5 crops).
- **Clearance by construction, two-sided:** (a) a raycast shell
  off the real eyeball mesh — the fitted ball PROTRUDES through
  the lid shelf (skin points sit up to 2.5 mm inside it), so no
  surface-hugging path can clear it; each path point is shelled
  to the true directional surface radius + stand-off. The eye
  component is not a sphere (radius 7–20 mm incl. the optic
  stalk), so the shell raycasts the mesh itself. (b) a skin
  clearance pass pushing path points out of the skin volume to
  ≥ +0.4 mm along the strand's OWN transported normal — the
  margin sits in a recess under the lid shelf, and un-pushed
  paths pass behind the shelf (front-camera raycast audit: 147
  of 245 ribbon centres skin-occluded in the surface-hugging
  variant). The v4 mesh ball-clearance pass then only mops up:
  final build needed 23 (R) / 28 (L) vertex moves of 2,450.
  Across-station path smoothing (roots excluded) removes
  single-station heading outliers.
- Rejected constructions, measured: free surface walk (folds at
  the lid crease), plane-profile chaining (dives into the
  socket), straight spine (swallowed by the lid fold), median-
  sphere shell (the component is not a sphere), pure
  surface-hugging (invisible from the front — socket-valley
  occlusion, above).
- **Wing to spec:** corner path along the temple surface,
  tangential-dominant headings, outer strands longest. Wing tip
  extent by the instrument of record: **0.612 (R) / 0.632 (L)
  eye-widths vs the 0.60 spec** (v4seat residual was 0.37/0.45).

### Metrics (instrument of record, final build)

| | R | L |
|---|---|---|
| root gap along lid, median / p90 / max (mm) | −0.54 / +0.49 / +2.92 | −0.54 / +0.49 / +2.86 |
| root gap forward, median (mm) | +0.15 | +0.16 |
| root distance 3D, median / max (mm) | 0.58 / 2.95 | 0.58 / 2.92 |
| root span (eye-widths) | 1.030 | 1.038 |
| wing tip extent (eye-widths, spec 0.60) | **0.612** | **0.632** |
| ball clearance min (mm) / verts inside | −0.026 / 1 | +0.008 / 0 |

Notes: the along-lid sign is the decomposition's (root offset
+0.55 mm along the ORIENTED normal — up/outward — where v4's raw
inward normal read +0.48 "below"); the 3D seat distance, 0.58 mm
median, matches v4's seat class. The max along-lid values sit at
the canthus stations where the margin segment is shortest (same
family as v3's profile). The single R vertex at −0.026 mm is a
PINNED ring-0 root at the rim (26 µm — the root exemption is
deliberate; it is not moved so the seat cannot drift).

### Proof (engine stage only, own-eyes)

`proof/proof_lashseat5_front.png`, `proof/proof_lashseat5_q34.png`,
`proof/proof_lashseat5_eyes.png`, `proof/proof_lashseat5_profile.png`
— all frames rendered on the composite lane's engine stage
(three.js, double-sided, COLOR_0 alpha; harness
`glam/tools/render_lashseat_engine.py` drives the stage page).
Crop-by-crop verdicts, final build: front R/L — full-width band
seated on the lid line, roots tight at the rim, eyes open with
irises visible, wing extended along the corner; 3/4 near — band
sweeps back with the skull, wing follows the temple surface;
3/4 far — fringe reads clean, NO bars across the eye, NO dangling
trail below it; profile — fringe stands off the lid, wing runs
back along the temple as a tapered line; full front/3/4 — the
band reads as glam lashes at phone size, distinct from v3/v4 at
the same size. No tuft, fan-of-spikes, dotted fragments, or
detached marks in any crop.

### Honest residuals

- Two small dark flecks visible on the sclera in the 3/4-near and
  profile crops are fragments of the v1 LOWER lashes (frozen
  verbatim geometry, present identically in the v1/v3/v4 assets
  at the same views) — not v5 strays; the lowers' coarse zigzag
  read at close crop is likewise the frozen v1 geometry.
- One pinned R root vertex sits 0.026 mm inside the eyeball
  surface at the rim (above).
- Band strands still read as fine striations at extreme close
  crop under the stage's flat diagnostic lighting — the ribbon
  construction itself (0.19 mm ribbons, frozen from the approved
  style); at phone/full-head size the band reads solid.
- The builder has sub-0.1 mm run-to-run float jitter on the
  L-eye clearance path (set-ordering in component extraction);
  the shipped GLB is the exact build that was rendered for the
  proof above (md5 035114f67839ed4920e18ef0ccab6057).
- Eyebrows untouched; v1 natural set untouched; v3/v4 GLBs remain
  on main as history. The owner's eyes remain the final gate.

## LOWER LASHES v6 — rebuild (lowers only; v5 uppers byte-preserved)

**Supersedes the lowers inside v5seat; the v5 UPPER seat is carried
byte-identical** (sliced from `lashes_glam_v5seat.npz`, verified
array-equal — verts, shade, alpha — in the builder's report). The
v5 pass froze the lowers as v1 geometry verbatim; on the v5 proof
sheets they read as the worst thing on the face: a jagged black
zigzag strip under every eye, plus two small sclera flecks in the
angled crops. Asset: `glam/lashes_glam_v6.glb` (5,316 verts /
4,232 tris, md5 4852924e4e4a18a9ba158ef92c899780). Builder:
`glam/tools/build_lashes_glam_v6.py`; build report:
`glam/lash_build_report_v6.json`; v1-lower diagnosis measurements:
`glam/lower_v1_probe.json` (probe: `glam/tools/probe_lower_v1.py`).

### What was wrong with the v1 lowers — named causes, measured

Reproduced on the engine stage first (full + lowers-only renders),
then measured on the v5 asset's lower slices (per eye R/L):

1. **Sawtooth.** One continuous 3-ring ribbon, 50 stations ×
   (base/mid/tip), strand length 0.95–1.26 mm, flat alpha 0.95.
   Per-station direction = cross(curve tangent, NEAREST-VERTEX
   normal) with a hard Y-sign flip: adjacent-station direction
   change median 7.6°/13.0°, **p90 ≈ 93°, max 171°** — neighbouring
   strands routinely point opposite ways. Tip scatter vs a smoothed
   tip curve: median 0.44/0.51 mm, **max 2.5/2.6 mm** — on 1.1 mm
   strands the tips zigzag by more than twice the strand length.
   That is the zigzag, exactly.
2. **Wrong anchor.** Roots sit on the GNM eyeball-outline bottom
   arc (landmarks that wrap the eyeball), not on the fitted skin's
   lower lid margin — so the strip hangs across the aperture, over
   the iris and sclera, instead of under the eye.
3. **No ball clearance.** The lowers never got the uppers'
   clearance pass: **27/20 of 150 verts inside the eyeball**
   (deepest −1.43 mm), 24/26 of 196 triangles straddling its
   surface.
4. **The two sclera flecks ARE the lowers.** Split renders
   (uppers-only vs lowers-only GLBs, same cameras): the flecks
   appear in the lowers-only 3/4-near crop at the same screen
   position and are absent in uppers-only. Mechanism: the
   straddling ribbon triangles of cause 3, clipped by the eyeball
   surface, leave detached visible fragments on the sclera.

### Reference verdict + lower spec (DERIVED)

The held glam reference does **not** resolve her lower lashes: the
`lash_measure.py` lower-reach walk saturates at its 0.80-aperture
ceiling in nearly every group **including the bare controls**
(BARE_RENDER 0.8, both eyes) — an instrument artifact on downcast
frames, the same failure that invalidated its upper numbers in
PR #149. The spec below is therefore **DERIVED**, from the v1
lowers' placement intent (a short line under the eye) + standard
strip-lash construction + real lower-lash anatomy (fewer, shorter,
finer than uppers; graded longest just outer of centre, short at
both corners; visible gaps between fine tufts — never a solid
band):

- Roots on the fitted SKIN lower lid-margin curve, corner to
  corner (v5 projection method; margin projection distance median
  0.15 mm).
- 26 clump stations per eye (~1.15 mm pitch), one fine tapered
  ribbon per clump (root half-width 0.28 mm → tip 0.06 mm).
- Reach below the margin: peak **0.271 iris Ø (4.07 mm)** just
  outer of centre, median 3.31 mm, tapering to 0.90 mm at the
  corners.
- COLOR_0: shade 0.06 (the v5 upper band's shade), alpha ramp
  1.0 → 0.15 root→tip — the uppers' own rule (v1 lowers were a
  flat 0.95).

### The v6 construction

- Per-station surface frame on the fitted lower margin; initial
  heading = in-surface direction away from the aperture centre
  (down the lower lid), **smoothed across stations** (the step
  whose absence made the v1 zigzag), then a surface walk down the
  cheek: parallel-transported heading, re-projected onto the skin
  mesh each step, gentle outward bow (0.12 × reach at the tip).
- Ball clearance (v5 rule): every non-root vert projected to
  ≥ +0.10 mm outside the eyeball surface; roots pinned (ring 0
  exempt, as v5).

### Metrics (final build, per eye R/L)

- Adjacent strand-direction change: median 13.4°/10.7°, p90 37°,
  **max 65°** — the smooth radial fan around the eye; no reversals
  (v1 max was 171°). Tip scatter: median 0.27 mm, max 1.36 mm —
  on ~3.3 mm strands (v1: max 2.6 mm on 1.1 mm strands).
- Root gap to the margin curve: median 0.557 mm = the +0.55 mm
  root offset, by construction.
- Ball: non-root minimum **+0.100 mm** both eyes (clearance
  converged; 8/2 verts moved). Inside verts: 5/3, ALL pinned
  ring-0 roots, worst −0.12 mm at the rim — occluded inside the
  ball cap, the deliberate root exemption.
- Uppers byte-preserved: verified array-equal in the build report.

### Proof (engine stage only, own-eyes)

`proof/proof_lashseat6_front.png`, `proof/proof_lashseat6_q34.png`,
`proof/proof_lashseat6_eyes.png`, `proof/proof_lashseat6_profile.png`
— engine stage only (three.js, double-sided, COLOR_0 alpha).
Crop-by-crop verdicts, final build: front R/L close — a fine row
of individual lower strands seated ON the lower lid line, gaps
between strands, longest mid-eye, tapering at both corners; no
strip across the eye, no flecks. 3/4 near — the row follows the
lid; the sclera is clean (the two v1 flecks are gone in the same
camera that isolated them). 3/4 far — fine small strands under
the iris edge; no shards, no flecks. Profile — a short even fringe
in silhouette on the lid line. Full front/3/4 at phone size — a
subtle fine fringe under both eyes; the sawtooth is gone at every
size.

### Honest residuals

- At extreme close crop the strands read straight and slightly
  stiff — tapered ribbons, not hairs; they do not (yet) have the
  uppers' per-strand curl variance. At phone/full-head size they
  read as a natural lower lash line.
- In pure profile the fringe reads regular, almost comb-like
  edge-on — the strands seen side-on stack into an even row;
  inherent to a profile read of a strand row at this zoom.
- 5/3 pinned root verts sit ≤0.12 mm inside the eyeball surface
  at the rim (above) — the root exemption, occluded in every
  render; no non-root vert is inside.
- The lower spec is DERIVED, not measured from her reference
  (verdict above). If a future reference frame resolves her
  lowers, re-measure and adjust the profile numbers.
- Eyebrows untouched; v1 natural set untouched; v1/v3/v4/v5 GLBs
  remain on main as history. The owner's eyes remain the final
  gate.


## UPPER CURL + FLUSH v7 — PP curl build (uppers only; v6 lowers byte-preserved)

> **Not to be confused with western-heart's Megami lash v7** (WH PR
> #1717, owner-approved there): that is a different head and asset.
> This v7 is the physics-playground (Angel/GNM) build. The two v7s
> share only the version number and the root-on-the-visible-line
> method lesson.

Owner verdict on v6 (2026-11-10 ~06:34 CST): lowers **perfect**
(frozen); uppers must "roll forward about 45 degrees but curve back
about 30 or 25 degrees"; roots "not even placing them flush on the
right spot". Addendum (~06:37): per-strand placement is inconsistent
at zoom — some strands perfect, majority off — so the flush evidence
is per-root distributions, never medians.

### Step 1 — v6 measured (before building)

- **Angles** (instrument `tools/measure_upper_profile.py`; world
  tilt = atan2(h·fwd, h·up) in the eye frame, 0 = straight up,
  + = forward): v6 leaves the lid at world emergence ≈ **+10° in
  every band** (R 15.2/10.7/9.9, L 18.7/10.1/9.6 outer/centre/inner)
  with world back-curve **5.9/2.1°** at centre — in world terms the
  band stands nearly upright with effectively no curl. (Local-frame
  emergence read 86°/85° with back-curve 4.2/2.1° — same finding.)
- **Flush, per-strand** (instrument `tools/audit_perstrand.py`,
  every root, distance to the fitted margin curve): upper lid roots
  **0/189 flush (≤0.15 mm) per eye** — 174/172 in 0.30–0.60 mm,
  range 0.49–0.74 mm. The +0.55 mm strip root offset was uniform by
  design but scattered around it at the corners (off_n to −0.55,
  off_t to +0.63). Screen-space agreed: the root line rides above
  the visible lash line with a pale skin sliver over the mid/outer
  arc. The owner's eye and the meter said the same thing.
- **Lowers, per-strand:** d range **0.550–0.605 mm, zero scatter**
  (off_b/off_t medians 0.000) — the same uniform +0.55 mm strip
  offset, applied perfectly evenly. No per-strand defect exists.

### The v7 construction (builder `tools/build_lashes_glam_v7.py`)

- **Roots ON the margin:** base offset 0.55 → **0.0**; the root is
  the projected margin-curve sample itself. Across-station path
  smoothing removed (it dragged strands off their own stations).
- **Curl:** world-space path rebuild per ring span, then a
  **post-emission tilt servo** on the shipped ring centrelines in
  the audit's own eye frame: ring-segment tilts driven to
  **[45.0, 38.1, 31.25, 17.5]°** — the owner's profile interpolated
  at the ring-span midpoints (emergence 45°, tip segment 17.5°,
  back-curve 27.5°, the middle of his 25–30). Each span rotates
  about its own start ring; ring 0 (the root) never moves, so the
  servo cannot disturb the seat. Lengths, clump counts, widths,
  alphas, wing style: frozen.
- **Lowers:** sliced from `lashes_glam_v6.glb` exactly, array-equal
  verified in the build report. Per the addendum rule: no
  per-strand defect → ship byte-identical. (Their uniform +0.55 mm
  offset is the v1/v5 strip convention the owner approved as
  "perfect"; moving it would be a global seat change, available as
  a one-line change if he ever asks — not smuggled in here.)

### Shipped numbers (`lash_build_report_v7.json`)

- **World angles, all bands, both eyes:** emergence **45.0°**
  (p10–p90 within 45.0–45.1), tip segment **17.0–17.7°**,
  back-curve **27.3–28.0°** — inside the owner's 25–30.
- **Flush, per-strand, lid roots:** flush ≤0.15 mm **144/189 (R),
  140/189 (L)** — was 0/189. ≤0.30 mm: 183/189 both eyes. **Zero
  roots > 0.60 mm** (v6: 15/17). The 45 roots above 0.15 mm are
  pure along-tangent residuals (off_b = 0 exactly, off_t = ±0.443 /
  ±0.295 mm) at corner stations 0, 2, 23, 25, 26: they sit ON the
  curve, offset ALONG it by the station-sample quantisation at the
  corners where the curve bends fastest. Worst root overall:
  0.443 mm along-line, 0.000 mm off-line.
- **Ball clearance:** non-root minimum **+2.63 mm (R) / +2.82 mm
  (L)**, zero non-root verts inside. Ring-0 roots worst −0.143 mm
  (R) / −0.104 mm (L): R exceeds the documented 0.12 mm rim class
  by 0.023 mm — named, not hidden; roots are occluded at the rim in
  every render.
- **Wing:** tip extent **0.615 ew (R) / 0.596 ew (L)** vs 0.60 spec
  and the v5/v6 record 0.612/0.632 — the rebuild did not pull the
  wing in; L sits 0.004 under spec, inside the v5→v6 variance.

### Proof (engine stage only, own-eyes)

`proof/proof_lashseat7_front.png`, `..._q34.png`, `..._eyes.png`,
`..._profile.png`, plus `..._extreme.png` — twelve 0.048 m frames
(inner/centre/outer × upper/lower × both eyes) at the zoom the
addendum defect shows at. Crop-by-crop verdicts: front close R/L —
the root line now hugs the dark margin line with no skin sliver;
strands separated, fanned. 3/4 near — the band follows the lid
curve, lowers on the lower line, sclera clean. 3/4 far — strands
sweep forward off the lid in silhouette. Profile close — THE curl
check: strands leave the lid tilted forward, stand off the lid
surface, tips swept back/up; the v6 vertical-comb silhouette is
gone. Full front/3/4 — a full glam fan both eyes, wings at the
corners, lowers a fine even fringe. Extreme crops — per-strand
seating holds at zoom: roots land on the visible line station by
station on both rows; no dangling fragments, no forward tuft
(the v4 defects), no sclera flecks.

### Honest residuals

- **Comb-regularity persists at extreme crop:** the strands are
  uniform ribbons at near-equal pitch; the curl and seat are right
  now, but there is still no per-strand length/curl jitter beyond
  the frozen v5 jitter — at phone/full-head size it reads as a
  clean glam fan; at 0.048 m it reads machined. Named, not fixed
  here (jitter was out of scope: lengths frozen).
- The local-frame emergence medians (~113–119°) are frame-dominated
  (roots on the curve move the frame origin onto it); the binding
  numbers are the world-frame ones above — what the renders show.
- The iris remains the low-poly mosaic placeholder (the owed
  in-engine eye pass, unchanged by this build).
- Inner-band world numbers are servo-exact like the others, but
  the canthus frame caveat from v6 stands for any local-frame read
  there.
- Eyebrows, makeup bake, v1 natural set untouched; v1–v6 GLBs
  remain on main as history. The owner's eyes remain the final
  gate.

## DENSITY FIX v8 — inner-third distribution (Glam Eyelashes 1, LOCK transfers to v8)

Owner verdict on v7 (2026-11-10 ~08:18 CST), in substance: *"it
looks like you only have half of each eye filled with lashes on
that outer edge of each eye and on inner edge it is looking
thinned out or like the lashes are thin or like not as many
there."* The parent's read of the v7 sheets agreed: dense band
mass sits centre-to-outer; the inner third carried fewer/shorter
strands and read thin. **The LOCK on Glam Eyelashes 1 transfers
to this build:** `lashes_glam_v8.glb` supersedes
`lashes_glam_v7.glb` as the locked asset (v7 stays on main as
history, superseded-by-v8 for the reason named here). Everything
owner-approved in v7 is frozen here — curl profile, flush seat,
wing, lowers; ONLY the strand distribution changed. This is the
PP density build on the GNM head (distinct from WH's Megami
line). Builder `tools/build_lashes_glam_v8.py`; numbers in
`lash_build_report_v8.json`, `coverage_v7.json` +
`coverage_v8.json` (new instrument `tools/measure_coverage.py`).

### Step 1 — v7 measured: the audits counted roots, never coverage

New instrument (per-third strand count / total centreline
length / frontal projected coverage, 0.1 mm raster). Two coverage
reads: plain column coverage saturates ~1.0 everywhere (useless —
reported, not headline), and own-tip-reach coverage at +6 mm over
the margin (a column counts only if that third's OWN ribbons rise
>= 6 mm over the lid line there). The defect table (per eye,
outer/centre/inner):

- **Strand count: 63/63/63 — EQUAL.** Count was never the deficit.
- **Total strand length:** R 1480.3 / 1369.6 / **729.1 mm** —
  inner = **49% of outer**; L 1320.6 / 1299.5 / **649.9** (49%).
- **Mean strand length:** R 23.50 / 21.74 / **11.57**; L 20.96 /
  20.63 / **10.32** (inner = 50% of centre).
- **Station cliff** (mean length, stations 18..26, R): 23.9, 25.3,
  then **10.0, 8.7, 7.5, 5.9, 11.2, 7.8, 3.9** — stations 20–26
  collapse.

**Cause (verified in the v7 builder, `glam_upper_v5`):** the
canthus taper — `cn = smoothstep((u-0.60)/0.40)`, reach x
(1 - 0.72*cn), u = station/26 from the OUTER corner — multiplies
station reach by 1.00 (u <= 0.60) down to **0.28** at the inner
corner, stacked on the `prof_inner` ramp (x0.88 at u = 1): formula
reach at the inner corner = **x0.246 RISE**. Plus the canthus
bend blend turning the surviving inner strands vertical, so what
length remained hugged the corner instead of fanning over the
inner eye. The v7 audits counted ROOTS (189/eye, uniform) and
angles — band coverage was never instrumented. That blind spot
shipped this defect; the coverage audit now exists and is part of
the registered fit procedure (see PARTS-REGISTRY.md).

### The v8 construction — distribution ONLY

`build_lashes_glam_v8.py` is the v7 builder with exactly three
constants changed (verified by diff — everything else is renames
and output names):

- canthus taper factor **0.72 -> 0.38**;
- taper ramp start **u 0.60 -> 0.62** (ramp (u-0.62)/0.38, still
  reaching full taper at the corner);
- `prof_inner` **0.88 -> 0.95**.

Formula reach at the inner corner: **x0.246 -> x0.59 RISE**. The
tilt servo, flush-root machinery, wing construction and the v6
lowers path are byte-for-byte the v7 code.

### Shipped numbers (`lash_build_report_v8.json`, audits on the shipped npz)

- **Asset:** `lashes_glam_v8.glb`, md5
  `49b06ba9de7b2fa6da8fffae0ed57032`. Lowers **byte-preserved**
  (build report: `lowers_byte_preserved` R/L = true).
- **Coverage (the fix):** inner total strand length R 729.1 ->
  **943.9 mm (49% -> 64% of outer)**, L 649.9 -> **896.7 (49% ->
  68%)**; outer totals unchanged (R 1480.3 -> 1480.25, L 1320.6
  identical), centre ~unchanged (R 1369.6 -> 1378.3). Inner mean
  length R 11.57 -> **14.98**, L 10.32 -> **14.23**. Station cliff
  softened: R stations 20–26 now 12.5 / 11.9 / 11.5 / 12.5 / 12.7
  / 10.8 / 9.3 (was 10.0 / 8.7 / 7.5 / 5.9 / 11.2 / 7.8 / 3.9).
  Strand count still 63/63/63.
- **Angles (frozen spec holds):** world emergence median **45.01°**
  (p10–p90 45.00–45.03) in ALL bands, both eyes; back-curve
  median **27.3–28.0°** per band; tip segment 17.0–17.7° —
  identical class to v7.
- **Flush, per-strand, lid roots:** <= 0.15 mm **144/189 (R),
  140/189 (L)** — IDENTICAL to the v7 final counts; <= 0.30 mm
  183/189 both eyes; the only > 0.60 mm entries are the 56 wing
  roots, which live on the corner-tangent wing spine by
  construction and are audited separately, as in v7.
- **Ball clearance:** non-root minimum **+3.03 mm (R) / +3.05 mm
  (L)**, zero non-root verts inside. Worst root -0.143 mm (R) /
  -0.104 mm (L) — the same rim class as v7 (R 0.023 mm over the
  documented 0.12 mm class), named, occluded at the rim in every
  render.
- **Wing:** tip extent **0.615 ew (R) / 0.596 ew (L)** — identical
  to v7, vs the 0.60 spec.

### Proof (engine stage only, own-eyes)

`proof/proof_lashseat8_front.png`, `..._q34.png`, `..._eyes.png`,
`..._profile.png`, `..._extreme.png` (twelve 0.048 m frames,
inner/centre/outer x upper/lower x both eyes — same cameras as
the v7 set). Crop-by-crop verdicts: front close R — the band now
runs full-mass into the inner corner; the solid clump fan reaches
the canthus instead of dissolving into hairlines short of it,
and the lower fringe stays fine and seated. Front close L — same
full fan corner to corner, heavy outer wing intact. Full front —
symmetric glam fans both eyes, wings at the corners, lowers a
fine even fringe. 3/4 near L — the band follows the lid curve
into the inner corner with real strand mass; sclera clean. 3/4
far R — the forward-rolled fan stands off the lid in silhouette;
the short dark bars toward the nose are the inner-third strands
seen edge-on at this angle, seated on the lid line, not floating.
Profile close + full — the v7 curl silhouette unchanged: strands
leave the lid tilted forward, tips swept back. Extreme UPPER
INNER (the defect crop, same zoom as v7): the v7 frame showed a
dark corner wedge with only two or three short clipped strands
beyond it; the v8 frame shows a graded fan of separated full
strands rooted on the margin, tips falling at graded heights
down toward the corner — the inner third visibly carries the
band. Extreme centre/outer — dense seated fans, unchanged class.
Extreme lowers (byte-identical geometry) — unchanged fine
fringe, roots on the lower line, sclera clean.

### Honest residuals

- **Inner third is still the lightest third — by design, not by
  collapse.** Inner total length is now 64% (R) / 68% (L) of
  outer (was 49%), and the innermost station still tapers
  (station 26 mean 9.3 mm R): real and glam strip lashes grade
  down toward the canthus. The owner's complaint was the
  half-empty read; the graded fan now reaches the corner with
  visible mass in every crop. If he wants the inner third at full
  outer weight, that is a further distribution change, named
  here, not smuggled in.
- **Own-tip-reach coverage at +6 mm barely moved** (R inner 0.750
  -> 0.739, L 0.703 -> 0.670) even though inner strand length
  rose ~30–38%: the added length fans along the lid and rises
  less steeply at the corner stations, so fewer inner columns
  clear the +6 mm rise bar. Reported because the instrument
  says so; the visible mass gain is in strand length and the
  close/extreme crops, not in that one derived read.
- **Comb-regularity persists at extreme crop** (uniform ribbons,
  near-equal pitch) — same named residual as v7; lengths remain
  frozen by scope.
- The iris remains the low-poly mosaic placeholder (the owed
  in-engine eye pass, unchanged by this build).
- Eyebrows, makeup bake, v1 natural set untouched. v7 remains on
  main as history, superseded-by-v8. The owner's eyes remain the
  final gate.
