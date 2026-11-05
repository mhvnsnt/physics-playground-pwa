# Adri bald regression diagnosis (t39) — 2026-11-05 America/Chicago

## What Jay saw
Alive clip used `examples/adri/Adri.glb` (~81.2 MiB) + `Idle_Loop__retarget_ual`.
Motion OK; **hair missing** (bald). He has a perfect complete Adri and believes we pointed at the wrong/worse file.

## Blender 5.2 import of `examples/adri/Adri.glb` (this box)
- Meshes: **`Adri Mesh` only** (22852 verts) + tiny `Icosphere`
- Armatures: **`Adri Rig` only** (727 bones) — eye/eyelid bones present; **no Hair 1 Rig / Hair 2 Rig**
- Materials include Pupils-2, Cornea-2, Irises-2, Sclera-2 (eyes exist as materials on the body mesh)
- **No objects named Hair 1, Hair 2, eyelashes** — not hidden; **not in the file**
- Actions present: Idle_Loop__retarget_ual, Walk_Loop__retarget_ual

Conclusion: this GLB is the **stripped phone/body export**, not the complete Adrii v5.2 scene. Hair was never in this GLB (not a failed import of hidden meshes).

## What the complete file is supposed to contain (docs, prior inventory)
From `docs/MASTER-OWED.md` model-adri-fix and `docs/real-model-demo-v2-inventory.md` / `docs/bare-base-status-2026-11-03.md`:

| Piece | Complete source (`Adrii_v5.2.blend`) | `examples/adri/Adri.glb` |
|---|---|---|
| Body | Adri Mesh ~20.5k verts, 557 shape keys | Adri Mesh 22.8k, morphs stripped |
| Hair | **Hair 1 + Hair 2** meshes + Hair 1 Rig (89) + Hair 2 Rig (57) | **ABSENT** |
| Eyes | Pupils-2 / Cornea-2 textured | materials present, may be untextured |
| Clothing | Dress/Bottom/etc. (bare-base hid them) | none (bare intentional) |
| Size | ~340 MB blend / ~325 MB rar | ~81 MB GLB |

Cited local paths (NOT on this box right now after exhaustive search):
- `browser_downloads/sess-3768164200/Adrii_v5.2.rar` (339,853,206 bytes) — all-urls-todo on_disk_path
- `~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend` (~340 MB)
- `adri_bare.blend` (~355 MB) — hair kept, clothes hidden

## Search result this pass
- `find /` for `Adrii_v5.2.rar`, `Adrii_v5.2.blend`, `adri_bare.blend`: **zero hits**
- Only GLBs: `examples/adri/Adri.glb` and near-identical `/workspace/rt/out/Adri.glb`
- Google Drive search: (see companion note after MCP returns)

## Rules in force
- **Do not** keep rendering bald `Adri.glb` as if it is complete Adri
- **Do not** invent hair with AI
- **Do not** overwrite a good complete file with this worse GLB
- Re-export phone GLB **from** Hair 1+2 blend once source is recovered; keep complete blend/rar intact

## Next actions
1. Recover `Adrii_v5.2.rar` / `.blend` from Drive, Jay machine, or one SmutBase re-download of https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ (queue: SmutBase 13 / STEP 3 — may need Jay priority bump over Batch H head for t39)
2. Blender inventory Hair 1/2 + re-export hero GLB with hair (not morph-stripped bald body-only)
3. Only then re-render Adri alive clip

_Generated 2026-11-05 11:24 box-local (America/Chicago)._

## Parent-verified (same day)
- Clip bytes ~85,331,312; pygltflib: 1 mesh "Adri Mesh", 731 nodes, 18 mats, 20 images, 2 anims; no Hair 1/2.
- Complete: Adrii_v5.2.blend (Hair 1/2 + rigs + Eyelashes + clothes, 161 meshes) at `/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend` and rar `browser_downloads/sess-3768164200/Adrii_v5.2.rar` (339,853,206 B) — neither on this box.
- SmutBase: https://smutba.se/project/e371196e-c8ac-4c48-b9ee-a73450bc474e/ (MilkGuy_3D, CC BY-NC-ND 4.0).
- Idle_Loop__retarget_ual moves only 17 joints — keep that motion feel; hair must come from complete source.
- We did not overwrite a good complete file; phone export dropped separate hair/lash meshes.
