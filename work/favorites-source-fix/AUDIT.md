# Favorites source fix — AUDIT (steps 1–2)

Job: fix Qhala, Adri, Kiriko Original from their REAL SmutBase source files
(Pond method). No guards, no machinery around broken files — fix the files.

## 1. Originals on disk — VERIFIED by file (Blender inventory pending a slot)

| Model | Original file | Size (bytes) | Record | Match |
|---|---|---|---|---|
| Qhala | `browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend` | 117,072,476 (ls 112M) | 117,072,476 B, CC BY-NC-SA 4.0, qhala_rig 1,463 bones, 0 actions | YES — SHA-256 `d5b715ec3f085f75fbac6a16b69c5b9f366c512ba56c36363b32ed4edff867b4` |
| Adri | `real-model-demo-v2/_adri/Adrii_v5.2.blend` | 355,696,902 (ls 340M) | 355,696,902 B, 557 shape keys (Adri Mesh), Adri Rig 727 | YES size; bones/keys/actions to confirm by Blender inventory |
| Kiriko | `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend` | 28,463,254 (ls 28M) + `textures/` 79 files, 169 MB | 28,463,254 B + 169 MB textures, Genesis 246 + Rigify 624, 415 shape keys, 0 actions | YES size; bones/keys/actions to confirm by Blender inventory |

Adri note: the summary's "252 MB face blend" does NOT match any file found —
the only Adri original on disk is the 355,696,902 B Adrii_v5.2.blend (also in
`ui-art-work/extract/`, same size). The 252 MB figure is uncorroborated; the
inventory run will settle bone/shape-key counts from the file itself.

## 2. Shipped / select GLBs — DIAGNOSED by GLB JSON parse (no Blender needed)

### Qhala — `integrated-rebuild/models/Qhala_complete.glb` (30,880,812 B)
- 2 skins: qhala_rig 1,463 joints + cobra_girl_metarig 774 joints. Bones PASS.
- 8 meshes, ALL skinned. Morphs: body 34, head 36×3, feet claws 1,
  eyebrows (Cube) 0, eyelashes (Cube.002) 0, eyes (Tiny Eye) 0.
- 10 images. 3 animations: QHala_AUTHORED_LIFE_v01 (6 s, 4,396 channels) +
  lash/head shapekey anims (0.84 s each).
- FAULTS (confirmed): (a) clip is T-pose — measured 88.8–105.4° upper-arm
  angle, hands at shoulder height 6 s, max 4.6° arm-bone rotation; (b) morph
  targets missing on eyebrows (orig 7), eyelashes (orig 40), eyes (orig 15)
  while the GLB's own shapekey animations target exactly those meshes;
  (c) 3 images missing vs original 14: body_glow.png, head_glow.png,
  head_eyemask.png (only *_glowTrim variants kept); (d) textures at 2048 px
  vs original 4096 px (size flag).

### Adri — `integrated-rebuild/models/Adri_phone.glb` (85,331,312 B)
- 1 skin: Adri Rig 727 joints. Bones match working-copy armature (727).
- 1 mesh: "Adri Mesh", 18 primitives, ALL skinned, **0 morph targets**.
- 20 images. 1 animation: AUTHORED_idle_60 (2.5 s, 2,183 channels).
- FAULTS (confirmed): (a) NO hair — original has Hair 1 (63,720 verts) +
  Hair 2 (86,237 verts); (b) NO clothing — original has Dress, Top, Bottom,
  Pantie; (c) 0 morph targets vs original 557 shape keys on Adri Mesh
  (face is bone-driven per mapping, so motion does not depend on morphs —
  but the file claims completeness it does not have); (d) clip is FROZEN —
  measured 0.00° bone motion in 2.5 s (only rig root moves 1.1°); the life
  the player sees comes from the procedural breathing/sway driver, not the
  clip; (e) 2 untextured materials (Pupils-2, Cornea-2).

### Kiriko — `integrated-rebuild/models/Kiriko_phone.glb` (45,569,364 B)
- 1 skin: 624 joints present BUT the only mesh node ("Kiriko Mesh",
  21 primitives, Genesis8Female data) has NO skin — STATIC mesh.
  The skin exists in the file; the mesh is not bound to it.
- 7 images. 1 animation: AUTHORED_idle_60 (2.5 s, 1,874 channels).
- FAULTS (confirmed): (a) mesh renders static — the worst fault of the three;
  (b) missing meshes vs original: 'Mask' (1,017 verts, rigid) and
  'PS Panty Mesh' (596 verts, ARMATURE SkinBinding); (c) 0 morph targets vs
  original 415 (Kiriko Mesh) + 12 (eyelashes) + 12 (eyebrows) + 268 (Panty);
  (d) missing texture 'Kiriko_Eyes_B' on EyeMoisture-4; (e) clip FROZEN —
  0.00° bone motion in 2.5 s, same as Adri; (f) only the Rigify 624 skin is
  in this file — the Genesis 246 rig from the original is absent here
  (the audit's other staged Kiriko GLB has the opposite fault: Genesis only).
  Correct re-export carries BOTH rigs (870 joints total).

## 3. Motion sources — VERIFIED on disk

- Retarget library (`mocap-library/library/by-model/`): covers videos 1–129
  ONLY. None of the top-15 clips (301/139/027/386/341/151) exist there.
- Qhala v153: `models-do-top15/qhala-lane/v153_qhala.blend` (144 MB),
  1,917/1,917 frames keyed on her own rig (IK-target driven), face via
  verified mapping (48 mapped; candidate cheekPuff/jawForward/jawLeft/
  jawRight USED by that lane). Source was a copy of
  `bare-base-work/qhala/qhala_bare.blend` — a working copy, not the raw
  original. REUSE the action; do not rebuild.
- Kiriko v151: `models-do-top15/out/v151-kiriko.blend`, action
  RETARGETED_TOP15_v151_kiriko, 160 frames, armature "Kiriko" (Genesis),
  47 face channels keyed, shape_map empty (face is bone-driven).
  Source was `all-models-fix/kiriko/kiriko_work.blend`. RENDER IN PROGRESS
  by the top15 driver at job start (chunk 129–144 of 1–160).
- Adri 301/139/027: NOT baked yet. Bake 301 with retarget_top15.py
  (run_commands.sh line) from the original Adrii_v5.2.blend in hold 2.

## 4. Face control — bone-driven on all three (mappings verified)

- Qhala: Rigify bones, 697 unique face bones, tongue chain 94.
- Adri: Genesis/Daz-style bones, 137 face / 47 mouth / tongue 18.
  Morphs are original-only alternatives, not the face driver.
- Kiriko: Genesis 123 + Rigify ~134 face bones (253 total), tongue 19 unique.
- Consequence for export: morph restoration matters for completeness
  (Qhala lash/brow/eye keys drive her GLB shapekey anims; Kiriko lash/brow
  keys), but FACE MOTION comes from bones. Phone GLBs keep face-named
  shape keys + all keys on small meshes (<2,000 verts); body-shape morphs
  (Adri 557 mostly body, Kiriko 415 mostly Genesis proportions) stay in the
  work blend — restorable on demand, excluded from the phone GLB for size.
  This decision is recorded here, not hidden.

## 5. Blender queue at job start (2026-11-05 ~13:00 UTC)

- RUNNING: top15 driver, Kiriko v151 render, chunk 129–144 (118/160 frames).
  ~28 min left at ~103 s/frame, then the driver exits.
- WAITING: Qhala life job (needs 2× 5-min free checks, 3 h deadline from
  12:06); Adri deform runner (30 s poll, runs fix_v2 on first free window).
- THIS JOB: watcher1 armed 13:03 — polls every 10 s, claims BLENDER-LOCK
  on the first genuinely free window, runs inventory + exports, releases.
  Hold 2 (Adri 301 bake + motion GLBs + proof renders) follows after review.
