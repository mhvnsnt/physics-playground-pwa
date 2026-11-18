# Adri Anus Orifice — MERGE Report (onto GP-RESTORED base + dark tube cap)

**Date:** 2026-11-18 ~00:25–00:35 EST · **Lane:** organ-id workdir `~/workspace/_adri-organ-id-20261117/merge/`
**Base:** `adri-gp-restored.glb` from release `adri-gp-restored-20261117` (PR #253),
sha256 `e62185a34fb58de55e910ab2c838faf29ca1786e3926334bba9a8523487fe0f3`, 14,509,496 B
(parent-verified; re-verified here before touching it). Working copy:
`merge/adri-gp-restored-base.glb` (same sha). The downloaded file was never modified.
**Spot:** approved AS-IS — Blender `(0, 0.1676, 0.9261)` = GLB `(0, 0.9261, −0.1676)`.
**Spec:** `mouth-study/MOUTH-ARCHITECTURE.md` §4 + `build/BUILD-REPORT.md` (the build
this merge re-runs). Blender 5.2.4 headless under `xvfb-run`. Disk 67% throughout.
**Output:** `adri-anus-orifice-merged.glb`, 15,076,944 B,
sha256 `ab18fecf6b9c9477e277bfe853b1e75cf022243cc6c4d196cc54319f257ae2a7`.

## What this merge is

The build lane's splice (`build/`, on the GP-removed base) re-run against the
GP-RESTORED base, plus one addition: a dark interior occluder cap closing the
tube at its back (s = 100 mm), killing the build's residual #1 (bright see-through
slot). No physics, no proof video, no PR — the parent does those.

## Deliverables (in `merge/`)

| File | Size | sha256 |
|---|---|---|
| `adri-anus-orifice-merged.glb` | 15,076,944 B | `ab18fecf6b9c9477e277bfe853b1e75cf022243cc6c4d196cc54319f257ae2a7` |
| `test_render_merge_rest_close.png` (rest) | 1,343,704 B | `2cad327c6b55ff8b8a203b3e21afa0b292faefc4405ee32de063f334c320ec72` |
| `test_render_merge_proof_close.png` (10 mm spread) | 1,366,901 B | `fcee4cbf34d327d3fa5bfb25a465d995bc631602bacde52d56d77a514b637c6a` |
| `test_render_merge_proof_open.png` (open pose) | 1,367,758 B | `e06f8f023854194cd1e726ccd008de66c5adc5db5f619e14b589afc011e989ea` |
| `test_render_merge_front_crotch.png` (front, GP-1 as skin) | 1,261,497 B | `952d22be181f605f1b121e8dce714b18885f64870d0cf16edb6a2ed5a1a39579` |

## Measured results — vs the build report

| Measurement | Build report (GP-removed base) | This merge (GP-restored base) |
|---|---|---|
| UV remap black verts | 16 → 0 black | 16 → 0 black (identical) |
| Faces cut (Torso-3) | 893 | 893 (centroid y 0.131–0.176, all cleft) |
| Rim | 34 verts, radii 7.65 / 9.85 / 10.42 mm, max gap 14.6° | **identical: 34 verts, 7.65 / 9.85 / 10.42 mm, max gap 14.6°** |
| Cut arcs | 66 + 65 verts | 66 + 65 verts |
| Chord-moved unselected arc verts | 97, max 4.88 mm | 97, max 4.88 mm |
| Ring | 170v / 136 quads (272 tris) | 170v / 136 quads |
| Tube | 544v / 510 quads (1,020 tris), 100 mm deep, 22 mm back | 544v / 510 quads, identical |
| Stitches | ring-outer 0.000, tube-front 0.000 mm | ring-outer 0.000, tube-front 0.000 mm |
| Rim → new Torso-3 nearest | max 0.0007 mm | max 0.0007 mm |
| Sphincter bones | 4, heads as reported | 4, heads identical (Top (0, 0.16597, 0.93597), Bottom (0, 0.16923, 0.91623), Left (−0.01, 0.1676, 0.9261), Right (0.01, 0.1676, 0.9261)) |
| Skin joints | 727 → 731 | 727 → 731 (nodes 731–734, children of DEF-spine) |
| Torso-3 verts | 5,089 → 6,180 | 5,089 → 6,180 |
| Adri Mesh total verts | 22,016 | 22,016 + 2,641 GP verts = 24,657 (splice-level; Blender import count in render log) |
| Untouched primitives byte-identical | 15/15 | **17/17** (all non-Torso-3 prims incl. both GP prims) |
| UV remap present in final Torso-3 | 16/16 | 16/16 |

The splice is base-agnostic as the build report claimed: every orifice measurement
reproduced exactly on the restored base.

## GP_Back clearance — PARENT'S CORRECTION VERIFIED IN THE MERGED GLB

The build child's residual #1 (restored GP_Back would cover the orifice) is wrong,
as the parent measured. Re-measured here in the MERGED GLB by closest point on
any of GP_Back's 569 triangles:

- **Spot → GP_Back surface minimum distance: 29.65 mm** (parent measured 29.7 mm;
  0.05 mm = rounding). Closest triangle: tri 3.
- **Nearest GP_Back vertex: 29.65 mm. Zero GP verts within 15 mm of the spot.**
- Rim radius ~10 mm → the orifice clears the GP patch by ~19.7 mm.
- **NO GP piece was cut, moved, or touched.** GP_Torso-1 (prim 16, 2,267 verts)
  and GP_Torso_Back-1 (prim 17, 374 verts) are byte-identical to the restored base.
  The orifice hole is cut in Torso-3 only, as in the build.

## The cap (NEW in this merge)

Fixes the build's residual #1 (bright see-through slot through the open tube).
A disc closing the tube interior at its back, so the tube remains a canal and
the cap reads as the dark rectal interior:

- **Geometry:** 35 verts (34 rim + 1 centre), 34 fan tris. Centre Blender
  `(0, 0.0689, 0.9098)` m = SPOT + AXIS × 100 mm (GLB `(0, 0.909814, −0.068935)`).
  Diameter **22.0 mm** (rx = rz = 11 mm, matching the tube back cross-section).
  Normal faces −AXIS (toward the opening); material is doubleSided regardless.
- **Stitch:** cap rim vs tube back ring **0.000 mm** (34/34); cap centre vs
  tube-back centre 0.000 mm.
- **Material:** Mouth-2.002 (same as the tube).
- **UVs:** all verts `(0.7344, 0.8906)` Blender = glTF `(0.7344, 0.1094)` —
  the darkest 64×64 block of `Mouth_D_2` (PNG x 1472–1536, y 192–256 from top;
  block mean RGB ~98; darkest single texel in the texture is RGB (77, 51, 40)).
  Dark reddish-brown, reads as interior shadow, not a bright slot.
- **Weights:** Rectum 1.0 (like the tube back).
- **Shading note:** the cap is smooth-shaded in the export. The first splice
  (sha `135ed5a9…`, superseded, never released) used flat shading and the
  exporter split the cap to 47 verts; all 34 fan tris are coplanar so smooth
  normals are identical to flat normals, and the re-export holds 35 verts.
- **Render behaviour:** the cap is included in the coherent-spread point set,
  so it moves with the nearest rim vert in the spread renders (it does not shear
  away from the tube).

## Verification (verify_final.py — ALL OK)

- Untouched 17 primitives byte-identical to the restored base (accessor bytes
  compared, incl. GP_Torso-1 + GP_Torso_Back-1).
- Skeleton zero-diff except the 4 new bones (joint remap by NAME; Blender 5.2.4
  inserts the new bones at a different offset than 4.0.2 did — remap handles it).
- Ring 170 / tube 544 / cap 35 verts; materials 0 / 7 / 7; Adri Mesh 21 prims.
- Stitches 0.000 mm ×3; rim→Torso-3 max 0.0007 mm; remapped UVs 16/16.
- GP clearance 29.65 mm (see above); GP pieces present, skin-textured (unchanged).
- Loads in Blender (render_proof.py imports it and renders — see below).

## Test renders (own-eyes — checked 2026-11-18 ~00:35 EST)

- `test_render_merge_rest_close.png`: rest rear close-up — small dark closed
  slit in the cleft, visible and real; ring band reads as a slightly darker
  disc around it.
- `test_render_merge_proof_close.png`: 10 mm/side coherent spread — the orifice
  IS a distinct dark opening with depth. **No bright slot: the cap works** — the
  interior reads black, no background visible through the tube. The opening
  reads as a horizontal black bar (the closed-slit design parted by the spread),
  angular/faceted, with pale flaps above and below (the ring band + cleft fold —
  same character as the build's proof, not new).
- `test_render_merge_proof_open.png`: sphincter bones +5 mm — essentially the
  same frame as the spread shot; the open drive is subtle at +5 mm (carried-over
  residual, as in the build).
- `test_render_merge_front_crotch.png`: front crotch, rest — **GP_Torso-1 present
  as skin**: vulva/labia anatomy reads in skin, no white triangle, no flat blank.
  The GP restore survives the merge intact.

## Release

LANDED — `adri-anus-orifice-merged-20261118`
(https://github.com/mhvnsnt/physics-playground-pwa/releases/tag/adri-anus-orifice-merged-20261118):
merged GLB (15,076,944 B) + proof close + rest close + front crotch.
**Pull-back verified:** release GLB downloaded to /tmp, sha256
`ab18fecf6b9c9477e277bfe853b1e75cf022243cc6c4d196cc54319f257ae2a7` — EXACT match.

## Web variant

NOT BUILT. The GP lane's web method splices the surgery into the harness GLB
(sha `672f97cf…`), which is a GP-REMOVED web base; no GP-restored web base
exists, so a restored web variant cannot be spliced honestly. Owed/blocked,
not faked — needs either a restored harness GLB or a parent decision.

## Residuals (named honestly)

1. **Ring band slightly paler/flatter** than surrounding cleft skin (carried over
   from the build; same class as the GP lane's paler-patch residual).
2. **Cleft surfaces faceted** (source topology); the ring follows the fold.
   Carried over from the build.
3. **Open pose subtle at +5 mm** bone translation (carried over).
4. **Web variant owed** (see above).
5. **Web proof owed via a browser lane** (carried over; headless Chrome verified
   working by the parent).
6. **Cap darkness is texture-limited:** the darkest texel in `Mouth_D_2` is
   RGB (77, 51, 40) — dark brown, not black. The cap kills the bright
   background slot; whether it reads dark enough is for the parent's own-eyes
   check on the spread render. A darker result would need a new texture region
   or a darker material, not a geometry change.

## Scripts (in `merge/`)

`build_orifice.py` (stage 1, retargeted paths/base), `build_stage2.py`
(+ RectalCap), `splice_final.py` (+ cap prim), `verify_final.py`
(+ cap checks + GP-clearance measurement), `render_proof.py`
(+ rest + front-crotch renders, cap in the coherent-spread set).
Logs: `build_stage1.log`, `build_stage2.log`, `splice_final.log`,
`verify_final.log`, `render_proof.log`. Measurements: `build_measurements.json`.
