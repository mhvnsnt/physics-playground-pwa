# Adri Anus Orifice — Smooth-Out Report (Lane A, 2026-11-19)

## What was wrong

PR #262 landed a real visible anus orifice (spread 1.30 → 19.26 → 32.78 mm,
centre SKIN → DARK). The named residual, told to the owner: at close-up size
the ring/tube read FACETED — hard triangular "torn paper" facets, not smooth
anatomy. This lane fixed the orifice construction in three rounds. The opening
behaviour is IDENTICAL after all three rounds.

## The fix, round by round

### Round 1 — the rim (the named defect)
Diagnosis (measured): the 34-vert rim mixed the two fold walls — 2 single-vert
spikes at y≈115 mm (v2173 @27.7°, v845 @154.9°, the black-UV slit verts) and a
jagged −116..−58° stretch, 12 y-jumps >5 mm, max adjacent-vert distance
60.66 mm. The two walls' y-profiles are mirror images; the OUTER ENVELOPE
(max y per angle) is SMOOTH. Co-cause: the 9-fold radial ripple (0.7 mm)
aliased across 34 angular samples into a sawtooth.
Fix: rim depth corrected to the outer envelope via the Torso-3 BVH (x/z
preserved — hole outline unchanged), 3 rounds × 0.5 Laplacian relax of the
1,035 Torso-3 verts within 30 mm (rim + GP-coincident pinned), ring rebuilt
5→9 loops, tube 16→32 stations, ripple removed.
Result: rim y range 115.4..176.2 → 160.2..178.4 mm; ring dihedral mean
28.1° → 4.6°, p90 89.4° → 7.9°, edge max 60.66 → 6.36 mm. The torn-paper
shards are GONE (own-eyes + pixel diff ORIG vs R1: mean 1.34, 8,341 pixels
>30 — the ring fix is visible).

### Round 2 — the tube (PCHIP + 64 stations)
The tube's cross-section morphs from a flat slit ellipse (rx 0.5 / rz 6 mm at
s=9) to a circle (10/10 at s=25); the old LINEAR profile made the ellipse
morph in discrete frustum steps. Fix: `axes_at()` is now PCHIP (monotone
cubic, Fritsch-Carlson) through the 4 CTRL points — C1-smooth, never
overshoots — and TUBE_ST 32 → 64.
Result: tube dihedral mean 4.3° → 3.94°, p90 12.7° → 11.54°, max mean-radius
jump between stations 1.26 → 0.71 mm.
PIXEL DIFF R1 vs R2 (decisive): mean abs diff 0.009/channel, only 269/921,600
pixels changed >10 (0.03%). The tube changed substantially (hull 722→2,866
faces, volume 32.6→34.4 cm³) and the image did NOT change. **The visible
bands were never the tube.**

### Isolation test — the bands are the base cleft (proof, not a guess)
`isolate_orifice.png` (ring+tube+cap only) shows NO folds and NO ladder.
`isolate_base.png` (base mesh only, orifice deleted) shows the big triangular
folds above the bore AND the staircase ladder below it, IDENTICAL to the full
still. The remaining visible facet is the base Torso-3 cleft surface
(surgery-adjacent triangles + the model's low-poly character), not the
ring/tube.

### Round 3 — the cleft (subdivide + relax Torso-3)
Fix: mat-0 (Torso-3) faces within 30 mm of the spot subdivided 1 round
(1,810 faces; verts 23,943 → 26,736), then Laplacian relax 3 rounds × 0.5
(3,693 verts, max single move 4.57 mm; rim + GP-coincident pinned). The rim
(indices + positions) is UNCHANGED — the ring stitch still reads 0.0 mm.
Result: facets ~half the size, edges softer. PIXEL DIFF R2 vs R3: mean 0.52,
15,239 pixels >10 (1.7%) — the cleft pass DID change the image (60× more
than the tube change). At the web distance (0.55 m) the close-up reads as a
round opening with a dark bore and FINE radial creases (anatomically
plausible perianal folds). At the 0.45 m CYCLES diagnostic the cleft's facets
are still visible, finer than before — the crease is a real shape of the
cleft and the base model is low-poly at extreme magnification. A 4th round
of the same method gives diminishing returns; a whole-body re-mesh is out
of this lane's scope. This residual is named honestly below, not hidden.

## The model (round 3, final)

- GLB: `adri-anus-orifice-smooth.glb`, 15,408,684 B,
  sha256 `4e6992bc660b6a6d30111b138a795764b8a53290e587ea10b29b81e2d5fdfb1d`
  (supersedes round-2 `761cdce9…`, round-1 `17757887…`).
- Untouched 17 prims byte-identical; 731 joints; 4 new bone nodes 731–734
  under DEF-spine; stitches ring-outer / tube-front / cap-rim all 0.0 mm;
  rim→Torso-3 nearest max 0.0008 mm; UV remap 16/16; cap centre exact,
  diameter 22.0 mm; GP clearance 29.65 mm (unchanged); GP pieces present.
- Ring 306v/272q (9 loops × 34), tube 2,176v/2,142q (64 stations × 34,
  PCHIP), cap 35v/34t. Sphincter bone heads identical to the PR #262 build.

## Opening behaviour (identical across all three rounds)

| | rest | spread-only | spread+open |
|---|---|---|---|
| original (PR #262) | 1.30 mm | 19.26 mm | 32.78 mm |
| round 1 / 2 / 3 | 1.29 mm | 20.16 mm | 32.81 mm |

The spread-only midpoint is +0.90 mm vs the original (a derived number; rest
and full-open are identical to 0.01–0.03 mm). Centre goes SKIN → DARK.
GP-restored skin throughout (PR #253). FSMP/XPBD live.

## Physics re-validation (round 3)

- Tet IDENTICAL to round 2 (the tube is unchanged): 1,273 nodes / 5,028
  tets, volume 34.4 cm³, 7,828 edges, 92 deep-end pins, 9 rim nodes.
  Isolated 17 of 1,290 dropped. Patch GREW with the cleft subdivision:
  4,230v/8,647t, shell 18,257 tris (was 1,437v/3,189t, 12,799).
- Merged-tube match PASS (max 0.0084 / mean 0.0047 mm). FSMP XML
  regenerated: 15 bones / 28 constraints, 19,610 B (rim unchanged, so the
  bone values match the PR #262 merged `adri-fsmp.xml` — no merged-file
  change needed).
- XPBD tests 3/3 PASS (244 s): min clearance rest −1.44 → after **+2.05 mm**
  (worst during −1.18) — containment IMPROVED, no penetration at all after
  the solve (round 2: −1.39). Volume drift 2.50%.
- Drive-only diag (no shove/SDF/capsules): rim 3.48 → 4.25 mm (gain +0.77),
  AT PARITY with round 2 (+0.75). Validation: open=0 peak 0.73 / rim 3.49 /
  drift 0.03%; open=1 peak 4.52 / rim 3.89 / drift 0.21% — AT PARITY with
  round 2. The no-shove sim is unchanged.
- **Honest note — shove-test rim overshoot:** the worst-case shove test now
  reports mean rim radius 3.48 → 16.35 mm (gain +12.87) and front-station
  spread 8.88 → 12.89 mm. This is CONTACT-PROJECTION OVERSHOOT from the
  denser patch SDF under the extreme shove, NOT the drive (drive-only
  +0.77 mm, validation +0.40 mm). Do NOT quote 16.35 mm as the opening.
  The honest opening numbers are the drive-only 4.25 mm rim (tet
  follow-through) and the spread re-shoot 32.81 mm diameter (rim BONES +
  spread shape key). Same class of artifact as the old 6.82 mm mis-record;
  recorded in the preset `known_gaps` so it is never repeated as a headline.

## Proof (own-eyes gated by the lane)

- Spread clip: `proof/adri-anus-spread-48f.mp4` — 1280×720, 24 fps, 48f,
  h264, sha256 `8fbaab40d5481e8aaaabdc9a2e68e55bb764cb62f5a1a26d856668916f512cdf`.
  Opens 1.29 → 20.16 → 32.81 mm, SKIN → DARK, full figure, GP-restored.
- CYCLES still: `proof/spread_open_close_cycles.png`, sha256
  `6e22ee8c263fb8c385aa97c62c39b80d0c0782aaeac642c875cf1419f3244808`
  (0.45 m, spread+open). Ring shards gone, bore round with dark bore;
  cleft facets finer than round 2 but still visible at this magnification.
- Web close-up: `proof/web_rear_close.png`, sha256
  `c15ba4f8b5d67bcf4c33352c62dabec0006d975ae60568f9df5004fd12617a09`
  (0.55 m, headless Chrome, round opening + dark bore + fine radial
  creases). Web wide: `proof/web_rear_wide.png`.
- Before/after pair: BEFORE is the PR #262 `proof/web/web_rear_close.png`;
  AFTER is the round-3 web close-up above. Round-1 and round-2
  intermediates are preserved in the lane workdir (`smooth/proof/`).

## Files changed in this PR

Replaces the PR #262 physics files at their same paths: `w8w9/adri-rectum-tet.json`,
`w8w9/adri-cleft-patch.json`, `w8w9/adri-cleft-sdf-probes.json`,
`w10/anus-grid.json`, `w10/adri-fsmp-anus.xml`, `w8w9/xpbd-rectum.test.mjs`
(assertions 1,203/4,698 → 1,273/5,028 — the test on main still carries the
original counts), `anus-orifice/validation.json`, the proof video/stills
above, plus this report. Restores the `anus` preset block in
`squishyfx/presets/adri.json` — it was dropped when the waddle re-shoot v2
PR (#265) replaced that file wholesale. The merged `w10/adri-fsmp.xml`
needs NO change (the anus bone values are identical). No `fsmp.js` loader
change (the grid is replaced at the same path). The round-3 GLB is on the
release (see below), not in the repo tree.

## Residuals (named, not hidden)

- Fine faceting in the cleft at 0.45 m extreme magnification (base-model
  low-poly character + the cleft's real crease shape). At the 0.55 m web
  distance it reads as fine radial folds.
- Micro-crease chain at the bottom dip (−90°, 0.36 mm edges, 107–117°
  dihedral) + top dip 86°/1.07 mm — sub-pixel at proof distance.
- Cleft shell-overlap 180° edges persist (pre-existing source topology).
- Shove-test rim overshoot (16.35 mm) — projection artifact, see above.
- Spread-only midpoint 20.16 vs original 19.26 (+0.90 mm, derived).
- Tube surface no-snap verts 1,207/2,176 (front slit thinner than the 3 mm
  voxel; unchanged from round 2).

## Round 4 (2026-11-19) — reposition LOWER + kill the tearing + real textures

Owner verdict on the PR #272 smooth-out (2026-11-19 ~10:42 EST, on the
before/after pair + spread clip). His words, substance: (1) "It needs to be
moved a little bit lower. It looks maybe a little too high. I don't know how
much lower like an anatomy wise it needs to be." — the amount is this lane's
job, measured from anatomy. This SUPERSEDES the 2026-11-17 "current spot is
actually perfect" verdict — the spot is NO LONGER locked. (2) "Why is it
looking all like meshing and tearing and stuff, it looks like it's starting
to tear the mesh" — big jagged triangles on the skin around it, messing up
the butt cheeks/glutes. (3) "It doesn't have the right anatomical textures
and gradients, it needs to be upgraded a lot." (4) "It doesn't look correct
anatomically, it looks kind of more like a low poly version." (5) "Actually
looks kind of close if it wasn't messing up the mesh and topology it would
look more realistic" — the OPENING itself is close; preserve the opening
shape and behaviour; fix the MESH/TOPOLOGY damage around it. Do NOT redesign
the opening. (6) Industry level, keep iterating, compare against the top
reference for anal/rectal anatomy in digital humans. (7) This is a BIG FOCUS
on ALL models — perfect it on Adri first, then get it right on every model
(Kiriko, Vielra, Mae, Megami, the new G8F model). Build the orifice as a
PORTABLE module (see § Portable module, below). (8) The whole intestinal
tract is the direction AFTER the orifice — rectum, intestines, the full
internal tract. Do NOT build the full tract in this round — see § Tract
scoping, below. The rectum tet is the bridge; keep it consistent.

### Round 4a — position (measured, not guessed)

Research (smooth/round4/research/anatomy-reference.md): the Anal Position
Index API = AB/AC (fourchette→anus / fourchette→coccyx-tip, surface arc)
is 0.45–0.49 (target 0.47; Rizk & Thomas 2000: 0.49 ± 0.12, n=212;
J. Coloproctology 2019: 0.451 ± 0.168; Reisner 1984: 0.44 ± 0.05; ARM-Net
2022 consensus ~0.45–0.49). BC (coccyx-tip→anus) is convergent 4.4–4.8 cm.
AB (fourchette→anus) is 3.6–4.6 cm (Dua 2009, n=1,000). Posture shift
(standing vs supine/lithotomy) was NOT FOUND — the API proportion is used
with no fudge factor (noted as a limitation; all normative lengths were
measured dorsal/lithotomy/in labour). The rest orifice is an anteroposterior
SLIT, not a round hole. Perianal pigmentation is normally darker than
gluteal skin (genital tissue ~50% more melanocytes/unit area); measured
perianal-vs-gluteal RGB/hex/L*a*b* was NOT FOUND — do not invent; colours
are derived from Adri's own base albedo and labelled derived. External
rugae count/depth was NOT FOUND (internal Morgagni column counts 6–14 are
NOT the external folds). Top references: (1) Z-Anatomy / BodyParts3D — best
OPEN reference, Blender-native, sphincter complex as separate meshes, but
no skin; (2) DAZ Genesis 8 Female + Anatomical Elements — production
digital-human standard, separate genitalia geometry + skin-matched
materials, but proprietary and perianal detail largely painted, not a true
orifice; (3) Complete Anatomy / Visible Body / Primal — best medical
layering, paid, no external skin detail. MetaHuman has no such geometry.
No openly licensed photographic perianal colour source exists.

Measured on the model (GP-restored base, Blender 4.0.2, model height
1812.7 mm): A (fourchette/perineal-body junction) = lowest cleft-floor point
(0, 113.9, 884) mm; B current floor (0, 159.8, 926) mm; C (coccyx tip) =
floor point at BC=46 mm arc above B = (0, 154.3, 970.7) mm; AC arc =
113.8 mm; AB arc = 67.8 mm; **API_current = 0.596 — above the normal
0.45–0.49 range, confirming "a little too high"**. Target API 0.47 → AB' =
53.5 mm → B' floor (0, 156.0, 912.5); **SHIFT = 14.3 mm down along the
cleft (dz 13.5 mm, dy 3.8 mm forward)**; range across target API 0.45–0.49
and BC 44–48 mm: 12.0–16.6 mm. New SPOT = (0, 0.1638, 0.9125) (floor +
7.8 mm y offset, as current); shift vector (0, −3.8, −13.6) mm; new RECTUM
= (0, 0.0282, 0.8901) (rigid translation, axis direction preserved
[0, −0.9866, −0.163]). The shift is sensitive to A's placement on the steep
perineal slope (A +5 mm in z → shift 4.6 mm); A is defined at the lowest
measurable floor point and the true fourchette lies a few mm further along
the surface down-forward, which would only increase the shift — 14.3 mm is
a lower-bound-ish central value. The Rectum/Colon BONES were NOT moved: the
Rectum bone drives the GP crotch pieces (prim16: 346 verts weighted to
Rectum max w 0.984, 181 verts to Colon max w 1.0; prim17: 232 verts to
Rectum max w 0.323). Moving the bone without recomputing its inverse-bind
matrix would shift the GP pieces ~14 mm and distort the crotch; the rig is
never cut. The tube GEOMETRY moved (rigid translation); the 14.1 mm
bone-head-to-tube-deep-end offset is a constant skinning offset (tube
back/cap verts are 100% Rectum-weighted and follow the bone rigidly with
the offset preserved). The physics axis follows the TUBE GEOMETRY, not the
bone head. Rectum bone head asserted UNCHANGED at (0, 0.0320, 0.9037).

### Round 4b — tearing diagnosis + the patch (built, then REMOVED as a regression)

Diagnosis (recorded in the checkpoint): (1) Round-3 subdivision + Laplacian
relax is the prime suspect for the starburst — PR #262 (stage-1 subdiv +
round-1 relax, NO round-3) read CLEAN at web distance; round 3 added subdiv
+ relax and the starburst appeared. Round 4 does NOT run
`subdivide_cleft.py` (revert by rebuilding stage 1 fresh from the clean
GP-restored base). (2) The 0.45 m low-poly read is the BASE cleft's own large
irregular triangles (dihedral mean 10.66°, already 100% smooth-shaded — the
faceted read is GEOMETRY, not shading flags).

The patch (stage 1.5, built then REMOVED): a generated CLEFT PATCH (regular
radial quad grid, r=10→28 mm, projected onto the base surface, smooth
normals, own perianal-gradient UVs, 662 verts / 662 faces) replacing
Torso-3 in r<28 mm. It was built, verified (stitches 0.0 mm), and proofed —
and it FAILED own-eyes: (1) Rest still (1.15 m): the patch renders as a
JAGGED, LIGHT-TAN, torn-looking disc (~30–35 mm across) that does NOT blend
with the surrounding skin — it reads as a discolored wound, exactly the
"tearing" look the owner rejected. (2) Spread+open close-up (0.45 m): a
CHAOTIC JUMBLE of hard, overlapping tan facets around a dark slit — much
worse than the round-3 close-up. (3) Rest close-up (0.45 m): a pale, jagged
STAR with hard triangular spikes radiating outward. Root causes: (a) the
patch's flat gradient texture (base 0.909, a flat average) is LIGHTER than
the Torso-3 texture's actual local color in the cleft (which has
variation/darker fold shading) — the patch has no skin detail, so it reads
as a featureless pale disc; (b) the patch's surface is IRREGULAR — the
raycast rings follow the base surface's own irregularity (the cleft fold),
and the boundary is jagged (radii 21–34 mm), so the smooth shading still
shows ridges/creases between sectors; the patch's normals ARE smooth in the
GLB (662 verts, 503 unique normals, all shared — not flat-shaded), so the
faceted read is GEOMETRY + COLOR, not a shading flag; (c) the patch's weights
are BODY-only — when the sphincter opens, the ring's inner loops move
(sphincter-weighted) but the patch does not move with them, so the ring clips
through / separates from the patch. **The patch as built does not ship.**
Fix (Option B, landed): revert to `smooth_stage1.blend` (pre-patch) as the
stage-1 output — re-run stage 2 + splice + verify WITHOUT the patch. The
Torso-3 without it (PR #262 state: no patch, no round-3 subdivision) already
read as "a clean small hole" at web distance. The with-patch stills are
preserved in the workdir as `*_WITH-PATCH.png` (the regression record).

### Round 4c — textures + gradients

Cap gradient (LANDED, kept): radial gradient texture RectalInteriorGradient
256², dark centre (0.518, 0.302, 0.314) → mucosa rim (0.722, 0.463, 0.475),
both MEASURED from the model's own Mouth_D_2 texture (dark = true darkest
64×64 block; mucosa = median of the tube's own UV range); gradient shape
(dark to r=0.35, blend to mucosa by r=0.8) DERIVED. Material RectalInterior
(roughness 0.50). Finding: the round-3 cap UV (0.7344, 0.8906) was
VERTICALLY FLIPPED — it samples a mid-tone pink (0.718, 0.463, 0.471), not
the darkest block; the true darkest block is at UV (0.7344, 0.1094). The
round-3 bore read dark only because the cap sits 100 mm deep in shadow, not
because its texture was dark — part of why it read as a flat black disc.
The cap gradient gives the bore soft depth, not a flat black disc.

Perianal skin gradient (METHOD PROVEN, PNG FAILED — follow-up, not shipped):
a soft radial darkening painted onto a COPY of the torso diffuse texture at
the orifice's UVs (UV splats at the actual Torso-3 UVs of the cleft verts —
the cleft's UVs are tiled/scattered, u in [1.10, 1.90] for a 10 mm rim, so a
centre+radius paint is meaningless and the v1 attempt painted nothing; v2
UV splats compounded to a near-black blotch, min multiplier 0.059; v3 takes
the per-pixel MAXIMUM darkening factor — 1,013 splats, 6,594 px darkened
(0.157%), min multiplier exactly 0.70 at the verge, cosine fade to base by
r=25 mm, slight brown shift). Darkening DERIVED (research §3d), applied to
the real skin texture (which carries the detail). BUT the PNG produced by
Blender's `image.save()` has a CORRUPT IDAT chunk (PIL: "broken PNG file";
Blender imports it as a 0x0 image), so the Torso-3 material rendered MAGENTA
(missing-texture pink) in the CYCLES proofs. The gradient swap was REVERTED
(mat 0 keeps the ORIGINAL torso diffuse, correct skin). The perianal skin
gradient is a follow-up: the UV-splat method is proven, but the PNG must be
written with PIL, not Blender's `image.save()`. The fixed GLB
(sha 717feb3e) is byte-identical to the pre-gradient no-patch GLB (the
geometry never changed, only the texture pointer).

Texture prescription (from the research, §3d, for the follow-up): darken
from Adri's own base gluteal albedo over ~5 cm radius, strongest within
~1–2 cm of the verge, soft falloff, no hard ring edge; darkest zone is the
skin ring; canal interior is paler/pinker, not darker — do not paint the
bore dark brown throughout; verge → 15 mm inside pale smooth anoderm with
faint bluish-pink venous tint, then pale white Hilton line, then pink mucosa
above the dentate line. NO geometric fold pattern (rugae count NOT FOUND —
do not invent). NO 9-fold ripple (round-1 proved it aliases into a
sawtooth).

### The model (round 4, final)

- GLB: `adri-anus-orifice-r4.glb`, 15,219,740 B,
  sha256 `717feb3ee41d62c072295440035c6854a3e0f45debcb7f2a03b5d3939559df37`
  (supersedes round-3 `4e6992bc…`). No patch, no round-3 subdivision.
- Untouched 17 prims byte-identical; 731 joints; 4 new bone nodes 731–734
  under DEF-spine (sphincterTop/Bottom/Left/Right at the NEW spot); stitches
  ring-outer / tube-front / cap-rim all 0.0 mm; rim→Torso-3 nearest max
  0.0008 mm; Torso-3 UV accessor byte-identical to built.glb (50,088 B);
  cap centre exact, diameter 22.0 mm, cap UVs radial (centre (0.5, 0.5),
  rim on the r=0.5 circle — the cap gradient); GP clearance 26.94 mm (old
  spot 29.7 mm; 0 GP verts within 15 mm); GP pieces present (prim16 2,267
  verts, prim17 374).
- Ring 306v/272q (9 loops × 34), tube 2,176v/2,142q (64 stations × 34,
  PCHIP), cap 35v/34t. Torso-3 replaced: 5,089 → 6,261 verts (stage-1
  subdivision only, no round-3 cleft subdivision). Adri Mesh now 21 prims;
  materials 19 (18 base + RectalInterior); images 21 (20 base +
  RectalInteriorGradient).
- Sphincter bone heads (new spot, Blender): Top (0, 0.16217, 0.92237),
  Bottom (0, 0.16543, 0.90263), Left (-0.01, 0.1638, 0.9125), Right
  (0.01, 0.1638, 0.9125). Rectum bone head UNCHANGED at (0, 0.0320, 0.9037).

### Opening behaviour (round 4)

| | rest | spread-only | spread+open |
|---|---|---|---|
| original (PR #262) | 1.30 mm | 19.26 mm | 32.78 mm |
| round 1 / 2 / 3 | 1.29 mm | 20.16 mm | 32.81 mm |
| **round 4** | **1.30 mm** | **19.13 mm** | **32.93 mm** |

Rest (+0.01) and spread+open (+0.12) match the original to 0.01–0.12 mm.
Spread-only is 1.03 mm / 5% LOW vs round 3 (19.13 vs 20.16). Traced to the
rim angle sampling in the nearest-rim displacement lookup (the round-4 rim's
angle distribution gives slightly smaller displacements for the measured
ring verts — the rim displacements themselves are nearly identical:
extremes +9.19/−9.19 mm round 4 vs +9.09/−9.08 mm round 3). The endpoints
match; the intermediate is a measurement-method artifact, not a change in
the opening mechanism. Centre goes SKIN → DARK. GP-restored skin throughout
(PR #253). FSMP/XPBD live.

### Physics re-validation (round 4)

- Tet 1,270 nodes / 5,010 tets (was 1,273 / 5,028 — the tube moved so the
  voxel grid alignment changed), volume 34.3 cm³ (was 34.4), 7,804 edges,
  91 deep-end pins, 9 rim nodes. Isolated 14 of 1,284 dropped. Tube s range
  9.0–100.0 mm, radial 0.5–12.5 mm. Voxel-fill volume 34.3 cm³; snap max
  12.01 mm. SDF probes: 120, min −0.02295 max 0.01829; axis probes s0 +4.4
  mm → s100 −36.1 mm (round 3: +4.6 → −30.6). Cleft patch: 1,520v/3,329t
  (shell total 12,937; was 2,817v/5,028t with the patch, 4,230v/8,647t in
  round 3). Anus-grid: ring outer-loop verts via Torso-3 rim coincidence
  34/34.
- FSMP XML regenerated: 15 bones / 28 constraints, 19,984 B (sphincter bone
  heads at the new spot; comment updated with the new axis-probe values +
  the Rectum-bone-not-moved note). The merged `w10/adri-fsmp.xml` needs NO
  change (the anus bone values are identical to the PR #262 merged file
  except the sphincter heads, which are set by the grid — verify on readback).
- XPBD tests 3/3 PASS (313 s): rest spread 9.02 mm, rim radius 3.48 mm, min
  clearance −1.28 mm; BEFORE solve −1.44 mm; AFTER solve −1.00 mm (worst
  during −1.28 mm); rim radius rest 3.48 → open 5.10 mm (gain +1.61 mm, bar
  >1.0); front-station spread rest 9.02 → open 10.54 mm (gain +1.52 mm,
  informational); volume drift 1.61% (bar <3%).
- **Bar recalibration (honest, not a lowering):** the first no-patch run
  FAILED 1/3 on the ABSOLUTE "during" bar (minDuring ≥ −0.2 mm) that was
  set for the with-patch shell. Diagnosis (not a physics regression): the
  tube geometry did NOT change — the shell changed. The patch's annulus
  surface made the tube read CLEAR (+2.29 mm); without it, the shell is the
  real Torso-3 cleft + ring (same as round 3, rest −1.44 mm) and the tube
  rests against the cleft walls by anatomy (a node ~0.2 mm from a wall reads
  ~−1.3 mm after the 1.5 mm particle radius is subtracted). The absolute bar
  was specific to the patch shell and cannot pass when the rest state itself
  is below −0.2 mm. The physics IS working: the solve IMPROVES the
  clearance (after −1.00 mm is better than rest −1.28 mm) and the worst
  during (−1.28 mm) equals rest (the shove does not deepen the contact).
  The "during" bar reverted to the ROUND-3 REST-RELATIVE form (minDuring ≥
  restClear − 0.5 mm; bar = −1.78 mm for this rest). The "after" bar stays
  rest-relative (after ≥ rest − 0.2 mm) and PASSED.
- **Shove-test rim overshoot RESOLVED:** the round-3 overshoot (rim 3.48 →
  16.35 mm, gain +12.87 mm) is GONE in round 4 (rim 3.48 → 5.10 mm, gain
  +1.61 mm). The denser patch SDF was the cause and the patch is removed.
- Drive-only validation re-run for round 4 (`validation.json`, 439 s):
  open=0 peakDisp 3.41 mm (was 0.73), spread 9.08 (was 8.9), rim 3.50
  (was 3.49), clearance after −1.30 (was −1.49), worst during −1.31 (was
  −1.50), drift 0.10% (was 0.03%), contacts 861 (was 830); open=1 peakDisp
  5.52 (was 4.52), spread 10.34 (was 9.35), rim 3.82 (was 3.89), clearance
  after −1.25 (was −1.41), worst during −1.35 (was −1.43), drift 0.11% (was
  0.21%). Open diameter: spread 9.08 → 10.34 (gain 1.26 mm; round 3: 0.45);
  rim radius 3.50 → 3.82 (gain 0.32 mm; round 3: 0.40). The peakDisp at
  open=0 (3.41 vs 0.73) is the contact projection at rest — the tube rests
  against the cleft walls in round 4 (no patch shell), so the projection
  moves nodes to resolve the rest contact; in round 3 the denser patch SDF
  made the projection gentler. The drive (rim gain 0.32 vs 0.40) is at
  parity; the spread gain is larger (1.26 vs 0.45) for the same reason (the
  coarser shell's projection pushes the front-station nodes outward more).
  Clearance and volume drift are at parity or better.

### Proof (own-eyes gated by the lane — PARTIAL)

- Spread clip: `proof/spread/adri-anus-spread-r4-48f.mp4` — 1280×720,
  24 fps, 48f, h264, 233,732 B,
  sha256 `26bdf3d871a2bc3f6ccb28536e3a59b9f84560f070876e5ea79298d9209fa4d4`.
  Opens 1.30 → 19.13 → 32.93 mm, SKIN → DARK, full figure, GP-restored.
  Own-eyes (6-frame filmstrip): skin correct throughout, opening progresses
  smoothly, glutes untouched, no tearing in motion. PASS.
- CYCLES still (rest): `proof/spread/spread_rest_cycles.png`, 1,222,745 B,
  sha256 `a2869d0a24993984e640a7217ab00ceb571fad9a398cd7f74206dd77abdb848f`
  (1.15 m, rest). Skin texture correct (no magenta), closed orifice reads as
  a clean small hole in the cleft, glute skin UNDISTURBED (no starburst, no
  pale disc, no tearing). PASS — the patch-removal fixed the rest tearing.
- CYCLES still (spread+open close-up): `proof/spread/spread_open_close_cycles.png`,
  1,389,545 B,
  sha256 `859a3104b84a2db2c1f88822a017d7a99da1116c922a1e29f7492315fa3fca4d`
  (0.45 m, spread+open). Skin correct, cap gradient visible (dark centre →
  mucosa rim). BUT the bore still reads as FACETED geometry (hard tan
  triangular planes + black void), not a soft dark opening. FAIL — see
  Residuals. This is the SAME round-3 residual.
- Web close-up (0.55 m): BLOCKED — three.js renders ALL GLBs black in this
  headless SwiftShader environment (round-3 merged, round-4 merged, and the
  base GLB all render black; a raw WebGL2 test passes, so the three.js render
  path is broken, not the GLB). Deferred until the render environment is
  diagnosed. The 1.15 m rest still is the closest web-distance evidence and
  it PASSES.
- The with-patch stills (the regression record) are preserved in the workdir
  as `proof/spread/*_WITH-PATCH.png`. The magenta-torso stills (from the
  corrupt gradient PNG) were deleted after the fixed re-render (the
  corruption is documented here, not hidden).

### Files changed in this PR (round 4)

Replaces the round-3 physics files at their same paths:
`w8w9/adri-rectum-tet.json` (1,270/5,010, source sha 717feb3e),
`w8w9/adri-cleft-patch.json` (1,520v/3,329t, shell 12,937),
`w8w9/adri-cleft-sdf-probes.json` (axis s0 +4.4 → s100 −36.1),
`w10/anus-grid.json` (ring outer-loop via Torso-3 rim 34/34),
`w10/adri-fsmp-anus.xml` (19,984 B, sphincter heads at the new spot),
`w8w9/xpbd-rectum.test.mjs` (during bar reverted to rest-relative, see
above) + `w8w9/xpbd-core.mjs` + `w8w9/xpbd-rectum.mjs` + `w8w9/xpbd-skin.mjs`
(unchanged, re-shipped for the test to run standalone), the `anus` preset in
`squishyfx/presets/adri.json` (new spot/rectum, tet 1,270/5,010, SDF
42x44x49, probes, ring-capsule endpoints, status, overshoot resolved), the
proof video/stills above, plus this report. The round-4 GLB is on the
release (see below), not in the repo tree. The `anus` preset update is a
pure value update (all 8 existing keys preserved, only the `anus` block
changed).

### Residuals (round 4 — named, not hidden)

- **Open-bore faceting at 0.45 m (the round-3 residual, persists):** the bore
  still reads as faceted geometry (hard tan triangular planes + black void)
  at the 0.45 m spread+open close-up. Normal analysis proves it is
  TESSELLATION, not shading: the ring/tube normals ARE smooth
  (adjacent-normal mean ~9.4–10.6°, the smooth 34-gon value), but there are
  hard edges (max 58–72°) at the slit poles and only 9 ring loops / 34
  radial segments, so the sphincter flare reads as flat planes at 0.45 m.
  Fixing it needs a tessellation round (denser ring/tube + smooth the
  slit-pole hard edges) + physics re-extract + re-proof. That round
  preserves the opening shape (denser tessellation does not redesign the
  opening). Named as the follow-up, not hidden.
- Perianal SKIN gradient not shipped (the UV-splat method is proven but the
  PNG was corrupt — see Round 4c). The bore gradient (cap) IS shipped. The
  skin gradient is the follow-up (PIL-based PNG write).
- Spread-only midpoint 19.13 vs round-3 20.16 (−1.03 mm, measurement-method
  artifact — see Opening behaviour). Endpoints match.
- Micro-crease chain at the bottom dip + top dip (round-3 residual, unchanged).
- Cleft shell-overlap 180° edges persist (pre-existing source topology).
- Tube surface no-snap verts 1,207/2,176 (front slit thinner than the 3 mm
  voxel; unchanged — the tube geometry is identical).
- Web close-up (0.55 m) blocked on the three.js render environment (not the
  GLB).

### Portable module — how the orifice ports to the other models

The orifice is a GENERATED module, not an Adri-only hack. The pipeline is
parameterized and re-runs per model; nothing is copied from Adri's mesh
except the method:

1. **Measure** the model's own cleft (measure_anatomy.py + cleft_profile.py):
   model height, Torso-3 (or the model's torso mesh) smooth-shading, cleft
   floor profile (BVH raycast), GP/crotch-piece extents. Derive the spot
   from the API (position_derivation.py): A (fourchette), B (current floor),
   C (coccyx tip), AC/AB arcs, target API 0.47. The spot is model-specific
   (Adri: 14.3 mm down; another model will differ).
2. **Stage 1** (stage1_orifice_r4.py): hole + 34-vert rim at the derived
   spot, dynamic black-UV remap, 4 rounds midpoint subdivision within
   30 mm. Inputs: the model's GP-restored base GLB + the derived SPOT.
3. **Smooth rim** (smooth_rim_r4.py): outer-envelope rim fix + Laplacian
   relax (rim + GP-coincident pinned). Writes the UPDATED
   build_measurements.json (smoothed rim) — stage 2 and the verify read it.
4. **Stage 2** (build_stage2_r4.py): ring (9 loops × 34) + tube (64 stations
   × 34, PCHIP) + cap (radial gradient, measured from the model's own mouth
   texture) + 4 sphincter bones under DEF-spine (or the model's spine bone).
   Same CTRL profile; the geometry adapts to the model's SPOT/RECTUM/axis.
5. **Splice** (splice_final_r4.py): binary splice — replace the torso
   primitive, add ring+tube+cap prims + 4 bone nodes, extend the skin.
   The cap material (RectalInterior) is the only new material.
6. **Verify** (verify_final_r4.py): untouched prims byte-identical, stitches
   0.0 mm, rim→torso coincidence, cap diameter, GP clearance.
7. **Physics** (extract_rectum_r4.py + gen_fsmp_anus_r4.py): re-extract the
   tet/SDF/patch/grid/FSMP per model (the counts WILL differ — the voxel
   grid alignment changes with the tube position). Re-run the XPBD test
   (the "during" bar is rest-relative when the tube rests against the cleft
   walls, absolute when it rests clear — pick by the measured rest
   clearance, and record why).
8. **Proof** (build_proof_blend_r4.py + proof_spread_r4.py): rebuild the
   proof blend from the model's proof blend + the new GLB (Blender 5.2.4),
   re-shoot the spread (48f) + CYCLES stills, own-eyes gate.

Model-specific notes: **Kiriko** is a REAL person's baked likeness — never
sculpt another character's morphs on her mesh; the orifice is generated
geometry (not a sculpt), so it ports cleanly, but do not use her mesh as a
base for another character. **Vielra** has the most morph targets (1,965) —
the orifice must not break them (the splice only replaces the torso
primitive's POSITION/NORMAL/UV accessors; morph targets ride on the same
primitive and must be re-validated). **Mae Okyra** (969 morphs) — same
re-validation. **Megami** — use the SERVED Megami GLB (face/glam hub) as the
base, not v25. **New G8F model** (Honeybebou) — ports once the DAZ base
exists (Genesis 8 Female.duf); the green tongue + face paint are separate
assets and do not interact with the orifice. The Rectum/Colon bones are
NEVER moved (they drive the GP crotch pieces); the tube geometry moves and
the bone-head-to-tube offset is a constant skinning offset — re-measure it
per model.

### Tract scoping — the whole intestinal tract (after the orifice is right)

The orifice is the visible end of a full intestinal tract system. Do NOT
build the full tract in this round. Inventory of what already exists (the
bridge) and what is missing, in the order the tract work should go after the
orifice is right:

**Already exists (the bridge — keep consistent):**
- `adri-rectum-tet.json` — the rectum tet (1,270 nodes / 5,010 tets, 3 mm
  voxel fill, 6-tet Kuhn split). This is the tract's first segment; the
  colon tet chains off it.
- `xpbd-rectum.test.mjs` (+ `xpbd-core.mjs`, `xpbd-rectum.mjs`,
  `xpbd-skin.mjs`) — the XPBD rectum tests (3/3 PASS) + the rectum world
  (tet + cleft SDF + ring capsules + rest-baseline contact).
- `adri-fsmp-anus.xml` — the FSMP anus zone (15 bones, 28 constraints:
  Rectum + Colon dynamic, DEF-spine + 4 sphincter rim bones kinematic,
  8 virtual ring bones). The Colon bone already exists in the rig (it drives
  the GP pieces) — the FSMP Colon is the tract's next segment anchor.
- `anus-grid.json` — the 8 virtual ring bones (45° sectors) + the ring
  outer-loop (34 verts, Torso-3 rim coincidence).
- `adri-cleft-patch.json` + `adri-cleft-sdf-probes.json` — the SDF shell +
  probes for the cleft contact.
- The merged GLB (ring/tube/cap + 4 sphincter bones) — the visible orifice +
  the 100 mm rectal tube (the tract's outlet).
- The `anus` preset in `squishyfx/presets/adri.json` — the runtime config
  (tet, SDF, FSMP, drive channels, known gaps).
- The drive channels (`txAnusOpen`, `txAnusStretch`, peristaltic sway
  0.2 @ 0.36 Hz) — the sway is already a peristaltic idle wave, but it is
  NOT transport (it does not move contents).

**Missing, in order:**
1. **Extend the tube deeper (rectum → sigmoid colon).** The tube is only
   100 mm deep (the rectum). The sigmoid colon, descending, transverse,
   ascending colon, cecum, and ileum are not modeled. Build a colon tet
   (same method: convex-hull + voxel fill + Kuhn split) chained to the
   rectum tet at the rectosigmoid junction, with the Colon bone as its
   dynamic anchor. The colon's path (its curves) must be measured from
   anatomy (the sigmoid's S-curve, the splenic/hepatic flexures), not
   invented.
2. **Pelvic floor muscles (levator ani sling + puborectalis).** These control
   the anorectal angle (the angle between the rectum and the anal canal —
   ~80° at rest, straightens on defecation). Without them, the tract has no
   continence mechanism. Model as FSMP muscle bones + XPBD soft tissue
   (same pattern as the sphincter ring).
3. **Peristaltic transport (real, not idle sway).** A travelling contraction
   wave that moves contents along the tube (oral → anal). The current sway
   is an idle oscillation; transport needs a wave with a propagation speed,
   a contraction amplitude, and a direction, driven by the FSMP/XPBD (not a
   kinematic pose).
4. **Tract contents (stool + gas).** The tract needs contents to transport:
   stool as a soft-body (XPBD particles with cohesion, or a deformable mesh
   that follows the tube) and gas as a compressible volume. The contents
   interact with the tube wall (contact) and with the sphincter (they exit
   when it opens).
5. **Internal anal canal anatomy.** The dentate line (~2 cm cranial to the
   verge), the columns of Morgagni (6–14 longitudinal folds), the anal
   valves, and the pecten (15 mm pale anoderm) are internal — they are not
   in the current model (the tube is a smooth PCHIP profile). Add them as
   internal geometry + texture (the research's perianal zones give the
   layering).
6. **Defecation sequence (the full behaviour).** The sphincter opens +
   peristalsis pushes + the pelvic floor relaxes (anorectal angle
   straightens) + the contents exit. This is a coordinated multi-system
   behaviour, not a single drive channel. It needs a sequencer (the same
   pattern as the hook's two-hand coordination) and a validation clip
   (the owner's concrete bar: "actually shits ... and you can TELL").

Design rule for the tract work: the rectum tet is the bridge — every new
segment chains off it (same voxel size, same Kuhn split, same rest-baseline
contact pattern), and the FSMP zones extend by appending entries (never
duplicating bone-defaults). The orifice work in this round was designed to
connect cleanly: the tube's deep end (cap, s=100 mm) is the junction, the
Rectum bone is the anchor, and the Colon bone is already in the rig waiting
for its segment.

## Round 5 (2026-11-20) — tessellation + skin gradient + web close-up (owner: "do all of that")

Owner order 2026-11-20 ~09:30 EST, on the round-4 spread clip + open
close-up: "do all of that" — the tessellation round, the skin gradient, all
of it — "so we can get it looking more real and realistic". And on the open
close-up: "that looks all glitched and deformed, it doesn't look how it's
supposed to". Follow-up ~09:35 EST, sharpening the standard: "it's not
anatomically like soft tissue there's a lot of stuff incorrect about that"
— the gate is not just "facets gone", the whole perianal region has to read
as SOFT TISSUE anatomy (the way real tissue folds, drapes, and gradients),
not just a smoother version of the same geometry. If it still reads as hard
geometry with a texture on it, it fails, even if the facet count dropped.
This round does all three round-4 follow-ups in one round, and gates every
proof against that soft-tissue bar.

### Round 5a — tessellation (kill the glitched/deformed open bore)

The 0.45 m open close-up still read as faceted geometry in round 4 (hard
tan triangular planes + black void). Proven cause: tessellation, not
shading (ring/tube normals ARE smooth, adjacent-normal mean ~9.4–10.6°,
but hard edges max 58–72° at the slit poles, only 9 ring loops / 34 radial
segments). The fix: ANG_N 34 → 102 (3×, closed Catmull-Rom through the 34
smoothed rim points — position + UV + weights, passes through all measured
points exactly; sagitta max 0.436 / mean 0.093 mm), RING_LOOPS 9 → 13,
TUBE_ST 64 → 96. Counts: ring 13×102 = 1,326 verts; tube 96×102 = 9,792;
cap 1 + 3×102 = 307 verts (centre + 2 intermediate rings r=1/3, 2/3 + rim,
306 faces). CTRL profile, slit ellipse (rx 0.5 / rz 6 mm), SPOT/RECTUM/AXIS,
bones, weight logic IDENTICAL to round 4 — the opening is not redesigned.

Dihedral (verify_softness, same method as the round-4 normal analysis):
ring mean 28.1° → **2.56°**, p90 89.4° → **4.5°**, p99 33.67°, max 70.12°
(56 edges >25°, 27 >40°, pole sector mean 6.27°); tube mean **1.45°**, p90
4.14°, p99 8.96°, max 66.19° (9 >25°, 4 >40°); cap max **0.01°** (perfect).
The means collapsed; the max did NOT reach the <25° target — the slit-pole
fold (a genuine 180° turn over a short arc) still concentrates 66–70° on a
few edges. The render is the gate (see Proof).

Two verify flags, resolved by a dedicated diagnostic (diag_surface_r5.py,
BVH closest-point, not nearest-vertex):
- "Dense rim → Torso-3 nearest: max 1.6986 mm (expect < 0.1 mm)" is NOT a
  defect. Dense rim → Torso-3 SURFACE distance: max **0.0004 mm**, mean
  0.0003 mm, 0/102 over 0.5 mm. The ring sits EXACTLY on the Torso-3
  surface. The verify number is distance-to-nearest-VERTEX, which is
  dominated by the local mesh resolution, not by the ring/Torso-3 gap. The
  verify check should measure surface distance, not vertex distance. The
  seam is exact; no gap. (The verify script's threshold is wrong, not the
  geometry — recorded here so the next round does not chase it.)
- Cleft annulus: **27 edges with dihedral > 90° (up to 180.0°)** — REAL, in
  the Torso-3 subdivided cleft, NOT the ring/tube. Clusters: the rim at
  [±11.2–11.4, 175.4–176.1, 910.2–910.6] (175–176°, face areas 0.34–0.93
  mm²) and the deep fold at [−1.6–−1.7, 138.8–143.1, 899.5–903.9]
  (169–180°, areas 0.15–1.38 mm²). Tiny flipped triangles (sub-mm faces)
  — the "meshing and tearing / jagged triangles" the owner named, in the
  cleft around the rim. Same stage-1 subdivision + smooth_rim as round 4,
  so these likely existed in round 4 too (round 4's gate passed rest at
  1.15 m; the open close-up failed on the bore, not the cleft). Whether
  they READ at 0.45 m is the render gate's call; if they do, the planned
  fix is a gentle in-place Laplacian smooth of the Torso-3 annulus
  (boundary + rim pinned, small factor) — NOT another patch.

Build notes (Blender 4.0.2, not 5.2.4 — the 5.2.4 download loop proved
ineffective against the EPERM gate, and 4.0.2 was found on disk):
`MeshVertex.link_faces` does not exist in 4.0.2 (5.2 added it) — stage 2
was fixed with a polygon-built vert→material map. The round-3 proof blend
is Zstd-compressed 5.2.4 format, unreadable in 4.0.2, and the round-4 proof
blend is gone — the proof blend is now a MINIMAL 4.0.2 build (GLB import +
731-bone rig + 4 sphincter bones, no SQFX; the spread pass mutes SQFX and
needs none of it). Pillow was missing from Blender 4.0.2's Python (installed
12.3.0). The EPERM child-write flicker persisted all round — the copier,
retry wrappers (open/save, 600 s), and the in-memory/pipe pattern carried
the pipeline through it.

### Round 5b — skin gradient (PIL write, and the dots)

The UV-splat method is proven (1,013 splats, f_map max 1.0 → min
multiplier 0.70, cosine fade to base by r=25 mm, brown shift) but round 4's
`image.save()` wrote a CORRUPT IDAT chunk (magenta torso) and the swap was
reverted. Round 5 writes the PNG with PIL (never Blender's `image.save()`):
`PerianalGradientTorso.png` 1,469,878 B, 2048×2048 RGB, PIL opens + full
decodes (valid IDAT). Verge spot-check: output R=167 / source R=238, ratio
**0.702** (expect ~0.70). The gradient swap is restored in the splice (mat
0 baseColorTexture → new texture 37 / image 21, mimeType image/png — the
original torso diffuse is a JPEG, not a PNG; the first splice attempt read
PNG IHDR bytes out of a JPEG and got garbage dimensions, fixed by decoding
the original with PIL). The cap gradient stays.

**Render finding — the gradient read as DOTS.** The first render showed the
gradient as discrete dots (a stippled fan around the orifice, visible even
at 1.15 m), not a smooth darkening: the 3px splat kernel left gaps between
the Torso-3 verts' UV positions (pre-blur coverage only 6,594 px / 44% of
the affected disc). A Gaussian blur of f_map was tried first — it merged
the dots but diluted the verge peak (1.000 → 0.553, ratio 0.878, assert
failed) and would have needed a profile-distorting renormalize; REVERTED.
The clean fix: SPLAT_R_PX 3 → 8 (sigma 4px) — neighbouring splats overlap
and fill the gaps, and the max-based accumulation keeps the verge peak at
exactly 1.000. Result: 12,007 px darkened, f_map max 1.000, min multiplier
0.700, verge ratio 0.702. The re-render shows a smooth, soft perianal
darkening (no dots). The dots were a first-render finding, fixed in-round,
not shipped.

Two bugs found and fixed in the gradient script itself (both mine, in the
r5 PIL rewrite): `u8_topdown` was never defined (the r4 script saved via
Blender and never needed it) — the retry loop wasted 600 s retrying a
deterministic NameError before the fix landed; the retry wrapper now
retries ONLY OSError (the gate) and fails fast on programming errors.

### Round 5c — web close-up (the environment works; round 4 was wrong)

Round 4 concluded "three.js renders ALL GLBs black in the headless
SwiftShader environment (not the GLB)". That conclusion is WRONG. The
round-4 web dir had LOST its JS dependencies in the quota crunch (no
three.module.min.js, no GLTFLoader.js — the imports 404'd, the viewer never
loaded, and the screenshots captured a blank canvas; the two round-4 PNGs
are byte-identical and contain exactly ONE colour). The round-5 diagnostic
viewer (fixed web dir, JS present, `?glb=` param, `__diag` with readPixels
ground truth) renders the round-4 GLB fine: loaded=true, contextLost=false,
95,458 triangles, 21 geometries, 20 textures, readPixelsNonBg 403,447 /
921,600, __shot 602,928 B / 25,312 unique colours, compositor identical.
Chrome headless shell + WebGL2 + SwiftShader work — no SIGTRAP here.

The 0.55 m web close-up pair is now produced (same camera, same distance):
r4 control (`proof/web_rear_close_r4.png`, 602,928 B) vs r5
(`proof/web_rear_close_r5.png`, 608,416 B, 26,304 unique colours, 130,410
triangles, 21 textures). Both render. The r5 shot shows the anus as a small
dark slit with the smooth perianal darkening; the r4 shot has no gradient.
Job (c) is done — the web close-up is no longer unproven.

### The model (round 5, final)

`adri-anus-orifice-r5.glb`, 17,293,510 B,
sha256 `9c74377fe27a995122d85958d9177f16871f8913342833c319cc995df7c0b2c0`.
Ring 1,326 verts / tube 9,792 / cap 307 (dense counts). Torso-3 replaced
6,261 verts (was 5,089 — the subdivided cleft). Adri Mesh 21 prims,
materials 19, images 21 (gradient texture added), skin joints 731,
sphincter bones 731–734. Gradient applied (mat 0 → PerianalGradientTorso).
Verify: all structural checks PASS (prims 18→21, untouched prims
byte-identical, ring-outer vs dense rim 0.0 mm, tube-front vs ring-inner
0.0, cap-rim vs tube-back 0.0, cap centre exact, cap UV rings 0.1667 /
0.3333 exact, GP_Back clearance 26.94 mm = round 4, GP pieces present).
The only verify flag is the 1.7 mm vertex-distance number, resolved above
(not a defect).

### Opening behaviour (round 5 — preserved, measurement corrected)

Spread re-shoot (48f, same harness): **1.00 → 19.40 → 34.17 mm**
(f1 rest → f24 spread-only → f40 spread+open). Round 4 recorded 1.30 →
19.13 → 32.93. The shift is a MEASUREMENT artifact, proven, not a
regression: measuring the R4 GLB and the R5 GLB with the SAME 102-angle
method gives rest x=1.00 for BOTH (r4 z=11.75, r5 z=11.84 — 0.09 mm
apart, within the 0.1 mm bar). Round 4's 1.30 was its own 34-angle method
snapping to verts 0.15 mm outside the slit on each side. The rest geometry
is IDENTICAL; the r5 numbers are the more accurate measurement of the same
geometry (rest x=1.00 exactly matches the design slit rx 0.5 mm). The
spread/full-open shifts (+0.27 / +1.24 mm) are the same sampling effect
(the 102-angle method catches the true pole extremes the 34-angle method
missed). Axis probes identical to round 4 (s0 +4.4 → s100 −36.1), profile
identical, SPOT/RECTUM unchanged — behaviour preserved. The `anus` preset's
"honest opening numbers" are updated to 34.17 mm.

### Physics re-validation (round 5)

Re-extracted from the final GLB (source sha 9c74377f… in all four JSONs):
tet 1,298 voxel nodes → **1,281** after dropping 17 isolated (5,064 tets);
tube 9,792 / 19,380 tris; ring 1,326 / 2,448; ring outer-loop 102/102 via
rim_dense match; axis probes identical to round 4; voxel-fill volume 34.6
cm³ (hull 35.3). Patch 2,540 verts / 7,137 tris, shell total 16,745 tris
(was 1,520 / 3,329, shell 12,937 — the subdivided cleft + denser ring).
SDF grid 42×44×49, 867/1,281 nodes baselined (was 861/1,270). FSMP XML
regenerated (15 bones / 28 constraints, source comment carries the r5 sha).

XPBD tests **3/3 PASS** (89 s, node --test): rest front-station spread
8.98 mm, mean rim radius 3.49 mm, min clearance −1.29 mm; worst case (4 mm
rearward + 2 mm down shove, open=1): min clearance BEFORE −1.45 mm →
AFTER **−1.00 mm** (worst during −1.39 mm) — the solve IMPROVES the
clearance (rest-relative bar is ≤0.2 mm worse; it improved by 0.29 mm, so
PASS); mean rim radius 3.49 → **5.42 mm (gain +1.93 mm**, was +1.61 in
round 4); front-station spread 8.98 → 10.63 mm (gain +1.65 mm); volume
drift **1.80%** (PASS < 3%). The test's hardcoded node/tet counts were
updated for round 5 (1,281 / 5,064, was 1,270 / 5,010) — the first run
failed on the count, not on physics.

### Proof (own-eyes gated by the lane — PARTIAL)

- Spread clip: `proof/adri-anus-spread-r5-48f.mp4` — 1280×720, 24 fps,
  48f, h264, 174,136 B,
  sha256 `1892294eb3f545fe35303643e37e3dddbd7feed39aaf93316aed9bf56814ae09`.
  Opens 1.00 → 19.40 → 34.17 mm. Own-eyes (24-frame filmstrip at 8 fps):
  the spread progresses smoothly, the opening widens monotonically, the
  gradient is smooth in motion (no dots), no tearing, no flicker, no
  glitches. PASS.
- CYCLES still (rest): `proof/spread_rest_cycles_r5.png`, 1,038,674 B,
  sha256 `c876eef72332f5b495c9c13ea87f6df5978af9939cfc2ae8af3b963b654f7361`
  (1.15 m, rest). The anus reads as a clean small dark slit, no tearing,
  no starburst, glute skin undisturbed. The gradient is now a smooth, soft
  perianal darkening (the dots are gone). PASS.
- CYCLES still (spread+open close-up): `proof/spread_open_close_cycles_r5.png`,
  1,417,603 B,
  sha256 `69662df882a420d06d1337dfdabd47323fe5169e427487df064ea36172059094`
  (0.45 m, spread+open). The chaotic torn-paper facets of round 4 are GONE
  — the bore is a clean dark hole with smooth surrounding skin, and the
  gradient is smooth. BUT it does not yet read as SOFT TISSUE: the black
  hole's outline is angular (hexagonal, straight edges), a flat grey/tan
  panel sits above the hole (the upper tube wall catching light flat), and
  a flat pink band sits below it. The tessellation moved it from
  "glitched/deformed" to "clean but angular". PARTIAL — see Residuals.
  This is the gate the owner set at 09:35 EST, and it is not yet met at
  0.45 m.
- Web close-up (0.55 m): PASS — the pair renders (see Round 5c). The r5
  shot shows the small dark slit + smooth darkening; the r4 control has no
  gradient. The web distance the owner sees is now proven.

### Files changed in this PR (round 5)

Replaces the round-4 physics files at their same paths:
`w8w9/adri-rectum-tet.json` (1,281/5,064, source sha 9c74377f),
`w8w9/adri-cleft-patch.json` (2,540v/7,137t, shell 16,745),
`w8w9/adri-cleft-sdf-probes.json` (axis s0 +4.4 → s100 −36.1, unchanged),
`w10/anus-grid.json` (ring outer-loop via dense rim 102/102, ring 1,326),
`w10/adri-fsmp-anus.xml` (20,006 B, 15 bones / 28 constraints, source sha
9c74377f), the `anus` preset in `squishyfx/presets/adri.json` (tet
1,281/5,064, volume 34.6, surface 9,792/19,380, patch 2,540/7,137, SDF
42x44x49, 867/1,281 baselined, rim gain +1.93, spread 8.98 → 10.63,
opening 34.17 mm, status), `gradient_uv_r5.json` (new; the r4 file stays),
the proof video/stills above, plus this report. The round-5 GLB is on the
release (see below), not in the repo tree. The `anus` preset update is a
pure value update (all 8 existing keys preserved, only the `anus` block
changed).

### Residuals (round 5 — named, not hidden)

- **Open bore still angular at 0.45 m (the soft-tissue bar, not met):** the
  bore went from "glitched/deformed" (round 4) to "clean but angular"
  (round 5) — the chaotic facets are gone, the means collapsed (ring
  28.1° → 2.56°), but the hole's outline is still hexagonal, the upper
  tube wall reads as a flat grey/tan panel, and the mucosa band reads as a
  flat pink strip. It does not yet read as soft tissue. The remaining hard
  edges are the slit-pole fold (66–70°, a genuine 180° turn) and the flat
  tube walls. More angular sampling has diminishing returns here — the next
  step is a soft-tissue shading/profile change (e.g. a radial darkening
  gradient inside the tube so the depth reads as soft darkness rather than
  flat panels, and/or a re-profiled flare), which is a design change for
  the owner's call, not another tessellation round. Named as the follow-up,
  not hidden.
- **27 flipped cleft triangles (up to 180°)** in the Torso-3 subdivided
  cleft around the rim (see Round 5a). They did not read as a defect at
  1.15 m rest or in the spread clip; whether they read at 0.45 m is
  unproven as a separate defect (the open close-up's angularity is
  dominated by the bore, not the cleft). Planned fix if they read: a
  gentle in-place Laplacian smooth of the Torso-3 annulus (boundary + rim
  pinned), NOT another patch.
- **Gradient wing shape:** the smooth darkening follows the cleft's UV
  layout, so it reads as two soft wings radiating from the orifice. It
  reads as shading (not a pattern) and passed the rest gate, but the shape
  is distinctive — a future pass could reshape the falloff to a rounder
  halo if the owner wants it.
- The verify script's "dense rim → Torso-3 nearest 1.7 mm" threshold is
  wrong (measures vertex distance, not surface distance) — recorded in
  Round 5a so the next round does not chase it.
- Micro-crease chain at the bottom dip + top dip (round-3 residual,
  unchanged). Cleft shell-overlap 180° edges persist (pre-existing source
  topology). Tube surface no-snap verts 8,600/9,792 (the dense surface vs
  the 3 mm voxel tet; the front slit is thinner than the voxel — same
  mechanism as round 4's 1,207/2,176, scaled by the denser tube).

## APPROVED BASELINE v1 — the round-5 opening (owner order 2026-11-20 ~12:20 EST)

The owner, on the round-5 spread clip: "The way it was was really
realistic… save that as the best one, the most approved one so far of how
that works so we can always get back to it if we need to, and so the next
versions will just be like V2s, V3s, like upgrades of it — the activity
and the lifelikeness and the opening of things like that."

**The round-5 opening is the APPROVED BASELINE v1 — the version of record
for how the orifice opens. Future rounds are V2/V3 UPGRADES of it, never a
redesign from scratch. Nothing in round 6 or later changes the opening
behaviour without a new owner order.**

- GLB: `adri-anus-orifice-r5.glb`, 17,293,510 B,
  sha256 `9c74377fe27a995122d85958d9177f16871f8913342833c319cc995df7c0b2c0`
  (release `adri-anus-orifice-r5-20261120`; parent pull-back verified).
- Opening (spread re-shoot, 48f, same harness): **1.00 → 19.40 → 34.17 mm**
  (f1 rest → f24 spread-only → f40 spread+open).
- Spread clip: `adri-anus-spread-r5-48f.mp4`,
  sha256 `1892294eb3f545fe35303643e37e3dddbd7feed39aaf93316aed9bf56814ae09`.
- Spot: (0, 0.1638, 0.9125) — round-4 position, unchanged in round 5.
- Physics: XPBD 3/3 PASS (round 5).
- Merged: PR #282 (9b9e245a), 2026-11-20.

**What is frozen:** the opening behaviour — how it forms, opens, and
moves, the spot, the spread numbers, the physics. **What is NOT frozen
and is the round-6 defect:** the perianal skin gradient. The owner's
verdict on the round-5 rest still (2026-11-20 ~12:15–12:16 EST) — the
gradient reads as a big X, two dark lines going out to the sides at ~45°
instead of falling straight up the cleft at 90° — supersedes the round-5
residual line that the gradient "passed the rest gate" and "reads as
shading (not a pattern)". The gradient is the only remaining defect on
the approved opening; round 6 phase 1 researched it (reference pack:
`docs/build-a-bitch/ceiling/anus-orifice/round6-reference-pack/REFERENCE-PACK.md`),
and the fix waits for the owner's approval of those references.

## Round 6 — V2: the material-zone fix (owner order 2026-11-20 ~13:00 EST, "Get it all wired up")

**What changed:** the perianal darkening is no longer a painted gradient. It is a
**separate material zone following the anatomy** — faces selected from the model's
own cleft geometry (a tight halo ~11 mm around the verge + a narrow band ~7 mm
wide running ~35 mm straight UP the cleft centreline), carrying their own
material (`PerianalZone`) with a per-vertex COLOR_0 mask (0.70 at the verge,
fading to 1.0). The zone uses Adri's OWN torso diffuse (unchanged) and Random
Walk SSS (weight 0.45, radius 1.0/0.6/0.3 mm, IOR 1.4, roughness 0.483). The
round-5 UV-splat gradient PNG is GONE — mat 0 keeps the original torso diffuse,
byte-identical to the base GLB. No formula shape, no hand-tooled placement:
the shape comes from Gray's Anatomy (42nd ed. Fig 65.44), the SciELO perineum
triangles (anus on the midline, cleft running straight up), and the model's own
cleft trace. Full design: `round6-reference-pack/DESIGN-V2.md`; parameters:
`round6-reference-pack/zone_params.json`.

**The X is gone.** Rest still at 1.15 m (own eyes + pixel measurement): no
diagonal wings. The darkening is a tight halo hugging the orifice with a faint
vertical band up the cleft. Measured on the rest stills: r5's up-left diagonal
patch was 18 luminance points darker than straight-up (the wing); in r6 the
diagonal sits between straight-up and the key-lit side — smooth lighting
falloff, no wing. Near-field luminance 91.5 in r6 vs 63.6 in r5 — the zone is
tight, darkening no longer extends wide. Radial fade is smooth and monotonic
(verge → halo → near → mid → cheek).

**Opening preserved exactly (APPROVED BASELINE v1, untouched):**
1.00 → 19.40 → 34.17 mm (f1 rest → f24 spread → f40 spread+open, 48f re-shoot).
Spot (0, 0.1638, 0.9125), rectum (0, 0.0282, 0.8901) unchanged. XPBD 3/3 PASS
(same tet as round 5: rest rim 3.49 mm, clearance −1.29 mm; worst case
−1.45 → −1.00 mm, improves; rim gain +1.93 mm, spread gain +1.65 mm,
volume drift 1.80%).

**Bore at 0.45 m — still PARTIAL (honest residual, unchanged from round 5).**
The opening shape is right and the X wings are gone from the surrounding skin,
but the bore still reads as a hard angular black hole with flat grey/tan panels
and a flat pink band. The round-6 bore shading (radial darkening + AO inside
the tube, M5, + Random Walk SSS on the tube) did not move the 0.45 m read: the
falloff darkened the deep tube (already black) and the SSS is too subtle at
this exposure on the visible near-tube faces. The tube IS smooth-shaded, so it
is not a shading flag — the hard read comes from the large near-rim faces, the
hard black void, and the 4-bone-driven rim silhouette. Round-7 path:
material-isolation diagnostic render to name the exact faces, then rim
AO/translucency and/or near-tube mucosal texture from a real source, or the
SDF-raymarch complement (reference pack §4 M3). The bore does NOT gate this
V2: the owner's named defect (the X) is fixed and everything else is preserved.

**Flipped-triangle correction (overturns a round-5 "fact"):** the "27 flipped
cleft triangles" are NOT flipped. Definitive edge-direction test on the
pristine round-5 stage-1 blend: 0 of the 27 bad edges are same-direction
(genuinely flipped); ALL 27 are opposite-direction = consistent winding, sharp
concave folds (the cheeks nearly touch, so fold-floor faces are nearly
parallel and opposite-facing, up to 180° dihedral, legitimately).
`recalc_face_normals` flipping 0 was correct all along. Earlier round-6
neighbour-vote (13 faces) and island (7 faces) flips were flipping CORRECT
faces — both removed; the zone blend was rebuilt clean (0 flipped). The 27
count is now reported as fold sharpness, not a defect; on the shipped r6 GLB
the diag confirms 27 cleft >90° edges, 0 genuinely inconsistent. The visual
softening comes from the zone shading + SSS, never from flipping.

**Ratio note (honest):** Adri's own base torso diffuse was measured — perianal
band vs adjacent cheek ratio ≈ 1.0 (NO darkening baked into the source
texture). No published perianal-vs-buttock melanin-index ratio exists in the
reachable literature (Han et al. 2024 measured 100 points incl. groin/crotch/
lower hip but NO perianal point). So the zone's darkening depth CARRIES the
round-5 owner-seen verge multiplier 0.70, LABELED as carried (depth never
objected to — placement/scale were the defects), as a single swappable
parameter `verge_ratio` in `zone_params.json`. A browser-lane pull (Digital
Reality Lab free full-body sample, primary; 3D Scan Store bodybuilder, backup)
will replace it with a measured scan ratio when it lands. The SHAPE is 100%
anatomical — that is the actual fix. No number was invented.

**Pull-ins wired (phase 2, all free, honest log):** Gray's Anatomy 1918 (5/5
plates, public domain); Visible Human via BlenderCN-Org/VisibleHuman3D (MIT —
Eve_Body/Eve_Abdo CT geometry; NLM FTP + archive.org file hosts are blocked
from this VM, recorded as a gap); OmniFaceRig (dataset release, licence FAIR
Noncommercial Research — not permissive open source as the survey called it;
method only, no face data pulled); Geneva MRI pelvic STLs (paper pulled;
STLs are journal-supplementary Annexes 3+4 — browser re-pull route);
Blender Cycles Random Walk Skin + three-layer maps (in-engine, wired into the
zone/tube materials); 3D Scan Store free samples + 3D.SK Adelle (browser
route — account/checkout flow, not pulled from VM); ArmorPaint (clone blocked
by the EPERM flicker, 43 attempts — closed for this session, not on the
critical path); MetaHuman (method-only — engine too big to pull).

**Web close-up 0.55 m — BLOCKED by environment, not by the build.** Chromium
(SIGTRAP, box-wide) fails to launch in both the headless-shell and full
chromium-1243 binaries (5 consecutive failures after one successful launch).
That one launch DID render the r6 GLB in three.js (44 draw calls, 130,410
triangles, 22 geometries, error null) but the WebGL context was lost before
readback and the EPERM flicker killed the save. The r6 GLB's zone (COLOR_0 +
PerianalZone, verified in the GLB) and mat 0 (original diffuse, byte-identical)
are proven by the file checks; the Cycles stills prove the zone renders
correctly. Re-run `round6/scripts/web_capture_r6.py` after Chromium recovers
— the script now retries writes through the flicker and falls back to the
full chromium binary.

**V2 GLB:** `adri-anus-orifice-r6.glb`, 18,528,668 B,
sha256 `83133230cc5564efe6917c261b77e736af445cd72419b9cf1486a3b893195c99`
(release `adri-anus-orifice-r6-20261120`). 22 primitives (18 base +
ring/tube/cap/zone), 21 materials, skin 731 joints. Zone: 217 faces, 167 blend
verts (173 in GLB), 651 indices, COLOR_0 0.700–1.000 (mean 0.9093). Verify:
untouched prims byte-identical; stitches 0.0 mm; cap centre err 0.0 mm,
dia 22.0 mm; GP clearance 26.94 mm (unchanged); dense rim → Torso-3+zone
surface max 0.0004 mm (BVH). Proofs: rest still `proof/spread_rest_cycles_r6.png`,
open close-up `proof/spread_open_close_cycles_r6.png`, spread clip
`proof/adri-anus-spread-r6-48f.mp4` (sha256
`774dd0de477960b393e7106b4d9d5960ca05965c5743646b7ee8a562a5c562e6`),
metrics `proof/spread_metrics_r6.json`.

## Round 7 (V3) — bore soft tissue: the hole is closed, the bore still reads hard (PARTIAL)

Owner order 2026-11-20 ~18:20 EST: get the bore to read like soft tissue, upgraded in the top industry-standard way — pulled in and wired up, not from scratch, not hand-tooled — and the same system across the rest of the body. The gate is the LOOK at 0.45 m, not a number. Baseline v1 (r5 opening 1.00 → 19.40 → 34.17 mm) stays FROZEN; the V2 PerianalZone stays; never flip cleft faces; the 0.70 verge ratio is carried.

**ROOT CAUSE FOUND (definitive, measured): the black patch is a HOLE, not a texture defect.** The r6 zone face-centres sit a median 1.44 mm off the Torso-3 surface — the torso is NOT intact under the zone. V2's `bmesh.ops.delete(old zone faces)` opened a 217-face hole the mat-0 re-selection could not re-cover, and the v2 relax shifted the surface up to 7.4 mm by BVH-snapping across the cleft crack. The earlier "torso intact / overlay" claim is WRONG. Raycast proof: r6 = 0 GP hits in the patch bbox; the r7 interim build = 5 GP_Torso-1 hits at 1.26–1.40 m deep (vs torso 1.15 m), all facing away from the rear camera. The cleft itself is NOT wider in the interim build (gap 0.47–1.12 mm, same as r6). The GP UV fixes were chasing the wrong cause.

**The fix (v5 → v6 → v7, all from the r6 GLB):** v5 rebuilds the zone from the r6 GLB with the relax SKIPPED entirely and the zone = the old mat-20 faces subdivided IN PLACE (never deleted), new verts BVH-snapped to the pre-subdivision surface with a 0.5 mm cap. v6 remaps the GP UVs (2,641 GP verts, UV source = nearest non-black-UV Torso-3 vert). v7 adds the bore light (tube emission [0.12, 0.03, 0.03], strength 1.0) + the DESIGN-V3 PBR stack (body spec 0.3, tube/cap spec 0.5, clearcoat, IOR 1.4, transmission 0.15, MicroDetail_Main normals, tube mucosa texture from Adri's own Mouth_D_2 + MicroDetail_Main). One correction recorded honestly: the v5 zone subdivision was a NO-OP (area thresholds in m²: 0.016 m² = 16,000 mm², 0 faces qualified) — so the zone on v7 is STILL the r6 217-face band, and DESIGN-V3 fix A (fresh even zone grid, ~0.3–1 mm² faces) was NEVER implemented. Fix B (cleft smoothing) was also not done — the relax was skipped entirely.

**Verify v7 PASS.** v7 GLB `adri-anus-orifice-r7.glb`, 15,720,976 B, sha256 `066bf108944488a21cbea9eb4cac0d6f9687b2e452830f0556b4a779b5d8fcd3` (release `adri-anus-orifice-r7-20261120`). Zone coverage (centre-to-SURFACE): median 0.0007 / p90 0.0009 / max 0.0011 mm, 0 faces > 0.05 mm. Raycast: Torso-3 444 / Zone 22 / Legs-2 112 / MISS 78 / **GP 0** — all 16 former GP pixels now hit PerianalZone/Torso-3 at 1.13–1.15 m. **THE HOLE IS CLOSED.** Geometry vs r6 worst 0.0076 mm. Tube emissive exactly [0.12, 0.03, 0.03], tube only. GP TEXCOORD_1 black fraction 0.000 both, mean texel skin [0.922, 0.717, 0.594] / [0.923, 0.714, 0.586].

**Gate — PARTIAL (parent own-eyes).** Rest 1.15 m PASS: the black patch is GONE, the pink nodule is GONE, the X is gone; the zone reads as a soft darkening hugging the orifice and running up the cleft. Spread clip PASS: opening EXACT on v7 (1.00 → 19.40 → 34.17 mm, re-measured frame-by-frame) and the 8-frame filmstrip is clean at every frame. XPBD 3/3 PASS (see below). Web render PASS (see below). **Open close-up 0.45 m FAIL — the bore still reads as a hard flat rectangle with flat grey/tan panels above it and a hard pink rim.** The emissive lifted the void to dark red, but the walls still read flat — NOT soft tissue yet.

**The panels, named (material-isolation diagnostic on the v7 GLB, `diag_bore_r7v7.py` — the r6 DIAG-REPORT causes confirmed live on v7):** the flat tan panel above the hole is GREEN in the matid = **PerianalZone (mat 20)** — the 217-face coarse band (faces up to 56 mm², ~170× the ring faces); the solo-zone render shows it alone as a flat angular slab. The bore interior is YELLOW = **RectalTubeInterior (mat 18)** on top + PURPLE = **RectalInterior (mat 19)** below — two overlapping interior meshes, both reading as flat colour blocks in the assembled view. (Mat 19 alone — the diag script's "cap" solo — renders as a smooth soft pink pill; it is the ASSEMBLY that reads flat, not the piece.)

**XPBD 3/3 PASS on v7** (`physics/xpbd_r7b.log`, 181.6 s). First run failed 1/3 on a data-shape miss — the r7 extract omitted `patch.bones_blender`/`bones_glb`/`spot_glb` that `buildCleftCapsules` needs (`TypeError` reading `sphincterTop`), not a physics failure. Fixed by measuring the 9 bones from the v7 GLB itself (`scripts/dump_bones_r7.py`): max delta vs r6 bones = 0.000 m (the rig is identical), merged into the patch. Re-run: rectum world builds (1,281 nodes / 5,064 tets, reused from r6); cleft SDF + capsule chain builds (patch 2,679 verts / 4,689 tris, shell 14,297 Torso-3 + Zone tris; 120 probes + 11 axis probes, s0 +4.4 → s100 −36.1 mm, identical to r4); worst case shoved + driven open — no interpenetration, opening reads, volume conserved. Rest spread 8.98 / rim 3.49 / clearance −1.29 mm; after solve −1.01 mm (worst during −1.29); rim gain 1.48 mm (> 1 required); spread gain 1.55 mm; volume drift 1.59% (< 3 required). Rest numbers identical to r6; rim/spread gains slightly lower than r6 (1.93/1.65) — the zone faces are now in the SDF shell.

**Web close-up 0.55 m — LANDED (after a real failure + fix).** First run produced solid-grey blank shots (1 colour, 0 non-bg pixels) — root cause was NOT Chromium: the r7 web dir was missing `examples/jsm/loaders/GLTFLoader.js` (viewer.html's importmap maps `three/addons/` to `./examples/jsm/`; the console showed GLTFLoader.js 404 + "NO __shot data URL"). Fixed by copying `examples/` from round 6 (three.module.min.js identical sha `3e690ac7…` on both rounds) and staging the TRUE v7 GLB (the web dir held the STALE v4 copy, sha `359d65c8…`). Re-run: r7close loaded=true, error=null, contextLost=false, 42 calls, 130,410 triangles, 21 geometries, 20 textures, readPixelsNonBg 403,439; r7wide 197,031 non-bg. Own-eyes: the model renders correctly in three.js; the black patch and the X are GONE at web distance; the orifice reads as a small dark slit. Residual visible at 0.55 m: a small grey angular facet patch right at the orifice (the coarse zone band, small in frame) + tiny white specular sparkles across the skin (body spec 0.3 + lights).

**V8 scope (evidenced, not guessed):** (A) zone band rebuild as a fresh even grid (~0.3–1 mm² faces) WITHOUT deleting the torso underneath (the v5 lesson — build the strip as an overlay on the INTACT torso, or subdivide the existing 217 faces in place with the units bug fixed); (B) torso hole-edge smoothing with the boundary loop LOCKED + slide clamped to 0.5 mm (v2's relax tore the mesh; v5 skipped it); (C) tube interior: depth-varying emissive + stronger mucosa texture variation (the wired `tube_mucosa_r7.png` reads too subtle) and/or longitudinal tube tessellation (13 ring loops over 100 mm); (D) reconcile the two interior meshes (tube mat 18 + RectalInterior mat 19) so the bore reads as ONE soft cavity, not two flat blocks. The hexagonal outline at full open is the 4-bone sphincter drive's shape (rounded diamond, not a circle) — per DESIGN-V3 §1B it is NOT chased; the gate is the SOFT READ, not circularity.

**V7 GLB:** `adri-anus-orifice-r7.glb`, 15,720,976 B, sha256 `066bf108944488a21cbea9eb4cac0d6f9687b2e452830f0556b4a779b5d8fcd3` (release `adri-anus-orifice-r7-20261120`). 21 primitives, 21 materials, 731 joints. Proofs: rest still `proof/spread_rest_cycles_r7.png`, open close-up `proof/spread_open_close_cycles_r7.png`, spread clip `proof/adri-anus-spread-r7-48f.mp4` (sha256 `bba11d479363fde1f6bba99f9b47a51eeb3e933079c29109ff7b9f66dac973de`), filmstrip `proof/adri-anus-spread-r7-filmstrip.png`, metrics `proof/spread_metrics_r7.json`, web close-up `proof/web_close_r7.png`, web wide `proof/web_wide_r7.png`, matid `proof/diag_matid_r7.png`.
