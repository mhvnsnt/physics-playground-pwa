# WORK_QUEUE — the ordered queue for Physics Playground PWA

**Rule: stabilization first.** Fix drift, stale docs, and the PR backlog before any new feature work. Work top-down; claim on `BOARD.md` before starting an item.

## Q1 — Refresh HANDOFF.md to reality (stabilization)

`HANDOFF.md` (last updated 2026-11-23) says main tip is `6da2bf7` (#301, 2026-11-22) and 26 open PRs. Verified 2026-12-04: main head is `e56e31757801ca931d1468c0858a4f38ac95df3c` (merge of PR #295, 2026-11-23) and there are **28 open PRs, 0 open issues**. Update the tip, the counts, and §6's held-PR list. Add, don't delete — per the file's own rule.

## Q2 — Triage the 28 open PRs (stabilization)

28 PRs are open, the oldest from 2026-10-14 (#19, NO-DATA-LOSS rules). Several are owner-law PRs that overlap: #306 (PULL-IN-FIRST, 2026-11-27), #280 (PRE-MADE PARTS FIRST), #278 (sourcing rule), #20 (AGENTS.md anti-clobber), #19 (NO-DATA-LOSS). Owner decides merge order for the law PRs; the rest get a keep / rebase / park verdict each, recorded here. Two are marked NO MERGE / draft by their own titles (#256, #41–#43 drafts) — leave those states alone unless the owner says otherwise.

## Q3 — Decide PR #305 or close the Adri morph gap another way (stabilization)

`HANDOFF.md` names the Adri served-GLB morph gap as "the gap to fix first" (source blend: 557 shape keys; served GLB: 0 morphs). PR #305 (2026-11-26) wires 556 named morphs into the served `examples/adri/Adri.glb` and is still open. Owner's call: land #305, or record why not and what replaces it.

## Q4 — Root README is a staging note, not a project README (stabilization)

`README.md` at root (12,634 bytes) is currently a staging doc — "Model measurements and bios — staging for parent push" — not an overview of the project. Give the repo a real front page (what the PWA is, how to run it, where the docs live, link to `WORKSHOP.md` / `HANDOFF.md`) and move the staging content under `docs/` where staging notes belong. Add-only until the owner approves the move of the staging text.

## Q5 — Branch sweep (stabilization)

At least 100 branches exist (the first page of 100 is full). Many are dated work lanes from Oct–Nov 2026 whose PRs already merged or are still open. List them, match each to its PR state, and propose a keep/archive list for the owner. No branch is deleted without the owner's say — NO-DATA-LOSS applies to branches too.

## Q6 — Performance budgets on paper (new capability, after Q1–Q5)

`INDUSTRY_STANDARD.md` marks performance budgets **Missing**: there are perf tests (`tests/perf-groups-wiring.test.mjs`) and a 2026-11-03 perf report in `docs/`, but no written budget (max served GLB size, first-load weight, frame-time target) that CI checks. Write the budget from the current served state, then wire the check.

## Q7 — ADR starter set (new capability, after Q1–Q5)

No `docs/adr/` exists. The big standing decisions already live as laws in `AGENTS.md` and rule PRs. Backfill ADRs for the decisions already made (static no-build PWA, self-hosted CI runner, Cloudflare Pages deploy with private/teardown exclusion, models-ship-in-the-game) so future agents read the *why* in one place.

## Done

- Workshop system landed (the 7 root docs) — 2026-12-04.
