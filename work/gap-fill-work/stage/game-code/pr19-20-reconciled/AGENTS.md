# AGENTS.md

Operating manual for AI agents working in this repo. The laws below are
mandatory for every agent, every commit, every merge. This file reconciles
two drafts that could not both merge as-is: PR #20 ("Add AGENTS.md with
anti-clobber laws", branch `agents-md-anti-clobber-20261017`) and PR #19
("docs: NO-DATA-LOSS rules + deletion guard", branch
`docs/no-data-loss-rules`, whose AGENTS.md was a short pointer to
`docs/NO-DATA-LOSS-RULES.md`). Nothing from either draft is dropped: the
PR #20 laws are kept in full in §1, the PR #19 rules are kept in §2 (full
detail in `docs/NO-DATA-LOSS-RULES.md`, which ships alongside this file),
and §3 records where the two drafts pulled in different directions and
how this reconciliation settles them. Where §3 names a genuine conflict,
Jay (the repo owner) is the one who settles it — see the gap-fill report.

## 1. ANTI-CLOBBER LAWS (PR #20, owner 2026-10-17 — the DXMMII 54k-file wipe)

On 2026-10-17, commit cd3bf38 ("DXMMII limb system", PR
mhvnsnt/western-heart#221) deleted 54,456 files against 105 additions.
The commit message said nothing about deletions. Nobody read the
deletion list before merging. The repo was 99.996% gone. These laws
exist so that never happens again. Every agent, every repo, every
commit, every merge.

1. DELETION CHECK — before every commit, read `git status` and the diff
   stat. Every deleted file in the diff must be something your task
   intended to delete. A deleted file your task did not delete on
   purpose means STOP: do not commit, do not push, report what you
   found. The working tree is wrong, not the task.
2. OWN THE TREE — never `git add -A` or `git commit -a` in a working
   tree you did not fully populate yourself. Before committing, verify
   the tree is complete: file counts match the remote branch you
   branched from (your task's own additions and changes aside). A tree
   missing files you didn't delete is damaged — don't sweep it into
   history.
3. CIRCUIT BREAKER — if a commit would delete more than a handful of
   files outside your task's scope, STOP and report instead of
   committing. A big deletion count is a hard stop, not a warning to
   scroll past. Committing unexplained deletions "and letting someone
   else figure it out" is the failure.
4. SAY THE DELETIONS — the commit message names every deletion. One
   deleted file gets one line; many deleted files get a count plus what
   category went. A commit whose message and diff disagree is a hard
   failure — don't push it.
5. MERGE GATE — the merger reads the PR's deletion list against the task
   description before merging. Unexplained deletions block the merge.
   "CI is green" does not excuse a deletion list the task never asked
   for. A red, conflicting, or lossy PR stays open with a comment
   naming the blocker.

## 2. NO-DATA-LOSS RULES (PR #19, MANDATORY)

Read and follow [`docs/NO-DATA-LOSS-RULES.md`](docs/NO-DATA-LOSS-RULES.md)
(canonical: mhvnsnt/agent-ops). In short, and binding even in short form:

1. History is permanent — no force-push (including `--force-with-lease`
   or `+refspec`) on any branch that has ever been pushed; no rebase,
   amend, reset or squash of pushed commits; no `reset --hard`,
   `checkout -- .`, `clean -fd` or stash drop/clear on shared or
   someone else's work (stash or commit to a `-wip` branch first); no
   filter-repo / filter-branch / BFG / history rewrite; no branch or
   tag deletion (local-only scratch excepted) without explicit owner
   approval in chat; merged PR branches are kept. To undo: `git revert`
   (a new commit), never rewrite.
2. Assets are never lost — no deleting or replacing an asset
   (GLB/FBX/PNG/audio/video/zip/any binary) unless a backup exists
   first: a SHA-256-verified Release asset in `mhvnsnt/box-storage`
   (release digest must equal the local `sha256sum`), or a pushed
   `backup/...` / `-wip` branch containing the file, verified with
   `git ls-tree`. Record the backup location + sha256 in WORKLOG before
   replacing. Replacements are additive where possible (new
   filename/version); the old file is kept until the owner approves
   removal.
3. Feature branches and PRs only — never push directly to `main`.
   Branch → PR → merge. Merge `origin/main` INTO the feature branch to
   catch up (merge commit); never rebase to catch up. A PR merges only
   when ALL hold: (a) GitHub says MERGEABLE and mergeStateStatus CLEAN;
   (b) CI is confirmed green (every latest workflow run = success);
   (c) `git diff --diff-filter=D --name-only origin/main...HEAD` is EMPTY
   (or the PR has the owner label `approved-deletion`); (d) `gitleaks
   detect` is clean; (e) the build passes; nothing on main is broken.
   Red or conflicting PRs stay OPEN with a comment naming the blocker.
4. Push incremental work as it gets done — commit and push small,
   often. Nothing valuable lives only on the box. Before stopping:
   `git status` clean and `git log @{u}..` empty in every clone
   (0 dirty / 0 unpushed). Use `-wip` branches for unfinished work.
5. WORKLOG — every repo keeps `WORKLOG.md`. Log every change: date,
   agent, branch, what, why, source, backups made (with sha256). Note:
   at reconciliation time this repo had no `WORKLOG.md` on main — the
   first merge of this file must create one, not assume it exists.
6. Backup and verify before any disk cleanup — before deleting anything
   on disk: push it (branch or Release asset), then verify (`git
   ls-remote` / `git ls-tree` for code, release asset digest ==
   `sha256:<local sha256sum>` for binaries). Only verified items may be
   removed from disk. Anything in doubt is backed up again, never
   deleted.
7. Never touch other agents' or Muse's work — do not reset, rebase,
   overwrite, close, or delete another agent's branches, PRs, worktrees,
   stashes or files. Claim work in `agent-ops/CLAIMS.md`; coordinate,
   don't clobber.
8. Secrets — never print or commit secrets (mask to 6 chars). `gitleaks`
   must be clean.

Enforcement: branch ruleset on the default branch (block force-push,
block deletion, require PR where the plan allows) and CI workflow
`.github/workflows/no-deletion-guard.yml` (fails any PR that deletes
files unless labelled `approved-deletion`, an owner-only label). That
workflow ships alongside this file.

## 3. Where the two drafts pulled apart — settled here, for Jay to confirm

(a) Closing a PR. PR #19 §7 says never close another agent's PR; PR #20
§5 says a red/conflicting/lossy PR stays open with a comment naming
the blocker. Settled: agents never close anyone else's PR. Only the
repo owner may close a draft, and only with a written reason (this is
the basis for the #42/#43 close-with-reason recommendation in the
gap-fill report — all three drafts are authored by mhvnsnt, so Jay as
owner is the one who can close them; an agent must not).
(b) "Push often" vs "own the tree". PR #19 §4 wants status clean before
stopping; PR #20 §2 forbids `git add -A` in a tree you did not populate.
Settled: the PR #20 check runs FIRST, then the PR #19 push. A clean
status is never achieved with `git add -A`.
(c) Catching up a branch. PR #19 §3 says merge `origin/main` in, never
rebase; PR #20 is silent. Settled: PR #19 governs — merge, don't rebase.
(d) Merge gate strictness. PR #20's gate (deletion list vs task) is a
subset of PR #19's gate (MERGEABLE CLEAN + green CI + empty D-filter or
`approved-deletion` + gitleaks + build). Settled: the stricter PR #19
gate governs; passing PR #20 alone is not enough to merge.
(e) What "AGENTS.md" is. PR #19's version was only a pointer; PR #20's
was the full laws. Settled: this file is the full text, and the pointer
survives as the §2 link to `docs/NO-DATA-LOSS-RULES.md` — neither
draft's content is lost.

Historical note (PR #20, kept as written there): co-authored with Aider
and Copilot per the ALL-AGENTS-WORKFLOW LAW. Cline's seat stays open —
its free-tier API was down during drafting.
