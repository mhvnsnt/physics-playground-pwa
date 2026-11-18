# CONTROL — txAnusOpen (Adri anus / rectal physics)

## Channel

| Field | Value |
|---|---|
| Name | `txAnusOpen` |
| Range | 0..1 (clamped; drive() slews 0.05/frame — never a step) |
| Type | Animator float, like `txJawOpen` / `txTongueCurl` |
| Owner | The 4 sphincter rim bones + the rectal tet (see below) |

## What it drives

`txAnusOpen` opens the anus the way the mouth opens: **kinematically, by
bones** — never by the tet alone. The mouth opens by the JAW + LIP BONES;
the tongue tet never opens anything. Same here: the 4 sphincter rim bones
open the slit; the tet gives soft-tissue follow-through.

### 1. The 4 rim bones (geometric opening — the real 1 → ~16 mm)

The rim bones move **radially outward from the centreline in the cleft
plane** (Blender x-z around the approved spot), by `open × 7.5 mm`:

| Bone | Rest head (Blender) | Direction from spot | At open=1 |
|---|---|---|---|
| `sphincterTop` | (0, 0.16597, 0.93597) | +z (up the cleft) | +7.5 mm further +z |
| `sphincterBottom` | (0, 0.16923, 0.91623) | −z (down the cleft) | +7.5 mm further −z |
| `sphincterLeft` | (−0.01, 0.1676, 0.9261) | −x | +7.5 mm further −x |
| `sphincterRight` | (0.01, 0.1676, 0.9261) | +x | +7.5 mm further +x |

Ring radius at rest ≈ 10 mm (the 8 virtual ring bones sit on a 10 mm
circle); at open=1 the ring is ≈ 17.5 mm. The slit itself: **0 = closed
slit ~0–1 mm** (the built slit: rx 0.5 mm, rest front-station spread
1.00 mm measured on the surface), **1 = ~15–20 mm open [DESIGN]** (the
ring diameter 20 → 35 mm bounds it; the exact open diameter is the rim
bones' doing and is proven on the merged model, not by this tet).

The 8 virtual ring bones (`fsmp_sphincter_r0`–`r7`, parent `DEF-spine`)
follow the same radial scale (`1 + open × 0.75`) — they are the FSMP
`Sphincter ring` zone (`adri-fsmp-anus.xml`), and the ring capsule chain
expands with them (`updateRingCapsules`, same factor). A static ring
would fight the opening.

### 2. The rectal tet (follow-through — measured, small)

`driveRectum` (`xpbd-rectum.mjs`) applies `txAnusOpen` two ways:

- **PRIMARY — rim anchor drive.** The 5 connected rim nodes (s < 15 mm)
  get shape-memory anchors (k = 0.02, the skin world's default) toward
  open-adjusted rest positions: their rest radial vector from the tube
  axis scales by `(1 + open × 0.75)`, slewed 0.05/frame. Measured
  (drive-only, `diag_anchor.mjs`): mean rim radius 2.87 mm → 4.09 mm
  (+1.22 mm, +42% of the 75% target — the edge constraints pull back;
  node 674 barely moves, 2.10 → 2.22 mm, held by its neighbours).
- **SECONDARY — longitudinal fibre shortening near the rim.** The tube
  shortens axially → the volume constraint forces the cross-section to
  expand → the slit opens. This is the corrected hydrostat mechanism
  (see below). GAIN 0.20, SLEW 0.02/frame, scale clamp [0.55, 1.15] —
  the tongue's numbers, verbatim.

Measured tet response (skinned front-station spread, `s < 15 mm`):
rest 1.00 mm → open 1.42 mm drive-only (+0.42 mm). That is the tet's
follow-through, **not** the opening. The test asserts the rim-radius
gain (> 1.0 mm), not the spread — see "Why the spread is not the bar".

## Why the spread is not the bar

The front slit is ~1 mm wide, **thinner than the 3 mm voxel**. The
voxel cells at the front are incomplete, so the front region has almost
no connected nodes (7 of the 12 original rim nodes were isolated and
dropped by the extract filter; 78 of 544 surface verts have no snapped
node and follow their nearest rim node plus a rest offset). The tet
cannot resolve a 1 mm slit with 3 mm voxels, and it cannot open it to
16 mm — its front nodes all sit near the axis. The opening is the
bones' job. Claiming the tet opens the slit would be faking the
number; the split is recorded here and in the test.

## Mechanism correction (spec §4e, measured)

The spec said "circumferential fibre shortening → the ring dilates".
That is backwards for a hydrostat: shortening circumferential fibres
**constricts** the tube (smaller radius) and the volume constraint
turns the constriction into **axial elongation**. Dilation comes from
**longitudinal** fibre shortening near the rim: the tube shortens
axially → the volume constraint forces the cross-section to expand →
the slit opens. This is the same hydrostat physics as the tongue's
lateral mechanism (unilateral longitudinal shortening bends the beam).

Fibre activation alone does **not** open the slit — measured: 60 frames
of drive-only open=1 left the front-station spread frozen at 0.42 mm
(`diag_rectum.mjs`). The slit opening is a BOUNDARY motion, not a bulk
hydrostat deformation. Hence the anchor drive above.

## Drive rules (W10 jaw rules, applied here)

- **drive(), not poke().** `txAnusOpen` is set on the animator and the
  harness calls `driveRectum` every frame with the slewed value. Never
  set a rim bone transform directly from a script and leave it — the
  FSMP zone and the tet anchors both read the channel.
- **Slew 0.05/frame on the anchor target, 0.02/frame on the fibre
  activation.** A step to full activation in one frame inverts tets
  (the tongue test's rule).
- **Rest pose carries the channel.** Like the W10 jaw: the rest pose
  used by the FSMP sliding pass and the rest-baseline SDF contact is
  the pose at the channel's current value — the contact's `dRest` is
  recorded at bind (open=0); opening moves nodes AWAY from the walls,
  which the baseline permits (pen = max(0, dRest − d) = 0 when d grows).
- **Ring capsules follow.** `updateRingCapsules` must be called every
  frame the channel moves; the capsule endpoints come from the live
  sphincter bone heads in the harness (here: the measured heads scaled
  by `1 + open × 0.75`).

## Companion channels

| Channel | Range | Effect |
|---|---|---|
| `txAnusStretch` | 0..1 | Circumferential lengthening near the rim → the ring circumference grows → radial stretch. |
| `txAnusSway` | 0..1 (amp) | Peristaltic idle wave 0.2 @ 0.36 Hz travelling along the tube. |

## Files

- `physics/xpbd-rectum.mjs` — `driveRectum`, rim anchor drive, `buildCleftContact`
- `physics/xpbd-rectum.test.mjs` — worst-case test (shove + open=1, 60f)
- `physics/adri-fsmp-anus.xml` — `sphincter_ring` zone (8 virtual bones, Rectum/Colon dynamic, 4 rim kinematic)
- `physics/adri-anus-preset.json` — the `anus` block for `docs/build-a-bitch/squishyfx/presets/adri.json`
- `physics/validate_rectum.mjs` — open=0 vs open=1 smoke validation
