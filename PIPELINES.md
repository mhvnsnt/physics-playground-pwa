# PIPELINES — how work flows in Physics Playground PWA

All pipeline facts below were read from the repo on 2026-12-04 (`.github/workflows/ci.yml`, `.github/workflows/deploy.yml`). If a workflow changes, update this file in the same PR.

## 1. Intake → branch

- Work starts from `WORK_QUEUE.md`, claimed on `BOARD.md`.
- Every change lands by pull request to `main`. Direct pushes to main are not the pattern — the recent history is merge commits from named lane branches (e.g. PR #295, #299–#303).
- Branch names carry the lane and date (`lane-d-handoff-refresh-20261123`, `pull-complete/rokoko-aimocap-20261122`). Keep that pattern.

## 2. Verify — CI (`.github/workflows/ci.yml`)

Runs on every PR and on pushes to `main`, on a **self-hosted** runner, Node 20:

1. **Unit + syntax tests:** `node --test tests/` — 18 test files plus `roster/`, `scaling/`, `toolchain/` suites under `tests/`.
2. **No-deletion guard (PRs only):** the job fails if the PR deletes any file versus its base. This is the repo's anti-clobber law enforced by machine — add-only PRs pass by construction.
3. **E2E smoke:** Playwright Chromium (installed per-run, `playwright@1.57.0`) serves the repo root on a local HTTP server and runs `e2e/smoke.mjs` (all labs, both models) and `e2e/nav.mjs`, uploading screenshots as an artifact (upload failure alone does not fail the job).
   - Known exclusion: `e2e/local.mjs` is **not** run — it tests the device file loader the owner unwired from the player path on 2026-11-08 (models ship in the game). The workflow file itself documents this.

## 3. Land

- Merge only when CI is green and the PR deletes nothing (the guard proves the second half).
- Owner-held PRs stay open until the owner calls them — several are held by design (see `WORK_QUEUE.md` Q2).

## 4. Deploy (`.github/workflows/deploy.yml`)

- Trigger: push to `main` (or manual dispatch). Self-hosted runner, repo-checked so it only runs in this repo.
- Stages a static `dist/` by copying the tree **excluding** `.git`, `.github`, `node_modules`, `e2e`, `tests`, `dist`, `private/`, and anything matching `*teardown*` / `*ripped*` / `assets-private/` — then **fails the deploy** if any private/teardown path still slipped into `dist/`.
- Publishes with Wrangler to **Cloudflare Pages** (project `physics-playground-pwa`, branch `main`). Requires the repo secrets for the Cloudflare token and account ID; the job errors clearly if they are missing.
- The PWA is also shaped for other static hosts (`vercel.json`, `wrangler.toml`, `_headers`, `manifest.json`, `sw.js` all at root) — Cloudflare Pages is the wired pipeline; the others are config on disk, not verified pipelines.

## 5. Asset pipeline (models and mocap)

- Intake brings **all** source data with a model (per `HANDOFF.md` / `AGENTS.md`): source blends land via GitHub Releases (e.g. the Adri source blend staged in release `adri-source-20261126`), served GLBs live in the repo (`examples/`, `content/`).
- The model registry is `content/models.json`, with `content/models-data.js` generated from it — regenerate, don't hand-edit the generated file.
- Mocap archive rule (AGENTS.md): every video's URL, hash/size/duration, mocap CSVs, animation clip, and pipeline script version are indexed in the repo; raw video bytes stay on disk (too big for git), and that limit is stated, never hidden.
- `LANDING-MANIFEST.md` at root (77 KB) is the running record of what has landed — keep it current when assets land.
