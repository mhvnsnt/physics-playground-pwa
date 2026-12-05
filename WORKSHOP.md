# WORKSHOP — Physics Playground PWA control room

**Repo:** `mhvnsnt/physics-playground-pwa` (private)
**What it is:** Physics Playground — a mobile physics lab PWA (touch demos, drills, 3D model viewer) and the home of the owner's digital-humans ("build a bitch") work: models, rigs, morphs, mocap and physics wiring, all served as a static site.
**This file:** the control room for the workshop system. Start here, then read the board, then the queue.

## Canonical home of the self-improve kit

**This repo is the canonical home of the self-improve kit.** The kit itself lives at
`docs/build-a-bitch/tools/self-improve/` — its own `REPO-HOME.md` in that directory says so:
this directory is the canonical home of the see-better / think-better / work-better kit, and
the workspace copy at `~/workspace/agent-ops/self-improve/` is only a working mirror.
When the kit improves, it lands here first (PR + full readback). Other repos point here —
do not fork the kit into another repo and call that copy canonical.

## The workshop system (7 files, all at repo root)

| File | Job |
|---|---|
| `WORKSHOP.md` | This control room — how the studio runs in this repo |
| `BOARD.md` | Who is working on what right now — claim before you edit |
| `WORK_QUEUE.md` | The ordered queue — stabilization first, then features |
| `PIPELINES.md` | How work flows: intake → build → verify → land → deploy |
| `TOOLCHAIN.md` | The exact tools this repo actually uses, as verified |
| `AGENT_WORKFLOW.md` | The step-by-step rules every agent follows here |
| `INDUSTRY_STANDARD.md` | 2026 studio practices, each marked Verified / Partial / Missing / Unknown from a live read |

## Standing laws already in force here (do not restate, obey)

- `AGENTS.md` — the repo's operating manual and accumulated laws (mocap archive rule, research-every-turn, pull-in-first is landing via PR #306).
- `HANDOFF.md` — read FIRST on pickup; update it in the same PR whenever state changes (add, don't delete).
- NO-DATA-LOSS / anti-clobber: never delete or overwrite existing work. CI enforces this on PRs (see `PIPELINES.md`).
- Source-first / pre-made parts first: pull in complete existing work before hand-building anything.
- Models ship in the game: served assets come from this repo, not from a device file loader.

## Verified state at landing of this system (2026-12-04)

- Main head: `e56e31757801ca931d1468c0858a4f38ac95df3c` (2026-11-23, merge of PR #295).
- Root: 35 entries — plain static PWA (`index.html`, `app.js`, `lab.js`, `model-viewer.js`, `styles.css`, `sw.js`, `manifest.json`), no `package.json` at root.
- Open issues: **0**. Open PRs: **28** (newest #306, 2026-11-27; oldest #19, 2026-10-14). Branches: at least 100.
- CI: `.github/workflows/ci.yml` (unit/syntax tests + no-deletion guard + Playwright e2e smoke, self-hosted runner). Deploy: `.github/workflows/deploy.yml` (Cloudflare Pages on push to main).
- Known drift: `HANDOFF.md` still names main tip `6da2bf7` (2026-11-22) and 26 open PRs — both stale. First queue item fixes that.

## How work moves

1. Pick the top item in `WORK_QUEUE.md`.
2. Claim it on `BOARD.md` before touching files.
3. Work on a branch, open a PR, let CI prove it.
4. Merge clean and add-only; close your claim on `BOARD.md` in the same PR.
5. Update `HANDOFF.md` when the state of the repo changed.
