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
