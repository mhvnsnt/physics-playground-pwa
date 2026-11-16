# GoldenThumbs counting reconciliation — ONE number, settled by re-measurement

Plain language first: GoldenThumbs' finished rig is **93 out of 160** deformation groups
with real weight on them. The old "30 out of 160" number was not a different way of
counting the same rig — it was a different rig file, made by a different fitting
pass. From here on, quote **93/160** for GoldenThumbs, and retire 30/160 as
"the second-run body-only rig", not as GoldenThumbs' count.

## The counting rule (use this rule every time from now on)

A DEF group counts **if and only if at least one vertex has a normalised weight
greater than 0.01** — that is, after each vertex's weights are scaled so they add
up to 1, the group's share on that vertex is more than 0.01 (more than 1%).
Groups with only dust-weight (0.01 or less after normalising) do not count.
Groups with no vertices at all do not count.

Why this rule: it is the rule the served lab's own weight cleanup already uses
(drop below 0.01, then normalise), and it matches how the phone build will
actually move — a group at 0.005 moves nothing you can see.

## Re-measured 2026-11-03, Blender 5.2.0, no files changed

The recount script opened each finished `.blend` read-only (it never saved) and
counted every DEF group three ways on the same mesh:

| File (mirrored mesh, 1,220 verts, 1,218 polys) | Any weight > 0 | Stored weight > 0.01 | Normalised weight > 0.01 |
|---|---|---|---|
| Canonical finished lane: `rigify-finish/golden-thumbs-rigify-finished2.blend` | **93** | **93** | **93** |
| Canonical first copy: `rigify-finish/golden-thumbs-rigify-finished.blend` | **93** | **93** | **93** |
| Second run: `rigify-finish-work/golden-thumbs-rigify-finished.blend` | **30** | **30** | **30** |

Full per-group tables are saved beside this file:
`goldenthumbs-recount-canonical-93.json`,
`goldenthumbs-recount-first-copy-93.json`,
`goldenthumbs-recount-second-run-30.json`.

## The threshold theory is dead — proven, not assumed

The earlier reconciliation note guessed the gap might be a threshold difference
(any weight > 0 vs > 0.01 after normalisation). That guess is now **disproven**:
in all three files, all three counting rules give the same number. There are
zero "trace-only" groups (groups with a tiny weight but nothing above 0.01
after normalising) in any of the three files. So no threshold choice can turn
93 into 30 or 30 into 93.

## What actually caused the gap: two different fitting passes

Both runs started from the same base mesh
(`local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend`),
applied the Mirror modifier (623 → 1,220 verts), generated a 706-bone Rigify
rig (160 DEF), and parented with automatic weights. But the metarig fit — where
the bones were placed before generating — was different:

- **Canonical lane** (`tools/blender5/rigify_finish.py`, landed in the repo):
  edit-mode scale + bounding-box align, arms rotated down to the mesh's hanging
  arm pose, finger/palm bones moved to the new wrist position. Pose test 8/8.
- **Second run** (`rigify-finish-work/rigify_finish.py`): per-bone landmark
  proportions, arms spread wide to the mesh's full arm span, spine chain made
  continuous. Pose test PASS on its own terms (6 controls, Subsurf-evaluated).

Automatic weights follow bone placement: verts go to the nearest bones. The
wide-arm fit pulled hand verts into DEF-hand (281 verts each side, vs 96 in
the canonical rig) and spine verts into DEF-spine (132 vs 6), and left the
finger, palm, face, breast, toe and neck/head-detail bones with no verts at
all. The hanging-arm fit spread the same 1,220 verts across 63 more groups.

Proof it is redistribution, not a counting trick — groups present in the
canonical rig but empty in the second run (63 groups): breast L/R, brow,
cheek, chin, ear, forehead, jaw, lid, lip, nose, temple, palm .01–.04,
finger .01 (index/ring/pinky/thumb), toe L/R, and DEF-spine.006. The only
groups the second run has that the canonical rig lacks are DEF-spine.001 and
DEF-spine.005 (covered by neighbouring spine segments in the canonical rig).
All 28 shared body groups are present in both; only their vert counts differ
(for example DEF-foot 11 vs 151, DEF-pelvis 43 vs 124 per side).

## The canonical rig, honestly stated

- Rig: 706 bones — 160 DEF, 159 ORG, 167 MCH, 384 with constraints, 44 IK.
- Skinning under the rule above: **93/160 DEF groups, 1,220/1,220 verts weighted**,
  symmetric left/right.
- Empty: 67 groups. They are finger segments .02/.03, most brow/lid/lip/cheek
  detail, tongue, nose-tip detail, and DEF-spine.001 / DEF-spine.005. This
  609-poly stylised base has no separate verts for those details, so automatic
  weights cannot fill them — a mesh limit, not a rig failure. Face-detail and
  finger-segment skinning stay coarse on this base.
- Thin coverage to keep in mind for jiggle: several canonical groups have only
  5–10 verts (brow, cheek, chin, ear, jaw, lid, DEF-spine with 6, DEF-spine.002
  with 10). They count under the rule, but they are not strong jiggle drivers
  — see the draft profiles, which only use well-covered chains.
- The second-run file is kept on disk for reference and is NOT deleted, but it
  is NOT the canonical GoldenThumbs rig and its 30/160 must not be quoted as
  GoldenThumbs' count. If anyone re-runs a fit, they must re-measure with the
  rule above and say which file they measured.

## What is still owed

- Nothing on the count itself: re-measurement is DONE, not owed.
- A real phone test of the canonical rig's phone GLB (409,612 bytes, local
  only, not in the repo) — but only AFTER the deployable build is up, per the
  2026-11-03 sequence correction. See `phone-viewport-smoke.md`.
- Finger/face weight painting on a higher-detail mesh, if Jay ever wants those
  67 groups filled — impossible on this base mesh, no matter how much painting
  is done on it.
