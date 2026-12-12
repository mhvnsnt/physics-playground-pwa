# AGENT_WORKFLOW — how an agent works in Physics Playground PWA

Step by step. This file sits **under** `AGENTS.md` (the repo's law book) and `HANDOFF.md` (the pickup doc) — if anything here conflicts with them, they win.

## On pickup

1. Read `HANDOFF.md` first, then `AGENTS.md`, then `WORKSHOP.md`, `BOARD.md`, `WORK_QUEUE.md`.
2. Check the live state before trusting any doc: current main head, open PRs, open issues. (Docs drift — at this system's landing, `HANDOFF.md` was one PR behind main and two PRs behind on counts.)
3. Take the top unclaimed item in `WORK_QUEUE.md`. Stabilization items outrank features.

## Before editing

4. **Claim on `BOARD.md` first.** No claim, no edit.
5. Search for existing work before building anything: this repo's `docs/` (310 entries), `tools/`, `examples/`, and the self-improve kit at `docs/build-a-bitch/tools/self-improve/`. Pull in complete existing work; hand-build only the gap, and say in the PR what you searched. (This is the pull-in-first / pre-made-parts-first law — PRs #306 and #280.)
6. For model work: source-first. Work from the model's own source files (blends, rigs, shape keys); served GLBs are built from source, never patched blind. Intake brings ALL source data.

## While working

7. Branch per lane, named with the lane and date, like the existing history.
8. **Add-only.** Never delete or overwrite existing files, models, or docs. CI's no-deletion guard will fail the PR anyway — treat a deletion as a design error, not a nuisance. Corrections are made by adding the corrected version and noting the supersession.
9. Big binaries do not go in the tree: source blends and other oversize files go to GitHub Releases, and the repo holds the index, hashes, and pointers (the mocap archive rule in `AGENTS.md` is the model for this).
10. Generated files are regenerated, not hand-edited (`content/models-data.js` comes from `content/models.json`).

## Landing

11. Open a PR to `main`. In the description: what changed, what you searched (rule 5), what you verified, and what is still owed. Plain words.
12. CI must be green: `node --test tests/` + the no-deletion guard + the Playwright e2e smoke. A red CI is not landed by argument.
13. Merge only clean, add-only PRs. Owner-held PRs (law PRs, anything the owner marked held) wait for the owner's call.
14. **Close your claim on `BOARD.md`** in the same PR or a follow-up, with the PR number.
15. If the state of the repo changed, update `HANDOFF.md` in the same PR (add, don't delete) and keep `LANDING-MANIFEST.md` current for landed assets.

## The self-improve kit

16. This repo is the kit's canonical home (`docs/build-a-bitch/tools/self-improve/`). Improvements to the kit land **here first**, by PR with full readback. The workspace mirror (`~/workspace/agent-ops/self-improve/`) follows this repo, never the other way round.

## Stop conditions

- You hit a rate limit, a missing secret, or a permission wall: stop, write down exactly where, and report. Do not route around a hard stop.
- A step would delete, replace, or ship something the laws above protect: stop and ask the owner.


---

## RIGHT FIRST TIME — THE LAW (boss order, 2026-12-05)

`RIGHT_FIRST_TIME.md` in this folder is standing law over all work here: sources arrive perfect (damage is our pipeline's fault, never the source's), full-system checklist before starting and before presenting, nothing half-finished presented as done, no excuses — and pull proven tools/systems first (commercial-grade, open source, community reverse-engineered). Hand-tooling is allowed only when the boss asks for innovation, when the thing genuinely does not exist yet, or as glue between proven systems. Where a proven tool exists, a homemade substitute is a rule violation.


## Enforcement pack (boss's order, 2026-12-05)

The full pack lives in `law/` in this folder: the law itself
(`law/RIGHT_FIRST_TIME.md`), the mandatory handoff structure
(`law/HANDOFF_TEMPLATE.md`), the deliverables verifier
(`law/verify_deliverables.py`), and the CI workflow
(`law/enforcement.yml`, ready to copy into `.github/workflows/`).
Rules for every job in this project: handoffs follow
`law/HANDOFF_TEMPLATE.md`; deliverables must pass
`law/verify_deliverables.py` before they are presented as done.
