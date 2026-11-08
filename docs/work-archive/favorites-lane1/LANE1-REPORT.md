# LANE 1 — Favorites wiring chain — report (staged docs only, NO repo push)

Lane: Kasumi, Melanie Hazelton, Chun-li Summer (Summer only, never Thick), Conduit.
NOT in this lane: Qhala (separate fix job, not duplicated).
Daldri: STOPPED at the 2026-11-03 ~11:58 order — Daldri is now owned by a separate
full-wiring job. Work I did on Daldri before that order is listed at the bottom
for handoff only and is NOT claimed as lane-1 delivery. My Daldri character-only
phone job was killed at the handoff and not resumed.

Status overall: NO character in this lane is at 100%. Nothing below is presented
as 100%, no render or GLB is faked, no purple ghost placeholder is used, and no
other character's render is used as a mini for anyone.

## Standing rules applied in this lane
- Originals untouched; working copies / extracts only. Model files never into a
  public repo. Docs staged only in ~/workspace/favorites-lane1/ — no push made
  by this lane.
- Own rig only. No Rigify fit substituted and called a file's own rig. Rig
  name / bone count / skin weights recorded per character where measured.
- Everything the file came with is recorded; nothing dropped silently. Phone
  copies, where attempted, are character-only (skinned meshes + modifier
  references) and that pruning is recorded by name/count — the full original
  is preserved elsewhere.
- Motion labels are strict: REAL / RETARGETED / AUTHORED, never mixed.
  A root-bob / hips-bob idle alone is NOT 100% motion. A realistic, seductive
  walk/animation set with natural arms (relaxed, opposite legs, never stuck
  in T-pose in motion) is still owed for every character below. T-pose is
  first-showcase still only.
- Jiggle: NOT baked in and NOT auto-applied in this lane. No jiggle numbers
  are invented here. Jiggle chains found in files are recorded; tuning values
  are owed pending Jay's per-character preview/confirmation. (The checklist
  says jiggle baked in, research-based, numbers only in docs — that bake step
  is therefore an owed step, not a done step, in this lane.)
- Bright lighting only from 2026-11-03 ~12:02 onward: bright, well-lit, plain
  background, subject clearly visible, no dark/moody lighting unless Jay asks
  for that specific render. No dark render is delivered by this lane.
- Odd/off-kilter file names rule (2026-11-03 ~11:20): NO item in this lane was
  set aside for its name. Chun-li Summer and Conduit .rar internals include
  texture files with explicit adult anatomical names (e.g. AP_HighMaps_*).
  Those files were extracted as-is, not renamed, not dropped, and not used
  to bypass any age gate, paywall, sign-in, or site adult-content block.
  Downloads went through the sites' normal adult free route only. No local
  filename in this lane caused a handling block, so no neutral alias was needed.
- Industry-standard tools rule (2026-11-03 ~11:36): Blender 5.2.0 LTS was
  verified on this VM (`Blender 5.2.0 LTS, build 2026-07-14`) and is the only
  tool used in this lane. Unreal Engine (most recent, NOT Unity) is for the
  Unreal lane, not this Blender/GLB lane — no Unreal version is claimed here.
  Rigify, Diffeomorphic, Wiggle Bones, MediaPipe, yt-dlp and ffmpeg were NOT
  used in this lane (no mocap/video step in this lane, jiggle not applied);
  their versions are therefore not claimed here. No hand-tooled hack is
  presented as a finished tool result.
- Checklist: ~/workspace/all-models-100-todo.md — my four characters are in
  its "All other models — same treatment, 100% each" line. That checklist
  item is NOT complete for any of them (see per-character owed lists).

## VM block that hit this lane repeatedly
VM: 7.7 GB RAM, no GPU, 4 CPUs. During this lane, 5+ sibling Blender jobs
were routinely running at once, using ~4–5 GB. My Blender jobs were killed
by the system with exit 137 (OOM) again and again, even for inspect-only
passes, while the same passes succeeded when the VM was quieter (Kasumi
inspect succeeded once; Conduit inspect succeeded once). This is a
contention block, not proof any file is corrupt. The required retry is:
one Blender job at a time on a quiet VM, with morph export off for phone
GLBs (see Conduit note), low Cycles samples, and no sibling Blender jobs.
Do NOT claim these characters as done until that retry lands.

## 1. Kasumi — PARTIAL, blocked
- Source: https://smutba.se/project/f608229b-c1c6-4ee5-bfdd-1181774fd04e/
  Arhoangel / GamePlayerFR, CC BY-NC 4.0
- Original on disk: ~/workspace/browser_downloads/sess-730209713/browser-download-20261103T155753.344721497Z-1-DOA_-_Kasumi.blend
  350,636,704 bytes, SHA-256 fa618bedc1679bcd66974d8c55bafd4cb8fd334122fdc17dcc47f24cfda4b73e
  Blender 2.93 file (header BLENDER-v293). Original untouched.
- Verified by load (Blender 5.2.0 LTS, inspect-only, succeeded once):
  - 300 mesh objects (300 mesh data blocks), 429,571 verts, 410,257 polys total
  - 1 armature object: Kasumi_rig, data name "rig", 875 bones
  - 115 materials, 155 images, all 155 packed (0 missing-path)
  - 1 action: "PoseLib", frames 1–16 — this is a pose library, NOT a clip,
    so it does NOT count as real motion
  - Shape keys present on multiple meshes (e.g. Body-related meshes with
    11 keys, lingerie/top meshes with up to 15 keys)
  - Main body object: "Body", 210 vertex groups, ARMATURE to Kasumi_rig,
    plus MESH_DEFORM to "Physics_Breast" (twice) and SUBSURF
- Own rig / skin weights: YES — Kasumi_rig, 875 bones. 64 meshes skinned to
  Kasumi_rig (Body, Body_eyes1/eyes2, Body_eyelashes, Body_teeth, hair,
  school/bunny/swimsuit/classic-costume sets, lingerie, shoes, stockings,
  etc.). 236 mesh objects are NOT skinned to that rig (mostly WGT rig
  widgets and alternative outfit meshes) — recorded, not silently dropped.
  Full skinned list is in ~/workspace/favorites-lane1/kasumi/rig_check.json.
  Jiggle chain found: Breast.L / Breast.R bones, "Physics_Breast" deform
  cage, "Tits Size" bone. No jiggle baked, no values applied or invented.
- Textured Pass 1: BLOCKED, not delivered. Cycles attempts killed (exit 137):
  full-scene render, then bright plain-background render framed to Body
  (bbox centre ~[0, -0.006, 0.957], max dimension 1.894). No Kasumi render
  file exists in this lane — no Workbench/clay image is presented as textured.
- Motion Pass 2: NOT delivered. An AUTHORED idle-bob action was built
  in-memory in failed GLB runs but never saved or exported because those
  runs were OOM-killed. No REAL clip exists in the file (PoseLib only).
  A realistic seductive walk/animation set, RETARGETED or REAL where
  possible, with natural opposite-leg arm swing, is owed. The in-memory
  AUTHORED bob must NOT be counted as that set.
- Phone GLB: BLOCKED, not delivered. Full export OOM-killed extracting
  primitives; character-only export (64 skinned + Physics_Breast) also
  OOM-killed extracting Genesis8Female. No phone.glb exists for Kasumi.
- Live mini: NO live 3D mini. Plain labelled fallback only: "Kasumi — no GLB
  yet, live mini owed". No purple ghost, no other character's render.
- Owed for Kasumi: bright plain-background textured Pass 1; real/retargeted
  seductive motion set (AUTHORED only if explicitly labelled as such, and
  not counted as the finished set); phone GLB (retry on quiet VM, morph
  export off, deform bones only); bone map; live mini; measurements in bio;
  jiggle tuning numbers (docs only) after Jay preview/confirmation.

## 2. Melanie Hazelton — BLOCKED at load, nothing verified in Blender
- Source: https://smutba.se/project/53d11e6b-83c5-4113-a923-3caed1ff571b/
  MsLewd, CC BY-NC-ND 4.0
- Original on disk: ~/workspace/browser_downloads/sess-730209713/browser-download-20261103T161126.234881845Z-2-MEL_LBF_V2_P.blend
  355,661,664 bytes, SHA-256 3fe1d9a7110aedb14ebe2660827a33b71421ef74873fadcad8fc73a091ef33d4
  Header is not plain BLENDER (zstd-compressed blend). Original untouched.
- Verified: file size and SHA only. Blender load was OOM-killed (exit 137)
  three times on inspect-only, after "Read blend" (once after 23 s, once
  after 91 s of processing). No bone count, mesh count, material count,
  image count, action list, or rig name is claimed for Melanie — none was
  successfully measured in this lane.
- Own rig / skin weights: UNKNOWN, not measured. Do NOT claim a rig for
  Melanie until a quiet-VM load succeeds. If the file has no rig, the
  report must say "no rig in file" with a labelled fitted-rig next step,
  never claimed as its own rig.
- Textured Pass 1 / Motion Pass 2 / Phone GLB / Live mini: ALL owed,
  none delivered. Live mini is plain labelled fallback only.
- Owed for Melanie: everything — load/verify, own-rig record, textured
  bright Pass 1, motion set, phone GLB, bone map, live mini, measurements,
  jiggle tuning (docs only, after preview).

## 3. Chun-li Summer — BLOCKED at load, Summer only
- Source: SmutBase, creator lacoux3d, CC BY 4.0, Summer ONLY.
  Never substitute Chun Li Thick for this item.
- Original on disk: ~/workspace/browser_downloads/sess-730209713/browser-download-20261103T162412.821922759Z-3-Chunli_Summer.rar
  482,206,622 bytes, SHA-256 234913928e5193889b67d4f38886cd799f548df30ffb251af74a31767c0b00a3
  (matching the page, as recorded at download). Original untouched.
- Extract (working copy only): ~/workspace/favorites-lane1/chunli-summer/extract/
  - "Chunli Summer .blend" (note the space before ".blend" — original
    internal name preserved), 363,405,392 bytes
  - textures/ folder, 78 files (counted at extraction)
  - .rar listing also shows AP_HighMaps_* texture files — extracted as-is
    under the odd-names rule above, not renamed or dropped.
- Verified: .rar listing and extracted sizes only. Blender inspect-only
  was OOM-killed (exit 137) after "Read blend". No bone/mesh/material/
  image/action counts are claimed for Chun-li Summer.
- Own rig / skin weights: UNKNOWN, not measured. Same "no rig in file"
  rule applies if a quiet-VM load finds none.
- Textured Pass 1 / Motion Pass 2 / Phone GLB / Live mini: ALL owed,
  none delivered. Live mini is plain labelled fallback only.
- Owed for Chun-li Summer: everything — load/verify, own-rig record,
  textured bright Pass 1, motion set, phone GLB, bone map, live mini,
  measurements, jiggle tuning (docs only, after preview).

## 4. Conduit — PARTIAL, inspected and rig-checked, render + GLB blocked
- Source: https://smutba.se/project/a575b642-a674-4afe-936b-e2cba9fdc7d7/
  lacoux3d, CC BY 4.0, Blender 4.4 female base with morphs
- Original on disk: ~/workspace/browser_downloads/sess-730209713/browser-download-20261103T164501.021888987Z-4-Conduit_Apex.rar
  540,977,380 bytes, SHA-256 528acd1476745c3c52149a8e5bc2b8cf6128d4d48d4f3bbf3e74c339fd7de8fb
  Original untouched.
- Extract (working copy only): ~/workspace/favorites-lane1/conduit/extract/
  - "Conduit Model.blend", 635,180,277 bytes
  - textures/ folder, 93 files (counted at extraction)
- Verified by load (Blender 5.2.0 LTS, inspect-only, succeeded once):
  - 119 mesh data blocks, 240,367 verts, 252,489 polys; 159 mesh objects,
    5 empties, 4 armatures, 3 lights, 1 camera
  - 73 materials, 119 images, 0 packed — all external, in textures/
  - 0 actions — NO real clip in the file; motion must be RETARGETED or
    AUTHORED (labelled), never claimed as real
  - Shape keys/morphs: Genesis8Female 1,039 keys, BodyHarness REDUX 116,
    Flow II_66417 152, suit_11929 161 — this is the morph-heavy base
    noted in the task. Morphs are in the original; they are NOT in any
    phone copy yet (see below).
  - Driver warnings on load (not a failure): invalid drivers on object
    "Rig" pose bones rToe(drv)/lToe(drv) scale channels — recorded, not
    hidden. Scripts "rig_ui.py" / "rig_ui.py.001" were skipped by Blender
    (scripts disabled in background mode).
- Own rig / skin weights: YES, multiple own rigs in file:
  - Main: object "Rig", data "rig", 663 bones
  - Object "Genesis 8 Female.001", 535 bones
  - Object "conduit upper kit", 18 bones; object "hair", 7 bones
  - Skinned to a rig: only 7 meshes — "Conduit Mesh" (169 vertex groups,
    main body, to Rig), "Body Suit" (28, to Rig), "suit Mesh" (88, to Rig),
    "Harness" (20, to Rig), "Eyelashes" (16, to Rig), "conduit upper kit
    Mesh" (17, to kit rig), "hair Mesh" (7, to hair rig)
  - 152 mesh objects are NOT skinned, including the large "BodyHarness
    REDUX" (128,457 verts) and "Flow II_66417" (66,416 verts) meshes and
    many WGT rig widgets. Those are in the file, preserved in the
    original, and recorded here — they are NOT part of the skinned
    character set, and no phone copy may silently claim them as rigged.
  - Full rig data: ~/workspace/favorites-lane1/conduit/rig_check.json
    and ~/workspace/favorites-lane1/conduit/inspect.json
  - Jiggle: no jiggle chain/bake measured yet in this lane; no values
    applied or invented.
- Textured Pass 1: BLOCKED, not delivered. Bright plain-background render
  framed to "Conduit Mesh" (bbox centre ~[0, -0.005, 1.044], max dimension
  1.503; kept set was the 10 character objects listed in
  conduit/render_bright.log) was OOM-killed (exit 137) during Cycles.
  No Conduit render file exists in this lane.
- Motion Pass 2: NOT delivered. No REAL clip in file. An AUTHORED idle-bob
  was built in-memory in failed GLB runs but never saved/exported.
  Realistic seductive motion set is owed, with natural arms opposite legs.
- Phone GLB: BLOCKED, not delivered. Full export OOM-killed; character-only
  export with morph export off (export_morph=False, deform bones only,
  unused images/textures off) still died during primitive extraction
  (Flow II_66417, then Genesis8Female, then suit_11929). The 1,039 morphs
  are loaded into memory on file open even when morph export is off, so
  the quiet-VM retry must also consider pruning morphs in a working copy
  (recorded by name/count) or a two-pass export. No phone.glb exists
  for Conduit.
- Live mini: NO live 3D mini. Plain labelled fallback only.
- Owed for Conduit: bright plain-background textured Pass 1; motion set
  (RETARGETED preferred, AUTHORED labelled only); phone GLB (quiet VM,
  morph handling recorded); bone map; live mini; measurements in bio;
  jiggle tuning (docs only, after preview).

## Daldri — HANDOFF ONLY, not lane-1 delivery
Before the ~11:58 handoff, this lane verified Daldri (Daldri_Final_2.02,
108,735,384 bytes, CC BY-NC-ND 4.0, version 2.02): 344 mesh data blocks /
538 mesh objects, 127,853 verts, 42 materials, 32 images (30 packed, 2
unpacked: "Daldri ears" and "Render Result"), 0 actions, armatures
"Daldri Rig" 1,046 bones and "metarig" 174 bones, 59 skinned meshes
(57 armature modifiers to Daldri Rig, 14 to no target), body "Daldri Body"
296 vertex groups, driver warnings for HARNESS BREASTS / GLOVES shape-key
mutes. A scene Cycles render (245 KB) and a body-closeup Cycles render
(638 KB) were produced, BUT both use the source purple/dark room lighting
and therefore FAIL the bright-lighting rule — they are NOT delivered as
final renders and must be re-rendered bright + plain by the owning job.
Daldri phone GLB was NOT completed (full-scene export OOM-killed;
character-only job killed at handoff). Do not duplicate Daldri in this lane.

## Files staged (docs only, no push, no binaries pushed)
- ~/workspace/favorites-lane1/LANE1-REPORT.md (this file)
- ~/workspace/favorites-lane1/kasumi/inspect.json, rig_check.json, logs
- ~/workspace/favorites-lane1/melanie/inspect*.log (failed loads only)
- ~/workspace/favorites-lane1/chunli-summer/extract/ (working-copy extract)
- ~/workspace/favorites-lane1/chunli-summer/inspect.log (failed load only)
- ~/workspace/favorites-lane1/conduit/extract/ (working-copy extract)
- ~/workspace/favorites-lane1/conduit/inspect.json, rig_check.json, logs
- Scripts: ~/workspace/favorites-lane1/inspect_only.py,
  rig_check.py, render_bright.py, phone_character2.py

## Recommended next step (for parent, not done by this lane)
Run ONE Blender job at a time on a quiet VM (no sibling Blender jobs),
in this order: Melanie load/verify → Chun-li load/verify → Kasumi bright
Pass 1 + phone GLB → Conduit bright Pass 1 + phone GLB (with morph pruning
recorded) → real/retargeted seductive motion sets for all four → jiggle
measurement (docs-only numbers) → Jay per-character preview/confirmation
→ live minis from completed GLBs only. Do not mark any of the four as 100%
until every item in its owed list above is verified on disk.
