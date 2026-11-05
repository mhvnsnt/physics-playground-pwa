# Roster truth — measured 2026-11-05

Measured from the real GLB bytes with `tools/roster/measure_glb.py` (parses GLB JSON + reads every animation
accessor; a clip counts as MOVES only if ≥3 skin joints change rotation/translation). Raw data:
`docs/roster-truth-2026-11-05.json`. Blender 5.2 import checks: `docs/blender-checks/`.
I measured files, not pixels — no screenshots were taken in this pass.

A clip named idle is **not** treated as moving. Verdicts: HAS_REAL_MOTION · FROZEN_CLIPS (clip exists, no bone moves)
· NO_CLIPS (rigged, zero animations) · MOTION_BUT_BROKEN_TIMES (bones move but keyframe times are garbage, e.g. 1e29 s)
· STATIC_PROP (no skin).

All 84 tracked GLBs: {'HAS_REAL_MOTION': 15, 'STATIC_PROP': 26, 'FROZEN_CLIPS': 13, 'NO_CLIPS': 28, 'MOTION_BUT_BROKEN_TIMES': 2}. Rigged characters (≥40 joints, not props/toys): 39 → {'FROZEN_CLIPS': 8, 'HAS_REAL_MOTION': 12, 'NO_CLIPS': 17, 'MOTION_BUT_BROKEN_TIMES': 2}.

## Jay's "looking good" set (Qhala, Adri, Kiriko, Pond)
| file | size | joints | clips | verdict | clips measured |
|---|---|---|---|---|---|
| `examples/adri/Adri.glb` | 85.3 MB | 727 | 1 | **FROZEN_CLIPS** | AUTHORED_idle_60 (2.5s, 0 bones move) |
| `examples/kiriko/Kiriko.glb` | 27.1 MB | 246 | 0 | **NO_CLIPS** | — |
| `examples/kiriko/Kiriko_full.glb` | 39.3 MB | 246 | 0 | **NO_CLIPS** | — |
| `examples/pond/Pond.glb` | 11.8 MB | 224 | 1 | **HAS_REAL_MOTION** | PondStep (1.292s, 8 bones move) |
| `examples/qhala/Qhala.glb` | 3.5 MB | 1463 | 0 | **NO_CLIPS** | — |
| `examples/qhala/Qhala_complete.glb` | 30.9 MB | 1463 | 3 | **HAS_REAL_MOTION** | QHala_AUTHORED_LIFE_v01 (6.0s, 226 bones move), QHala_AUTHORED_LIFE_lash_shapekeys (6.0s, 0 bones move), QHala_AUTHORED_LIFE_head_shapekeys (6.0s, 0 bones move) |

Plain words:
- **Qhala**: `Qhala_complete.glb` really moves — 226 of 1463 joints move in a 6 s clip. The lighter `Qhala.glb` has no clips. Blender 5.2's own glTF importer crashes on `Qhala_complete.glb` (shape-key weight animation on a mesh with no shape keys: `obj.data.shape_keys` is None) — that's an export defect to fix from the original blend.
- **Adri**: looks good in pose/materials, but its only clip `AUTHORED_idle_60` moves **0** bones. Any life on screen is the JS breathing layer, not clip data. Needs a real action re-exported from the original Rigify blend (727 bones, imports cleanly in Blender 5.2).
- **Kiriko**: both `Kiriko.glb` and `Kiriko_full.glb` have **zero** animations (246 joints). They use `EXT_meshopt_compression`, which the stock Blender 5.2 importer can't decode (`libmeshoptimizer.so` missing) — so the Blender lane needs the uncompressed original.
- **Pond**: real but small — `PondStep` 1.29 s, 8 bones move (224 joints). This is the newer 11,763,020-byte boots GLB. Imports cleanly in Blender 5.2.

## Everyone else
| file | size | joints | clips | verdict | clips measured |
|---|---|---|---|---|---|
| `examples/astra/Astra.glb` | 29.6 MB | 1099 | 4 | **HAS_REAL_MOTION** | Armature_Astra (0.367s, 0 bones move), Armature_Astra.001 (0.867s, 0 bones move), PoseLib (0.083s, 274 bones move) |
| `examples/baigo/Baigo.glb` | 6.8 MB | 651 | 1 | **FROZEN_CLIPS** | rigAction (0s, 0 bones move) |
| `examples/biofemale/BioFemale.glb` | 10.2 MB | 246 | 0 | **NO_CLIPS** | — |
| `examples/buildabod/buildabod_phone_clip.glb` | 1.7 MB | 174 | 1 | **HAS_REAL_MOTION** | AUTHORED_step_sway_loop (2.833s, 17 bones move) |
| `examples/chatur/Chatur.glb` | 2.4 MB | 52 | 0 | **NO_CLIPS** | — |
| `examples/chunli-summer/ChunliSummer.glb` | 18.7 MB | 670 | 0 | **NO_CLIPS** | — |
| `examples/conduit/Conduit.glb` | 44.8 MB | 663 | 0 | **NO_CLIPS** | — |
| `examples/daldri/Daldri.glb` | 31.7 MB | 1047 | 0 | **NO_CLIPS** | — |
| `examples/essi/Essi.glb` | 12.7 MB | 501 | 1 | **FROZEN_CLIPS** | 00_A_RIG_MiruAction (0s, 0 bones move) |
| `examples/goldenthumbs/goldenthumbs_phone_clip.glb` | 0.9 MB | 706 | 2 | **HAS_REAL_MOTION** | AUTHORED_step_sway_loop (2.833s, 85 bones move), EmptyAction (1.033s, 0 bones move) |
| `examples/jessy/jessy_phone.glb` | 15.7 MB | 526 | 4 | **FROZEN_CLIPS** | Esfera_acción.003 (0s, 0 bones move), Esfera_acción.008 (0s, 0 bones move), Esfera_acción.009 (0s, 0 bones move) |
| `examples/kasumi/Kasumi.glb` | 45.0 MB | 875 | 0 | **NO_CLIPS** | — |
| `examples/kirillvolkov/KirillVolkov.glb` | 7.7 MB | 743 | 1 | **FROZEN_CLIPS** | rigAction (12690.33s, 0 bones move) |
| `examples/laezel/laezel_real.glb` | 4.8 MB | 418 | 1 | **HAS_REAL_MOTION** | BG3 Female Rig.001|Scene (5.0s, 34 bones move) |
| `examples/lestya/Lestya.glb` | 3.8 MB | 779 | 6 | **MOTION_BUT_BROKEN_TIMES** | rig_anus (12690.33s, 779 bones move), rig_blink_bot (3.67573895453828e+27s, 779 bones move), rig_blink_top (1.7914180374195548e+28s, 779 bones move) |
| `examples/madelyn/Madelyn.glb` | 3.8 MB | 170 | 0 | **NO_CLIPS** | — |
| `examples/megami/Megami.glb` | 19.5 MB | 52 | 0 | **NO_CLIPS** | — |
| `examples/melanie/Melanie.glb` | 80.4 MB | 436 | 1 | **HAS_REAL_MOTION** | LBF RIGAction (4.25s, 145 bones move) |
| `examples/menajerii/Menajerii.glb` | 13.9 MB | 52 | 0 | **NO_CLIPS** | — |
| `examples/mrsmith/MrSmith.glb` | 10.7 MB | 609 | 0 | **NO_CLIPS** | — |
| `examples/orn/Orn.glb` | 20.0 MB | 460 | 1 | **FROZEN_CLIPS** | 000_HorsemannAction (0s, 0 bones move) |
| `examples/piranha-plant/PiranhaPlant.glb` | 20.4 MB | 117 | 3 | **HAS_REAL_MOTION** | FlipMocap (21.375s, 20 bones move), UAL_Idle (2.5s, 18 bones move), UAL_Walk (1.333s, 22 bones move) |
| `examples/poppy/Poppy.glb` | 11.3 MB | 425 | 1 | **FROZEN_CLIPS** | 000_RIG_PoppyAction (0s, 0 bones move) |
| `examples/rahkasa/Rahkasa.glb` | 51.0 MB | 975 | 0 | **NO_CLIPS** | — |
| `examples/ryusan/Ryusan.glb` | 2.1 MB | 73 | 1 | **HAS_REAL_MOTION** | CMU135_04_boxing (0.0s, 69 bones move) |
| `examples/scarlett/Scarlett.glb` | 19.9 MB | 251 | 0 | **NO_CLIPS** | — |
| `examples/spooki/spooki_phone.glb` | 2.7 MB | 284 | 0 | **NO_CLIPS** | — |
| `examples/studio-female/studio_female_clip.glb` | 3.5 MB | 706 | 1 | **HAS_REAL_MOTION** | AUTHORED_step_sway_loop (2.833s, 85 bones move) |
| `examples/succubus/Succubus.glb` | 12.1 MB | 557 | 0 | **NO_CLIPS** | — |
| `examples/tobi/Tobi.glb` | 4.1 MB | 73 | 1 | **MOTION_BUT_BROKEN_TIMES** | CMU135_04_boxing (1.2742542819600106e+29s, 45 bones move) |
| `examples/wolf-werewolf/wolf_werewolf_phone.glb` | 6.7 MB | 707 | 1 | **FROZEN_CLIPS** | AUTHORED_idle_60 (2.5s, 0 bones move) |
| `examples/yeahboy/yeahboy_phone.glb` | 5.4 MB | 74 | 1 | **HAS_REAL_MOTION** | AnonRigAction (1.0s, 31 bones move) |
| `examples/yeahgal/yeahgal_phone.glb` | 4.8 MB | 74 | 1 | **HAS_REAL_MOTION** | AnonRigAction (1.0s, 31 bones move) |
