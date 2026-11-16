# Western Heart intake audit for Physique Lab models

**Audit only. No pushes, no file moves, no Blender rendering, private only.**
**Date:** 2026-11-04. **Method:** read-only inspection of files already on disk
(GLB JSON chunks parsed with Python, JSON/text records read, directory listings).
No network fetch from the Western Heart repo was made in this audit, and no
Blender run was made. Anything not found on disk is reported as not found,
not reconstructed.

## 0. Headline — read this first

1. **The Western Heart repo itself is NOT on disk.** No `Western-Heart` /
   `western-heart` checkout or clone was found under `~/workspace/`. The only
   WH-repo record on disk is a prior root-directory listing snapshot
   (`~/workspace/hold-none-work/audit/raw/root_western-heart.json`), which
   proves a `roster/` directory and a `ROSTER.md` file existed in that repo
   at snapshot time, but contains **no roster contents, no profile, no
   moveset, and no model file**. Per the task rules, nothing was fetched
   from the WH repo over the network to fill that gap.
2. **`~/workspace/land-fold-work/wh-source/` does NOT exist.** The task's
   suggested path was checked and is absent. The WH-source material that
   *does* exist on disk is `~/workspace/pond-boots-work/wh-source/` (Pond
   only — see §3).
3. **Of the 8 served 3D-list models, 6 are WH-intake and 2 are NOT.**
   WH-intake (models.json `license` says "SmutBase intake via Western Heart
   (roster/…)"): **Pond, Ryusan, Tobi, Menajerii, Megami, Chatur.**
   Direct SmutBase, **not** WH-intake (no roster path, no tekkenBase):
   **Scarlett** (CC BY-NC-ND 4.0, Samzan via SmutBase) and **Madelyn**
   (CC BY-NC-ND 4.0, Madelyn/Weak2femboys via SmutBase). Scarlett/Madelyn
   are included in §2 only to record that negative finding; their full
   profiles already exist on disk (see §5).
4. **The claimed WH profile and moveset files do not exist in the places
   models.json points to.** `~/workspace/cleanui-test/content/` contains
   only `favorites.json`, `models-data.js`, `models.json`, `props-data.js`,
   `scenes-data.js` — there is **no `content/profiles/` and no
   `content/movesets/` directory** there, and therefore no
   `content/profiles/pond.json`, `content/movesets/pond.json`,
   `content/movesets/tobi.json`, etc. The moveset lab
   (`cleanui-test/lab/lab-moveset.js`) fetches `content/movesets/index.json`,
   which is likewise absent. The same search of
   `hold-none-work/content/profiles/`, `landing-pullin/`, and `pullin-1to6/`
   found profile files only for Scarlett and Madelyn. So every WH
   "profile" and "moveset" below is a **models.json pointer + claim, with
   no file evidence on disk** — it cannot be counted as available data
   until a real file is produced.
5. **No WH-intake GLB on disk contains "life" features.** Across all six
   WH GLBs: **0 morph targets, 0 idle, 0 blink, 0 gaze, 0 walk clips.**
   The only embedded animation in any of them is one boxing clip in
   Ryusan and Tobi (see §2). Idle/blink/gaze/walk, if they exist for
   these characters, live only in WH systems described in prior audits
   (see §4), not in the intake model files themselves.
6. **No bio text exists for any WH-intake model in any record checked.**
   models.json has no bio field for them; no WH profile file exists on
   disk; ROSTER.md contents are not on disk. "Bio" for these six is
   currently just: WH roster name + source-model name + Tekken base
   (all from models.json notes).

## 1. Sources actually checked (read-only)

| Source | What it is | What it yielded |
|---|---|---|
| `~/workspace/cleanui-test/content/models.json` (+ `models-data.js`, generated from it) | 32-entry served-model list | WH vs SmutBase split, roster paths, tekkenBase labels, rig/texture/tri claims, profile/moveset pointers |
| `~/workspace/cleanui-test/content/` (full listing) | — | No `profiles/` or `movesets/` subdirectories |
| `~/workspace/hold-none-work/src/*.glb` (8 files) | Pre-fix local copies of the 8 served GLBs | Ground truth for rig, textures, meshes, animations (GLB JSON parsed, §2) |
| `~/workspace/cleanui-test/examples/{pond,scarlett,madelyn}/*.glb` | Served copies | Pond identical to hold-none copy (7,053,488 B); Scarlett/Madelyn identical to hold-none copies — see the models.json-vs-file mismatches in §5 |
| `~/workspace/hold-none-work/content/profiles/{scarlett,madelyn}.json` | The only profile files on disk | Full profile schema for the two non-WH models (§5); no WH profiles |
| `~/workspace/pond-fix-work/POND-FIX-REPORT.md` + `audit_*.json`, `loc_before.json` | Pond fix lane, 2026-11-03 | Measured Pond diagnosis, boots verdict, v1/v2 status (§3) |
| `~/workspace/pond-boots-work/wh-source/intake/` | WH-source intake folder for Pond (see note below) | 1 `.blend` + 7 textures, no manifest/URL/creator/roster/profile/moveset (§3) |
| `~/workspace/pullin-1to6/wh-canonical-map.json` and `~/workspace/landing-pullin/local/pullin/wh-canonical-map.json` (+ `.test.js`) | WH canonical skeleton + retarget maps, already landed as data | The one WH system actually present on disk as a file (§4) |
| `~/workspace/gre-westernheart-audit.md` (2026-11-02) | Prior WH teardown audit (prior agent's repo reads) | WH systems claimed wireable as data/spec; cited here as *prior claims*, not re-verified by fetch (§4) |
| `~/workspace/hold-none-work/audit/raw/root_western-heart.json` | Prior WH repo root listing snapshot | Confirms `roster/` dir + `ROSTER.md` existed; no contents |
| `~/workspace/land-fold-work/inventory.json` | 2026-11-04 disk inventory (45 items) | Pond BLOCKED (no foot-boot shape; v1/v2 DO NOT STAGE); Rahkasa staged 51,012,464 B — a different file from hold-none Chatur.glb (see §2, Chatur note) |
| `~/workspace/all-models-fix/audit/glb-json.json` | Prior GLB JSON dump | Pond entry: source `pond-fix-work/Pond_fixed.glb / Pond_fixed_v2.glb (DO NOT STAGE)`, `exists: false`; Rahkasa entry: 2 skins, 7 images, 0 anims |
| `~/workspace/cleanui-test/lab/lab-face.js`, `lab-moveset.js` | Physique Lab's own labs | Face = FACS/ARKit-52 + blink/viseme drivers (Physique Lab code, not WH files); moveset lab = viewer that fetches the absent `content/movesets/index.json` |

**Note on timing (flagged, not hidden):** `pond-boots-work/wh-source/` was
empty on this audit's first listing and contained the `intake/` folder
(created 2026-11-04 ~12:30, during this audit) on a later listing. It
appears a concurrent lane placed it there. Its provenance (who placed it,
from which WH location) is **not recorded in the folder itself** — there
is no readme, manifest, URL, creator, licence, or roster file inside it.
Treat it as an intake folder of unknown provenance until the placing lane
confirms where it came from. This audit did not move, copy, or open it in
Blender.

## 2. Per-model findings (WH-intake six, plus the two non-WH for contrast)

All GLB figures below are from parsing the GLB JSON chunk of the
`hold-none-work/src/` copy (byte sizes match the served copies where a
served copy exists). Tri counts are index-count/3 summed over primitives.
"0 anims" means the GLB `animations` array is empty. "0 morphs" means no
primitive has morph targets.

### 2.1 Pond — WH roster `roster/tsuyu-asui`, source model Tsuyu Asui

- **WH roster name:** Pond. **Source model:** Tsuyu Asui.
  **Tekken base (models.json):** Raven. **Moveset claim:** `content/movesets/pond.json`
  ("real WH data, Raven/T7") — **file not on disk** (see §0.4).
  **Profile claim:** `content/profiles/pond.json` — **file not on disk**.
  **Bio fields on disk:** none (only the roster/source/Tekken labels above).
- **Rig (verified in file):** 52 joints, Mixamo-style, named `WH_Skeleton`
  in the fix lane. Joint list: Hips, Spine, Spine1, Spine2, Neck, Head,
  Left/Right Shoulder, Arm, ForeArm, Hand, HandThumb1–3, HandIndex1–3,
  HandMiddle1–3, HandRing1–3, HandPinky1–3, UpLeg, Leg, Foot, ToeBase.
  No breast bones. 9 skins in the file (one per mesh, same 52 joints).
- **Meshes / tris (verified):** 9 meshes, ~98,721 tris, ~295,975 verts
  (models.json "~99K tris" checks out). Mesh names include `Tsuyu`,
  `Holo_001`, `Plane_003`, `Belt`, `Googles`, `hair`, `Mask`,
  `Mesh0000_003` (boots material), `Mesh0000_004` (penis material).
  Internal mesh-name fragments reference an SFM-model naming pattern
  (`Tsuyu_Asui_MHA_rstar_…_SFM_mdl_…`); that is a name inside the file,
  not a SmutBase URL or creator record.
- **Textures/images (verified):** 5 embedded: `Tsuyu_skin.png`,
  `skin_face.png`, `suit_Base_color.png`, `penis.png`,
  `boots_Base_color.png`. Materials: Material, eyes, skin_face, suit,
  penis, boots, googles_mask, hair, outfit. Eyes/hair/goggles/belt
  materials have **no image** in the file (flat colours only) — the fix
  report confirms their textures cannot be restored from this file.
- **Actions/moves (verified):** **none** — 0 embedded animations, 0 morphs.
  No idle, blink, gaze, walk, or fight clip in the file. (The fix lane's
  v1 authored walk frames 31 exist only as renders of the fix lane's own
  work, not as a WH clip in this file, and v2 motion was never rendered
  because v2 fails the boots gate — see §3.)
- **Defects recorded in prior lanes:** cone-face / crushed-arm audit flags
  (models.json note, "WH fix lane re-rig in progress — refresh pending");
  UV shift of exactly −16 on 42,285 loops, fixed in the fix lane but not
  landed (fix report).
- **Adaptable (a):** 52-bone Mixamo-style rig + bone names (retargetable
  via WH-Canonical-22 / mixamo49 map, §4); mesh + skin/face/suit textures
  that are present; the roster/source/Tekken labels as metadata.
- **No file evidence (b):** profile, bio, moveset, idle/blink/gaze/walk,
  fixed boots, and any "fixed Tsuyu file" — none on disk (see §3).
- **Excluded (c):** any actual Tekken (Raven/T7) animation, mesh, or
  texture file, if one exists in WH — commercial-game asset, never to be
  copied into Physique Lab. The TekkenBase label alone is metadata, not
  an asset. Also excluded from landing as-is: the shipped GLB's
  crotch-positioned foreign pieces (see §3) — that is a defect, not a
  feature to wire in.

### 2.2 Ryusan — WH roster `roster/mina-ashido`, source model Mina Ashido

- **WH roster name:** Ryusan. **Source model:** Mina Ashido.
  **Tekken base:** Lucky Chloe. **Moveset claim:**
  `content/movesets/ryusan.json` ("real WH data, Lucky Chloe/T7") —
  **file not on disk**. **Profile claim:** `content/profiles/ryusan.json` —
  **file not on disk**. **Bio fields:** none on disk.
- **Rig (verified):** 73 joints, named `rig` (8 skins, same 73 joints).
  Full joint list: Hips, Spine, Spine1, Spine2, **LeftBreast,
  RightBreast**, Left/Right Shoulder, Arm, Arm.001, ForeArm, ForeArm.001,
  Hand, HandPalm1–4, HandThumb/Index/Middle/Ring/Pinky 1–3, Neck, Head,
  HeadTop, Left/Right Pelvis, UpLeg, UpLeg.001, Leg, Leg.001, Foot,
  ToeBase. The breast bones are the chest jiggle chain models.json cites
  as "live".
- **Meshes / tris (verified):** 8 meshes, ~73,431 tris (models.json
  "~73K tris" checks out). Mesh names: Circle, Cube, Fur, Hair, horns,
  Mesh0000_000, mina, Plane_001.
- **Textures/images (verified):** **0 embedded images** — matches
  models.json's defect flag ("0 embedded textures in current
  game-loaded file — WH fix lane is baking intake textures; refresh
  pending"). Materials present but imageless: body, eyes.
- **Actions/moves (verified):** **one** embedded clip:
  `CMU135_04_boxing`, 219 channels, time range 0–2.958333 s
  (~2.96 s; at 60 fps ≈ 178 frames; frame range in file units is the
  0–2.958 s sampler range, not a frame-numbered move table). No idle,
  blink, gaze, walk, or morphs (0 morph targets).
- **Adaptable (a):** 73-bone rig incl. breast bones; the boxing clip as a
  motion reference (it is an embedded clip in the intake GLB, not a
  Tekken file — its provenance label `CMU135_04` is a Carnegie-Mellon
  mocap-style identifier, but this audit does not assert its licence
  from the filename alone; confirm licence before re-use beyond
  private study); roster/source/Tekken labels as metadata.
- **No file evidence (b):** profile, bio, moveset, textures (0 in file),
  idle/blink/gaze/walk.
- **Excluded (c):** any actual Tekken (Lucky Chloe/T7) animation/mesh/
  texture file — commercial-game asset, excluded as in §2.1.

### 2.3 Tobi — WH roster `roster/miruko`, source model Miruko

- **WH roster name:** Tobi. **Source model:** Miruko.
  **Tekken base:** Hwoarang. **Moveset claim:**
  `content/movesets/tobi.json` ("real WH data, Hwoarang/T3, 698 moves") —
  **file not on disk**; the "698 moves" figure is therefore an
  unverified claim in this audit, not a counted file. **Profile claim:**
  `content/profiles/tobi.json` — **file not on disk**. **Bio fields:**
  none on disk.
- **Rig (verified):** 73 joints, named `rig` (11 skins, same 73 joints),
  identical joint list to Ryusan (§2.2), including LeftBreast/RightBreast.
- **Meshes / tris (verified):** 11 meshes, ~89,116 tris (models.json
  "~89K tris" checks out). Mesh names include `Mirko`, `Mirko_001–003`,
  `Mesh0000_002`, `Mesh0000_003`, `Plane`, `Cube_001`, `Torus`, and an
  ears mesh with an SFM-model naming fragment.
- **Textures/images (verified):** 6 embedded:
  `mirko-belt_Base_color.png`, `mirko_penis.png`,
  `miruko-hero-suit_Base_color.png`, `Mirko_body.png`, `Neck.png`,
  `Face.png`. Materials: belt, Penis, miruko-hero-suit, body, Neck,
  Eyes, Eyeshadow, Face, Hair, Body, Body.
- **Actions/moves (verified):** one embedded clip, same as Ryusan:
  `CMU135_04_boxing`, 219 channels, 0–2.958333 s. No idle, blink, gaze,
  walk, or morphs. A second local file, `Tobi_plain.glb`
  (7,648,736 B), carries the same clip with only 24 channels — a
  different export of the same clip, not a second move.
- **Defects recorded:** seam-split verts flagged by WH audit
  (models.json note, "refresh pending").
- **Adaptable (a):** as Ryusan, plus the 6 embedded textures.
- **No file evidence (b):** profile, bio, moveset (incl. the 698-move
  count), idle/blink/gaze/walk.
- **Excluded (c):** any actual Tekken (Hwoarang/T3) animation/mesh/
  texture file — commercial-game asset, excluded.

### 2.4 Menajerii — WH roster `roster/vixen`, source model Vixen

- **WH roster name:** Menajerii. **Source model:** Vixen.
  **Tekken base:** Roger Jr. **Moveset claim:**
  `content/movesets/menajerii.json` ("real WH data, Roger Jr./TTT2") —
  **file not on disk**. **Profile claim:**
  `content/profiles/menajerii.json` — **file not on disk**.
  **Bio fields:** none on disk.
- **Rig (verified):** 52 joints, Mixamo-style list identical to
  Pond/Chatur (§2.1), no breast bones. 1 skin.
- **Meshes / tris (verified):** 28 meshes, ~403,383 tris (models.json
  "~403K tris" checks out) — the heaviest WH-intake mesh set. Mesh
  names include hair strands, BDSM harness, bodystocking, top, choker,
  necklace, **Boots** (a mesh *named* Boots — its geometry/texture
  state is not verified by this audit, and it must not be confused with
  Pond's boots problem; see §3 note), suit, arms, and generic
  `geometry-N` pieces.
- **Textures/images (verified):** **0 embedded images** — matches the
  owner flag models.json records (2026-10-23: "Vixen missing textures
  fully — WH fix lane is baking intake textures; refresh pending").
  65+ materials are present but imageless.
- **Actions/moves (verified):** none — 0 animations, 0 morphs. No idle,
  blink, gaze, walk.
- **Adaptable (a):** 52-bone rig + bone names; mesh set (as geometry,
  untextured until the fix lane's baked textures exist); roster/source/
  Tekken labels as metadata.
- **No file evidence (b):** profile, bio, moveset, any texture, any
  animation/life feature.
- **Excluded (c):** any actual Tekken (Roger Jr./TTT2) animation/mesh/
  texture file — commercial-game asset, excluded.

### 2.5 Megami — WH roster `roster/parvati`, source model Parvati

- **WH roster name:** Megami. **Source model:** Parvati.
  **Tekken base:** Jun Kazama. **Moveset claim:**
  `content/movesets/megami.json` ("real WH data, Jun Kazama/TTT2") —
  **file not on disk**. **Profile claim:**
  `content/profiles/megami.json` — **file not on disk**.
  **Bio fields:** none on disk.
- **Rig (verified):** 52 joints, Mixamo-style list identical to
  Pond/Chatur, no breast bones. 1 skin.
- **Meshes / tris (verified):** 24 meshes (all unnamed in the GLB),
  ~311,325 tris (models.json "~311K tris" checks out).
- **Textures/images (verified):** **65 embedded images** — the richest
  WH-intake texture set (models.json's "65 embedded textures" checks
  out). Includes `Parvati_Torso`, `Parvati`, `Parvati_Leg`,
  `Parvati_Arm`, Genesis8 base maps, clothing/rose-bow/choker/stocking/
  heel pieces. Models.json owner flag stands: "clothing textures
  incomplete in source — WH fix lane; refresh pending" — this audit
  did not pixel-verify completeness, so that flag is carried forward
  as an open item, not confirmed or cleared.
- **Actions/moves (verified):** none — 0 animations, 0 morphs. No idle,
  blink, gaze, walk.
- **Adaptable (a):** 52-bone rig; the 65 embedded textures that are
  present; roster/source/Tekken labels as metadata.
- **No file evidence (b):** profile, bio, moveset, any animation/life
  feature, confirmation that clothing textures are complete.
- **Excluded (c):** any actual Tekken (Jun Kazama/TTT2) animation/mesh/
  texture file — commercial-game asset, excluded.

### 2.6 Chatur — WH roster `roster/rahkasa`, source model Rahkasa

- **WH roster name:** Chatur. **Source model:** Rahkasa ("the Oversoul
  spirit body"). **Tekken base:** True Ogre. **Moveset claim:**
  `content/movesets/chatur.json` ("real WH data, True Ogre/T3") —
  **file not on disk**. **Profile claim:**
  `content/profiles/chatur.json` — **file not on disk**.
  **Bio fields:** none on disk (beyond the "Oversoul spirit body" note).
- **Rig (verified):** 52 joints, Mixamo-style list identical to Pond,
  no breast bones. 1 skin. Models.json notes "WH audit verdict on this
  rig: OK" and "heavy-mass physics profile" — the physics profile file
  itself is not on disk (see §0.4), so the heavy-mass values are a
  claim, not verified data.
- **Meshes / tris (verified):** 1 mesh
  (`ReVAmped_body_base_female_standard`), ~58,911 tris (models.json
  "~59K tris" checks out).
- **Textures/images (verified):** 5 embedded:
  `Rahkasa_Body_BaseColor.png`, `Rahkasa_Body_Emission.png`,
  `Rahkasa_Head_BaseColor.png`, `Rahkasa_Head_Emission.png`,
  `Rahkasa_Eyes_BaseColor.png` (models.json "5 embedded textures"
  checks out). Materials: Rahkasa_Body, Rahkasa_Head, Rahkasa_Eyes.
  Note: the prior `glb-json.json` Rahkasa entry (7 images, 2 skins)
  and the land-fold inventory Rahkasa entry (51,012,464 B staged phone
  GLB) describe a **different, larger Rahkasa file**, not this
  2,361,776 B hold-none copy — do not merge their figures.
- **Actions/moves (verified):** none — 0 animations, 0 morphs. No idle,
  blink, gaze, walk.
- **Adaptable (a):** 52-bone rig; mesh + 5 textures; roster/source/
  Tekken labels as metadata.
- **No file evidence (b):** profile, bio, moveset, physics-profile
  values, any animation/life feature.
- **Excluded (c):** any actual Tekken (True Ogre/T3) animation/mesh/
  texture file — commercial-game asset, excluded.

## 3. Pond intake answer — SmutBase URL, boots, fixed file

**Direct answer: the WH intake record on disk contains no SmutBase URL,
no creator field, and no fixed Tsuyu file. It contains boots textures,
but no verified boots-at-feet geometry.**

### 3.1 What the intake folder actually contains (exact paths)

```
~/workspace/pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend   (14,248,117 B)
~/workspace/pond-boots-work/wh-source/intake/textures/Tsuyu_skin.png       (145,979 B, 2048×2048 RGBA)
~/workspace/pond-boots-work/wh-source/intake/textures/boots_Base_color.png (1,163,402 B, 2048×2048 RGB)
~/workspace/pond-boots-work/wh-source/intake/textures/boots_Roughness.png  (747,163 B, 2048×2048 L)
~/workspace/pond-boots-work/wh-source/intake/textures/penis.png            (119,133 B, 2048×2048 RGBA)
~/workspace/pond-boots-work/wh-source/intake/textures/skin_face.png        (365,230 B, 1024×1024 RGBA)
~/workspace/pond-boots-work/wh-source/intake/textures/suit_Base_color.png  (1,816,505 B, 2048×2048 RGBA)
~/workspace/pond-boots-work/wh-source/intake/textures/suit_Roughness.png   (1,748,546 B, 2048×2048 RGBA)
```

That is the whole folder. There is **no** readme, manifest, `.json`,
roster file, profile, moveset, URL list, creator/licence note, or
second `.blend` in it. The `.blend` filename itself ("Tsuyu Asui IK")
is the only naming evidence, plus one embedded Windows path fragment
visible in the file's uncompressed strings
(`C:\Users\Documents\blender saves\nsfw\made models\anime\mha\tsuyu asui\…`).
That fragment is an original author's local save path, not a SmutBase
URL and not a creator name.

### 3.2 The cited "creator leonite, 32.65 MB" — not verified on disk

- No record checked in this audit contains the name "leonite", a
  SmutBase URL for Tsuyu/Pond, or a 32.65 MB Pond/Tsuyu file. The
  citation therefore comes from outside the on-disk records checked
  here (parent context / a WH-repo record not on disk) and is
  **unverified by this audit** — it is not repeated here as a finding.
- Sizes that *do* exist on disk and do *not* match 32.65 MB:
  served/hold-none `Pond.glb` 7,053,488 B; fix-lane v1 `Pond_fixed.glb`
  15,702,008 B; fix-lane v2 `Pond_fixed_v2.glb` 18,208,864 B; intake
  `Tsuyu Asui IK.blend` 14,248,117 B. None is 32.65 MB.
- The intake `.blend` is Zstandard-compressed (`file` reports
  "Zstandard compressed data"), so its object/geometry inventory cannot
  be read by plain string inspection, and this audit ran no Blender
  (per task). **Whether the `.blend` contains boot geometry at the
  feet is therefore UNVERIFIED by this audit** — it is not claimed
  either way from the `.blend` itself.

### 3.3 Boots — what is verified, and what is not

**Verified (from the shipped GLB + fix report, not from the `.blend`):**

- A boots *texture* exists: `boots_Base_color.png` (2048×2048) embedded
  in the shipped GLB, and both `boots_Base_color.png` and
  `boots_Roughness.png` in the intake textures folder.
- A boots *material* and a boots-material mesh exist in the shipped
  GLB: `Mesh0000_003` (24,852 verts), weighted to Hips/Legs/UpLegs
  only — **no vertex group on any foot/toe bone**.
- That mesh sits at the **crotch, not the feet**: measured in the fix
  report as centre x ±0.083, y −0.241…−0.091, z 0.664–0.841, centroid
  z 0.757 (hip/crotch height, on a body z 0–1.662). The fix lane's v2
  render proof shows restoring it puts a dark boot-textured blob back
  between the legs while the feet stay bare.
- The fix report's conclusion, carried forward unchanged: **"Boots
  shipping: NO, in either file. v1 has no boots mesh/texture; v2 has
  boots mesh/texture but they sit at the crotch, not the feet. Real
  boot geometry is not in this file."** And: "no foot-boot shape in
  any Pond file" (land-fold inventory, Pond BLOCKED).
- The intake folder does **not** add foot-boot evidence: it adds a
  boots *roughness* texture the GLB lacks, but no boot mesh file, no
  boot geometry record, and no note saying boots are at the feet.

**Not verified / not present:**

- No "fixed Tsuyu file" exists on disk. The two fix-lane outputs are
  explicitly **DO NOT STAGE / DO NOT LAND**: v1 (`Pond_fixed.glb`,
  15,702,008 B, SHA-256 `7d887919…f0de2b`) removed both crotch pieces
  including the boots mesh/texture (flawed, superseded); v2
  (`Pond_fixed_v2.glb`, 18,208,864 B, SHA-256
  `b572af0e…b6c0882161b6`) kept the boots mesh but fails the render
  boots gate (see above). Neither is a fixed Tsuyu with boots at feet.
- No WH "fixed more in Western Heart" Pond version was found in the
  prior lane's read-only check of repo `mhvnsnt/TRIPPEDD-Production-studios-`
  (0 Tsuyu hits; Pond hits were only the word "correspond" in docs) —
  cited here as that lane's finding, not re-checked by fetch in this
  audit.
- Menajerii's mesh *named* `Boots` (§2.4) is a different character's
  mesh and is not Pond boot evidence.

**What Pond still needs (decision, not taken here — from the fix
report):** (1) a WH Pond source file that actually contains real boot
geometry at the feet, supplied from wherever it lives; or (2)
authorisation to build new boot geometry for her feet; or (3) acceptance
of a clean wedge-free bare-feet file as an interim land. None of those
is satisfied by the intake folder as it stands.

## 4. What WH provides that can legitimately be wired in (systems level)

This section separates **files actually on disk** from **prior-audit
claims about WH systems** (gre-westernheart-audit.md, 2026-11-02). The
prior claims are reported as claims, not re-verified by fetch.

### 4.1 On disk as files — adaptable now (as data, not as copied code)

- **WH-Canonical-22 skeleton + retarget maps** —
  `pullin-1to6/wh-canonical-map.json` and
  `landing-pullin/local/pullin/wh-canonical-map.json` (+ test file).
  22 canonical bones (Root, Hips, Spine, Chest, Neck, Head, shoulders/
  arms/forearms/hands, up-legs/legs/feet/toe-bases), Mixamo-compatible
  names, Y-up, metres, faces +Z. Maps: mixamo49 (49-joint Mixamo
  skeleton, as used by WH `game/assets/models/pantera.glb`,
  `demonio.glb` — per the map file's own source note), rigify13
  (13-bone rig from WH `roster/pantera/pantera_rigged.glb`; flagged
  incomplete — no forearm/hand bones), tekken3_rigid27 (Tekken 3 3DMK
  27-row part map; side resolved at import from stance pose).
  The map file itself states: "DATA ONLY — no Godot code copied" and
  "Not yet applied to a real model file in the repo". This is the
  correct vehicle for retargeting the six WH rigs (52- and 73-bone)
  into Physique Lab's 21-job canonical space. **Adaptable: yes, as
  data.**
- **Physique Lab's own face/moveset lab shells** (`cleanui-test/lab/`) —
  not WH files, but the wiring targets: `lab-face.js` (FACS/ARKit-52
  expression layer, blink weights `eyeBlinkLeft/Right`, look
  channels, visemes) and `lab-moveset.js` (startup/active/recovery
  frame timeline, frame-advance, import-your-own-JSON). Life features
  for WH models would be *built* in these labs from the canonical
  bone map + new authored clips, not imported from WH model files
  (which contain none, §0.5).

### 4.2 Prior-audit claims about WH systems — adaptable as spec/data only, files not on disk here

From `gre-westernheart-audit.md` §2A (that audit's repo reads; **not**
re-fetched here, and no corresponding files were found on disk in
this audit):

- **`lab/game/scripts/move_table.gd` — Godot move table, 60 fps frame
  data, source of "2,079 Western Heart moves already converted into
  Physique Lab's moveset lab."** Status in this audit: **claim with
  no file evidence on disk** — no move-table file, no converted
  moveset JSON, and no `content/movesets/index.json` was found. If
  the 2,079-move conversion exists, it lives in a repo/location not
  on disk here. Until a file is produced, the only moveset data this
  audit can count is the models.json pointers + the single embedded
  boxing clip in Ryusan/Tobi. **Adaptable in principle: yes, as
  re-implemented data/spec (move names, frame data, state
  transitions) — NOT as verbatim copied Godot code.**
- **Face: 20-param face-morph manifest + presets, runtime 10-morph
  driver (`faceRig.js`, auto-blink, `setExpression`), photo-to-fighter
  STUB backends only.** Status: **claim, no files on disk here**;
  the stub backends must not be presented as a live service.
  **Adaptable in principle: yes, as spec/data** (morph parameter
  names + preset values + blink/expression driver behaviour),
  re-implemented in Physique Lab's own face lab.
- **8 shipped GLBs already in Physique Lab `examples/`** — verified
  here only for the 3 with local served copies (Pond, Scarlett,
  Madelyn) and the 8 hold-none copies; Ryusan/Tobi/Menajerii/Megami/
  Chatur have no served copy in `cleanui-test/examples/` (that
  directory contains only madelyn, pond, scarlett).

### 4.3 Upgrades — what "upgrade" actually means on disk

No WH "upgrade" file (versioned upgrade pack, upgrade JSON, or upgrade
script) for any of these six models was found on disk. The only
upgrade-like activity recorded is the **WH fix lane** (in progress,
unlanded): texture baking for Ryusan/Menajerii, re-rig for Pond,
seam-split fix for Tobi, clothing-texture completion for Megami —
all noted in models.json as "refresh pending". Those are **pending
work items, not available upgrades**. The WH-Canonical-22 map (§4.1)
is the one completed, file-backed upgrade to the rig pipeline.

### 4.4 Excluded — never available, listed with reasons

| Item | Reason excluded |
|---|---|
| Any Tekken animation, mesh, texture, or code file (Raven, Lucky Chloe, Hwoarang, Roger Jr., Jun Kazama, True Ogre, Tekken 3/TTT2/T7 lineage) wherever found in WH | Bandai Namco commercial-game assets. Sitting in Jay's repo or being labelled a "base" does not transfer ownership, and private use does not make copying them into Physique Lab lawful. Patterns + public docs + own-build equivalents only. The TekkenBase *labels* in models.json are metadata and are fine; the *files* are not. |
| Any verbatim WH Godot code (`move_table.gd` or otherwise) copied into the web lab | Copying code verbatim across engines/projects is not adaptation. Move data may be re-implemented as Physique Lab's own JSON/JS; the Godot source itself is not pasted in. |
| Any commercial-game character art, dialogue, or logos (incl. any MHA/Tekken character likeness files beyond the SmutBase intake models themselves) | Protected assets, excluded by the same rule. The intake models are SmutBase-creator models (per models.json licensing) routed through WH, not commercial-game rips — but that distinction must be re-checked per file at landing time, especially for Pond/Tobi/Ryusan whose internal mesh names reference SFM-model naming. |
| Leaked/cracked/paid-game files, Def Jam / WrestleMania / gigaleak material (per gre audit §4) | Not WH-intake models, not wireable, not investigated further here. |
| Lyra Content / characters / maps into the PWA (per gre audit §2D) | UE-Only licence; Unreal lane only. Not relevant to these six models, listed so the exclusion is explicit. |
| The shipped Pond GLB's crotch pieces (`Mesh0000_003` boots-material blob, `Mesh0000_004` penis wedge) as "boots" or as features | Defects, not features. V2 proves restoring the boots-material mesh does not produce boots at the feet. |

## 5. The two non-WH models — why they are in this audit, and what differs

Scarlett and Madelyn are **direct SmutBase**, not WH-intake, but they
are the only two of the eight with real profile files on disk, so they
define what a "profile" actually contains when it exists:

- **Profile schema** (`hold-none-work/content/profiles/*.json`):
  `id`, `character`, `source`, `rig`, `animation` (boneMapUsed 21-job
  map + clip "Action.001, frames 1–72, baked at 24 fps in Blender",
  labelled "REAL RETARGETED — not authored, not a game file"),
  `jiggle` (chains detected + stiffness 60 / damping 1.4 / gravity
  −9.8 / sizes, status "DEFAULTS ONLY — NOT auto-applied"),
  `ragdoll` (friction 0.6, massScale 1.0, restitution 0.2),
  `softbody` (damping 0.12, pressure 0.8, stiffness 12), `skin`
  (CLAY FALLBACK for both — no true skin diffuse in source),
  `phoneGlb`, `notes`. **No bio field exists in this schema either**
  — "profile" here means physics/rig/animation profile, not biography.
- **models.json-vs-file mismatches (audit finding, not a fix):**
  models.json describes Scarlett as a "251-bone deform-only rig …
  17 morphs" and Madelyn as "170 joints … morphs restored (153)",
  both "fixed 2026-11-03". The files actually on disk
  (`cleanui-test/examples/` and `hold-none-work/src/`, identical
  sizes) are the **pre-fix** versions: Scarlett 1,111 joints, 16
  images, morph targetNames 2 eye + 14 body (not 17 distinct in the
  file's own counting — the "17" appears to count distinct morph
  names across meshes); Madelyn 522 joints, 17 images, **0 morph
  targets**, and a single-keyframe (static) `Control RigAction`, not
  a 170-joint deform rig with 153 morphs. The fixed versions
  models.json describes are **not the files on disk here** — the same
  class of claim-vs-file gap as the WH profiles/movesets, and the
  parent should not treat the models.json notes as file evidence
  until the fixed files are located.
- **Consequence for WH models:** if WH profiles are ever produced,
  they should follow this schema (rig + boneMapUsed + jiggle/ragdoll/
  softbody defaults + skin status + phoneGlb + notes, defaults
  explicitly NOT auto-applied), with a bio section added only if bio
  text is actually sourced — currently there is none to put in it.

## 6. Adaptable-vs-excluded summary (per model, one line each)

| Model | Adaptable now (file-backed) | Claimed, no file (do not count yet) | Excluded |
|---|---|---|---|
| Pond | 52-bone rig + names; 9 meshes; skin/face/suit textures; boots texture (not boots geometry); roster/source/Raven labels | Profile, bio, moveset, idle/blink/gaze/walk, fixed boots, fixed Tsuyu file, "leonite / 32.65 MB" citation | Any Tekken Raven file; crotch pieces as features; verbatim WH Godot code |
| Ryusan | 73-bone rig incl. breast bones; 8 meshes; `CMU135_04_boxing` 0–2.958 s clip (licence to confirm); roster/source/Lucky Chloe labels | Profile, bio, moveset, all textures (0 in file), idle/blink/gaze/walk | Any Tekken Lucky Chloe file; verbatim WH Godot code |
| Tobi | 73-bone rig incl. breast bones; 11 meshes; 6 textures; same boxing clip; roster/source/Hwoarang labels | Profile, bio, moveset incl. "698 moves", idle/blink/gaze/walk | Any Tekken Hwoarang file; verbatim WH Godot code |
| Menajerii | 52-bone rig; 28 meshes (geometry only); roster/source/Roger Jr. labels | Profile, bio, moveset, all textures (0 in file), idle/blink/gaze/walk | Any Tekken Roger Jr. file; verbatim WH Godot code |
| Megami | 52-bone rig; 24 meshes; 65 textures; roster/source/Jun labels | Profile, bio, moveset, clothing-texture completeness, idle/blink/gaze/walk | Any Tekken Jun file; verbatim WH Godot code |
| Chatur | 52-bone rig; 1 mesh; 5 textures; roster/source/True Ogre labels | Profile, bio, moveset, heavy-mass physics values, idle/blink/gaze/walk | Any Tekken True Ogre file; verbatim WH Godot code |
| Scarlett (not WH) | Direct SmutBase; real profile file exists; 1,111-joint file on disk; 16 images; eye+body morph names | The "251-bone / 17-morph fixed" file models.json describes | — |
| Madelyn (not WH) | Direct SmutBase; real profile file exists; 522-joint file on disk; 17 images | The "170-joint / 153-morph restored" file models.json describes | — |

**Shared adaptable system (all six WH models):** WH-Canonical-22 +
retarget maps (`wh-canonical-map.json`, §4.1) — the rig pipeline, not
per-character content. **Shared missing system:** a WH profile/moveset
file for any of the six, a bio for any of the six, and any idle/blink/
gaze/walk clip in any of the six GLBs.

## 7. What the parent still needs (not done by this audit)

1. **WH repo access decision:** the WH repo is not on disk and was not
   fetched (per task). If roster contents, ROSTER.md, `move_table.gd`,
   face manifests, or a Pond source with real boots are needed, they
   must come from an authorised WH-repo read (parent/delegate) or
   from Jay supplying the file — not assumed from models.json pointers.
2. **Pond provenance:** confirm who placed
   `pond-boots-work/wh-source/intake/` (created 2026-11-04 ~12:30,
   mid-audit) and from which WH location, and confirm the "leonite /
   32.65 MB" citation's source — neither is recorded in the folder.
3. **Pond boots decision** (fix report §"What landing needs"): supply a
   real boot-geometry source, authorise building new boots, or accept
   a clean bare-feet interim file. The intake folder does not settle it.
4. **Profile/moveset production:** WH profiles/movesets for the six
   must be created as real files (following the Scarlett/Madelyn
   schema in §5, defaults NOT auto-applied) before any "WH provides
   profiles/movesets" claim is used downstream. The Tobi "698 moves"
   and WH "2,079 moves" figures need a file before they are quoted.
5. **No changes made:** this audit wrote only the two deliverable
   files listed below. No model, profile, moveset, or repo file was
   moved, edited, pushed, or rendered.

## Deliverables

- `~/workspace/all-models-fix/audit/WH-AUDIT.md` (this file)
- `~/workspace/all-models-fix/audit/wh-audit.json` (machine-readable
  per-model record: roster path, rig, actions/moves, profile/bio
  fields, adaptable-vs-excluded split, evidence paths)
