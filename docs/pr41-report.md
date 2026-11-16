# CI branch + PR — DRAFT PR #41, one fix in, one fix blocked

## Outcome in one line
Draft PR #41 exists and is verified in the open-PR listing. It contains ONLY the E2E startup-entry fix. The deploy-allowlist fix is verified and staged, but NOT in the PR, because the GitHub App lacks the `workflows` permission to touch `.github/workflows/deploy.yml`. Do NOT merge PR #41 until the deploy fix is also applied. Main, Vercel, production, and branch protection are untouched.

- Repo: mhvnsnt/physics-playground-pwa (Physique Lab, private, NOT TRIPPEDD)
- Base verified live before branching, and branch created at exactly that commit: main `002fb48bb3256eb17cab0642190d04b75031bcca` (Live fix, cache v46, 2026-11-03T21:08:13Z)
- Branch: `fix/ci-deploy-allowlist-startup-entry` (NOT the old `ci/cf-deploy` branch / PR #14 era)
- PR: https://github.com/mhvnsnt/physics-playground-pwa/pull/41 — DRAFT, open, head = fix/ci-deploy-allowlist-startup-entry, base = main
- Branch commits: e2e/smoke.mjs `f0d4fdaffb1acbb65dd97f6fe37def34bf0a8107`, e2e/nav.mjs `345a12cf9954f7443aa10758903a2a729f394770`

## Base discrepancy resolved (15:30 audit note)
- The 15:30 note said main may have advanced, citing PR #40 merged with base `75f303eee4926292e5c8609d0b0c5e4ca3ddfb2c`.
- Re-verified live right now: current main HEAD is STILL `002fb48b...`, not `75f303ee...`.
- PR #40 is "Madelyn restored — 153 morphs back, deform-only rig", merged 2026-11-03 10:50 UTC, and its `75f303ee` is its base SHA at that time, before the later snapshot pushes that led to `002fb48b`. PR #40 touches no deploy packaging and no Playwright entry — zero overlap with either CI fix, nothing narrowed, nothing duplicated.
- No new CI PR existed before this job: open PRs were only #19 and #20, both unrelated. Job running is not PR created — PR #41 is now confirmed in the open-PR listing.

## Fix 1 — E2E entry: VERIFIED in files, FIXED, in PR #41
- Verified in `e2e/smoke.mjs` at HEAD: after `page.goto`, the very first click was `.tab-btn[data-tab="tab-lab"]`.
- Verified in `lab/lab-mainmenu-v2.js` at HEAD: `#pl2-root` is fixed, z-index 9999, boot screen with `#pl2-boot-start` (Tap to start) and `#pl2-boot-app` ("Go to the app (no menu)"); `lab/lab-boot.js` fallback has `#plGoApp` ("Go to the app (Models / Lab)"). The startup screen deliberately covers the tab bar.
- Fix (smoke.mjs + nav.mjs, same pattern — nav.mjs also clicked a tab immediately after goto, so CI would still fail on it): wait up to 10s for `#pl2-boot-app, #plGoApp`, click "Go to the app" if present, wait 500ms, then click the tab. All other test steps unchanged.
- This is a test-synchronization/coverage problem, not proof the new menu itself is broken.
- `e2e/local.mjs` deliberately unchanged: it does not click a tab immediately after goto (it waits on DOM text), so it does not hit the same overlay-click failure.
- Verification: `node --check` passes on both edited files. Headed Playwright run NOT claimed (no live browser in this job) — CI must run it.
- Read-back SHAs on branch: smoke.mjs `0241eb68abb4f460397043552670734cd25d27eb` (15,080 B), nav.mjs `d28fbdd8da9709b28f5aa1a4afbfbd622f813016` (2,068 B).

## Fix 2 — Deploy packaging: VERIFIED in files, STAGED, NOT in PR (blocked)
- Verified in `.github/workflows/deploy.yml` at HEAD (SHA `aec60995ddac0fa2b488972b4e4fc5cd2d323d43`): stage step rsyncs `./` to `dist/` excluding `.git`, `.github`, `node_modules`, `e2e`, `tests`, `dist`, lowercase `private/`, `*teardown*`, `*ripped*`, `assets-private/`; safety check `find dist -ipath '*teardown*' -o -ipath '*private*'` (find `-ipath` is case-insensitive).
- Verified offending path exists at HEAD: `local/lyra-mobile/Source/PhysiqueLabMobile/Private/PhysiqueLabMobileModule.cpp` (SHA `60fc06523a4cc62abf4cb00e218a2849a0b71122`). Lowercase `private/` exclusion misses uppercase `Private/`; the case-insensitive check then trips with `private/teardown assets in deploy`, and the Cloudflare step is skipped. Vercel success for `002fb48b` is a separate deployment and is NOT affected.
- Recommended correction (audit, adopted): explicit static-site allowlist — copy only `index.html, app.js, model-viewer.js, local-models.js, styles.css, sw.js, manifest.json, _headers, lab/, content/, examples/, icons/, vendor/, data/` into `dist/`; keep the same case-insensitive safety check as defense-in-depth; delete nothing from the source tree; intentionally do NOT deploy `docs/` (it holds teardown/research docs the check must never publish; the service worker already skips a failed shell file instead of failing).
- Simulation evidence (mock tree mirroring the case bug): old rsync logic copied `Private/` into dist and the `-ipath` check hit it; allowlist logic produced a dist with no private/teardown path and the check passed.
- Staged patch (text only, ready to apply): [deploy-allowlist-patch.yml](sandbox://workspace/ci-fix-pr/deploy-allowlist-patch.yml) — also at [stage/deploy.yml](sandbox://workspace/ci-fix-pr/stage/deploy.yml). YAML parses (PyYAML); no tabs.
- BLOCKER, exact: GitHub API 403 — "refusing to allow a GitHub App to create or update workflow `.github/workflows/deploy.yml` without `workflows` permission" — when this job tried to update that file on the new branch. Read-back confirms deploy.yml on the branch is still the OLD SHA `aec60995...`, unchanged.
- How to unblock (parent/Jay decision, NOT done here): either grant the Muse GitHub App the `workflows` permission and re-run the deploy.yml update on this branch, or apply the staged patch by direct git push with workflows permission. Do NOT bypass the safety check, do NOT expose private assets, do NOT delete source assets to get past it.

## NOT changed / NOT claimed
- No Vercel redeploy, no production change, no main push, no merge (PR is DRAFT), no branch-protection change. Branch protection is a separate proposal for Jay: the audit notes main currently reports no branch protection; recommendation is required CI checks + protected merges — NOT changed in this PR.
- No binaries, no model files, no private assets in PR #41. No deletions (CI "No deletions vs base" unaffected).
- No headed Playwright run, no Cloudflare deploy run claimed — both must pass in CI after the deploy fix is applied.
- PR #41 title/body state the draft status and the workflows blocker plainly, so a reviewer cannot mistake it for a complete two-fix PR.
