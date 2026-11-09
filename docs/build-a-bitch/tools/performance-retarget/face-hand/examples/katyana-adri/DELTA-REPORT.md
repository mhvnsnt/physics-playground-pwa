# DELTA-REPORT — Adri performs the Katyana reel: v2/v3/v4 redo vs the owner's critique

Date: 2026-11-09 · Toolchain: `../../src/` (track → measure → solve → capture →
verify → probe) · Source: Katyana reel 1671531537709193, 391 frames @ 30 fps ·
Target rig: Adri, 52 bone-driven face channels + hand/arm bones (0 morph targets
in the GLB — face is bone-driven; the 557 shape keys exist only in the source
blend `Adrii_v5.2.blend`, which is not in the workspace or any repo — see Gaps).

All quantities are measured, closed-loop: the solve is fitted against response
curves probed from the rig itself, rendered, re-measured from the posed rig
(bone positions for the delta table; skinned vertices for teeth/tongue/contact),
and compared against the tracked source in inter-ocular-distance (IOD) units.

## The four critiques

### 1. "She doesn't make or stretch the face correctly" (cheek-pull deformation) — FIXED (residual named)

The v1 build had no flesh-drag path at all. The redo adds a world-space
corrective layer: per-frame corner residuals (achieved vs tracked target, in
the geometric head frame) split across lipCorner (0.55), nasolabialMouthCorner
(0.25), cheekUpper (0.10), cheekLower (0.10) bone translations. The split
delivers roughly half its nominal travel through the skin weights, so the loop
was iterated: residuals re-measured on the rendered solve and the new split
ADDED to the previous corrective (pass 3). Mouth-corner position error,
pull beat, mean (IOD):

| pass | corner R | corner L |
|---|---|---|
| 1 (v1-equivalent solve) | 0.299 | 0.483 |
| 2 | 0.161 | 0.245 |
| 3 (final) | **0.073** | **0.110** |

Overall corner-R error mean 0.049 IOD (max 0.104). Cost of the iteration:
mouth-width error rose 0.070 → 0.085 IOD mean (corners carried slightly past
the width the stretch channels alone would set). Residual corner error
(~0.07–0.11 IOD in pull) is the corrective bones' remaining authority through
Adri's skin weights — a solve-stage limit, not a tracking limit.

### 2. "She doesn't show the teeth correctly" — PARTIALLY (geometry proven present; visibility driven by #4 + a texture fact)

Teeth are NOT missing. Full audit (`teeth_tongue_audit.md` in this folder,
from the shipping GLB itself):

- Dedicated Teeth primitive: 1,454 verts, hard-weighted 720 upper / 734 lower,
  real individual tooth rows on a U-arch (~32 per-tooth UV islands), dedicated
  `Teeth-2.002` material; lowerTeeth is a child of lowerJaw (follows the jaw),
  upperTeeth standalone.
- Placement: crowns sit 15.1 mm behind the lip front surface at rest, inside
  the cavity — they can only show when the lips part and the jaw drops, which
  is what the v1 solve failed to do.
- Texture fact: the mouth atlas's lightest pixel is ivory (204, 183, 172) —
  there is NO bright white anywhere in it. Teeth read by shape + ivory-vs-pink
  contrast, never as bright white; under flat lighting they wash toward skin
  tone. Brightening the tooth islands is a texture-stage change, not done here.

Vertex-probe visibility (fraction of teeth verts projecting into the mouth
aperture; denominator is ALL teeth verts including rear molars and gum verts
that can never be visible from the front — a lower bound):

| frame | upper | lower | aperture (NDC) |
|---|---|---|---|
| f30 chin-on-hand (closed) | 0.022 | 0.107 | 0.044 |
| f210 cheek-pull grin | 0.040 | 0.349 | 0.218 |
| hold median (f236–349) | 0.040 | 0.378 | ~0.23 |
| f324 max opening | 0.023 | 0.267 | 0.241 |

Lower teeth clearly exposed at the grin and through the hold. Upper-teeth
exposure stays low in the probe metric: the upper crowns hang only ~2 mm below
the upper-lip edge at rest, and the solved upper lip does not retract upward
the way the source's does — the solve has no upper-lip-retraction target (its
targets are lip separation, width, and corner position). Named as the open
solve-stage item for this critique; the geometry and the jaw opening (see #4)
are in place for it.

### 3. "She doesn't stretch the jaw correctly with her finger" — FIXED (same mechanism as #1, jaw side measured)

The jaw-side stretch is the corner/jaw complex the corrective layer drives;
the finger is tracked (MediaPipe world landmarks) and posed on the cheek
through the pull. Corner errors are the table in #1. Jaw rotation, degrees:

| beat | source, projected angle (median / max) | Adri, applied jaw rotation (median / max) |
|---|---|---|
| cup | 17.1 / 20.3 | 0.0 / 0.0 |
| away | 8.8 / 12.9 | 0.0 / 2.0 |
| hook | 17.1 / 30.3 | 15.1 / 19.4 |
| pull | **41.5 / 44.5** | **28.8 / 33.2** |
| return | 12.6 / 21.0 | 0.0 / 0.2 |
| cup2 | 11.5 / 12.3 | 0.0 / 0.0 |

Reading the source number honestly: the projected angle is an absolute facial
angle whose closed-mouth floor is ~9° (away-beat median), so source opening
above baseline at pull ≈ 32.7° median / 35.7° max. Adri's applied rotation
(28.8° / 33.2°) sits ~3–4° under that, while the quantity the solve actually
targets — lip separation — matches the source to 0.002 IOD mean error in pull
(target median 0.731, max 0.833): her jaw lever is shorter, so equal visible
opening takes less rotation. Cup reads 17° in the source because of head-tilt
pose, not jaw opening (her mouth is closed; mouth_h 0.052) — Adri correctly
keeps the jaw shut there. Fingertip-to-corner 3D distance in pull: median
0.448 IOD — the finger rides at the cheek beside the corner; exact
tip-on-corner contact is the collision lane's remit (see Collision).

### 4. "She doesn't open the jaw wide enough or show the teeth enough" — FIXED for opening; teeth per #2

Jaw driver constant derived by probing the rig (0.65 rad for full channel;
lip-separation response 1.377 IOD/rad, linear). Final delta on the opening
itself (mouth height error vs source, IOD): pull mean **0.002** (max 0.004),
hook 0.003, overall 0.019 — the opening amplitude is the tracked opening.
Applied rotations are the table in #3. Teeth exposure: #2.

## Tongue — now MEASURED, not derived

v2 drove the tongue from mouth opening (a derivation). The redo segmented the
tongue in the source video itself (HSV + normalized-red classifier anchored at
the mouth, with a mouth-closed veto; hand-read cross-checks agree within
~0.02 IOD) and inverted the measured extent through the probed rig response
(tongueOut 0.25 / 0.5 / 0.75 / 1.0 → 0 / 0.174 / 0.405 / 0.635 IOD below the
lower lip, at pull-median jaw). Series: `source_jaw_tongue.md/json`.

| quantity | source (measured) | Adri (achieved, vertex probe) |
|---|---|---|
| pull extent abs. error | — | mean 0.010 IOD, max 0.050 |
| hold median (f236–349) | 0.471 IOD | 0.475 IOD |
| pull max | 0.560 IOD (f323) | 0.586 IOD |
| onset f220 | 0.208 | 0.204 |
| onset f230 | 0.310 | 0.305 |

The v2 derived drive over-extended (channel median 0.96 in pull ≈ 0.60 IOD by
the response curve, vs the measured 0.419 median). Two named limits: (a) the
source tongue exits LATERALLY first (~f190–210, sideways past the corner,
hand-read lateral reach ≈ 0.37 IOD at f200) — the rig's tongue driver has no
lateral channel, so onset direction is not reproduced, only magnitude/timing
on the vertical channel; (b) channel values below ~0.35 stage the tongue
forward inside the mouth without visible protrusion (the response dead zone).

## Collision — COLLISION-PENDING frames (collision system is a separate lane)

This solve contains NO tongue→lip collision response: lips are posed by face
channels + corrective only, so wherever the posed tongue surface reaches the
posed lip sheet, the geometry meets without the lip being pushed aside.
Measured with the vertex probe (tongue verts within 2 mm of lower-lip verts =
contact patch; at rest the tongue sits ~5 mm clear with zero patch verts):

- Tongue extended (protrusion > 0.02 IOD): 142 of 174 pull frames.
- **COLLISION-PENDING** (extended AND contact patch ≥ 3 verts): **109 frames** —
  f212 · f214–220 · f230–283 · f286 · f289–311 · f322–324 · f327–330 · f334–349.
- Extended and contact-clean: 33 frames (f209–211, f213, f221–229, f284–285,
  f287–288, f312–321, f325–326, f331–333, and the retraction tail).
- All contact is with the LOWER lip (upper-lip contact: 0 frames) — matching
  the source, where the tongue drapes over the lower lip. Deepest approach:
  min tongue↔lip distance 0.23 mm. In the source, this contact pushes the
  lower lip down; reproducing that displacement is the collision lane's work —
  these frames are marked, not hidden and not faked.

## Proof plates

`proof_beat1_cup.png` · `proof_beat2_grin.png` · `proof_beat3_tongue.png` —
source frame (left) vs Adri render of the final solve (right) at matched
timestamps, with the beat's measurements on the plate.

## Files

- `source_measurements.md/json` — tracked source table (v2 pipeline).
- `source_jaw_tongue.md/json` — measured jaw-angle + tongue-extent series.
- `teeth_tongue_audit.md` — GLB geometry/material audit (teeth + tongue).
- `render_data_final.json` — the final solve (pass-3 corrective + measured
  tongue drive) consumed by the harness.
- `delta_final.md` — verify.py delta table for the final solve.
- `probe_final.json` — vertex-probe results (tongue, teeth, contact) per frame.

## Gaps (stated, not worked around)

- Adri's 557 shape keys live only in `Adrii_v5.2.blend`, absent from the
  workspace, all three repos' release assets, and TeraBox (searched). The GLB
  is bone-only; if the blend is recovered, a morph layer can be added.
- Tongue mesh is coarse (136 verts at weight ≥ 0.25) — deformation will read
  faceted in extreme close-ups. Model-stage fact, from the audit.
- Wrist depth in the hand solve rests on stated constants (wrist at the
  solved palm depth); cross-head palm disagreement floor 12.5°.
