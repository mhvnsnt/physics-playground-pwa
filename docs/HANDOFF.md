# Handoff: how to build and continue

## Run locally
```bash
python3 -m http.server 8123          # open http://127.0.0.1:8123/
node --test tests/                   # unit tests
npm i -D playwright && npx playwright install chromium
node e2e/smoke.mjs http://127.0.0.1:8123/ shots && node e2e/nav.mjs shots && node e2e/local.mjs shots
```
Add `?nosw` or clear site data if the service worker serves stale files. Always bump the `sw.js` version.

## Rules (no-data-loss)
- Work on branches and open PRs. Merge only when the PR is clean, CI is green, and `git diff --diff-filter=D origin/main...HEAD` is empty.
- No force-push, rebase of pushed branches, amend, `reset --hard`, or branch/asset deletes.
- Licensed sources only. Each third-party asset or library goes in `docs/THIRD-PARTY-LICENSES.md`, and model sources go in `docs/ASSET_SOURCES.md`.
- No teardown/ripped content in the deploy: `deploy.yml` excludes `private/`, `assets-private/` and `*teardown*`, and fails if any slip through. None may be added until Cloudflare Access protects the site (see DEPLOY-CLOUDFLARE.md).
- No sexual/arousal simulation subsystems. Explicit morph/bone names are filtered in Face.

## Adding things
- **A lab**: create `lab/lab-<id>.js` registering `PhysicsLab.labs.<id>`, add a script tag in `index.html` and an entry in `sw.js`, add it to `Lab.order` and `Lab.titles`, and add an e2e block in `e2e/smoke.mjs`.
- **A model**: put it in `examples/<name>/`, list it in `content/models.json` / `content/models-data.js` and the `MODELS` array in `lab/lab.js`, then record the license.
- **A moveset**: add JSON in `content/movesets/` and register it in `index.json`. The schema is in `lab/core/moveset.js`.

## Known state
- Scarlett and Madelyn: their GLB base-color textures are grayscale (Scarlett) or black/transparent (Madelyn). Re-export from Blender with baked base color to get the intended skin tones.
- Madelyn's rig is flattened (Auto-Rig Pro export), so full IK and ragdoll limb-follow are limited. The UI warns about this.
- Cloudflare: project `physics-playground-pwa`. Deploy needs the repo secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. Access (Zero Trust) is not enabled on the account yet.

- E2E smoke-test break is INFRA, not code (found 2026-11-26, parent-verified): the CI e2e job ("Headless browser smoke test") went red Nov 22 and has failed on every run since, but nothing merged broke it — the only tree difference between the last green main (aae9e3bf, Nov 22 15:00Z) and the first red main (352dd79b, 15:38Z) is HANDOFF.md, a doc no runtime code reads; the SAME tree passed its check 16:50–17:01Z and failed it 17:09–17:22Z, same runner, 8 minutes apart. Cause: the single self-hosted runner oracle-ppp got saturated Nov 22 (queue backed up hours), then died — status OFFLINE, verified Nov 26 via API; no runs at all since Nov 23 17:01Z. PR #294's e2e was already flaky Nov 21 while main was green. Unblock: bring oracle-ppp back online, re-run the failed e2e on PR #294 / main; a green re-run on the unchanged tree proves infra and unblocks the #294 merge cleanly. Only if it still flakes under load: one ci.yml change (kill the backgrounded http.server at step end, own port per run, --disable-dev-shm-usage). Tailscale on this VM is NOT connected (checked Nov 26) — reaching the Oracle box that way needs his approval tap on a join link.
