# ORIGINAL-02 vs ORIGINAL-01 — honest grade

ORIGINAL-01 is superseded. It stays in `~/workspace/own-character-pipeline/`
labelled as a prototype and is never presented as the template again.

## Measured comparison

| Measure | ORIGINAL-01 (superseded) | ORIGINAL-02 (this job) |
|---|---|---|
| Base geometry | Skin-modifier figure grown from a joint skeleton — procedural, no real anatomy | MPFB2 CC0 base mesh: 19,158 vertices in `base.obj`, real human proportions and topology, morphed by adult macros + targets |
| Face features | No nose, no brows (first render even put eyes/lips at chin level; fixed, but the face stayed simple) | Real head geometry: nose, brows, eyes, lips, ears, plus mouth/nose/cheek/chin/eye/eyebrow morph targets; smile shape key swept in the idle |
| Body detail | Plain proportions, no body morph system | Adult macros (gender/age/weight/muscle) + 1,258 bundled morph targets to draw on; build uses bust, breast, buttocks, hip, stomach, nose, lip targets |
| Rig | 21 bones, authored | MPFB2 `game_engine_with_breast`: 57 bones incl. breast bones, full finger bones (thumb/index/middle/ring/pinky × 3), spine chain, head/neck, legs/feet/toes — verified from `rig.game_engine_with_breast.json` |
| Skin | Procedural Principled colour only, no texture | Real CC0 skin texture (`young_caucasian_female`) via MPFB2 MAKESKIN node tree, plus real eye/teeth geometry from the system-assets pack |
| Motion | 48-frame authored idle (breathing, arm sway, head turn, smile) | 48-frame authored idle on the real rig (breathing chest, relaxed arms out of T-pose, head turn, smile sweep) — authored, labelled as such, never claimed as mocap |
| Licence tail | Fully original (its only virtue) | CC0 output — no licence tail either, and the base is a real human, not a stick figure |

## Build-run numbers (filled from build_report.json after the run)

- Body mesh vertices: (from report)
- Total objects / bones: (from report)
- Shape keys: (from report)
- Height in metres: (from report — adult height expected ~1.6–1.8 m)
- Skin applied: (from report — MAKESKIN ok, or fallback recorded)
- Motion range: chest rotation, arm angles, head yaw, smile value — from
  the idle action in the blend; verified visually frame by frame in proof.

## What is still NOT production-grade

- Hair and clothing are not on ORIGINAL-02 yet (separate CC0 asset packs
  in the same system-assets family — Stage 5 work).
- The face is a clean base face, not a sculpted distinct identity.
- No phone GLB export + side-by-side check yet (Stage 7 work).
- The idle is authored, not retargeted mocap; a real walk/life pass still
  needs open-licence clips retargeted to this rig's bone names.
