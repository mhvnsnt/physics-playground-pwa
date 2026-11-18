# STACK-COMPAT — Honeybebou NEW MODEL (G8F) × mechanics lanes

Owner final split (2026-11-17 ~19:25 EST): the mechanics are PROVEN ON ADRI
(the example videos are shot on Adri), and the NEW G8F Honeybebou model
carries the FULL STACK too — all physics/mechanics AND the aesthetics.
This doc is the contract so the mechanics lanes' systems port onto the new
model once the DAZ base unblocks and the likeness exists. Nothing here
re-implements a mechanic; it names the attach points.

## Status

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
| Eye + iris mocap (Lane 2) | `lEye` / `rEye` bones; eyelid bones `lEyelidUpper/Lower`, `rEyelidUpper/Lower` (+ Inner/Outer variants) | Eyes at (±0.0345, -0.0524, 1.6834); vergence = per-eye rotation, no geometry change needed |
| Tongue biology (Lane 3) | `tongue01`–`tongue04` bone chain; tongue texture `honeybebou_tongue_texture.png` | tongue01 (0,-0.033,1.6104) → tongue04 (0,-0.0644,1.6177); green top / pink edges per TONGUE-TEXTURE-SPEC.json (Lane 3 confirms UV mapping) |
| Two-hand hook (Lane 4) | `lLipCorner` / `rLipCorner` bones; mouth width | Corners (±0.0298, -0.0686, 1.6195); mouth width 0.0595 m; lip anchors in PAINT-SPEC.json |
| Universal contact (Lane 5) | Full G8F skeleton (246 joints, DAZ names) + per-part collision meshes | Hair/collar/braces are separate GLBs with their own meshes — include them in the collision set as rigid/attached parts (hair follows head bone, collar follows neckLower, braces follow lowerJaw/teeth) |
| Face paint (this lane) | `honeybebou_paint_rgba.png` — toggleable RGBA overlay on the G8F face UV | Toggle = swap face material map between `face_D` (bare) and alpha-composite (painted), or bind as a second transparent material; same mechanism as the Megami glam hub (`gnm_glam_makeup_rgba.png`) |
| ARKit-52 → G8F mapping (gated) | Needs the DAZ morph library (FACS/visemes/JCMs) from the unblocked base | BLOCKED with the base; the mapping table source names come from `import_daz.api.get_morphs` on the imported figure |

## Asset inventory (this lane)

| Asset | File | Seats on |
|---|---|---|
| Face-paint layer | `honeybebou_paint_rgba.png` (+ `PAINT-SPEC.json`) | G8F face UV (1024²) |
| Curly bob + flower clips | `honeybebou_hair.glb` | Head — center (0, 0.0175, 1.645), shell r ~0.128; bob to z ≈ 1.47 |
| Pleated ruff collar | `honeybebou_collar.glb` | Neck — `neckLower` (0, 0.0394, 1.5557), inner r 0.064, outer r 0.190 |
| Braces | `honeybebou_braces.glb` | Teeth — upper z 1.6275 / lower z 1.6135, x ±0.0225, front y ≈ -0.080 |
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
