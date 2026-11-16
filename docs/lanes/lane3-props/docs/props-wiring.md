# Lane 3 — Props wiring (STAGED ONLY, not pushed, no binaries in a push)

Private personal use only. Measured 2026-11-03 with Blender 5.2.0 LTS headless

## Lighting rule (standing, Jay 2026-11-03 ~12:02 — applies to this lane from now on)

No dark lighting in any render, motion video, showcase or demo from this
lane unless Jay explicitly asks for it for that specific render. Every
future render/preview in this lane (including the phone previews still
owed in §"What is still owed") must be bright, well-lit, plain
background, subject clearly visible — no dark/moody lighting, no dark
cave/room lighting. Dark-render check 2026-11-03 ~12:03: this lane has
produced NO renders or videos so far (measurements, phone GLBs and text
docs only), so there was no dark render/video in this lane to re-render.
This rule is recorded here so the owed previews comply when made.
(`~/workspace/blender/blender-5.2.0-linux-x64/blender`), one Blender job at a
time, read-only opens — no file was saved by a measurement run. Working-copy
SHA-256 hashes below match the originals exactly, so originals are untouched.

## Reading rule for attach points (applies to every entry)

- **Prop-side anchor** = a position actually measured in the prop file
  (object origin, mesh bounding box, bone head/tail, or Empty location).
- **Character socket** (hand / pelvis / mouth / any character bone) =
  **UNMEASURED** for every prop below, unless the entry says otherwise.
  No prop file on disk contains a character rig, a socket/attach-named
  Empty, or a hand/pelvis/mouth bone, so no character socket is claimed.
  A prop-side anchor is NOT a character socket, and a mesh/bone name is
  NOT a socket. The exact block is given per entry.
- Coordinates are the file's own units, as measured. File scales differ
  between props (milking machine frame ~48 units tall; OWTBP plugs ~0.08
  tall), so a scale step is owed before any in-scene use — no scale
  factor is claimed here.

## Resumed vs newly done in this run

- **Resumed and verified (NOT redone):** working copies
  `HTST_variant2.blend`, `milking_machine_v1.02.blend`,
  `milking_machine_v1.03.blend` — SHA-256 matches
  `docs/source-sha256-before.txt` exactly — and phone copies
  `milking_machine_v1.03_phone.glb` (26,242,976 B, 17:42),
  `milking_machine_v1.02_phone.glb` (26,252,764 B, 17:44),
  `htst_variant2_phone.glb` (14,503,888 B, 17:45), each re-parsed as
  valid glTF 2.0 (joints/meshes/images below).
- **Newly done in this run:** working copies + Blender measurement for
  HTST variant 1, OWTBP, Speculum, Fusta, Cum_Geometry v3, candycorn;
  Blender measurement for both milking machines and HTST variant 2;
  Spooki character-vs-prop decision; starter-OBJ geometry measurement;
  this staged wiring doc + `collection-items-draft.json`.
- **Not done by this lane, deliberately:** no repo push; no new
  downloads (the 30 SmutBase toys are a separate parent live-browser
  queue, list only); no Lane 2A Wolf work duplicated; no phone GLB made
  for the 3 starter placeholders (that would present placeholders as
  finished props).

## 1. Milking machine v1.03 — RESUMED phone copy, NEW measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T010944.394386151Z-11-milking_machine_-_v1.03_auMRVjL.blend` (37,834,254 B)
- Working copy: `lane3-props/working-copies/milking_machine_v1.03.blend`,
  SHA-256 `2fa23e52fbc9ddd765c55396d25ee52c6efde13cfa19d9ea51c5fa1686432722`
- Phone copy: `lane3-props/phone-glbs/milking_machine_v1.03_phone.glb`,
  26,242,976 B — re-parsed: 26 meshes, 74 nodes, 1 skin, **38 joints**,
  7 images, 27 materials, 0 animations.
- File contents (measured): 39 objects, 26 meshes, **1 armature
  `Armature`, 37 bones**, 0 empties, 0 actions, 13 image slots,
  28 materials. Cups mesh: 4,352 verts, 15 shape keys.
- Joint-count note: file has 37 bones, phone copy has 38 joints — the
  extra joint is the exporter's root node (`Root` in the phone node
  list), not a 38th bone in the file.
- Prop-side coupling, measured (world, file units):
  - `Cup_L` bone: head (7.4935, 25.5878, 35.6650), tail (7.4954, 25.5878, 31.3844)
  - `Milk Emitter.L` bone: head (7.4954, 25.5878, 30.0022), tail (7.4954, 25.5878, 29.5008)
  - `Cup_R` / `Milk Emitter.R`: exact X-mirror of the above
    (Cup_R head (-7.4935, 25.5878, 35.6650)).
  - `MIlk.L` mesh centre (7.4974, 25.5878, 30.0050) agrees with the
    emitter head within 0.003. Cups mesh bbox centre (-0.0033, 25.5878, 33.4614),
    size 19.7785 x 4.7854 x 4.4072 (both cups together).
  - Frame bbox centre (0.0000, 2.2645, 26.8200), size 21.4285 x 48.3428 x 47.3133.
- Character socket: **UNMEASURED.** Block: no character rig in the
  file, no socket/attach Empty (0 empties), no hand/pelvis/mouth bone.
  The Cup_L/Cup_R bones above are the prop-side coupling only.
- Preserved, not dropped: all 26 meshes, 15 Cups shape keys, 13 image
  slots, 28 materials, the `Floor` mesh (2426.3767 x 2426.3767 — part of
  the machine file, not a stage/environment file).
- Still owed: character-side placement test against a real character
  rig (parent decision), file-unit scale step, phone preview.

## 2. Milking machine v1.02 — RESUMED phone copy, NEW measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T012015.703477615Z-17-milking_machine_-_v1.02.blend` (38,136,240 B)
- Working copy: `lane3-props/working-copies/milking_machine_v1.02.blend`,
  SHA-256 `78185011b30db3da2ed77ff2440a07ff8eeaadb616ad926b05791799060526ba`
  (unchanged after measurement — nothing was saved).
- Phone copy: `lane3-props/phone-glbs/milking_machine_v1.02_phone.glb`,
  26,252,764 B — re-parsed: 28 meshes, 77 nodes, 1 skin, **38 joints**,
  7 images, 27 materials, 0 animations. Node list includes `MilkPath.L`,
  which the v1.03 phone list does not.
- File contents (measured): 40 objects, 27 mesh objects but **203 mesh
  data blocks** (unused data blocks beyond the scene objects), **1
  armature `Armature`, 37 bones**, 0 empties, 0 actions, 17 image slots,
  27 materials.
- Load note (measured, not a corruption claim): Blender 5.2 reports
  `ERROR ShapeKey KEKey.003 has an invalid 'from' pointer ((nil)), it
  will be deleted`. The file still opens and measures. Nothing was
  saved, so no shape key was actually deleted by this run; any repair
  must happen in a working copy, original untouched.
- Prop-side coupling, measured: **identical coordinates to v1.03**
  (Cup_L head (7.4935, 25.5878, 35.6650), emitter head
  (7.4954, 25.5878, 30.0022), Cup_R mirrored; Cups/Frame/MIlk.L/MIlk.R
  bboxes identical to v1.03). One structural difference: in v1.02
  Cup_L/Cup_R parent is `Root`; in v1.03 their parent is `Reservoir`.
- Character socket: **UNMEASURED** — same block as v1.03.
- Recommendation (parent decision, not taken): prefer v1.03 as the
  canonical version — same cup geometry, no load error, fewer unused
  data blocks/images. Keep v1.02 untouched as fallback. Do not drop
  either file on this lane's say-so.
- Still owed: canonical-version decision, then the same placement and
  scale steps as v1.03.

## 3. HTST variant 2 — RESUMED phone copy, NEW measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T010559.563231068Z-7-HTST_XEc2G42.blend` (10,883,795 B)
- Working copy: `lane3-props/working-copies/HTST_variant2.blend`,
  SHA-256 `01a235d5107f7c77c11cb1667c899b75b8ed139de4845e41fcdfa73d730ba59f`
- Phone copy: `lane3-props/phone-glbs/htst_variant2_phone.glb`,
  14,503,888 B — re-parsed: 14 meshes, 104 nodes, 6 skins,
  **81 joints**, 10 images, 15 materials, 3 animations
  (`DildoK2RigAction`, `DildoK2RigAction.001`, `DildoK2RigAction.002`).
- File contents (measured): 23 objects, 15 mesh objects, **6 armatures,
  81 bones total** (Condom Packaged 2 + String 7 + DildoK2Rig 9 +
  DildoK2Rig.001 5 + DildoK2Rig.002 5 + Gag Rig 53), 0 empties,
  3 actions, 13 image slots, 15 materials.
- Mesh-count note: phone copy has 14 meshes vs 15 mesh objects in the
  file — 1 mesh fewer, not identified by name here (owed step: diff
  the mesh name lists before wiring).
- Per-piece prop-side anchors, measured (shared pieces have identical
  coordinates in variant 1 — see §4):
  - Gag piece: `Gag` mesh centre (-0.0807, -0.0771, 0.0033),
    size 0.0508 x 0.0511 x 0.0501, 3,020 verts; `Ball_gag` bone head
    (-0.1030, -0.0771, 0.0000), tail (-0.0776, -0.0771, 0.0000);
    Straps span Y -0.3256..0.2191, Rings Y -0.3418..0.0242.
  - Dildo piece (main rig): `Root` head (0.0000, -0.3123, 0.0000);
    `head` bone tail (0.0899, -0.3123, 0.4374); `meshdildoNoBalls`
    centre (0.0146, -0.3123, 0.2201), size 0.1935 x 0.1793 x 0.4421.
  - Extra dildo copies (variant 2 only): `meshdildoNoBalls.001`
    centre (0.0123, -0.6245, 0.4800), size 0.1594 x 0.1471 x 0.4772;
    `meshdildoNoBalls.002` centre (0.0252, -1.0280, 0.4420),
    size 0.2642 x 0.2335 x 0.8875.
  - `meshdildoBalls` bbox centre (-0.1016, 0.0000, 1.7661),
    size 2.0129 x 1.9345 x 3.5908 — measured as-is; it is far larger
    and more spread than the NoBalls mesh, i.e. it reads as posed,
    not rest. No cause is claimed here.
  - Condom packaged: mesh centre (0.0005, 0.1039, 0.0000),
    size 0.0552 x 0.0513 x 0.0042; string mesh centre
    (-0.0005, 0.2888, 0.0000), length 0.3076 along Y.
  - Included Candycorn (inside HTST, distinct from §8): centre
    (0.0000, -0.1630, 0.0418), size 0.0350 x 0.0353 x 0.0846, 506 verts.
  - Included Pumpkin / ToT: Pumpkin centre (-0.0379, 0.0000, 0.0009);
    ToT centre (-0.0417, 0.0434, 0.0000). Variant 2 also adds
    Pumpkin.001 centre (0.0000, -0.6226, 0.1423) and Pumpkin.002
    centre (0.0094, -1.0267, 0.1436).
- Character sockets (mouth / pelvis / hand, per piece):
  **UNMEASURED for every piece.** Block: no character rig in the file,
  no socket/attach Empty (0 empties), no hand/pelvis/mouth bone. Piece
  names above identify file pieces only, never a character socket.
- Still owed: dropped-mesh diff, canonical-variant decision vs
  variant 1, per-piece character placement tests, phone preview.

## 4. HTST variant 1 — NEW working copy + measurement, phone pre-existing

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T010309.378239299Z-6-HTST.blend` (10,588,951 B)
- Working copy: `lane3-props/working-copies/HTST_variant1.blend`,
  SHA-256 `e3dd3e665fc995776d604a403afbd356c185c0cc3bb33acd17302bb1f01d4af6`
  (identical to the source hash — original untouched).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/htst_phone.glb`,
  14,179,156 B, 10 meshes, **71 joints**, 10 images, 12 materials, 1 animation.
- File contents (measured): 16 objects, 11 mesh objects, **4 armatures,
  71 bones total** (Condom Packaged 2 + String 7 + DildoK2Rig 9 +
  Gag Rig 53), 0 empties, 1 action, 12 image slots, 12 materials.
- Per-piece anchors: identical coordinates to variant 2 for every
  shared piece (Gag, DildoK2Rig, Condom, Candycorn, Pumpkin, ToT — see
  §3). Variant 1 lacks the two extra NoBalls rigs/copies and the two
  extra Pumpkins.
- Character sockets: **UNMEASURED** — same block as variant 2.
- Still owed: canonical-variant decision (variant 1 has the
  long-standing phone copy; variant 2 has more pieces/actions), then
  the same placement steps as variant 2. Neither variant is dropped
  by this lane.

## 5. OWTBP (Overwatch plug set) — NEW working copy + measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T005902.566714316Z-3-OWTBP_ywjBsWZ.blend` (2,273,490 B)
- Working copy: `lane3-props/working-copies/OWTBP.blend`,
  SHA-256 `5c77d116165e8cce0946416ea96a6dd798cbf6d60798b17d93743ea5dc7814ac`
  (identical to source — original untouched).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/owtbp_phone.glb`,
  3,364,816 B, 11 meshes, **0 joints**, 14 images, 15 materials, 0 animations.
- File contents (measured): 11 objects, 11 meshes, **0 armatures,
  0 bones, 0 empties**, 0 actions, 14 image slots (13 packed + 1 empty
  `Render Result`), 16 materials. Blender notes the file was written
  by a newer Blender (502.45); driver warnings on shape masks only,
  non-fatal.
- Per-plug measured anchors (file units; plugs stand along +Y, base
  at Y ≈ 0, tip at bboxMax Y; the X positions are the file's display
  row layout, NOT attach positions):
  | Plug | Origin X | Base Y (bboxMin Y) | Tip Y (bboxMax Y) | Bbox centre Y | Size (X x Y x Z) | Verts |
  |---|---|---|---|---|---|---|
  | Deadlock | -0.0503 | -0.0016 | 0.0760 | 0.0372 | 0.0490 x 0.0777 x 0.0425 | 1,527 |
  | DMON | -0.1023 | -0.0016 | 0.0745 | 0.0365 | 0.0503 x 0.0761 x 0.0420 | 1,811 |
  | Hashimoto | -0.1455 | -0.0006 | 0.0841 | 0.0417 | 0.0353 x 0.0847 x 0.0350 | 4,160 |
  | Kiriko | -0.1824 | -0.0006 | 0.0841 | 0.0417 | 0.0353 x 0.0847 x 0.0350 | 4,160 |
  | Kitsune | -0.2207 | -0.0006 | 0.0841 | 0.0417 | 0.0353 x 0.0847 x 0.0350 | 4,160 |
  | MEKA | -0.2485 | -0.0014 | 0.0746 | 0.0366 | 0.0385 x 0.0760 x 0.0620 | 1,551 |
  | Null Sector | -0.2827 | -0.0027 | 0.0743 | 0.0358 | 0.0349 x 0.0770 x 0.0373 | 1,470 |
  | Talon | -0.3221 | -0.0050 | 0.0745 | 0.0347 | 0.0435 x 0.0795 x 0.0511 | 1,756 |
  | Talon Empire | -0.3682 | -0.0035 | 0.0742 | 0.0354 | 0.0421 x 0.0777 x 0.0493 | 1,989 |
  | Vishkar | 0.0000 | -0.0010 | 0.0746 | 0.0368 | 0.0408 x 0.0756 x 0.0514 | 1,409 |
  | Viskar Gem (child of Vishkar) | 0.0000 | -0.0027 | 0.0329 | 0.0168 | 0.0151 x 0.0027 x 0.0323 | 6 |
- Character socket: **UNMEASURED for every plug.** Block: no armature,
  no Empty, no socket/attach name in the file. The vertex groups
  (`Egg Head`, `Teardrop Head`, `Cone Head`, `Curved Head`, `Bead
  Head`, `Round Base Jewel`, `Round Base`, `Heart Base Jewel`) are
  shape-variant/mask groups — Hashimoto, Kiriko and Kitsune carry
  10–11 MASK modifiers each — not sockets.
- Still owed: per-plug character placement test, file-unit scale step,
  phone preview. Rig note (own-rig rule): "no rig in file" — next step
  is placement as unrigged props, not substituting another prop's rig.

## 6. Speculum — NEW working copy + measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T010730.455452597Z-9-Speculum.blend` (292,889 B)
- Working copy: `lane3-props/working-copies/Speculum.blend`,
  SHA-256 `02375777cf65d17bce8abba7da0b0cca7d9428b4a1f69c4b375bc81914df71a6`
  (identical to source).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/speculum_phone.glb`,
  208,928 B, 4 meshes, **0 joints**, 0 images, 2 materials, 0 animations.
- File contents (measured): 5 objects, 4 meshes (`top`, `bot`,
  `screw`, `nut`), **0 armatures, 0 bones**, 1 Empty, 0 actions,
  1 image slot (empty `Render Result`), 3 materials.
- Measured geometry: assembly (`top` mesh) bbox centre
  (-0.0534, 0.0024, -0.0298), size 0.1479 x 0.0409 x 0.1085;
  `bot` centre (-0.0742, 0.0000, -0.0384); `screw` centre
  (-0.0126, 0.0057, -0.0215); `nut` centre (-0.0182, 0.0154, -0.0216).
  The single Empty is named exactly `Empty`, parent `top`, location
  (-0.0100, 0.0000, -0.0214).
- Character socket: **UNMEASURED.** Block: the only Empty is generically
  named `Empty` — it names no socket, no hand/pelvis/mouth target —
  and there is no armature. Per the task rule it does not count as a
  socket. Its measured location is recorded above for a future
  working-copy socket decision (parent decision; original untouched).
- Still owed: character placement test; decide (parent) whether to
  name/add a socket in a working copy only.

## 7. Fusta — NEW working copy + measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T011258.015015859Z-14-Fusta.blend` (1,639,292 B)
- Working copy: `lane3-props/working-copies/Fusta.blend`,
  SHA-256 `851cd03ca7ca6e88e9810fdabdfc939dc863fa8ae8a82a368d1fd3a8d16a9637`
  (identical to source).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/fusta_phone.glb`,
  215,720 B, 1 mesh, **3 joints**, 0 images, 3 materials, 0 animations.
- File contents (measured): 2 objects, 1 mesh (3,113 verts, 3 mats,
  0 images), **own rig `Fusta_rig` (`Armature.006`), 3 bones**, 0 empties,
  0 actions. Rig UI script skipped headless (normal, not an error).
- Own-rig bones, measured (world, file units, chain along +Z):
  - `Bone`: head (0.0000, 0.0000, 0.0194), tail (0.0000, 0.0000, 1.0000), length 0.9806
  - `Bone.001` (parent Bone): head (0.0000, 0.0000, 1.0000), tail (0.0000, 0.0000, 4.2148), length 3.2148
  - `Bone.002` (parent Bone.001): head (0.0000, 0.0000, 4.2148), tail (0.0000, 0.0000, 4.7964), length 0.5816
  - Mesh bbox centre (-0.0005, 0.0001, 2.4099), size 0.3999 x 0.1250 x 4.7996;
    modifiers ARMATURE (`Fusta_rig`) + SUBSURF.
- Preserved oddity, not silently dropped: the mesh carries vertex
  groups `Bone.003` and `Bone.009`, which have no matching bones in
  the 3-bone rig — those weights currently drive nothing.
- Hand/grip socket: **UNMEASURED.** Block: no Empty, no grip/handle
  bone name in the file. Prop-side anchors are the chain ends only:
  base = `Bone` head (z 0.0194), tip = `Bone.002` tail (z 4.7964).
  Which end is held is NOT named in the file and is not assigned here.
- Still owed: hand placement decision, 3-bone bend test, phone preview.

## 8. Cum_Geometry v3 — NEW working copy + measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T011045.971987371Z-12-Cum_Geometry_v3_by_Ren_Ceifer.blend` (149,250 B)
- Working copy: `lane3-props/working-copies/Cum_Geometry_v3.blend`,
  SHA-256 `cd3ae52f97e7bdf2ddba1ba01cea9b54bed15abb2bffb26035c6f34ef2827d81`
  (identical to source).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/cum_geometry_phone.glb`,
  95,532 B, 2 meshes, **0 joints**, 1 image, 2 materials, 0 animations.
- File contents (measured): 4 objects, 2 meshes, **0 armatures,
  0 bones, 0 empties**, 0 actions, 2 image slots, 3 materials.
  `check_rim_dark.jpg` is packed, 512x512; the other slot is an empty
  `Render Result`.
- Measured geometry: `Cubo.001` centre (-0.6083, -2.0549, 0.6283),
  size 2.6791 x 2.6791 x 2.6791, 8 verts; `Cubo.012` centre
  (0.1447, -1.6373, 1.3941), size 1.5516 x 2.0863 x 1.4769, 42 verts,
  NODES modifier.
- Effect placement on a character: **UNMEASURED.** Block: no character
  rig or reference in the file, no socket, no Empty.
- Still owed: placement test on a character (working copy only),
  phone preview. This is effect geometry, not a handheld prop — do not
  wire it a hand socket.

## 9. Candycorn (standalone) — NEW working copy + measurement

- Source: `browser_downloads/sess-1454347494/browser-download-20261103T005654.459786345Z-0-candyshop_candycorn_1_0_0.blend` (132,748 B)
- Working copy: `lane3-props/working-copies/candycorn.blend`,
  SHA-256 `5711978059cf8e2d6d8d9e4ed6fbc125076a0841ef0bb8a5c746976f65cea0f8`
  (identical to source).
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/candycorn_phone.glb`,
  6,560 B, 1 mesh, **0 joints**, 0 images, 1 material, 0 animations.
- File contents (measured): 3 objects, 1 mesh `CandyCorn` (100 verts,
  1 material used; 2 material data blocks in file), **0 armatures,
  0 bones, 0 empties**, 0 actions, 1 image slot (empty `Render Result`),
  modifiers MIRROR + SUBSURF.
- Measured geometry: origin (0.0000, 0.0000, 0.0000), bbox centre
  (0.0000, 0.0000, 0.9325), size 1.2987 x 0.6848 x 2.0952, standing
  along +Z (bbox Z -0.1151..1.9801).
- Do NOT merge with HTST's Candycorn: different object (HTST's is
  506 verts, 0.0350 x 0.0353 x 0.0846). Different scale, different mesh.
- Character socket: **UNMEASURED.** Block: no rig, no Empty, no socket
  name in the file.
- Still owed: character placement test, scale step, phone preview.

## 10. Spooki — DECISION: CHARACTER, not a prop

- Source zip (listed, not extracted by this lane):
  `browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip`
  (9,289,900 B, 46 entries, zip test clean), containing
  `Spooki - Public Release/Spooki.blend` (12,491,752 B) plus body, hair,
  eyes, brows, lashes, teeth, flame, sweater, panties and fabric texture PNGs.
- Phone copy (pre-existing, re-parsed): `all-models-work/phone-glbs/spooki_phone.glb`,
  2,706,916 B, 11 meshes, 327 nodes, 1 skin, **284 joints**, 1 image,
  10 materials, 0 animations.
- Evidence for CHARACTER: meshes named Spooki-Body, Spooki-Eye.L/.R,
  Spooki-Brows, Spooki-Flame, Spooki-Hair, Spooki-Lashes, Spooki-Panties,
  Spooki-Shirt, Spooki-Sweater, Spooki-Teeth; a 284-joint full-body rig
  with breast, arm, elbow, hand and finger control bones
  (`breast.L/R`, `control-breast.l/r`, `control-hand.l/r`,
  `control-fingers.l/r`, finger chains). That is a rigged figure, not
  a handheld prop.
- Consequence: NO prop attach measurement applies. Spooki is NOT a
  collection prop item in `collection-items-draft.json`. Owed work
  belongs to a character lane: open/measure the source .blend, bone-map
  the 284 joints. The phone copy already exists; no new phone copy
  was made by this lane.

## 11. Starter-kit placeholders — measured geometry only, NOT finished props

- Files: `free-makeown-starter-kit/starter-prop-1-rounded-handle.obj`
  (8,761 B, 192 verts, bbox 0.7000 x 2.0000 x 0.7000),
  `starter-prop-2-bat-shape.obj` (10,419 B, 224 verts,
  0.6400 x 2.0000 x 0.6400), `starter-prop-3-wand-shape.obj`
  (10,388 B, 224 verts, 0.5200 x 2.0000 x 0.5200). All span Y -1.0..1.0.
- Status: **PLACEHOLDER, not finished props.** No rig, no Empty, no
  phone GLB — none was made, deliberately, so a placeholder is never
  presented as a finished toy. Character socket: UNMEASURED (OBJ, no
  rig/empty).
- Still owed: replace each with a real prop, or finish it as an
  original — then it gets a real working copy, rig check and phone copy.

## 12. 30 SmutBase toys — LIST ONLY, not downloaded

- Manifest: `finish-everything/props/props-30-manifest.json`
  (35 entries with duplicates, every entry `NOT_DOWNLOADED`,
  `wired: false`, per the inventory). None of the 30 are on disk.
- This lane downloaded nothing and claims none of them. They remain
  on the separate parent live-browser queue. Listed here only so the
  collection draft does not silently imply they exist.

## 13. Wolf — OVERLAP NOTE, not duplicated (Lane 2A)

- Wolf women's version: still zipped, inner rig unmeasured.
  Wolf werewolf GLB: parses but has 0 skins / 0 joints (no rig in it).
- No wolf phone copy was made and no wolf file was measured by this
  lane. Wolf work stays with Lane 2A; this note exists only so the
  overlap is plain, not hidden.

## Phone-copy status after this run

Every on-disk prop now has a phone copy: milking v1.03 (new, resumed),
milking v1.02 (new, resumed), HTST v2 (new, resumed), HTST v1
(pre-existing), OWTBP, Speculum, Fusta, Cum_Geometry v3, candycorn
(all pre-existing, re-parsed). Remaining phone copies owed: NONE for
on-disk props — except the starter placeholders (intentionally none,
see §11) and the wolf files (Lane 2A, see §13).

## What is still owed, whole lane

1. Character-side placement for every prop (§1–§9): needs a real
   character rig + a parent decision per prop. Nothing here invents it.
2. Canonical-version decisions: milking v1.03 vs v1.02; HTST v2 vs v1.
3. HTST dropped-mesh diff (phone 14 meshes vs file 15 mesh objects;
   same -1 pattern in variant 1: phone 10 vs file 11).
4. File-unit scale step per prop before in-scene use.
5. Phone previews for all phone copies.
6. Spooki bone map (character lane, not this lane).
7. Starter placeholders replaced or finished as originals.
8. The 30 SmutBase toys (parent live-browser queue) and any repo
   landing (parent decision — this lane staged text only, no push).

## Raw measurement files (this run, read-only Blender output)

`lane3-props/docs/measure-candycorn.txt`,
`measure-Speculum.txt`, `measure-Fusta.txt`,
`measure-Cum_Geometry_v3.txt`, `measure-OWTBP.txt`,
`measure-HTST_variant1.txt`, `measure-HTST_variant2.txt`,
`measure-milking_machine_v1.03.txt`,
`measure-milking_machine_v1.02.txt`, plus `measure.py` (the script used).
