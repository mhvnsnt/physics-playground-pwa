# Deploy + CI fix — staged plan

Live files untouched. CI green is NOT claimed here.

## What exists

- `.github/workflows/ci.yml` and `.github/workflows/deploy.yml` exist in
  the clone. Deploy runs on push (Cloudflare Pages); its secrets are not
  checked here and its result is pending after any push — never claimed
  green locally.
- Live `sw.js` is cache v56 (v6 world neighbour-switch + push-out). Any
  build that changes a precached file must bump the cache version, as
  v56 did — a changed file served under an old cache name is a stale
  build, not a deploy fix.

## The allowlist work (from the pasted report, to be verified in the workflow files before landing)

- Staging allowlist: only the files the app actually serves. Fully
  EXCLUDED: `local/` teardown files, oversize GLBs (the 11 files over
  25 MiB in `plans/mobile-textures.md` are never precached and never
  pushed as precache entries), the e2e boot overlay, and the broken
  unit-test path.
- Known broken test path (pre-existing, from the side-chat verification):
  `tests/gameplay.test.cjs` requires `../stage/lab/gameplay-touch.js`,
  which is not in the clone — local runs show 539 pass / 1 fail for
  that reason. Fix = land the missing staged file or repoint the test;
  do NOT delete the test to make CI green.
- Merge rule for this work: merges on green only. A red CI run is
  reported with the failing job name, not worked around by excluding
  the test that caught it.

## Order

1. Verify the allowlist against the actual `ci.yml`/`deploy.yml` text
   (this package did not edit them).
2. Fix the gameplay-touch test path.
3. Land the toolchain package (see `LANDING-MANIFEST.md`) in small
   chunks (the land job's proven ~30 MB chunk rule for large pushes).
4. After push: check CI, then check the live cache version, then run
   the 390×844 live-URL gate in `plans/start-flow.md`. Only then is
   anything called live.
