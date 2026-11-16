# mdown authenticated-mode landing — staged 2026-11-06 ~11:15 CST (worker 9738810f)

Repo: mhvnsnt/physics-playground-pwa (PRIVATE), target dir tools/mdown/ on main.
Status: STAGED ONLY — do NOT push without Jay's tap. Parent pushes.
Supersedes the 10:20 staging (browser-fix landing, commit 10692b5d —
already landed and verified by read-back).

## Files (workspace copy -> repo path)

| File | Bytes | SHA-256 | git hash-object | Repo path | Old repo blob (main, commit 10692b5d) |
|---|---|---|---|---|---|
| download.py | 41367 | 462b22107b2094ece53607093d7c8bf68ca87f62c39156c6ab8a2c3524f24172 | 5582968784a95e6859161bcea5a2777153f6a9a0 | tools/mdown/download.py | 9776a2785e46c7d0bb3889fd9c05b3377960c248 |
| README.md | 9490 | 6657d3e7e070ca3e143e725e3c55a6bf595d5cc6806ae7f01f6524d72e75f183 | b1d3dec8301bf4c82798aa357e0f36981951ad8f | tools/mdown/README.md | 45beec80f09cc6923a3a17ceee36e730f3ab853b |
| TEST-LOG.md | 17563 | 916c49435466048c8bf637b5d889993c50311f6636d1b5dafcb54bf54e96789b | 4d7ccfa0939bb84d0d519b70044cdef2fe3e1af9 | tools/mdown/TEST-LOG.md | c800ff525a08891bb5a89b19be97aba568a91727 |
| AUTH-EXPORT-BRIEF.md | 3775 | 4236d9a086c98598d3b6c05d110ab9a502b0dbf2bcafd9ad393b91bf9fefae84 | aa3bfb0c5cd3c4d61397d5e4851e1b1c33a2f8ba | tools/mdown/AUTH-EXPORT-BRIEF.md | (new file) |

## What changed vs the repo copy

- download.py: authenticated mode — `browser_resolve(url, auth=True)`
  loads Jay's signed-in session (Playwright storage_state from
  ~/workspace/mdown/.auth/facebook-storage-state.json, or
  $MDOWN_AUTH_STATE) into the headless context, so the 18+ gate passes
  on public reels his account can already see. New: `load_auth_state`,
  `auth_status` (counts only, never values), auth-aware age-gate error
  (says to re-export when the session is stale), commands
  `browser-info-auth`, `auth-status`, `download --auth`. Logged-out
  stays the default. No password is read, typed, or stored anywhere.
- README.md: authenticated-mode section + new commands.
- TEST-LOG.md: mechanism finding (no local profile exists — the live
  browser is a leased VM browser; profile store unreachable by design;
  storage_state export is the only route), plumbing tests, the
  authenticated run list, and the MOCAP HOLD (no mocap on wins until
  the fixed standard pipeline is proven).
- AUTH-EXPORT-BRIEF.md (new): the exact browser-task brief for
  exporting the session state from the live browser. No secrets in it.

## What is NOT staged (never stage these)

- ~/workspace/mdown/.auth/ — holds the live session state once
  exported (session cookies). It is outside this staging dir by
  design. Before ANY push, confirm no file from .auth/ is in the
  paths list. The venv (~/workspace/mdown/venv/) is NOT staged either.

## Push (parent, with Jay's tap)

All four are text and under 16 MiB: use `github push-files` to
tools/mdown/ on main (one commit, e.g. "mdown: authenticated mode
(Jay's signed-in session) + storage_state export brief"). After push,
verify each new blob SHA equals the git hash-object above
(read-back check). Remote HEAD at staging time: 10692b5d (the
browser-fix landing).
