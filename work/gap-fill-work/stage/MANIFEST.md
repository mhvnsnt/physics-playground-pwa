# GAP-FILL UNIFIED STAGE — MANIFEST, 2026-11-04 (STAGED ONLY, nothing pushed)

Repo: mhvnsnt/physics-playground-pwa (PRIVATE). Base: main HEAD a7504c1, cache v53.
This folder unifies the three gap-fill sub-jobs. Per-item detail lives in:
- [game-code/REPORT.md](../game-code/REPORT.md)
- [blender-exports/REPORT.md](../blender-exports/REPORT.md)
- [fb-method/REPORT.md](../fb-method/REPORT.md) and [other/OTHER-ITEMS.md](../other/OTHER-ITEMS.md)

## game-code/ — staged text patches (see game-code/stage/MANIFEST.md for full detail)
- `game-code/lab/lab-menus-v6-world.js` — in-world neighbour switch bar + named-building MTV push-out. Tests: gap-fill.test.cjs 20/20, menus-v6 67/67, node --check PASS. NOT-PROVEN-LIVE (needs headed check).
- `game-code/lab/lab-menus-v6-world.diff` — review aid only, do not land.
- `game-code/tests/gap-fill.test.cjs` — test only, do not land in lab/.
- `game-code/phone-proof/phone-proof.mjs` + `PHONE-PROOF-PROCEDURE.md` — repeatable phone-proof procedure/script (syntax-checked, NOT RUN — no live browser in this job).
- `game-code/pr41-reconciled/` — PR #41's 5 files verbatim (ci.yml, deploy.yml, build-public-dist.sh, e2e/nav.mjs, e2e/smoke.mjs) + RECONCILIATION.md. Nothing merged; #42/#43 recommended CLOSE-WITH-REASON by owner.
- `game-code/pr19-20-reconciled/AGENTS.md` + `docs/NO-DATA-LOSS-RULES.md` + `.github/workflows/no-deletion-guard.yml` — one reconciled AGENTS.md; 5 rule conflicts flagged for Jay (see REPORT.md §8).

Landing note: apply the v6 patch with a SINGLE cache bump — do NOT stack it blindly with the land-fold v54 bump; the parent picks one next version.

## blender-exports/ — 13 Toybox phone GLBs (13,269,396 B total; full per-file bytes/SHA/meshes/images/anims in blender-exports/stage/MANIFEST.md)
BaseballBat_phone.glb, BenWa_phone.glb, CokeBottle_phone.glb (0 images — CokeTexture2K.png missing from disk), CokeCan_phone.glb (label texture missing), Corncob_phone.glb, DoggyDong_phone.glb, DoubleEnder_phone.glb, FloorDildo_phone.glb, HairBrush_phone.glb, HorseDilder_phone.glb (procedural/transmissive as authored), LubeTube_phone.glb, MagicWand_phone.glb, Sharpie_phone.glb.
Proof stills: `blender-exports-proof/` (Cycles 128, denoised, bright; Sharpie also has a side view).
NOT in this stage (deliberately, not substitutes): Lae'zel textured GLB (OOM-blocked), recovery favorites finished versions (blocked — see REPORT.md), AnalHook (already has a GLB).

## fb-method/ — NO staged method
No METHOD.md: gallery-dl and Cobalt both failed on video 6 (see REPORT.md §9). Evidence logs are in fb-method/test-v6/ in the sub-job folder, not copied here because there is no working method to stage.
