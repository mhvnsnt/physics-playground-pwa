# TOP-FIVE MODELS — RANKING DECISION (measured, 2026-11-16)

**Decision (owner rule, 2026-11-16 ~12:29 EST):** the #5 spot is decided by what the
actual information says inside the models' own data, on the same criterion as #1–4
— **rig/skeleton/facial capability from verified records** — not by which memory entry
says what.

## Verdict: #5 is MEGAMI. Da'Ree is alternate #5 (first alternate).

The two MEMORY.md entries disagreed (one ranked Da'Ree 5th, one Megami 5th). Both models
were measured from their own files with the same instruments on 2026-11-16. The numbers
below are the decision; the record stops disagreeing with itself here.

## Measured comparison (same instruments, same day)

| Dimension | Megami | Da'Ree | Winner |
|---|---|---|---|
| Rig size, source armature | **469 bones** (Parvati armature, census) | **1,399 bones** (rig) + metarig 371 + rig.001 57 + rig.002 36 | Da'Ree (3.0×) |
| Rig size, served GLB skin | 54 joints (WH rig) / **470** (v25 Parvati line) | **1,400 joints** (Rigify rig) | Da'Ree (served line) |
| Deforming face bones | **131 face bones** total (60 `(drv)` drivers + 71 plain) | **82 DEF face bones** (of 315 DEF) | Da'Ree on count; see distinct-controls row |
| Distinct face CONTROLS (base names, layer/side/segment/driver stripped) | **92** (brow inner/mid/outer, cheek upper/lower, eyelid inner/upper/lower × inner/outer, squint, lip corner/upper/lower inner/outer, nasolabial, nostril, nose, chin, jaw, jawClench, tongue, teeth, gaze, ears, upper/lowerFaceRig) | **81** raw — but padded with Rigify mechanism bones (handles/glues/offsets/reparents); **17 deforming** (DEF brow.B/T, cheek.B/T, chin, eye_rotator, forehead, jaw, lid.B/T, lip.B/T, nose, teeth.B/T, tongue) | Megami |
| Face morphs (unique, by name) | **58** (jaw/lip/mouth/tongue + assists, PHM brow/nose compression, cheek crease) | **3** (Eye - Heart, Eye - Pupil Size, Eye - Size) | Megami (19×) |
| Total unique morphs | **474** (source census; served GLB carries all 474; v25: 476) | **38** source (39 key blocks) / **23** served | Megami (12× source, 20× served) |
| Raw morph-target total (measure_glb.py, per-primitive sum) | 7,584 served / 6,678 v25 (474 unique × 16 primitives) | 108 served (23 unique × primitives) | Megami — but raw totals double-count duplicated primitives; unique is the capability number |
| Corrective morphs | 24 (+ tongue/mouth assists) | ~6 (elbow/knee) | Megami |
| Finger / palm bones | 68 | **198** (full finger IK chains + masters + targets) | Da'Ree |
| Breast / butt bones | 2 / 0 | **54 / 34** | Da'Ree |
| Real animation clip in file | 0 clips (Tekken moveset frame data: 304 moves in `content/movesets/megami.json`) | **rigAction, 4,201 channels** over 1,403 nodes (1,314 face channels) — the only new intake with a real clip | Da'Ree (clip) / Megami (moveset data) |
| Face system built on her | **GNM 383-param face + lash v7 + afro v2** (face/glam hub) | None | Megami |
| Base | DAZ Genesis-based Parvati; Tekken base Jun Kazama | Genesis 8 Female mesh + Rigify rig (Samzan) | — |
| Licence | SmutBase intake via Western Heart | CC BY-SA 4.0 | — |

## Why Megami wins on the #1–4 criterion

The #1–4 precedent weights **facial data + morphs over raw joint count**:
- #1 Adri: 727 joints + **557 shape keys + 52 blendshapes tracked / 40 ever active** ("most facial data").
- #2 Kiriko: 246 joints + **full DAZ face rig**.
- #3 Vielra: **1,965 morphs** (most morphs in a served GLB).
- #4 Mae Okyra: **969 morphs**.

Joint count alone never carried a rank. By that precedent, Megami's facial advantage
is decisive: **58 face morphs vs 3, 474 total morphs vs 38, 92 distinct face controls
vs 17 deforming**, plus the GNM face system and the face/glam hub work built on her.
Da'Ree's rig is the biggest in the line (1,399 bones) with the fullest finger and
breast/butt chains and the only real clip — that is real, and it is why she is the
alternate — but on rig/skeleton/**facial** capability as #1–4 define it, the face
is where the rank is decided, and Megami's face is far ahead.

## Da'Ree stays alternate #5

If the owner ever weights raw rig size over facial data, Da'Ree takes the spot: she
has the biggest rig in the line (1,399 bones), the only real animation clip
(rigAction, 4,201 channels), full finger IK (198 bones), and breast/butt chains
(54/34) no other top-five model has. She is first alternate, not dropped.

## Sources (all measured 2026-11-16, files named)

- Megami source census: `docs/build-a-bitch/models/megami/CENSUS.json` (PR #194) —
  Parvati(Commission).blend: 469 bones, 475 key blocks (474 morphs + Basis),
  55 meshes, 66 objects, 123 packed textures, 0 actions.
- Megami served GLB: `examples/megami/Megami.glb` (18,562,548 B, sha256
  `e0035dc0…`) — 54 joints, 7,584 raw / 474 unique morphs, 0 anims.
- Megami v25 GLB: `megami-angel-graft-v25.glb` (62,221,612 B) — 470 joints,
  6,678 raw / 476 unique morphs, 0 anims.
- Da'Ree source blend: `Daree.blend` (291,790,873 B, release
  `model-intake-20261108`) — audited in Blender 5.2.3 headless: rig 1,399 bones,
  metarig 371, rig.001 57, rig.002 36; 39 shape-key blocks (38 unique);
  4 actions (rigAction, ChockerAction, GoddessDressAction, SpeedoPose).
- Da'Ree served GLB: `examples/daree/Daree.glb` (14,466,516 B, sha256
  `6bfb28c9…`) — 1,400 joints, 108 raw / 23 unique morphs, rigAction 4,201 ch.
- Method: `measure_glb.py` (same instrument for all GLBs); GLB JSON-chunk
  name extraction + camelCase-aware token classification (face stems split on
  case transitions, so `rBrowInner(drv)` counts as brow; `ear` matched whole-token
  only, so `forearm`/`rear` are not face); distinct controls = base names with
  layer prefix (ORG/DEF/MCH), side (.L/.R), numeric segment suffix (.001–.004),
  and `(drv)` stripped. Workdir:
  `~/workspace/_ceiling-100-20261116/build/top5-ranking/` (audit JSONs,
  measure outputs, classify scripts).
- Caveat: Da'Ree's served GLB is meshopt-compressed, so per-joint weight counts
  are not readable from the raw BIN; the 1,400-joint skin list and the 1,399-bone
  source rig agree within 1, so the rig size is verified two ways. Megami's
  served 54-joint rig is the weak line; her ranking rests on the 469-bone source
  armature / 470-joint v25 line, the same source-level basis #1 Adri is ranked on.

## Standing top five (after this decision)

1. **ADRI** — 727-joint skin, 557 shape keys, 52 blendshapes tracked / 40 ever active.
2. **KIRIKO** — Genesis 8, 246 joints, 259,879 verts, full DAZ face rig.
3. **VIELRA** — 1,965 morphs served (most morphs in a served GLB).
4. **MAE OKYRA** — 969 morphs served.
5. **MEGAMI** — 469 bones / 474 morphs (source), 131 face bones, 58 face morphs,
   92 distinct face controls, GNM face hub, Tekken moveset (304 moves).
   Alternate #5: **DA'REE** — 1,399-bone Rigify rig, rigAction clip (4,201 ch),
   198 finger bones, 54 breast / 34 butt bones, 38 morphs (3 face).
