# Pages verdict — checked 2026-11-03, repo mhvnsnt/physics-playground-pwa

## Verdict in one line

GitHub Pages is NOT verified live, and NO Pages URL is claimed here.
What DOES exist in the repo is a Cloudflare Pages deploy workflow, not
a GitHub Pages setup. Those are different services; do not present a
`github.io` address as live.

## Exactly what was checked (GitHub connector read tools only, no push)

- Connector status: connected. Live tool catalogue (2026-11-03): 40
  tools covering branches, files, pull requests, issues, releases,
  collaborators and search. NONE enables Pages, sets a Pages source
  branch/folder, creates a Pages site, or changes repository settings.
  There is no `enable_pages`, `create_pages_site`, `update_repository`
  or settings tool. This task does not claim a Pages tool exists.
- `CNAME` at repo root: does NOT exist (get_file_contents returned
  "path does not point to a file or directory, or the file does not
  exist"). No custom-domain file, so no custom-domain claim either.
- `.github/workflows/` at HEAD 23a846c91b1ed7a1ba067307c2800197d781ae2d
  contains exactly two files:
  - `ci.yml` (SHA ee7c764292e3ba316a13f0c6e9560a5c4d8ce964) — unit +
    syntax tests and a headless Playwright smoke test. Not a deploy.
  - `deploy.yml` (SHA aec60995ddac0fa2b488972b4e4fc5cd2d323d43) —
    "Deploy to Cloudflare Pages": on push to main it stages the static
    site into `dist/` (excluding `.github`, tests, `private/`,
    teardown/ripped assets) and runs
    `wrangler pages deploy dist --project-name physics-playground-pwa
    --branch main`, requiring repo secrets CLOUDFLARE_API_TOKEN and
    CLOUDFLARE_ACCOUNT_ID. If those secrets are missing the workflow
    itself errors out. This is Cloudflare Pages, not GitHub Pages.
- `search_code` for "pages" through the connector is NOT repo-scoped
  in practice: it returned global results (160,694,272 hits, unrelated
  repos). It was therefore NOT used as evidence for this repo; the
  verdict above rests on the direct file reads (CNAME, workflows dir,
  deploy.yml, ci.yml), which are repo-scoped.
- HEAD confirmed: latest commit is still
  23a846c91b1ed7a1ba067307c2800197d781ae2d ("Get it all done 100%…",
  2026-11-03T13:38:39Z). This staging task made no commit.

## What this means for "the build is up"

- GitHub Pages route (if Jay wants a github.io link): still needs
  Jay's step in repo Settings > Pages > Build and deployment > Source
  "Deploy from a branch", branch main, folder / (root), Save — then the
  link GitHub shows on that same Settings page, read back and loaded,
  is the verified link. Until then, no github.io URL may be presented
  as live. That Settings switch cannot be flipped by any Muse
  connector tool; it is technically impossible Muse-side (see summary).
- Cloudflare Pages route (already wired in the repo): the parent push
  to main will trigger deploy.yml, but it only succeeds if the two
  Cloudflare secrets are set in the repo. Whether they are set cannot
  be checked through the read tools used here (secrets are not
  readable), and no deployed Cloudflare URL is claimed here — the
  workflow names a project (`physics-playground-pwa`) but no public
  URL was verified from it. After the parent push, the workflow run
  result and the URL it reports are the verification step.
- Either way, the Muse-controlled alternative in this job is the
  served-build verification + local http.server smoke in
  `served-build-verification.md` and `phone-viewport-smoke-2026-11-03.md`.
  That proves the files serve; it does not prove a public Pages URL.
