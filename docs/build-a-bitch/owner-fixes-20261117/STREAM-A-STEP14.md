# Stream A — Step 14 report (2026-11-17)

Da'Ree re-shoot with v3 GLBs + fixed tools blend, filmstrip gate, and the
owed Blender reads (Mae hair COLOR_0, Scarlett + Vielra visual checks,
Megami bangs candidate visual gate). Follow-up to PR #243 (merged
2026-11-17T15:40:10Z, merge `8f034f82b3645ae8c9a7493c421950eff4b3e7c2`).

## 1. Tools-blend probe (daree-tools.blend, 53,315,347 B)

All three dupes confirmed present: **WaterCasteNeck** (mesh
Genesis8Female.004, 2046 verts), **Mouth** (mesh Genesis9Mouth, 5079
verts), **T'AU** (mesh Genesis8Female, 17,905 verts). 54 mesh objects.
Face material factor was [0.8, 0.8, 0.8, 1.0] (grey-white, not tan).

## 2. Tools-blend fix — three rounds

**Fix #1 FAILED** (`ReferenceError: StructRNA of type Mesh has been
removed` — mesh name read after `bpy.data.meshes.remove(m)`). Dupes were
deleted but the Face fix + save never ran.

**Fix #2 SUCCEEDED** (`daree-tools-fixed.blend`, 51,304,895 B): dupes
deleted (WaterCasteNeck, Mouth, T'AU; meshes Genesis8Female,
Genesis8Female.004, Genesis9Mouth removed); Face tree before showed
Metallic/Roughness ← SEPARATE_COLOR ← TEX_IMAGE `FSLulsShadowShmr10a`
(the RED blush map, confirmed in the tools blend too); Face after:
base_color [0.8, 0.68, 0.6, 1.0] TAN, metallic 0, roughness 0.5, all
unlinked; bad tex nodes removed (`Mark`, `FSLulsShadowShmr10a`); Face.001
removed; mesh objects 54 → 51; remaining dupes [].

**The face still rendered BLUE** in the fixed blend (probe #2: 4,523
blue-dominant pixels in the face region, mean RGB [106, 113, 143]).
Probe #3 found the smoking gun: Face BSDF **Specular Tint =
[0.929, 2.766, 5.0, 1.0]** (blue, B = 5× R — the GLB's
specularColorFactor carried into the .blend import). The v3 GLB fix had
rebuilt Face as plain PBR (specular/clearcoat dropped) — the walk face
was tan; the tools-blend fix had left the specular path intact.

**Fix #2b (specular tint)** neutralised Specular Tint to [1, 1, 1, 1]
(`daree-tools-fixed2.blend`, 51,129,061 B) — but the head render was
**still blue**. The specular tint was not the (only) cause.

**Fix #3 SUCCEEDED** (`daree-tools-fixed3.blend`, 51,128,557 B): removed
the Normal chain (NORMAL_MAP + `skin-5_normal` + MAPPING). Face is now
plain PBR, zero texture nodes — exactly mirroring the v3 GLB Face.
Head render: **blue GONE** (cheek mean [126, 127, 128], R = G = B).

**Face A/B (same framing/lighting):** the v3 GLB Face material and the
fixed3 blend Face material are IDENTICAL in every Principled BSDF input
(base [0.8, 0.68, 0.6], metallic 0, roughness 0.5, specular tint white,
specular IOR 0.5, coat 0, nodes only [BSDF_PRINCIPLED, OUTPUT_MATERIAL]).
The remaining render difference (GLB face warm tan, blend face pale
grey-white) is mesh normals / pose / studio-light angle — the two figures
face OPPOSITE directions (GLB −Y, blend +Y) under a fixed studio key
light — not a material defect. The face fix is complete at the material
level.

Fixed blend (work artifact, home is the w17 tooling workdir, NOT this
repo — hash + path recorded here):
`/tmp/streama-step14/daree-tools-fixed3.blend`, 51,128,557 B.
Original `daree-tools.blend` untouched.

## 3. Re-shoot v2 (fixed3 blend) — filmstrip gate PASSES

`daree-reshoot-v3.mp4` — 724,878 B, 1280×720 @ 24 fps, 81 frames,
3.375 s, sha256
`c772c0a0c45db69c7f3b9453f0d64960868afaced6a700018e56144815f03902`
(0 zero-byte frames; framing gates all pass in shoot.json).

- **Full motion arc watched** (every 6th frame, 14 thumbs): walk — ONE
  figure on the gold disc, legs alternate; knee — single leg; elbow —
  single figure; hand — single white-gloved hand, fingers curling.
  **Double defect GONE.**
- **Knee, frame 59 (full bend, own-eyes):** shin folds BACKWARD,
  foot/boot up BEHIND, heel toward buttocks — **anatomy CORRECT**.
  (Minor white fragment at the fold — source weights, not a gate
  failure, same as the first re-shoot.)
- **Elbow, frame 68 (90°, own-eyes):** forearm folds FORWARD toward the
  chest, white glove at chest — **direction CORRECT**.
- **Walk face, frame 24 (own-eyes):** TAN.
- **Tools-blend face, frame 68 (own-eyes):** pale grey-white, **NOT
  blue** (0 blue-dominant pixels in the face box). Blue defect FIXED.
  Residual: the tools face is paler/cooler than the walk face's warm
  tan (lighting-angle cause, §2) — for the owner to judge side by side.

## 4. Owed Blender reads — all answered

Sources (hashes match the A2 audit exactly): `examples/vielra/Vielra.glb`
(`2e2890c6…`), `examples/scarlett/Scarlett.glb` (`b09a40ca…`),
`examples/maeokyra/MaeOkyra.glb` (`35c3d900…`, 6,563,484 B).

### Mae hair COLOR_0 — answered definitively
All 8 hair meshes carry COLOR_0 mean **exactly [1.0, 1.0, 1.0, 1.0]**
(CORNER, white): `_BackHair.002` (8,914 verts), `BackHair` (2,400),
`FrontHair` (1,480), `FrontSideHair` (1,326), `SideHair1` (2,004),
`SideHair2` (1,917), `SideHair3` (300), `UnderStrand` (3,310).
**No hidden hair colour exists in the GLB.** The hair is white because
the material has NO factor, NO texture, and white COLOR_0. A fix needs
an owner/source reference colour; none exists in the source. (Mae head
renders framed wrong — camera inside the hair / at the crotch, Mae rig
orientation differs — recorded as a framing failure; the COLOR_0
verdict stands on the numbers.)

### Scarlett — visual check, both defects confirmed
Hair renders **flat white-grey** (empty `Hair` mat = default white).
Skin renders **BLACK / metallic-mirror** (face black, white eyeball) —
the A3 flag confirmed visually. No fix built (needs reference colours).

### Vielra — visual check
Hair is **textured** and renders pale iridescent blue-white with
rainbow strand streaks — **NOT "white gold"** as the mat name
(`hair long.white gold`) says; name-vs-colour mismatch confirmed.
Skin (`gen of elf.dark`) renders **warm brown — looks correct**; the
grey-base suspect is **cleared** visually.

### Megami bangs candidate v1 — VISUAL GATE PASSES
Bangs are now **BLACK, strand-textured**, falling across the forehead —
**no flat-white mass**. (The cap renders white in Workbench because
TEXTURE mode shows the white Cap texture and ignores the 0.011 factor;
in three.js texture × factor = near-black. Workbench artifact, not a
GLB defect.)

## 5. Residuals (honest, not built)

- Da'Ree SuitMAT base/metRough look SWAPPED + Gold metal base =
  `normal ` map (orig AND v3) — follow-up, not built; v3 stays the
  re-shoot baseline.
- Mae outfit `Part.2` / `Part.4` base = own NORMAL maps (blue) — not
  built.
- Scarlett skin (grey Mask base + RED metRough) + hair (empty mat) —
  needs reference colours; not built.
- Da'Ree tools-blend face paler/cooler than the walk face (§2–§3) —
  lighting-angle residual; owner judges.
- Mae head renders need re-framing (rig orientation) if a visual is
  wanted later.
- Torso/Legs/Arms in the v3 GLB still carry the blue specular tint
  [0.929, 2.766, 5.0] + Metallic 1.0 / Roughness 1.0 + ToonT/G8
  texture chains — the v3 fix rebuilt Face mats only; body skin renders
  tan via its linked textures.
