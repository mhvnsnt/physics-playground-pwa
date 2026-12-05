# INDUSTRY_STANDARD — 2026 studio practices vs. this repo

Each practice is labelled from a **live read of the repo on 2026-12-04** (root listing, both workflow files, `tests/` listing, recent commits, open PR/issue lists):

- **Verified** — seen in the repo, working as described.
- **Partial** — present but incomplete, stale, or enforced only in part.
- **Missing** — looked for, not there.
- **Unknown** — could not be settled from what was read.

## 1. Trunk-based git + CI — **Partial**

`main` is the single trunk and all recent work lands by PR from short named lane branches (merges #295–#303 in the last 15 commits) — that part is trunk-based in practice. CI exists and runs on PRs. But the trunk discipline is strained by the backlog: **28 open PRs** and **at least 100 branches**, some PRs open since 2026-10. Trunk-based only works when branches are short-lived; the sweep is queued (`WORK_QUEUE.md` Q2/Q5).

## 2. Automated verification — **Verified**

`.github/workflows/ci.yml` runs three real gates on every PR and push to main: unit + syntax tests (`node --test tests/` — 18 test files plus roster/scaling/toolchain suites), a no-deletion guard, and a headless-browser e2e smoke (Playwright Chromium, `e2e/smoke.mjs` + `e2e/nav.mjs`, screenshots uploaded). One documented gap, stated in the workflow itself: `e2e/local.mjs` is intentionally not run since the owner unwired the device file loader (2026-11-08).

## 3. Build / release pipeline — **Verified**

No build step (static site — see §7), and the release side is a real pipeline: `deploy.yml` stages a filtered `dist/`, hard-fails if private/teardown material slips in, and deploys to Cloudflare Pages via Wrangler on every push to main. Deploy docs also exist (`docs/DEPLOY-CLOUDFLARE.md`, `docs/pages-ready.md`). Caveat: it runs on a self-hosted runner and depends on two repo secrets; there is no staging/preview environment in evidence — that part is **Unknown**, not claimed.

## 4. ADRs (architecture decision records) — **Missing**

No `docs/adr/` directory exists in the 310-entry `docs/` listing. Architecture is documented (`docs/ARCHITECTURE.md`) and decisions live as laws in `AGENTS.md` and rule PRs — but there is no ADR set where each decision stands alone with its why. Backfill is queued (`WORK_QUEUE.md` Q7).

## 5. Asset provenance by checksum manifest — **Partial**

Strong habits exist: `LANDING-MANIFEST.md` (77 KB) records landings at root; the mocap archive rule in `AGENTS.md` requires every video's hash/size/duration and pipeline version to be indexed; measurements in `README.md` publish method and uncertainty with each number. But a single checksum manifest covering served assets (file → SHA → source) was **not** found as one artifact — provenance is spread across the landing manifest, release notes, and per-system JSONs in `docs/`. Partial, with the pieces present.

## 6. Performance budgets — **Missing**

Performance is *measured* — `tests/perf-groups-wiring.test.mjs`, `docs/perf-report-2026-11-03.md` — but no written budget (max GLB size, first-load weight, frame-time target) exists that a check can fail against. PR #305 alone grows the served Adri GLB from ~4.2 MB to ~16.1 MB; with no budget on paper, that trade-off has nothing to be judged against. Queued as `WORK_QUEUE.md` Q6.

## 7. The practices this repo already leads on

- **Add-only / no-data-loss, machine-enforced** — the CI deletion guard is stricter than most studios run. **Verified.**
- **Provenance-first intake** — source blends preserved (GitHub Releases), served files derived, methods published with numbers. **Verified** as a working rule (see §5 for the manifest gap).
- **Handoff discipline** — `HANDOFF.md` as a maintained pickup doc is the practice most teams skip. **Partial** only because it had drifted one PR behind at this reading (Q1 fixes it).
