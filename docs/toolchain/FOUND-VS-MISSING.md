# Toolchain wire-up — found vs missing (2026-11-04, staged)

Private repo only: `mhvnsnt/physics-playground-pwa`. Nothing in this folder
is pushed, merged, or live. Live files were not touched.

## What Jay pasted vs what is actually here

| Pasted claim | Verified here | Status |
|---|---|---|
| Branch `chore/sandbox-toolchain-roadmap-20261104` with `scripts/setup-toolchain.sh`, `docs/TOOLCHAIN.md`, `docs/ROADMAP-SANDBOX.md` | Local clone `~/workspace/repo-push-work` has main only; `git ls-remote` shows NO remote branch with that name (checked 2026-11-04) | NOT FOUND on this machine. Rebuilt below from what IS here; the original branch, if it exists elsewhere, still needs a verified fetch before its exact files are claimed. |
| Draft PR #44 start-flow research | Remote head ref `refs/pull/44/head` = `efe98a8…` = branch `docs/start-flow-research-20261103` | HEAD EXISTS remotely. Draft-vs-ready title/state NOT verified: the GitHub MCP read tool for PRs is not in Muse's reviewed read-only set (it demands a write-capable approval), so no approval card was triggered and no PR was opened, merged, or changed. Main already carries `docs/game-start-flows.md` (Lyra start research). |
| Draft PR #46 ASSET-PIPELINE.md, MODEL-STATUS.md, AGENTS.md pointer | Remote head ref `refs/pull/46/head` = `489e9d5…` = branch `docs/asset-pipeline-model-status-20261104` | HEAD EXISTS remotely. Same PR-state limit as #44. Neither `ASSET-PIPELINE.md` nor `MODEL-STATUS.md` exists on main (main has `docs/HANDOFF.md` only). Content must be fetched from the PR branch in a verified step before landing. |
| Draft PR #47 HANDOFF.md, REFERENCES.md, full list mapped | Remote head ref `refs/pull/47/head` = `35101e2…` = branch `docs/handoff-references-20261104` | HEAD EXISTS remotely. Same PR-state limit. Main has `docs/HANDOFF.md`; a `REFERENCES.md` with the full list mapped was NOT found on main. |
| Toolchain "installed and verified": Blender 4.3.2, MPFB2 2.0.18, ffmpeg 7.1.5, yt-dlp 2025.04.30, OpenCV 5.0.0, PySceneDetect 0.7.2, MediaPipe 1.2.2, gltfpack/meshoptimizer 1.3, gltf-transform Draco 4.5.1, KTX2 toktx 4.4.2, Playwright 1.48.2 | Re-verified on THIS VM (see TOOLCHAIN.md) | MIXED. Blender is 5.2.0 LTS (not 4.3.2); ffmpeg is 8.1.2 (not 7.1.5); yt-dlp is 2026.10.26 via `python3 -m yt_dlp` (not 2025.04.30; bare `yt-dlp` is not on PATH). OpenCV 5.0.0 confirmed. MediaPipe import FAILS (NumPy 1.x vs 2.5.4 mismatch) — 1.2.2 NOT verified. gltfpack, meshopt, toktx NOT on PATH. MPFB2 NOT installed into Blender 5.2 (only a CC0 assets zip + source on disk). Playwright/PySceneDetect/Draco versions NOT re-verified in this job — not claimed. |
| Deploy/CI fix + start flow "still running" | `.github/workflows/ci.yml` + `deploy.yml` exist in the clone | EXISTS as files. CI result is NOT claimed green here. One pre-existing local test failure is known from the side-chat verification (gameplay-touch requires a `stage/` file not in the clone) — it is owed, not hidden. |
| "Pond and Ryusan asset work, and Lake" on hold | Jay's correction 2026-11-04: NOTHING is on hold | ACTIVE queue — see ACTIVE-QUEUE.md. No item in this package is labelled on-hold. |

## The "ignore blockers" instruction — how it was applied

Jay said to ignore blockers and that there are no holds. That was applied
as: **no work item is parked**. It was NOT applied as permission to skip
licence, verification, or safety gates: no commercial game file was copied,
nothing was bought, no PR was merged, and nothing is claimed live or
playable until the 390×844 live-URL test passes. Real blockers (MediaPipe
import failure, missing gltfpack/toktx, unmerged PRs, unpassed live test)
are listed as OWED work below, not ignored and not hidden.

## What this package wires up, staged

- `TOOLCHAIN.md` — toolchain rebuilt from versions verified on this VM.
- `scripts/setup-toolchain.sh` — re-runnable check script for this VM.
- `ROADMAP-SANDBOX.md` — Lyra layers → Experiences → staged PWA screens.
- `modules/studio-v1.js` + `tests/studio-v1.test.mjs` — Studio v1: lights,
  camera presets, photo capture, and clip-based poses driving the real
  staged scene (see the module header for its honest limit: it drives
  clips the GLB already carries; full bone-pose authoring is phase 2).
- `plans/mobile-textures.md` — KTX2 loader wiring + the 11 GLBs over 25 MiB.
- `plans/cards.md` — character/outfit/scene cards (PNG + embedded settings).
- `plans/start-flow.md` — default pick, live menu model, live minis,
  5-step tutorial, first goal, 390×844 live-URL gate.
- `plans/deploy-ci.md` — deploy/CI allowlist work.
- `ACTIVE-QUEUE.md` — Pond, Ryusan, Lake status (all ACTIVE).
- `LANDING-MANIFEST.md` — what the land job takes next.

## Explicitly NOT done here

- No push, no PR opened/merged/closed, no live file changed.
- No GLB rewritten, no texture converted (gltfpack/toktx missing — owed).
- No Blender render (other jobs hold the one-Blender slot).
- No claim that anything here is live or playable on a phone.
- The pasted branch's exact files were NOT recovered — only rebuilt
  equivalents from verified local sources.
