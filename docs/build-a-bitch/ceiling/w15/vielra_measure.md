# Vielra — measurement + morph audit (W15, 2026-11-16)

Measured from her own in-repo source files with the same instruments as the
top-five ranking (`measure_glb.py` + Blender 5.2.3 headless). All numbers
below are from this lane's runs, in
`_ceiling-100-20261116/build/w15-vielra/out/`.

## Served GLB — `examples/vielra/Vielra.glb`

| Field | Value |
|---|---|
| Size / sha256 | 20,993,740 B / `2e2890c6…` (matches R6 record) |
| Verts / tris | 57,834 / 93,010 |
| Meshes / skins / joints | 8 / 8 × 920 (distinct joints 920) |
| Animations | 0 |
| Images | 26 |
| Generator | glTF-Transform v4.5.1, `EXT_meshopt_compression` (GLB JSON weight counts unreadable — Blender read required, done) |
| Morphs RAW | 1,965 |
| Morphs UNIQUE names | 219 |

RAW 1,965 = 218 names × 9 primitive slots (body.006 8×218 + body.008 1×218)
+ "Key 1" ×3 (Sphere.027). body.006 and body.008 target-name sets are
identical.

## Joints — 920 distinct

MCH 340 / bare 235 / ORG 174 / DEF 171. Distinct control bases 189
(layer/side/segment/driver stripped). DEF face bones 98.

Blender-measured weighted verts on "body of elf" (DEF face): brow 634,
cheek 1,277, chin 839, ear 1,508, eye 51, forehead 649, jaw 2,005, lid 1,304,
lip 1,149, nose 959, teeth 2,221, temple 456, tongue 442.

- Breast: DEF-breast.L 761 verts / R 757 verts — closes R6 gap 4.
- NO butt/glute joints — confirms R6 gap 3.
- Face forward is −Y in Blender coords; head bone ≈ (0, 0.013, 1.347);
  eye height z ≈ 1.416.

## Source blend — release `model-intake-20261108`

`Vielra.blend` 90,450,047 B, sha256 `c03b21e6…` — MATCHES the release
`model-intake-models-SHA256SUMS.txt`. `Vielra.zip` 456,993,781 B in the same
release.

- "body of elf" mesh: 20,038 verts, 219 shape keys (relative, **0 drivers**),
  169 vertex groups. "ELF BREASTS PHY": also 219 keys. eye.003: 2 keys.
- rig.015: 920 bones. metarig.014: 174 bones. 0 actions. Only text block:
  `rig.015_ui.py.001`.
- Source images: 39 total, 0 packed, 36 missing (`//textures/` relative
  paths) — source-blend renders would be untextured; the GLB import
  (embedded textures) is the render path.
- Licence: CC0 1.0 (BBiyagi via SmutBase) per R6/D-MAP; no licence text
  inside the blend.

## Morph audit — 219 unique names (camelCase-aware)

| Role | Count | Notes |
|---|---|---|
| Expression | **0** | No face/expression morphs exist. The 1,965 count is body/anatomy morphs, not face. |
| Mouth-adjacent | 1 | "tongue" — measured 0.0 mm displacement at value 1.0 (no-op, not mapped) |
| Body | 179 | anatomy-region 64, shape/other 115 |
| Corrective | 37 | XtPM_* 35 + 2 "Fix" (`Labia Majora_Front Fix`, `Urethra_Wide Open_Clit Fix`) |
| Unclassified-orphan | 2 | "Key 1", "Key 218" |

Consequence: ARKit-52 maps to her Rigify FACE BONES, not morphs — the same
bone-driven pattern as Adri's mapping. No morph is joint-driven in the
source either (0 drivers), so the corrective role is by name/function only,
not driver linkage.

## Face-bone probes (this lane)

- probe2 — DEF rotations, GLB import (96 bones): DEF-jaw rot X → chin down
  (centroid z −2.0 mm per 0.2 rad); DEF-jaw rot Z → pure lateral; DEF-tongue
  rot X → tip up 7.07 mm; DEF-eye.L rot X → eyeball down 2.62 mm, rot Z →
  lateral 2.61 mm (eyeLook: X vertical, Z lateral); lid/lip DEF rotations
  weak (~1.5–3.4 mm max per 0.2 rad).
- probe3 — control-bone rotations, source blend (99 bones): almost nothing
  (≤~1 mm) except jaw_master rot X (chin −13.4 mm per 0.2 rad).
- probe4 — control-bone translations, source blend (99 bones): Rigify face
  controls are location-driven — translating a control 1 cm moves its local
  patch ~1:1, whole-head centroid barely moves (locality confirmed).
- probe6 — DEF-bone translations, GLB import (96 bones): the clean drive
  signal for patch bones — 1 cm moves the bone's own patch ~5–10 mm
  (e.g. DEF-brow.T.L local Y → up 5.6 mm; DEF-cheek.B.L local X → forward
  5.1 mm; DEF-jaw local Z → down 6.45 mm; DEF-tongue local Y → forward
  9.76 mm). Segment bones with <10 strongly-weighted verts excluded as too
  noisy (brow .002/.003/.004, lid .001–.003).
- Segment ranking by DEF bone-head |x|: brow.T.L inner=.003 → outer=base;
  brow.B.L inner=.004 → outer=base; lid.T.L outer=base → inner=.003;
  lid.B.L inner=base → outer=.003.

## Right-eyeball gap (found this lane)

`eye.003` (GLB mesh `Sphere.027`, 384 verts, x range 0.0164–0.0468, all +X)
is ONLY the left eyeball, single instance, no negative-scale node. The
source blend's eye.003 carries a Mirror modifier (not applied on the
`export_apply=False` GLB export), so the served GLB shows one eyeball.
Render plan used: re-add a Mirror modifier (with vertex-group mirroring)
to eye.003 at render time only. DEF-eye.R rotates ~nothing visible in the
served GLB as shipped.
