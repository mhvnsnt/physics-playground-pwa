# Adri Anus Orifice — Build Report

**Date:** 2026-11-17 (night) · **Lane:** organ-id workdir `~/workspace/_adri-organ-id-20261117/build/`
**Base:** `adri-gp-removed.glb` from release `adri-gp-removed-20261117` (PR #252),
sha256 `469236b34e840879f3216b9bd233a9a6f751eb84fee3cdb702e4005d7e731f38`, 14,509,052 B.
**Spot:** approved AS-IS by the owner 2026-11-17 ~17:53 EST — Blender `(0, 0.1676, 0.9261)` =
GLB `(0, 0.9261, −0.1676)`. The 11.7 mm move is CANCELLED; the defect was invisibility
(a shallow pink dimple, ~12 verts, no depth/opening/sphincter).
**Spec:** `mouth-study/MOUTH-ARCHITECTURE.md` §4 (mirror-spec). Blender 4.0.2 headless
(`blender-softwaregl` under `xvfb-run`; 5.2.4 was wiped by a VM restart mid-run).
**Release:** `adri-anus-orifice-20261117` (see shas below).

## Deliverables

| File | Size | sha256 |
|---|---|---|
| `adri-anus-orifice.glb` | 15,073,352 B | `b694ea40ef1e48283b034cdb400ec4ffd7194f21d502a646fb6e7dffff376b92` |
| `adri-anus-orifice-web.glb` | 4,764,092 B | `754328e8d1c9b1c594a21c3ae5d765e9fbb0af68fc2fded8c63944d58b8c7a8c` |
| `test_render_proof_close.png` (10 mm spread) | 1,402,826 B | `c6b6e1665b6364c6c71adf10cb45ec2263877d6886372c17fb3c2ff8542fab9f` |
| `test_render_rest_close.png` (rest) | 1,381,576 B | `1a568c32f1451106cf92048f3c2859d4ccdc67585b4810c82e07f2a5280bdff5` |

## Measured results

- **Hole:** 893 Torso-3 faces deleted (centroid y 0.131–0.176, all cleft; the belly was
  never holed). Subdivision 4 rounds in the region: 12 → 691 faces, verts 20,211 → 21,685.
- **Rim:** 34 mesh verts, radii min **7.65** / mean **9.85** / max **10.42** mm
  (design 10 mm), max angle gap **14.6°** (full circle). Two low-radius verts:
  v2173 7.65 mm @27.7°, v845 7.78 mm @154.9° (both original black-UV slit verts;
  projection fell back inward there). Rim y range 115.4–176.2 mm — a **60.8 mm depth
  zigzag**: the rim follows the folded cleft surface, so the ring band is wavy by
  construction (it sits IN the fold, per §4a).
- **Cut arcs (measured, corrected the plan twice):** the two cut arcs are NOT left/right
  halves — each is a nearly complete loop around the hole (arc0 66v, angles −140°..+160°;
  arc1 65v, −180°..+167°), one per shell of the folded surface, overlapping. Combined
  they cover the full circle except a ~13° notch at the left point. The rim is 34 verts
  selected by angle bins from the COMBINED arcs; the 97 unselected arc verts were moved
  onto the chords between same-arc neighbours (max 4.88 mm) so the mesh boundary
  coincides with the ring. No bridges, no welding, no dissolving — the slit stays as in
  the source model.
- **Stitches (measured):** ring-outer vs Torso-3 rim **0.000 mm** (34/34); tube-front vs
  ring-inner **0.000 mm** (34/34); rim → new Torso-3 nearest max **0.0007 mm**
  (float32 round-trip noise only).
- **Ring:** 170 verts / 136 quads (272 tris), 5 loops, band depth 9 mm [DESIGN],
  rest slit ellipse rx 0.5 / rz 6 mm [DESIGN], 9-fold radial ripple 0.7 mm [DESIGN]
  on the 3 intermediate loops. Material Torso-3 (skin).
- **Tube:** 544 verts / 510 quads (1,020 tris), 16 stations, s = 9–100 mm along the
  spot→Rectum axis (137.4 mm measured spot→Rectum head; spec said 137.8 mm from
  rounded coords). Cross-section: slit (0.5 × 6 mm) at the rim → circular 20 mm @
  s=25 → max 25 mm @ s=55 → 22 mm open back @ s=100. Open at the back (like
  Mouth-2.002). Material Mouth-2.002 (`Mouth_D_2` texture); UVs cylindrical into the
  measured Mouth-2.002 UV bbox u [4.1528, 4.8472], v [0.6163, 0.9772].
- **Bones (new, parent DEF-spine):** `sphincterTop` head (0, 0.16597, 0.93597),
  `sphincterBottom` (0, 0.16923, 0.91623), `sphincterLeft` (−0.01, 0.1676, 0.9261),
  `sphincterRight` (0.01, 0.1676, 0.9261); tails 10 mm outward (spot + 20 mm radial).
  Skin 727 → **731 joints**; the 4 new nodes are 731–734, children of DEF-spine
  (node 720), joint indices 727–730.
- **Weights (measured):** rim e.g. DEF-spine 0.823 + DEF-thigh.R 0.122 + DEF-thigh.R.001
  0.054 (spec range 0.72–0.96 + 0.04–0.17). Ring blends outer (rim weights verbatim)
  → inner (sphincter bones, split by angle). Tube: sphincter at the rim end →
  Rectum 1.0 at the back (Rectum weight 0 for f<1/3, ramping to 1.0 by f=1).
- **UV remap:** 16 black-UV cleft verts → **0 black** (all now skin RGB ~0.89–0.93,
  0.68–0.74, 0.55–0.61); shift ±0.05 in u [DESIGN, spec range 0.03–0.07]. All 16
  remapped UVs present in the final Torso-3 (16/16).
- **Open diameter:** 15–20 mm is a [DESIGN] value for the physics lane, not built here.
  The built rest state is a closed slit (rx 0.5 mm); the open pose (bones +5 mm)
  widens it — see renders.

## Verification (all passed)

- Untouched 15 primitives **byte-identical** to the base (accessor bytes compared).
- Skeleton zero-diff except the 4 new bones (joint order verified by NAME — Blender
  inserts the new bones mid-list at 722–725; JOINTS_0 and IBMs remapped accordingly).
- Loads in Blender: Adri Mesh 22,016 verts / 39,559 polys, 731 bones, 1 action (main);
  same counts for the web GLB (3 actions preserved, TEXCOORD_1 preserved,
  EXT_texture_webp intact).
- Web variant: same surgery re-run against the harness GLB (sha `672f97cf…`,
  Torso-3 5,089 verts, float32, interleaved + TEXCOORD_1 + WebP); identical rim
  numbers; same verify ALL OK (stride-aware byte comparison).
- Renders (own-eyes): rest = small dark closed slit in the cleft (visible, real);
  10 mm spread = distinct dark oval opening with visible depth; open pose = ring
  responds to the sphincter bones (subtle at +5 mm — the spread dominates).
  The 50 mm diagnostic spread gaping the 20 mm orifice to ~110 mm wide is the honest
  physical result of that extreme pose, not a tear (v1's tear was fixed by the
  coherent spread; v2 moves the orifice with the nearest rim vert).

## Residuals (named honestly)

1. **See-through bright slot:** looking through the open tube, the background is
   visible (tube open at the back per spec; the body shell is single-sided from
   inside, so its interior doesn't block the view). Expected geometry, reads as a
   bright slit inside the dark opening. A closed-back variant or an interior
   occluder is a physics-lane decision, not built here.
2. **Ring band reads slightly paler/flatter** than the surrounding cleft skin (its
   UVs sample a narrow skin strip) — same class as the GP lane's paler-patch residual.
3. **Cleft surfaces are faceted** (source model topology, 22–46 mm edges); the ring
   band follows the fold, so its facets show. Not introduced by this build.
4. **GP-restore interaction (parent must coordinate):** this build is on the
   GP-removed base as briefed. PR #253 restored both GP pieces with skin texture
   (release `adri-gp-restored-20261117`, GLB `e62185a3…`). GP_Torso_Back-1 overlays
   the anus core (14 verts coincident with Torso-3 in ANUS_CORE, measured) — a
   restored skin-textured GP_Back applied unmodified would COVER the new 20 mm
   orifice. The splice is base-agnostic (re-runs against the restored base), but
   the merge decision and any GP_Back cut-out are the parent's + the GP lane's.
5. **Open pose is subtle at +5 mm** bone translation; a larger open demonstration
   needs a bigger translation. The bones do drive the ring (weights + render delta).
6. **Web proof is owed via a browser lane** (headless Chrome is now verified working
   by the parent; the web GLB is built and verified here, not yet rendered in the
   harness).

## Scripts (in `build/`)

`build_orifice.py` (stage 1: UV remap + cut + rim), `build_stage2.py` (ring + tube +
bones + export `built.glb`), `splice_final.py` (binary splice → `adri-anus-orifice.glb`),
`verify_final.py`, `render_test.py` (v2 coherent spread), `render_proof.py` (10 mm
proof), `*_web.py` (web-variant copies), `probe_stage2.py`, `diag_arcs.py`,
`diag_bvh.py`, `inspect_*.py`. Measurements: `build_measurements.json`,
`build_measurements_web.json`.
