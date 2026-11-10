# Throttled landing plan — this stack reaches the repo on a schedule, not in a burst

## Owner override — landed 2026-11-10 (supersedes the Nov 17 schedule below)

Owner order 2026-11-10 ~15:54 CST ("Get all work into the repo now")
overrides the Day 8 (Nov 17) schedule in this document: the stack
landed 2026-11-10, on the git-push (plumbing) route with minimal
spaced gh calls — not the retired per-file API pattern. The throttle
discipline in this document stays the standing rule for future
landings; this landing is the recorded exception, by direct owner
order. PR / merge / readback record lives in
`~/workspace/_mocap-cleanup-20261109/STATUS.md`.

**Why this document exists (2026-11-09):** the account's GitHub API
access was warned/throttled for automated-pattern traffic (rapid
successive file uploads and per-file readback comparisons across many
lanes look like bulk retrieval). The old landing pattern — one blob
upload per file plus a blob-compare readback per file, ~45+ requests
inside minutes — is RETIRED for this stack and must not be run.
This plan replaces it. No bypass of any kind: no secondary accounts,
no proxies, no header tricks. We tolerate the reputation window; we
do not route around it.

## The artifact: ONE zip, not dozens of files

`mocap-cleanup-stack-2026-11-09.zip` — the entire
`docs/build-a-bitch/tools/mocap-cleanup/` tree (code, protocol,
adapters, proof outputs) as a single archive, with `MANIFEST.sha256`
inside listing every payload file's sha256, built locally with zero
network calls. One blob upload carries the whole stack.

## Schedule (America/Chicago)

| When | Action | Requests |
|---|---|---|
| Days 1–7 (Nov 9–16) | **Cool-down. Zero GitHub API requests for this landing.** The zip sits local; other work proceeds offline. | 0 |
| Day 8 (Nov 17) | **Landing session** (below) — one sitting, one branch, one PR. | ≤ 8 |
| Day 9 (Nov 18) | **Verification session** — consolidated readback (below). | ≤ 2 |
| Later, only if wanted | Materialise the unpacked tree in-repo from the zip (single follow-up session). | ≤ 12 |

Total for the whole landing: **≤ 10 requests** (vs ~45+ under the old
pattern), spread across ≥ 8 days — a few requests on two single days,
nothing on the other six. That is deliberately far under any
"couple hundred per hour" line: the target is a few dozen per WEEK
while reputation recovers.

## The landing session (Day 8, ≤ 8 requests, in order)

1. Conditional GET branch ref (If-None-Match against the local cache —
   a 304 costs no further calls and confirms nothing moved).
2. POST create blob — the zip (base64), once.
3. POST create tree (zip at `docs/build-a-bitch/tools/mocap-cleanup/
   mocap-cleanup-stack-2026-11-09.zip` + `THROTTLED-LANDING.md` beside
   it so the plan itself is visible in-repo).
4. POST create commit.
5. PATCH branch ref.
6. POST create PR.
7. PUT merge PR.
8. One GET of the merged commit's tree (verification, recursive) —
   compare the zip blob SHA-1 against the local zip's git blob hash.

Between steps 1–2, 3–4, 5–6 and 6–7: **randomised pauses of 20–90
seconds** (real jitter, drawn per session — not a fixed interval, not
a metronome). No parallel calls. No other lane runs GitHub writes
during this session.

## Verification (Day 9, ≤ 2 requests)

One GET tree (recursive) on main + one conditional GET of the zip's
contents entry. Payload integrity is proven by the MANIFEST.sha256
inside the zip (hashes computed locally at build time) against the
blob SHA returned in the tree — per-file blob fetches are NOT repeated.
If the unpacked tree is ever materialised, its files verify against
the same manifest locally after unzip.

## Caching rule (standing)

Every GitHub GET this stack ever makes goes through a local cache
directory (`gh-cache/` beside the workspace): store ETag +
Last-Modified with the body; revalidate with If-None-Match /
If-Modified-Since; on 304 serve the cache and make no further calls
that session unless a write depends on changed state.

## 403 / 429 tolerance (standing)

- Any 403 or 429 at any step: **stop the session immediately.** No
  retry loop, no immediate re-attempt, no alternate route.
- Resume no earlier than the next day, from the step that failed
  (each step is idempotent-checkable via the cache/tree state).
- Expect this to trigger during the reputation window even at this
  low volume; the schedule above has slack for exactly that.
- Maximum one landing attempt per day, ever, until a full clean
  session completes.

## What does NOT happen

- No per-file uploads, no per-file readback comparisons, no tree
  walks for verification beyond the two consolidated GETs.
- No bulk fetch through this account for this stack until the
  Day 8 session — and after it, only on this schedule.
- No scheduling machinery that fires request bursts unattended:
  the sessions above are run deliberately, by an agent, watching
  each response.
