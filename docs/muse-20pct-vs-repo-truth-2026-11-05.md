# Muse “20%” vs repo truth (t41u) — 2026-11-05 America/Chicago

SHA: `3cf3441` + follow-ups this pass. Branch: `feat/source-first-roster-and-dcc`. **No PR #48/#49/#50 merge. No `--branch main`.**

## Muse claimed → measured now

| Muse said | Repo truth |
|---|---|
| ~20% / only Adri staged | Site + menus v6 + character select + talk/act/gift/studio + **schedules, needs, memory, Invisible God / god hand, drive loop, tissue, VIEW camera, toys/USE, town lot dressing** are in-repo and tested |
| “38 characters” whole roster | Use `docs/roster-truth-2026-11-05.*` — not a flat 38. Many examples/* GLBs on this branch |
| Adri / Kiriko / Qhala frozen | **Adri:** Idle moves (17 joints) but **bald** phone GLB (1 mesh). Complete = Adrii_v5.2 Hair 1/2 — rar/blend **not on box**; CF blocks SmutBase cloud fetch. **Kiriko:** Walk UAL moves (mse_mid ~398); clip short (~2.75s loop). **Qhala:** was dual-rig / wrong map stuck; **fixed** `Qhala_ual_phone.glb` (3.4 MiB) Idle+Dance+Walk on DEF-bip_* skin (20/20 map) — wired as live featured file |
| Schedules / needs / memory not built | `DEFAULT_LIVING_SCHEDULES` in `lab/lab-menus-v6-world.js`, `lab/lab-living-mind.js`, `lab/lab-drive-loop.js` — present |
| Maker not built | HS2-**pattern** maker windows exist in menus-v6 — not a ripped HS2 install |
| Unreal not built | Honest: machine-blocked |
| One tap 21 patched files | **Do not merge** those PRs; UAL already on **23** example GLBs this branch — wire into play (done for roster FEATURED list) |

## Landed this push-train (playable jump)

- `lab/core/viewer-camera.js` + viewInspect (Prisma/WWE orbit/crane/truck/dolly, presets)
- TOY_CATALOG expanded + Items USE + LOT_DRESSING furniture/toys + autumn_park HDRI
- `docs/staged-url-inventory-2026-11-05.md`, Adri bald diagnosis
- **Qhala whole-body phone:** `examples/qhala/Qhala_ual_phone.glb` (Dance featured). `Qhala_complete.glb` untouched
- **Pond UAL phone:** `examples/pond/Pond_ual_phone.glb`
- Alive proofs under `/workspace/rt/living-systems/alive-video/` (pond, chunli, qhala dance, kiriko, wand, deform)
- menus-v6 tests: **206 passed**

## Still owed (honest)

- Adri hair from complete source (SmutBase browser/CF or Jay upload of Adrii_v5.2.rar)
- Longer Kiriko showcase (loop/hold Idle 4s+)
- all-urls-todo recovered downloads (CF bot wall from cloud IP — needs box browser + optional Route-traffic)
- 151 URL NOT RECOVERED — never invent
- Jay-blocked: Batch M 18+, Kyoko, Amethyst, Vo, Sketchfab, Areola method
- Every model talking / full GPU face pipeline — not one day
- Pages 25 MiB: Adri/Kiriko_full/Qhala_complete over cap → R2 or phone variants
- Unreal: machine-blocked

## Preview

Deploy with wrangler **feature branch alias only** (never `--branch main`). Deployed this pass (Cloudflare Pages, **not** `--branch main`):
- Deployment: https://683205a5.physics-playground-pwa.pages.dev
- Alias: https://feat-source-first-roster-and-t9pn.physics-playground-pwa.pages.dev
- Latest (t42u ViewerCamera): https://d2afd402.physics-playground-pwa.pages.dev
- Includes `Qhala_ual_phone.glb` + `Pond_ual_phone.glb` + viewer-camera; oversize GLBs stripped for 25 MiB cap

_Generated 2026-11-05 11:31 box-local (America/Chicago)._
