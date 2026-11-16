# PR #41 / #42 / #43 RECONCILIATION (staged, nothing merged)

Base checked: main HEAD `a7504c1` (cache v53), PR #41 head `060ebb06`
(base main `96aef375`), PR #42 head `74195588` (base = PR #41 branch at
`5a4384a0`), PR #43 head `6d8643d5` (base main `35cbabe1`). PR bodies and
branch files were fetched with the GitHub read API; per-PR file lists
were not available from that API, so file counts below are the ones
from the earlier merge report (5 / 14 / 13 files), re-checked only where
a branch file was fetched directly.

## The ONE reconciled version (this folder, 5 files, text only)

- `.github/workflows/ci.yml` — PR #41's file verbatim. It ADDS a
  `public-dist` job (build + checksum-verify the allowlist, assert
  internals absent, upload artifact, no deploy) and leaves main's
  `test` and `e2e` jobs untouched. Verified by diff: main → PR #41 is a
  pure addition of that one job. No v48–v53 regression in CI.
- `.github/workflows/deploy.yml` — PR #41's file verbatim. It replaces
  main's rsync staging step with `bash scripts/build-public-dist.sh
  dist`. Main's rsync already excluded `.github`, `node_modules`,
  `e2e`, `tests`, `private/`, `*teardown*`, `*ripped*`,
  `assets-private/` and failed on teardown/private paths — but it did
  NOT exclude `docs/`, `tools/` or `local/`, so docs and tooling were
  still copied into the Cloudflare deploy. The allowlist closes that.
- `scripts/build-public-dist.sh` — PR #41's file verbatim (new on main;
  main has no such script). Copies only: `index.html app.js
  model-viewer.js local-models.js styles.css sw.js manifest.json
  _headers content examples icons vendor data` + `lab/*.js`,
  `lab/core/*.js`, `lab/vendor/*.js`; fails if a required item is
  missing, if `docs local tools e2e tests .github` ever appears in
  dist, if a teardown/private path appears, or if a non-`.js` file
  appears under `lab/`. Note: `*.js` does NOT match `*.mjs`, so the
  `lab/menus-v6.test.mjs` and `lab/perf.test.mjs` test files are
  correctly NOT copied. `data/` exists on main (contains
  `data/video-study`) so the required-item check passes — but see the
  size warning below: `data/` is copied whole by this allowlist.
- `e2e/nav.mjs`, `e2e/smoke.mjs` — PR #41's files verbatim. Both changes
  are additive: after clicking the Lab tab, click the bright menu's
  explicit escape hatch `#pl2-boot-app` ("Go to the app (no menu)") and
  wait for `#pl2-root` to hide, before the existing legacy-shell
  checks. That control still exists in live `lab-mainmenu-v2.js`.
  VERIFY BEFORE MERGE: at v53 the glass entry auto-enters Live World
  v6 on the Lab tab, so the boot screen may already be gone when this
  step runs and its `:visible` wait may time out. Re-run both e2e files
  against a v53 build; if the boot is auto-dismissed, the step needs
  updating to wait for the boot first — do not merge on the assumption
  that it passes.

## SIZE WARNING — do not change the allowlist scope silently

The allowlist copies `examples/` whole. The land-fold inventory counts
12 staged GLBs at ~510 MB not yet landed; once those land, the next
Cloudflare deploy built by this script copies all of them into that
deploy. That is PR #41's own scope (it was written before those GLBs
were staged), and this reconciliation does NOT narrow it — narrowing
it silently would change what the deploy serves. Jay/parent decision
needed at merge time: accept the ~510 MB Cloudflare copy, or
deliberately scope `examples/` (a separate, named change with its own
review, because it changes served content).

## #42 / #43 — recommendation: CLOSE WITH REASON (owner only, per §3a of the reconciled AGENTS.md)

Blind merge is rejected for both: their bases are v47-era
(`35cbabe1`, and PR #41 at `5a4384a0`), their file sets touch
`lab.js`, `lab-mainmenu-v2.js`, `lab-menus-v6-world.js`, `index.html`
and `sw.js` — every one of which was rewritten by the v48–v53
real-systems work (D-pad hold, 3D tap poke, 3-slot save/load,
re-entry position, glass entry, cache v53). Merging either branch
would overwrite those fixes with v47 code. The staged v6 file here
(76,521 bytes) is larger than PR #42's v6 file (62,156 bytes) by the
v48–v53 work alone.

Still-valid ideas from #42/#43, and where they already live on main:
- Bright menu as real entry → live at v53 via the glass entry.
- Character Select → Qhala → Play, readiness-gated → live: Play
  auto-enters v6, model load is the Lab chain's own load path.
- Held D-pad, keyboard movement, third-person-style camera modes →
  live in v6 (hold repeats every 150 ms; camera modes incl. first
  person and Invisible God).
- Open Lab world step, lazy Lab registration + retry → live via the
  glass entry's retry loop (6 attempts, 600 ms apart).
- Separate Library / Archive / About windows → live as v6 windows
  (Archive & About is a v6 window; Library content lives in the
  Collection / main app sections, not as a separate world window —
  that one difference is honest, not a gap to re-merge).
- Mobile Playwright acceptance path → NOT yet live as a phone-proof
  run: carried forward as `phone-proof/phone-proof.mjs` in this stage
  (item 3), which supersedes the v47 acceptance test rather than
  merging it.
- Architecture/coverage doc mapping Lyra / Western Heart / teardown
  standard to runtime consumers → not found as a live doc in the
  files fetched; if Jay wants it, it is a new docs-only follow-up,
  not a reason to merge v47 code.

Suggested close reason (for Jay to post, not posted by this job):
"Superseded by v48–v53 real-systems work on main (D-pad hold, 3D tap
poke, 3-slot save, glass entry, cache v53). Its still-valid ideas are
already live on main or carried forward in the gap-fill stage
(phone-proof procedure); merging this v47 branch would regress them.
Reopen only with a fresh branch off current main."

## What still needs a human before any of this merges

1. Jay confirms the size warning (accept ~510 MB into Cloudflare, or
   scope `examples/` deliberately).
2. Parent re-runs `e2e/nav.mjs` + `e2e/smoke.mjs` against a v53 build
   (escape-hatch race, above) and confirms CI green on the reconciled
   set — PR #41's own body says CI has NOT passed yet; nothing here
   claims it has.
3. Jay (owner) posts the close reasons for #42/#43, or directs
   otherwise. No merge and no close was done by this job.
