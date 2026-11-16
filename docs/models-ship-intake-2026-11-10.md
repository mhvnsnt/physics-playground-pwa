# Batch-3 intake — census addendum (2026-11-10)

Follow-on to `docs/models-ship-census-2026-11-09.md` (PR #160, live cache v69,
52/52 served). This addendum covers the batch-3 intake models from GitHub
release `model-intake-20261108` (all 10 payloads re-downloaded and verified
size + sha256 against `batch3-models-manifest.json` before use).

## Converted, registered, served (3) — live cache v70, probe 55/55 GLB-OK

| Model | Entry | Served build | Contents preserved | Named gaps |
|---|---|---|---|---|
| Vielra (dark elf OC, BBiyagi, CC0 1.0) | examples/vielra/Vielra.glb | 5,032,260 B | 8 meshes, 1 skin, 1,965 morph targets | 0 anims (named-gap state in viewer); textures are external links in the source .blend (0 packed) — export carries geometry/rig/morphs with default material factors, texture relink owed; authoring set-dressing (backdrop plane + volumetrics cube) removed at export, disclosed |
| Mae Okyra (OC, baloonyboi, CC BY-NC-ND 4.0) | examples/maeokyra/MaeOkyra.glb | 6,563,484 B | 26 meshes, 2 skins used, 8 images, 969 morph targets | 0 anims (named-gap state); 2 orphan shape keys (invalid 'from' pointers) deleted by Blender on load — source defect, disclosed |
| Da'ree (Samzan, CC BY-SA 4.0) | examples/daree/Daree.glb | 14,466,516 B | 53 meshes, 1 skin, 28 images, 108 morph targets, rigAction (4,201 ch) | 3 of the source's 4 actions (ChockerAction, GoddessDressAction, SpeedoPose) are pose actions on other objects, not the armature's active action — not exported, disclosed |

Conversion method: official Blender 4.2.3 LTS portable, export with
`export_apply=False` (with apply=True the Blender glTF exporter strips ALL
shape keys — measured: Mae 672 keys → 0, Vielra → 1; with apply=False morphs
survive and the standard dedup/prune/weld/texture-reduce/WebP/meshopt pipeline
preserves them: Vielra 1,965, Mae 969, Da'ree 108 morph targets in the served
builds). Proof: `docs/models-ship-intake-proof-2026-11-10/` — harness renders
through the game's own loader stack (intake-vielra.png shows the elf in her
maid set, untextured per the note above; intake-maeokyra.png; intake-daree.png
at rigAction 0.4 s) + `intake-proof-info.json` + live probe
`probe-after-v70.json` (55/55 real GLB bytes at
https://physics-playground-pwa.pages.dev, cache v70, deployment
e2d5a75f-0a88-41a6-85cb-c87bce884885).

## Blocked — named, with exact blocker (7)

Reptilian/Alien woman (Trumbonsukk, CC BY-SA 4.0), Juniper Actias (Samzan,
CC BY-NC-ND 4.0), Matara Kan (Samzan, CC BY-NC-ND 4.0), Grussy (justyschultzy,
CC BY 4.0), Desert Gobbo (PalewdasArts, CC BY-NC-SA 4.0), Lizzy (TealGerudo,
CC0 1.0), Hara (GREENGRASS, CC BY-NC-ND 4.0).

Blocker: the source .blend files are a nonstandard serialization variant —
17-byte header `BLENDER17-01v0502` instead of the stock 12-byte header — and
are rejected with "not a blend file" by stock Blender 4.2.3 LTS and 3.6 LTS,
including the two files that were never compressed (so this is not a
decompression artifact; the zstd decompression of the others was verified
byte-identical via two independent readers). Payload content is genuine
Blender data (REND/GLOB/TEST/DNA1/ENDB blocks at coherent offsets, real
scene strings, low wrapper entropy — not encryption), but the block-header
layout does not match any stock walk. Remaining routes: (a) re-pull the
originals from SmutBase — per `model-intake/INTAKE.md`, SmutBase is Anubis
bot-walled to plain HTTP and earlier pulls went through the owner's browser
session, so this needs one browser pass over the 7 project pages; or
(b) a DNA1 self-describing-format parser/converter (the files carry their
own structure definitions) as its own RE lane.
