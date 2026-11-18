# STACK-COMPAT — Honeybebou NEW MODEL (G8F) × mechanics lanes

Owner final split (2026-11-17 ~19:25 EST): the mechanics are PROVEN ON ADRI
(the example videos are shot on Adri), and the NEW G8F Honeybebou model
carries the FULL STACK too — all physics/mechanics AND the aesthetics.
This doc is the contract so the mechanics lanes' systems port onto the new
model once the DAZ base unblocks and the likeness exists. Nothing here
re-implements a mechanic; it names the attach points.

## Status

- **MEASUREMENT CORRECTION (2026-11-17 ~22:30 EST):** `NECK-JAW.json` v1 was WRONG by ~5–8 cm in z — it read EDIT bones (GLB rest pose); the imported armature's POSE bones sit lower, and the render uses the pose/evaluated mesh. Marker spheres in the render proved eyes at z~1.61, lips at z~1.55 (v1 claimed 1.683/1.6195). All attach-point positions in this doc are the CORRECTED v2 (pose-bone) values; v4 assets + renders use them. The v1 numbers placed hair/collar/braces ~7 cm too high (braces at the nose, not the teeth).
- DAZ G8F base (.duf/.dsf) is BLOCKED on the login-gated unblock (see
  CHECKPOINT.md step 1). The likeness morphs + ARKit→G8F mapping do not
  exist yet. Everything in this lane is built to G8F-standard UVs, bone
  names, and scale (measured off Kiriko.glb, origin/main
  69cbf08e…), so it seats onto the real G8F base unchanged when it lands.
- Adri's tongue stays pink. The green tongue texture in this lane is for
  the NEW model only.

## Attach points (measured on the G8F skeleton)

| System (lane) | Attach point on the new model | Measured value |
|---|---|---|
| Eye + iris mocap (Lane 2) | `lEye` / `rEye` bones; eyelid bones `lEyelidUpper/Lower`, `rEyelidUpper/Lower` (+ Inner/Outer variants) | Eyes at (0.0261, -0.0748, 1.6112) / (-0.0428, -0.0717, 1.6079) — POSE bones, NECK-JAW.json v2 (v1's 1.6834 was the wrong rest-pose value) |
| Tongue biology (Lane 3) | `tongue01`–`tongue04` bone chain; tongue texture `honeybebou_tongue_texture.png` | tongue01 (-0.0036,-0.0362,1.544) → tongue04 (-0.005,-0.0684,1.5432); green top / pink edges per TONGUE-TEXTURE-SPEC.json (Lane 3 confirms UV mapping) |
| Two-hand hook (Lane 4) | `lLipCorner` / `rLipCorner` bones; mouth width | Corners (0.0246,-0.0743,1.5453) / (-0.0348,-0.0717,1.5423); mouth width 0.0595 m; mouth center (-0.0051,-0.073,1.5438); lip anchors in PAINT-SPEC.json |
| Universal contact (Lane 5) | Full G8F skeleton (246 joints, DAZ names) + per-part collision meshes | Hair/collar/braces are separate GLBs with their own meshes — include them in the collision set as rigid/attached parts (hair follows head bone, collar follows neckLower, braces follow lowerJaw/teeth) |
| Face paint (this lane) | `honeybebou_paint_rgba.png` — toggleable RGBA overlay on the G8F face UV | Toggle = swap face material map between `face_D` (bare) and alpha-composite (painted), or bind as a second transparent material; same mechanism as the Megami glam hub (`gnm_glam_makeup_rgba.png`) |
| ARKit-52 → G8F mapping (gated) | Needs the DAZ morph library (FACS/visemes/JCMs) from the unblocked base | BLOCKED with the base; the mapping table source names come from `import_daz.api.get_morphs` on the imported figure |

## Asset inventory (this lane)

| Asset | File | Seats on |
|---|---|---|
| Face-paint layer | `honeybebou_paint_rgba.png` (+ `PAINT-SPEC.json`) | G8F face UV (1024²) |
| Curly bob + flower clips | `honeybebou_hair.glb` | Head — center (-0.0034, 0.0069, 1.591), shell r ~0.13; bob to z ≈ 1.46; bangs z 1.66, flowers z 1.645/1.675 |
| Pleated ruff collar | `honeybebou_collar.glb` | Neck — `neckLower` (0, 0.0336, 1.5028), inner r 0.085, outer r 0.145 |
| Braces | `honeybebou_braces.glb` | Teeth — upper z 1.540 / lower z 1.528, x ±0.0225, front y ≈ -0.088/-0.082; lower mesh follows `lowerJaw` pivot (-0.0047,-0.0147,1.5875) |
| Tongue texture | `honeybebou_tongue_texture.png` (+ `TONGUE-TEXTURE-SPEC.json`) | Lane 3's tongue mesh (UVs to confirm) |

## What the mechanics lanes must NOT assume

- No morphs exist on the new model yet (served GLBs carry 0 morphs; the
  DAZ library is gated). Any drive that needs shape keys must go through
  the bone rig until the base unblocks.
- The stand-in renders in this lane use Kiriko's mesh for UV/scale ONLY.
  Her baked vertex positions are a real person's likeness — never use the
  stand-in mesh as the new model's face.
- The paint layer is a texture only: it does not move with expressions
  beyond the face UVs. Extreme mouth stretch (the hook beat) will stretch
  the painted lips — that is correct behavior (the paint is ON the skin),
  and the overlined lip shape is drawn for the closed-lip pose; the hook
  beat is Lane 4's to verify visually.
