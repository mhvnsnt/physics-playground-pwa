# Pond boots — RESTORED FROM THE ORIGINAL (not the shipped file)

## What was wrong before, and why

Every earlier Pond fix worked from the **shipped GLB imported into Blender**.
That file never had boots: its "boots"-labelled piece (`Mesh0000_003`)
sat at hip height with only hip/leg weights and was a crotch piece, and
restoring it recreated a crotch blob with bare feet. The boots live in the
**original SmutBase file**, which is not the shipped GLB.

## Original found — where, exactly

- **All-downloads todo, item 36:** "Tsuyu Asui", creator **leonite**,
  32.65 MB, status was "URL NOT RECOVERED", not_started
  (`~/workspace/all-downloads-100-push/docs/all-urls-todo.md` line 176).
- **Physique Lab models record** (`cleanui-test/content/models.json`,
  Pond entry): "SmutBase intake via Western Heart (roster/tsuyu-asui)".
- **Western Heart intake record** (`mhvnsnt/Western-Heart`,
  `roster/tsuyu-asui/CANON.md` + `PARTS.md`): "Model (SmutBase intake
  2026-10-22)", source `.blend` at
  `roster/tsuyu-asui/intake/Tsuyu Asui IK/`, with separate modeled meshes:
  body (`OBtsuyu`), bodysuit (`OBsuit`), **boots (`OBboots`)**, gloves,
  belt, mask, goggles, hair (`OBHair`). PARTS.md maps the shipped GLB's
  `Mesh0000_003`/`Mesh0000_004` to `OBboots` fragments — but in the shipped
  GLB those fragments lost their foot placement and weights; in the
  original they are feet.
- **No SmutBase project URL survives in any of these records.** The todo
  row has no URL column filled, and the Western Heart intake records name
  the source file and intake date but no `smutba.se/project/...` link.
  So the original was recovered from the Western Heart intake copy of the
  SmutBase file — the exact place Jay's models record points to — not from
  a guessed SmutBase URL. No URL is invented here. If Jay wants the
  smutba.se link itself added to the record, it must come from his sent
  links; the 186-URL SmutBase set searched contains no Tsuyu/Pond title
  (see "Searched and not found" below).
- **File pulled, byte-verified against the repo listing:**
  `roster/tsuyu-asui/intake/Tsuyu Asui IK/Tsuyu Asui IK.blend`,
  **14,248,117 bytes** (matches the repo listing exactly),
  SHA-256 `034d0972eafd2f9fb8766b8af9d92115b577ae0c49ac31d915bd42cabcfc2d05`.
  Downloaded with the signed-in git tool (Jay authorised the sign-in
  2026-11-04); the MCP text route was NOT used for the binary.
  Local copy (source, untouched):
  `wh-source/intake/Tsuyu Asui IK.blend`.
  Textures from the same intake folder, sizes matching the repo listing:
  `boots_Base_color.png` 1,163,402 B, `boots_Roughness.png` 747,163 B,
  `suit_Base_color.png` 1,816,505 B, `suit_Roughness.png` 1,748,546 B,
  `Tsuyu_skin.png` 145,979 B, `skin_face.png` 365,230 B,
  `penis.png` 119,133 B. All images are also **packed inside the .blend**.

## Boots proof (original .blend, Blender 5.2, audit on a copy)

- Object **`boots`**, 3,084 verts, world bbox X −0.546…0.546,
  Y −0.661…0.277, **Z −0.187…1.44** — feet and lower legs on a figure
  Z 0…4.05. At the feet, not at hip height.
- Armature **`tsuyu rig`**, 224 bones, incl. `foot.L/R`, `toe.L/R`,
  `shin.L/R`, `thigh.L/R`, `Knee.L/R`.
- Boots vertex weights (the check the shipped fake fails):
  `foot.L` 1,224 verts max 0.99, `foot.R` 1,224 max 0.99,
  `toe.L` 934 max 0.92, `toe.R` 934 max 0.92,
  `shin.L` 785 max 1.00, `shin.R` 785 max 1.00,
  `Knee.L/R` 162 max 0.69, `thigh.L/R` 200 max 0.98.
  Real foot/toe weights — the shipped piece had none.
- Material **`tsuyu-boots`**, image nodes packed 2048×2048:
  `boots_Base_color.png` + `boots_Roughness.png`.
- In the GLB export the boots mesh is named **`Cube`** (its mesh-data name
  in the original; object name is `boots`, material `tsuyu-boots`,
  3,814 POSITION verts after export splitting). That is the boots mesh,
  not a stray cube — verified by material + vertex count mapping.

## Corrected build (working copy only, original untouched)

Working blend: `pond_boots_work.blend` (copy of the original).
Character meshes kept, all with the original rig:
`tsuyu` (body), `suit`, `boots`, `gloves`, `Hair`, `Body_google.dmx`
(goggles), `Body_mask.dmx` (mask), `Body_belt.dmx` (belt).
Rig helpers (`face_template`, `mouth_template`, `directional`, `switch`,
`up/down`, `WGT-*`) excluded from renders and export.

Differences restored vs the shipped version, by name:
- **Boots ON** — black thigh boots, gold trim, green frog feet (see
  stills). Bare feet gone.
- **Hair** — dark green, textured (`hair` 1024×512, packed). Shipped:
  pale, flat colour, no image.
- **Goggles** — brown (`googles_mask` 512×512, packed). Shipped: pink,
  flat colour, no image.
- **Eyes** — textured (`eyes` 512×256, packed). Shipped: flat colour.
- **Belt** — textured (`outfit` 2048×2048, packed). Shipped: flat colour.
- **Bodysuit** — textured (`suit_Base_color` 2048×2048, packed).
- **Wedge / crotch blob GONE** — the shipped wedge was the original's
  `Penis` mesh made visible and distorted. In the original, `Penis` and
  `Bulge` are both `hide_render=True` (author-hidden); the corrected
  build keeps them hidden and they are **absent from the exported GLB**
  (verified: no Penis/Bulge mesh in the GLB). Nothing was deleted from
  the original file.
- **Rig difference, stated plainly:** the original rig has 224 bones
  (IK + face bones); the shipped file's rig was a 52-bone Mixamo-style
  skeleton. The staged GLB keeps the **original 224-bone rig** — the
  game side must use this rig, not the old 52-bone mapping. Figure
  height is the original ~4.05 units; the game already handles Western
  Heart-scale figures (the WH intake GLB is the same scale), but the
  scale must not be silently changed here.

## Proof (bright background, Cycles, denoising ON)

- Front still, 720×720, 128 samples: `renders/pond_boots_front.png`
- 3/4 still, 720×720, 128 samples: `renders/pond_boots_q34.png`
- Motion video, 640×640, 32 samples, 31 frames, 3/4 camera:
  `pond_boots_motion.mp4` — step-in-place on the original rig
  (`PondStep` action, frames 1–31, loop closes at rest pose).
  This is a **motion proof, not a finished walk cycle**: it proves the
  boots stay attached to the feet through leg swings, with no floating,
  no detachment, no bare feet. A finished walk is separate work.
- GLB re-import check still: `renders/pond_boots_glb_front.png`
  (rendered from the exported GLB, same camera) — proves the export kept
  the boots and textures. Blend vs GLB front still: mean absolute pixel
  difference 0.118, only 132 of 518,400 pixels differ by more than 10 —
  essentially identical, same PASS bar as the earlier Blender-first test.

## Export fix found during proof (mask modifiers do not export)

The first GLB export looked wrong in its own check still: skin-coloured
feet showed over the frog feet. Cause, measured: the original body has
Mask modifiers the glTF exporter does not apply — `Bootshide` hides
2,280 body verts at Z −0.025…0.442 (the feet), `suit hide` hides 10,613
body verts under the suit, and the suit's `boots hide` hides 2,068 suit
verts under the boots. The exporter shipped the full unmasked body, so
the body's feet rendered through the boots.
Fix, working-copy only (`pond_boots_export.blend`, original untouched):
the masked verts were deleted in Edit mode (all mask-group weights are
exactly 1.0, so deletion = exactly the mask), which preserves the shape
keys for the remaining verts — body 20,911 → 5,730 verts, suit
12,403 → 10,230 verts, shape keys kept (body 66 morphs + base, suit
9 morphs + base in the GLB). The mask modifiers could not simply be
"applied": Blender refuses to apply a modifier on a mesh with shape
keys, which is why the Edit-mode deletion was used. The re-exported GLB
below is the fixed one; the first 17 MB export was superseded and is
not staged.
Note: on GLB re-import Blender lists one extra `Icosphere` object that
is not in the GLB's own mesh list (8 meshes) and does not render — an
importer-side placeholder, not shipped content.

## Side-by-side vs Jay's sheet (left column = SOURCE clean .blend)

| Sheet (SOURCE) | This build | Match? |
|---|---|---|
| Dark green hair | Dark green, textured | Yes |
| Brown goggles on forehead | Brown goggles on forehead | Yes |
| Green suit, black + gold trim | Green suit, black + gold trim | Yes |
| Belt at waist | Belt at waist | Yes |
| Black thigh boots, gold trim | Black thigh boots, gold trim | Yes |
| Green frog feet | Green frog feet | Yes |
| Smooth suit crotch, no wedge | Smooth suit crotch, no wedge | Yes |
| White gloves | White gloves | Yes |

Remaining differences from the sheet, honestly:
- My stills frame the figure smaller (camera farther) than the sheet's
  tight crops — same figure, different framing, not a model difference.
- The sheet's source column is a Cycles rest-pose render; mine is the
  same rest pose, same lighting style (bright, plain background).
- No frog hat: the Western Heart intake record confirms a frog hat was
  **never modeled** in the source — there is no hat mesh to restore.
  (The sheet's source column also shows no frog hat.)

## Staged files (NOT landed — parent lands after Jay sees the proof)

- `pond_boots.glb` — **11,763,020 B**,
  SHA-256 `212050a6bfdc3552b5d013492046faa316e9865e3ae7dc15a61042b2a21c8bd1`
  (8 meshes, 1 skin / 224 joints, `PondStep` animation 674 channels,
  10 images incl. boots/suit/hair/eyes/goggles/outfit/skin,
  body 66 morphs, suit 9 morphs). This is the mask-fixed re-export;
  the first 16,925,340 B export (SHA `4dd016c3…`) is superseded.
- `pond_boots_work.blend` — working copy with `PondStep` action
  (masks intact, as in the original).
- `pond_boots_export.blend` — export copy with masked verts deleted
  (see export fix above).
- `pond_boots_motion.mp4` (46,080 B — 31 frames, 640×640, 12 fps, 2.58 s,
  SHA-256 `594cb8ac4bf53e79de9f8c5271b59edf6f541eeb3baca8f76cb34eeeba0cfb80`),
  `renders/pond_boots_front.png`,
  `renders/pond_boots_q34.png`, `renders/pond_boots_glb_front.png`,
  `renders/pond_boots_side_by_side.png`.
- This report: `BOOTS-REPORT.md`.

## Searched and not found (no guessing)

- Titled SmutBase inventory, user-sent 186-URL list, download queue,
  snapshot titles: no Tsuyu/Pond/Frog title row.
- Local disk: no `Tsuyu Asui IK.blend`, no `boots_Base_color.png`
  before this pull — only shipped-derived GLBs/blends (which is why the
  earlier work found no boots).
- GitHub code search for Tsuyu/Pond/leonite in Western-Heart returned
  0 hits on every query — that search is unreliable here; the intake
  folder was found by direct directory listing instead, which is the
  evidence used above.

## Still owed / decisions for parent

- SmutBase project URL for Tsuyu Asui: not in any record checked; do
  not invent one. If Jay supplies it from his sent links, add it here.
- Landing: parent only, after Jay approves the proof. The old served
  `examples/pond/Pond.glb` (7,053,488 B, pre-fix, bare feet + wedge)
  must be replaced, not kept alongside, or the game will keep serving
  the messed-up version.
- Game rig mapping: 224-bone original rig vs the old 52-bone mapping —
  needs a game-side check before the staged GLB is wired in as a
  playable character.
