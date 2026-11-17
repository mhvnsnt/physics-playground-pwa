# STREAM A AUDIT — Visible-Model Correctness (OWNER-FIXES 2026-11-17)

Repo: `mhvnsnt/physics-playground-pwa`. Workdir: `~/workspace/_owner-fixes-20261117/stream-a/`.
Status: DRAFT — A1 GLB fix verified; A2/A3 JSON audit complete; Blender-gated
items (re-shoot, visual gates) still owed. Nothing in this doc is "done" until
its PR is merged on main and read back file by file by sha256.

## Inputs (hashes verified on disk 2026-11-17)
| File | Size | sha256 (prefix) | Provenance |
|---|---|---|---|
| `/tmp/megami-main.glb` (Megami) | 18,653,568 | `1b0a0af0…` | origin/main `examples/megami/Megami.glb` = Megami_repaired.glb (PR #225) |
| `/tmp/streama-main/Daree.glb` | 14,466,516 | `6bfb28c9…` | origin/main served Daree |
| `/tmp/streama-main/Adri.glb` | 4,199,500 | `e717a9ae…` | origin/main |
| `/tmp/streama-main/Kiriko_full.glb` | 5,286,424 | `69cbf08e…` | origin/main |
| `/tmp/streama-main/Vielra.glb` | 20,993,740 | `2e2890c6…` | origin/main |
| `/tmp/streama-main/Scarlett.glb` | 22,025,596 | `b09a40ca…` | origin/main |
| `/tmp/streama-main/Madelyn.glb` | 7,444,140 | `a3ad8fd0…` | origin/main |
| `/tmp/streama-main/MaeOkyra.glb` | 6,563,484 | `35c3d900…` | origin/main |
| `fixed/Daree.v3.glb` | 14,465,956 | `d84b003b…` | Stream A v3 fix (see A1) |

Full machine-readable audit: `a3-audit-full.txt` (836 lines, sha256
`eb66ee5a7ae492f4dc32fd4fe7e33b8000bae111dfb6f9a45c62219add28964b`) —
every image (PIL mean RGB), every mesh prim (UV? COLOR_0?), every material
(all texture slots resolved to image names, incl. `EXT_texture_webp`).
Tool: `a3_audit.py`. Hair-only pass: `hair-audit-main.txt`,
`hair-audit-main2.txt` (tool `hair_audit.py` — NOTE: it did NOT resolve
`EXT_texture_webp` sources, so its `baseTex='?'` for Megami Cap-1 was a
script bug, corrected in `a3_audit.py`).

## A1 — Da'Ree doubled mesh + black/red face: FIX COMPLETE at GLB level
- Root cause (measured, image-level proof): `FSLulsShadowShmr10a` (img 21,
  the Face material's metallicRoughnessTexture) is a SOLID RED image
  (#FF0000 + two white blush blobs) — a DAZ blush/shadow map MISWIRED by the
  export into the metallicRoughness slot. Only mats 16+27 (Face) use tex 17.
  The black face was `Mark` (black decal + white Y) wired as Face baseColor.
- Duplicates removed: `T'AU` (17,905v static duplicate), static `Mouth`
  (5,079v; rigged `Mouth.APPLIED` kept), `WaterCasteNeck` (mesh .004, full-head
  shell; body Face prim sits 20mm in front of it).
- v3 fix (`fix_glb_raw3.py`, JSON-only, BIN verbatim): Face mats 16+27 rebuilt
  as plain PBR {baseColorFactor [0.8,0.68,0.6,1], metallic 0, roughness 0.5},
  all textures + clearcoat/specular extensions removed; + v2 changes (node
  removal with full reindexing, COLOR_0 dropped mesh 19 prim 1, hair factor
  [0.82,0.82,0.85,1]).
- v3 hashes: walk `5b1873a8…` (14,568,068 B); served `d84b003b…`
  (14,465,956 B); hands `71baadd4…` (14,545,720 B). All in `fixed/`.
- Verification (`verify_v3.log`, `face-v3.png` 270,869 B sha `9eaafe4b…`):
  tau/mouth-static/watercaste false, mouth_applied + daree true, 428 objects,
  face factor [0.8,0.68,0.6,1.0]. OWN EYES (twice): face TAN, no red, no black
  shell; hair silver-white; eyes heavy-lidded (source look); mouth/chin
  slightly odd (source model); neck/collar white+blue fragments (source outfit).
- Residual (honest): NO usable face base-colour map exists in the GLB (`Mark`
  is a black decal; `G8_1FBaseFaceMapS_1001` is dark/specular). v3 face renders
  clean skin-tone FLAT, no photographic face detail; a real face map needs the
  DAZ source.
- OWED: probe `daree-tools.blend` (walk renders from the walk GLB, but
  knee/elbow segments render the tools blend's OWN copy — see CHECKPOINT.md
  flow fact), then re-shoot Da'Ree with v3 walk+hands GLBs, filmstrip-gate the
  WHOLE video. Blender-gated: no Blender running + avail >= 1500 MB required;
  NOT met at last check (12 Blender procs, avail 3,167 MB, 2026-11-17 ~13:40 UTC).

## A2 — Hair, all models: colored + textured?
| Model | Hair geometry | Texture? | Verdict |
|---|---|---|---|
| Megami | Flora Hair mesh 13: prim0 Cap-1 (UV yes), prims 1–8 Bangs1-1 (NO UV) | Cap-1: `WFFloraCapT` (plain white, mean 255,255,255) x factor [0.011,0.0055,0.0037] = near-black. Bangs1-1: NO texture, NO factor = default WHITE | DEFECT (bangs = flat-white mass in served video). Fix built as CANDIDATE: `fixed/Megami.bangs-v1.glb` sha `c48d82de…` (18,653,652 B) — Bangs1-1 factor set to Cap-1's own measured factor. Only JSON diff is that one factor; BIN byte-identical (13,094,656 B). Visual gate still owed. |
| Mae Okyra | 8 hair meshes (Back/Front/Side/UnderStrand), mat `MaeOkyraHair` | NO texture, NO factor, NO UV; hair prims carry COLOR_0 | CANNOT FIX from JSON: COLOR_0 values are unreadable from JSON (accessors carry no min/max; BIN is meshopt-compressed). Colour unknown. Needs Blender COLOR_0 read + a reference colour. NO fix built — no defensible colour exists. |
| Da'Ree | 6 hair meshes + 2 skinned (.UnMirror), mat `HairMesh.001` | NO texture exists in any Da'Ree copy; HairBase.002 has NO UV layer | Factor-only silver-white [0.82,0.82,0.85,1] in v3, verified visually (face-v3.png). Texture wiring impossible without generating UVs (modeling change, out of scope). |
| Adri | NONE — single mesh `Adri Mesh`, 18 prims, all body parts, no hair material | n/a | NO HAIR GEOMETRY in the served GLB. Nothing to colour. Hair is a source-side job (import from source blend), out of JSON scope. |
| Kiriko | `Kiriko FInal Hair_217516`, 4 prims, all UV yes | YES — `hair_D` mean (32,80,73), `hairA_RGBA` (22,60,51), `hairB_RGBA` (32,93,79): dark teal, textured | GOOD — no fix needed. |
| Vielra | `NurbsPath.029/.030`, UV yes, mat `hair long.white gold` | YES — base + normal both `m main hair random`, mean (98,115,138) grey-blue | TEXTURED. Colour-vs-name check owed visually (mat name says "white gold", texture mean is grey-blue — strand-texture means are background-dominated, so no verdict from numbers alone). |
| Scarlett | `BézierCurve.001/.038`, UV yes (x3), mat `Hair` | NO — `Hair` mat is EMPTY (no pbrMetallicRoughness at all) = default white; NO hair image exists in the GLB | DEFECT, no JSON fix without a reference colour. Factor-only needs an owner/source colour; not built. |
| Madelyn | `Hair001 (merged).002`, UV yes, mat `Hair.001` | YES — base `Hair` mean (62,31,31) dark reddish-brown; metRough `glosswet` | GOOD — no fix needed. |

## A3 — Texture audit, all models (14 miswire flags → 12 unique)
Method: `a3_audit.py` on all 9 files above. 0 unreferenced images anywhere.
0 NO-SOURCE textures (after EXT_texture_webp fix). Pixel means are in
`a3-audit-full.txt`.

CONFIRMED REAL (same defect class as the Da'Ree red face):
- Mae `MaeOkyraOutfit_Part.4` + `Part.2`: baseColorTexture = their own NORMAL
  maps (means (128,127,255) / (127,127,254)) → those outfit parts render BLUE.
  No BaseColor image exists in-GLB for Part.4/Part.2 (only Part.1 has one,
  mean (87,64,78) dark mauve, correctly wired). Fix needs a source colour.
- Scarlett skin (Torso/Face/Legs/Arms/Neck): base = `OsoSnakefolk Skin
  Pattern2 1001 Mask` (mean (132,132,132) mid-grey) → flat GREY skin;
  metallicRoughness = `Untitled` (255,6,0) / `Kaede9 Extra2 W_1001` (255,7,0)
  pure RED → metallic ~1.0, roughness ~0.02 (mirror-metal skin);
  normal = `Anus` (0,0,0) pure black on Torso, `goth-mu-g8f-lips-ol-4`
  (1,1,1) black on Face → broken normals. No real skin diffuse exists in-GLB
  (`HF_TH_Arms_B`/`Legs_B` are grey bump maps). Fix needs source skin maps.
- Da'Ree `SuitMAT` (mats 0+7, orig AND v3): base = `TauSymbolSimple-…_roughness`
  while metallicRoughness = `SuitThing_4Paint_SuitMAT_BaseColor_sRGB` — the two
  slots look SWAPPED. `Gold metal (Imperfections)`: base AND normal both
  `normal ` (a normal map as base colour). NOT in v3 scope (v3 fixed Face
  only); follow-up candidates, not built — one change at a time, v3 stays the
  re-shoot baseline.
- v3 diff confirmed (orig vs v3): nodes 1826→1823, COLOR_0 dropped mesh 19
  prim 1, Face mats rebuilt, hair factor set; everything else identical.

SUSPECT — needs a visual check, no verdict from numbers alone:
- Vielra `gen of elf.dark`: base = `GoldenPalace_WetMap` (mean (119,119,119)
  mid-grey) — a wetness mask as base colour.
- Adri `GP_Torso-1` (prim 16): base = `GoldenPalace_Translucency`,
  normal = `GoldenPalace_Specularity`, specCol = `GoldenPalace_WetMap` —
  GoldenPalace helper maps wired into colour slots.
- Vielra hair (see A2): textured but mat name vs texture mean disagree.

## A4 — Served Megami identity: VERIFIED, not stale
origin/main `examples/megami/Megami.glb` sha `1b0a0af0…` = Megami_repaired.glb
(PR #225, merged 2026-11-17T04:10:58Z, merge `32fdfc96`). 18,653,568 B,
52 mats, 24 meshes, 218,104 verts, 474 morphs on every prim of geometry-5
(16 prims, 7,584 targets total). The served walk video used this model + the
v2 walk GLB (`be3b6d8f`, 18,717,720 B). NOT a default base body; full kit.
(The stale local clone branch v71-models still holds `e0035dc0` — use
origin/main for identity checks.)

## A5 — Frame-count reconciliation: NO DISCREPANCY
| Video | Frames | fps | Duration |
|---|---|---|---|
| your_files `sqfx-adri-proof-v2-20261116.mp4` (Blender concat) | 192 | 24 | 8.0 s |
| workdir Blender finals `proof-v2/*/full.mp4` (all 8 models) | 96 | 24 | 4.0 s |
| workdir zone halves (all 8 models) | 96 | 24 | 4.0 s |
| web `sqfx-native-b2-*-v2-20261116.mp4` (all 5 served) | 180 | 30 | 6.0 s |

Blender = 96 (full) + 96 (zone) @24fps = 192f/8s; web = 90+90 @30fps =
180f/6s. Adri + Kiriko pixel-verified identical (mean abs diff 0.000) between
your_files frames 0/95/96/191 and workdir full f0/f95 + zone f0/f95. The owner
watched the 192f Blender concat + the 180f web concat — two packagings of the
same halves. PR #234 payload = harness code only (no videos). No
megami-served v2 exists (Blender or web) — P3 held served for P1.
Full per-file table: `a5-table.txt`.

## Licence
Licence status was NOT assessed in this audit (logged honestly as
not-assessed). Per standing order, licence never gates pulling, wiring, or
use; source + licence are logged next to the item when known.

## Open items (exact next steps, in order)
1. Quiet window (no Blender running, avail >= 1500 MB) → probe
   `daree-tools.blend` for T'AU / WaterCasteNeck / static-Mouth + Face
   material; fix the .blend the same way if present.
2. Re-shoot Da'Ree via `shoot_proof.py` with v3 walk + v3 hands GLBs;
   filmstrip-gate the WHOLE video (every 6th frame + anatomy direction gate:
   knee folds shin backward, elbow folds forearm forward).
3. Blender reads owed: Mae hair COLOR_0 means; Scarlett + Vielra visual
   checks (skin/hair as rendered); Megami bangs candidate visual gate.
4. A3 follow-up candidates (after the v3 re-shoot lands): Da'Ree SuitMAT
   swap + Gold-metal normal-as-base; Mae outfit Part.2/Part.4 blue; Scarlett
   skin rewire (needs source maps); each as its own change with its own proof.
5. PR: this audit doc + fixed GLBs + re-shot proof videos, merge when green,
   read back EVERY payload file from main by sha256.
