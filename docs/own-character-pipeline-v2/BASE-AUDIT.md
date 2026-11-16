# BASE-AUDIT — what base templates were already on disk vs newly pulled

Audit date: 2026-11-04. Rule applied: list exactly what exists, with paths
and licences, before building. Nothing was guessed.

## Already on disk (before this job)

| Template | Where | Licence / status |
|---|---|---|
| Genesis8Female base mesh (inside original Kiriko's blend) | `~/workspace/own-character-pipeline/teardown/` documents it; the blend itself is Kiriko's original file (SultryRenders, SmutBase) | **NOT reusable as a base.** It is part of a collected character's file (Daz Genesis base + her morphs). Copying it out into a new character would copy a collected/Daz-derived mesh. Technique only: Genesis shows the right topology pattern (separate head/body, morph families), but ORIGINAL-02 does not use this mesh. |
| Collected character blends (Adri, Kiriko, Qhala, Daldri, Pond, Kasumi, Jessy, …) | Various `~/workspace/` model folders (see v1 teardown) | All are finished characters under their creator licences for private use — none is a free base template, none was copied. |
| Blender 5.2.0 LTS | `~/workspace/blender/blender-5.2.0-linux-x64/blender` | GPL (Blender Foundation). The host app, already on disk. |
| MPFB2 / MakeHuman / MB-Lab / HumGen / MetaHuman / VRoid / Daz bases | **None present.** No mpfb, makehuman, mblab, humgen, metahuman, or vroid file existed anywhere on disk before this job (targeted directory checks + the v1 pipeline's own audit, which lists no such base). | — |

## Newly pulled in this job (free route, no sign-in, no paywall)

| Item | Source | Size / version | Licence |
|---|---|---|---|
| MPFB2 source | `git clone --depth 1 https://github.com/makehumancommunity/mpfb2.git` → `~/workspace/own-character-pipeline-v2/tools-src/` | Commit `6ff1eb3` ("Merge pull request #459") | Code GPL-3.0; bundled assets + generated output CC0 1.0 (LICENSE.md §B/§C/§D, read from the clone) |
| makehuman_system_assets CC0 pack | `https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip` → `~/workspace/own-character-pipeline-v2/makehuman_system_assets_cc0.zip`, unpacked to `system_assets/` | 268 MB, SHA-256 `b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107` | CC0 1.0 (asset pack). Contains skins (incl. `young_caucasian_female`), eyes, teeth, tongue, hair, clothes, eyebrows, eyelashes. |
| MPFB2 bundled data (inside the clone) | `tools-src/src/mpfb/data/` — `3dobjs/base.obj`, `targets/` (body + face morphs), `rigs/standard/` (incl. `game_engine_with_breast`), `textures/` (face/lips/ears/nails maps) | Part of the clone above | CC0 1.0 (bundled assets) |

## What was NOT pulled, and why

- **Daz Genesis Starter Essentials:** needs Jay's own Daz account sign-in
  in a browser; not downloaded here. Even if downloaded, its mesh may not
  ship in a phone GLB without an Interactive License per product (see
  TOOLS.md row 5).
- **MetaHuman / Unreal:** needs Unreal Engine 5.6 + Core Data + Epic
  account; not installed on this VM in this job.
- **HumGen3D:** paid ($68/$128); not bought, not installed.
- **MB-Lab:** free, but AGPL output licence + Blender 4.0 target; kept as
  fallback, not pulled, since MPFB2 succeeded.
- **VRoid / Ready Player Me / UMA:** wrong style or wrong engine; not pulled.

## Build inputs actually used for ORIGINAL-02

MPFB2 clone + system-assets pack only. See `build_original_02.py` for the
exact macro values, target list, skin path, and rig name. The build report
(`build_report.json`, written by the build script) records vertex counts,
bone list, shape keys, dimensions, and skin success/failure.
