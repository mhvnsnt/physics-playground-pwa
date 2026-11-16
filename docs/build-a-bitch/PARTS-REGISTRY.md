# PARTS REGISTRY — registered swappable parts (Build-A-Bitch)

Principle 7 (`MODEL-TWEAKING-PRINCIPLES.md` §7): eyes and hair are
registered parts/options; which option is the default is owner-ruled;
building a new option never replaces a default silently. Character
recipes (`ARCHITECTURE.md`) reference parts by assetId in their
`slots: {part: assetId…}` block. **This file is that registry**: every
swappable part option is registered here, in the same entry format,
with its status and — where the part is a fitted part — the fit
procedure that is part of its definition.

Entry format: part slot · option name · status · asset (repo path +
md5) · spec · fit · notes.

---

## Slot: eyelashes

### Glam Eyelashes 1 — OWNER-APPROVED / LOCKED 2026-11-10

- **Status:** OWNER-APPROVED / **LOCKED** (2026-11-10 ~08:10 CST).
  Owner verdict, verbatim: *"Way better lock that is as the perfect
  flame eyelashes 1 for all models can use it swap on and that it'll
  fit perfectly to their eye."* Name corrected by the owner
  ~08:15 CST — he meant GLAM: **primary name "Glam Eyelashes 1";
  accepted alias "Glam Flame"** (his words: *"u can say glam
  flame I guess"*). **The canonical glam lash part for
  ALL models** — swap it onto any model and fit it to that model's
  own eye by the procedure below.
- **Asset:** `docs/build-a-bitch/proving-case/gnm-fit/glam/lashes_glam_v8.glb`
  — md5 `49b06ba9de7b2fa6da8fffae0ed57032` (density-fix build;
  builder `glam/tools/build_lashes_glam_v8.py`; numbers
  `glam/lash_build_report_v8.json` + `glam/coverage_v8.json`;
  full build record `glam/GLAM-LASHES.md`). **The lock
  transferred v7 → v8 on 2026-11-10** on the owner's density
  verdict (~08:18 CST: the v7 inner third read thinned out /
  half-empty). v8 changed ONLY the strand distribution (canthus
  taper 0.72 → 0.38, ramp start u 0.60 → 0.62, prof_inner
  0.88 → 0.95); every other audited property below is identical
  to v7. `lashes_glam_v7.glb` (md5 `dbadbadb1918fb1c0c6c16cd3a839b51`,
  built PR #167) is superseded-by-v8 — history, do not fit.
- **Audited spec (on the shipped geometry):** emergence (forward
  roll off the lid) **45.0°** in every band, both eyes; back-curve
  **27.3–28.0°**; wing tip extent **0.615 eye-widths (R) / 0.596
  ew (L)**; eyeball clearance non-root minimum **+3.03 mm (R) /
  +3.05 mm (L)**, zero non-root verts inside the ball; **per-third
  coverage:** strand count 63/63/63 per eye (outer/centre/inner),
  inner total strand length **64% (R) / 68% (L) of outer** (v7:
  49%); lowers
  **byte-identical to the v6 lowers** (owner-ruled perfect
  2026-11-10; per-strand audit d 0.550–0.605 mm, zero scatter).
- **Fit:** the UNIVERSAL FIT PROCEDURE below is part of this part's
  definition — the lock is on the set **plus** its fit.

### Superseded lash history — do NOT fit to any model

`lashes.glb` (v1 natural) · `lashes_glam.glb` (v2 glam) ·
`lashes_glam_v3seat.glb` · `lashes_glam_v4seat.glb` ·
`lashes_glam_v5seat.glb` · `lashes_glam_v6.glb` ·
`lashes_glam_v7.glb` (superseded-by-v8, 2026-11-10 density
verdict) — build history
only, kept on main as record (see `glam/GLAM-LASHES.md`). The v1
natural set's status as the **bare-face default** is a separate
owner ruling (2026-11-09) and is unchanged by this lock; Glam
Eyelashes 1 is the locked **glam** standard for all models.

---

## UNIVERSAL FIT PROCEDURE — fitted parts (Glam Eyelashes 1)

**The geometry is authored once; the FIT is re-derived per model
from that model's own margin — never a global transform from
another head.** (The single-transform transfer from a different
head was the v1–v4 failure class on this line: roots anchored on
landmarks that ride the eyeball dome or on another head's margin
never seat on the target eye.) Fitting Glam Eyelashes 1 to a
model means:

a. **Roots pinned flush, per-strand, on the target model's OWN
   visible lash line.** Roots are the projected samples of that
   model's own lid-margin curve (base offset 0.0 — the root IS the
   margin sample). Placement evidence is a **per-strand audit**:
   count roots flush ≤0.15 mm / ≤0.30 mm / >0.60 mm off the margin,
   per eye. **Averages alone never prove placement** — a good
   median hid 0/189 flush on v6; the distribution is the evidence.
   (Reference result, Angel/GNM head: ≤0.15 mm 144/189 R, 140/189
   L; ≤0.30 mm 183/189 both eyes; zero >0.60 mm; worst residual a
   pure along-tangent offset at the fastest-bending corner
   stations, off-line component 0.000 mm.)
b. **Strand profile: 45° forward roll at emergence, 25–30°
   back-curve** along the strand (owner spec 2026-11-10; shipped
   build realises emergence 45.0°, back-curve 27.3–28.0°, audited
   on the shipped geometry in the world eye frame — instrument
   `glam/tools/measure_upper_profile.py`).
c. **Raycast eyeball clearance against the model's own eyeball
   mesh: non-root minimum clearance positive** (shipped build:
   +3.03 mm R / +3.05 mm L, zero non-root verts inside the ball).
   Ring-0 roots sit at the rim by construction and are occluded in
   render; any root inside the ball beyond the documented rim
   class (~0.12 mm) is named in the fit report, never hidden.
d. **Wing extent 0.60 eye-widths spec** — the fit must not pull the
   wing in (shipped build: 0.615 R / 0.596 L ew).
e. **Lowers fitted with the same audit** on the model's own lower
   margin: per-strand flush distribution + raycast clearance,
   reported the same way. (The shipped lowers are the v6 geometry,
   owner-ruled perfect; a fit re-derives their seat per model, it
   does not redesign them.)
f. **Per-third coverage audit** (added 2026-11-10, the v7 → v8
   lesson): per eye, report strand count, total strand length
   and frontal projected coverage per band THIRD (inner / centre
   / outer) — instrument `glam/tools/measure_coverage.py`. Root
   counts alone never prove the band: v7's roots were uniform
   189/eye while the inner third carried 49% of the outer third's
   strand length and read half-empty. A fit passes only when the
   inner third carries real length (locked-build reference:
   inner total length 64% (R) / 68% (L) of outer at equal strand
   count 63/63/63) and the inner third visibly carries the band
   in the front close crop and the extreme UPPER INNER crop.

A fit is only done when the per-model fit report carries (a)–(f)
with numbers and engine-stage close-crop proof (front both eyes,
3/4 near/far, profile, plus extreme crops at the zoom placement
defects show at) has been eyeballed.

---

## Other registered slots

Eyes and hair are registered parts under the same principle-7 rule
(defaults owner-ruled; new options never replace a default
silently). Their option-level build records currently live with
their own lanes' docs (eyes: the glam layer, `proving-case/gnm-fit/glam/GLAM.md`;
hair: the western-heart hair-fit lane) and are registered here by
reference until their catalogues are consolidated into this file.
Lashes are the first slot with a locked universal part:
**Glam Eyelashes 1**, above.
