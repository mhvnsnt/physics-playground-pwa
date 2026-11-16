# Toolchain verification — 2026-11-04 (side-chat land + stage + wire job)

Private repo only. This note verifies what was actually checked on this VM.
It does NOT copy version numbers from a pasted report without checking them,
and it does NOT claim a branch, PR, or tool as landed unless it is in this
clone and verified below.

## Clone state at start of this job

- Clone: ~/workspace/repo-push-work, origin
  https://github.com/mhvnsnt/physics-playground-pwa.git
- Branch: main only in this clone. HEAD = e31a74c, working tree clean.
- Branch `chore/sandbox-toolchain-roadmap-20261104` does NOT exist in this
  clone (no local branch, no remote branch in `git branch -a`).
- Draft PRs #44 (start-flow research), #46 (ASSET-PIPELINE / MODEL-STATUS /
  AGENTS pointer), #47 (HANDOFF / REFERENCES) are reported by the parent
  only. They are NOT verified in this clone, NOT merged here, and NOT
  claimed as landed in this batch. Their content, if it is to land, must be
  fetched from the PR branch itself in a separate, verified step.

## Versions verified on this VM (2026-11-04 CST)

Checked by running the tool, not by copying a pasted list:

- ffmpeg: 8.1.2 (NOT 7.1.5 as in the pasted report)
- yt-dlp: 2026.10.26 via `python3 -m yt_dlp --version`
  (NOT 2025.04.30 as in the pasted report; bare `yt-dlp` is not on PATH)
- Python: 3.12.3
- Node: v24.22.1 locally. The repo CI workflow uses Node 20, so the local
  `node --test tests/` invocation differs from CI — see Tests below.
- OpenCV: 5.0.0 (opencv-python-headless 5.0.0.93,
  opencv-contrib-python 5.0.0.93)
- MediaPipe: pip package 1.2.0 installed, BUT `import mediapipe` FAILS
  on this VM with a NumPy 1.x vs 2.5.4 mismatch (matplotlib / numpy core
  import error). MediaPipe is therefore NOT working in this Python
  environment right now, and version 1.2.2 from the pasted report is NOT
  verified. This is a blocker for any new MediaPipe run here until the
  NumPy mismatch is fixed or a clean environment is used. It does NOT
  invalidate CSVs already tracked on disk.
- Blender: NOT on PATH on this VM. Blender 4.3.2 from the pasted report is
  NOT verified and NOT claimed. The repo already contains a Blender 5.2.0
  split archive under tools/blender-5.2.0/ (parts landed in earlier
  commits) and tools/blender5/TOOLCHAIN.md describes a Blender 5.x
  pipeline. Reassembling / running Blender 5.2.0 is a separate step.
- gltfpack / meshoptimizer: NOT on PATH on this VM (unverified, not claimed).
- MPFB2, Playwright, Unreal Engine, MetaHuman, Daz Studio, Live Link Face,
  Rokoko, FaceCap, SheepIt, Steam: NOT verified in this run. They are
  documented in the repo as desktop-side / check-later sources
  (tools/blender5/TOOLCHAIN.md, docs/TOP50-PULLINS.md) and are NOT claimed
  as installed here.

## Lyra roadmap pointers (already in this repo, not duplicated here)

- docs/ROADMAP.md
- docs/lyra-5.8-upgrade.md, docs/lyra-linux-fix.md,
  docs/lyra-mobile-game-flow.md
- tools/blender5/TOOLCHAIN.md and tools/blender5/README.md
- docs/fullstack-adult-10-wiring.md (earlier full-stack wiring, distinct
  from the new docs/fullstack-wiring/ batch in this landing)

## Top 3 next builds (reported by parent, NOT done in this batch)

1. Studio v1: Pose & Photo Studio panel lights, poses, camera and photo
   mode driving the real scene.
2. Mobile textures: KTX2 loader, slim the 11 GLBs over 25 MiB.
3. Character, outfit and scene cards: PNGs with settings embedded, for
   save, load and share.

No GLBs are landed in this batch, so item 2 is not started here.

## Tests / CI (local, before pushing)

- Fullstack tests (new batch): `python3 docs/fullstack-wiring/tests/test_fullstack.py`
  — 9 tests, OK (pytest is not installed; the file runs under unittest).
- Repo tests: `node --test tests/*.mjs tests/*.cjs` on this VM
  (Node 24; the CI workflow's `node --test tests/` form does not resolve
  as a directory on Node 24 locally) — 539 pass, 1 fail.
  The 1 failure is PRE-EXISTING and unrelated to this batch:
  tests/gameplay.test.cjs requires `../stage/lab/gameplay-touch.js`,
  which is not in this clone. It failed the same way on the clean tree
  before staging.
- GitHub Actions CI (unit + e2e smoke) and Cloudflare Pages deploy run
  on push and are NOT verifiable locally. Their result is pending after
  push; it is NOT claimed green in this note. Deploy requires the repo
  Cloudflare secrets, which are not checked here.

## What is NOT wired up by this note

- The sandbox toolchain branch and its setup script
  (scripts/setup-toolchain.sh, docs/TOOLCHAIN.md, docs/ROADMAP-SANDBOX.md
  as described in the pasted report) were not found in this clone and
  were not landed here. If that branch is recovered, its files must be
  staged, hashed, and verified in the same stage-then-land order.
- No work is claimed as live or playable on a phone by this batch.
  Deploy and start-flow work remain running / owed, per the parent.
