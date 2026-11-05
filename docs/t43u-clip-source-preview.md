# t43u — stop Cycles prototypes; named study/BVH → full deform (2026-11-05)

America/Chicago.

## Binding

Jay (t43u): stop short 12fps Cycles MP4 loops. Use automatic in-repo pipelines
(`data/video-study` → BVH → `tools/roster/retarget_inject.py`) onto each
character’s full deform. In-game mixer playback of real GLB clips is the product.

## Proof (named source → moving skin joints)

| Asset | Source | Clip | Moving skin joints | Notes |
|-------|--------|------|--------------------|-------|
| `examples/qhala/Qhala_complete.glb` | authored | `QHala_AUTHORED_LIFE_v01` | **204** | File not overwritten |
| `examples/kiriko/Kiriko_study_phone.glb` | `data/video-study/v5/v5.bvh` | `STUDY_v5_bvh` | **16** (19 jobs mapped) | ~13.2s, 22 MiB Pages-safe |
| `examples/kiriko/Kiriko_study_v5.glb` | same BVH | `STUDY_v5_bvh` | **16** | 38 MiB full sibling |
| `examples/pond/Pond.glb` | authored | `PondStep` | **6** | Real clip |
| `examples/adri/Adri.glb` | UAL | `Idle_Loop__retarget_ual` | **13** | `AUTHORED_idle_60` is root-only (~2ch) — kept UAL |

Pipeline scripts: `tools/video-study/study.py` → `tools/roster/bvh_to_mixamo_glb.py` → `tools/roster/retarget_inject.py`.

Detail JSON: `docs/clip-source-joint-proof-2026-11-05.json`.

## LIFE_ROSTER (repo)

- Qhala → `Qhala_complete.glb` / `QHala_AUTHORED_LIFE_v01`
- Kiriko → `Kiriko_study_phone.glb` / `STUDY_v5_bvh`
- Pond → `Pond.glb` / `PondStep`
- Adri → `Adri.glb` / `Idle_Loop__retarget_ual`

## Preview (Cloudflare Pages — **not** `--branch main`)

- Deployment: https://faa0e861.physics-playground-pwa.pages.dev
- Alias: https://feat-source-first-roster-and.physics-playground-pwa.pages.dev
- Oversize (≥25 MiB) stripped from deploy tree only: `Qhala_complete`, `Kiriko_full`/`_study_v5`, `Adri.glb`, etc.
- Deploy-tree Qhala fallback: `Qhala_ual_phone` Dance (repo still points at complete+AUTHORED). R2 not enabled on account yet.
- menus-v6 tests: **206 passed**

## Still owed

- R2 for hero GLBs over Pages cap (complete / Adri / Kiriko_full)
- Adri hair when Jay routes SmutBase traffic
- Fix remaining partial-channel gaps (hands static in this v5 study clip — source BVH itself)
- No PR merge, no production `--branch main`, no BioMechania, no smutba until routed
