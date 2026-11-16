# Face-on-body V2.4: bun re-seat — lower + root

Owner verdicts: 2026-11-14 — bun floats too high, not connected, "you can see
that she's bald underneath 'cause you don't have it sitting placed correctly"
(lower it + root it so scalp is covered). 2026-11-16 02:31 EST, after seeing
the v23 shots — "The bun is still floating." Repeated 02:33 EST, same words,
emphasis: "still floating too high and not seated on her head." Two failures:
TOO HIGH and NOT SEATED. This lane fixes both, bun only.

Base: `megami-angel-graft-v23.glb` (90,454,208 B, md5
575246001a8309c7e673bc7b39d95e38). New: `megami-angel-graft-v24.glb`
(90,454,208 B, md5 6bcaff140e58d967989527eb365b840f) on draft release
`megami-facebody-20261110` (pull-back verified, sha256 match).

## Why v23 didn't take (diagnosis, measured)

- The v23 lane did the audit's Step 1 only (rigid drop 10 mm + pitch -15°).
  The audit (BUN-AUDIT.md §5-6) proved no rigid motion seats the knot's level
  ring on the scalp dome (best rigid motion: 10.2% of the ring seated, 22.9%
  buried) and said a root skirt (Step 2) was REQUIRED — v23 skipped it.
- Re-measured on v23 with the v23 lane's own instrument (numbers reproduced
  exactly): ring 10-47 mm outside the skin (mean 29.2, front 18.9, back 42.3),
  0% of the ring within 2 mm of skin; daylight 11.1% of columns > 5 mm.
- Parent own-eyes on the v23 profile still: ball perched on the swept hair,
  hard shadow line under it, worst at the back where the ball overhangs the
  head by 52 mm. Front view hides it; profile gives it away. The v23 claim
  "seated from all four angles" was wrong.

## The fix (knot verts only, 7,126 verts, mesh 2 prim 0)

1. **LOWER — rigid drop 18 mm** of the whole knot. Top 1676.9 -> 1658.9 mm,
   centroid y 1626.2 -> 1608.2 mm. No pitch, no forward shift.
2. **ROOT — gap-driven drape** of the knot's lower band (the audit's Step 2
   skirt, as a per-vertex deformation, no new geometry): each lower-band vert
   drops by its column's neighbourhood daylight + 3 mm embed (cap 50 mm),
   falloff 1 at the ball's bottom tapering to 0 at the top (silhouette kept).
   Pass 2 added a targeted drape of the far back-edge tip (3 columns,
   29.4/21.5/20.4 mm, 36 verts, max 32.4 mm) after the first pass left it
   open. Normals recomputed from the deformed triangles for knot verts only.

## Numbers (same instrument throughout)

| Metric | v22 | v23 | v24 |
|---|---|---|---|
| Knot top (mm) | 1695.6 | 1676.9 | **1658.9** |
| Knot centroid y (mm) | 1649.0 | 1626.2 | **1608.2** |
| Ring-to-skin mean (mm) | 45.2 | 29.2 | **17.8** |
| Ring-to-skin, front sector (mm) | 33.5 | 18.9 | **2.2** (kissing scalp) |
| Ring-to-skin, back sector (mm) | 60.2 | 42.3 | **34.5** (overhang — see limits) |
| Ring within 2 mm of skin | 0% | 0% | **4.7%** |
| Daylight columns > 5 mm | 18% (>10 mm) | 11.1% | **1.5%** |
| Daylight columns > 10 mm | 8% (>20 mm) | 7.4% | **1.5%** |
| Worst REAL daylight column | 24-38 mm back corners | 47.4 mm back edge | **3.7 mm** |

## Own-eyes verdict (lane, on the v24 renders)

Profile (both sides), front, q34, back, joinclose + profile joinclose all
read: the bun sits LOW and IN the head, not on it. The hard bottom-edge line
under the ball is gone; the ball's base merges into the swept crown/back hair
with no daylight and no hard edge from any angle. Side-by-side v23 vs v24
profile shows the drop and the seat clearly. **Gate met.**

## Scope verification (bun only)

- Nodes identical v23 vs v24, skins identical, mesh meta identical (487 nodes).
- Only mesh 2 prim 0 POSITION differs: exactly 7,126 verts, ALL knot verts,
  0 knot verts unmoved; normals differ only there. Every other mesh/prim
  POSITION identical.
- Skin crown unchanged: 1602.12 mm both. Face, neck, tattoos, afro untouched.

## Honest limits (stated, not hidden)

- **Back skin distance:** the back ring is still 34.5 mm from the skin — the
  knot overhangs the back of the head by ~52 mm and there is no scalp under
  it. Skin contact all around is geometrically unachievable for this knot as
  built (audit §5-6); the achievable bar is "no visible daylight", and that
  bar is met — the back is rooted into the back-fall HAIR, not the skin.
- **Ring-to-hair 3D mean 9.4 mm** (was 5.1 on v23): the ring now sits UNDER
  the hair mass in places, so the nearest hair is above it. The daylight gate
  is the eye's gate and it passes; the 3D number is reported, not hidden.
- **Two artefact columns** (122.4 / 104.7 mm at x ±10, z -40) are a
  vertical-projection artefact of the sloped hair surface — hair is ~5 mm away
  in 3D there, not a real gap. Deliberately not "fixed" (draping them would
  have wrecked the crown).
- A few thin stray strand-card spikes at the back-top of the ball are
  pre-existing (also in v23) — strand ends, not a seat gap.
- The pale hairline band at the front hairline is a separate cap defect, out
  of this lane's scope (audit §4).

## Files in this PR

- `FACE-ON-BODY-V24-BUN-RESEAT.md` (this report)
- `v24-bun-front.png`, `v24-bun-profile-right.png`,
  `v24-bun-profile-left.png`, `v24-bun-q34.png`, `v24-bun-back.png`,
  `v24-bun-joinclose.png`, `v24-bun-joinclose-profile.png`
- `v24-sbs-bun-profile.png`, `v24-sbs-bun-front.png`,
  `v24-sbs-bun-back.png`, `v24-sbs-bun-q34.png` (v23 left, v24 right)
- `v24-bun-measure-final.json` (final gap field), `v24-bun-fix.json`
  (pass-1 params), `v24-bun-fix-pass2.json` (pass-2 params),
  `v24-bun-scope.json` (scope verification), `v24-bun-measure-base.json`
  (v23 baseline for before/after)
- GLB: draft release `megami-facebody-20261110`, asset
  `megami-angel-graft-v24.glb` (not in the repo — 90 MB).
