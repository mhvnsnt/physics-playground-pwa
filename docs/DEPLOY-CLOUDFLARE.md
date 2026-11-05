# Deploying to Cloudflare Pages

GitHub Pages stays the default; this adds a parallel Cloudflare Pages target.

1. `npx wrangler login` (once), then `npx wrangler pages deploy . --project-name physics-playground-pwa`.
2. Or connect the repo in the Cloudflare dashboard: framework preset **None**, build command empty, output dir `.`.
3. `_headers` sets SW no-cache, long-cache for `vendor/` and `examples/`, CORS on model files so Western-heart can load them cross-origin.
4. Pages caps single files at 25 MiB. Scarlett.glb is ~20.7 MB (OK). Larger future models should go to R2
   (`npx wrangler r2 bucket create pp-models`) and be referenced by URL in `content/models.json`.

Optional CI deploy: add repo secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, then a workflow step
`npx wrangler pages deploy . --project-name physics-playground-pwa` (not enabled here; needs the user's account).

## Auto-deploy (GitHub Actions)
`.github/workflows/deploy.yml` deploys every push to `main` to https://physics-playground-pwa.pages.dev using wrangler@3 on Node 20.
Required repo secrets (Settings → Secrets and variables → Actions): `CLOUDFLARE_API_TOKEN` (permission: Cloudflare Pages: Edit) and `CLOUDFLARE_ACCOUNT_ID`.

## Private assets never deploy
Anything under `private/`, `assets-private/`, or with `ripped` in its path is excluded from the Pages upload, and the job fails if any of those slip through.
Teardown study files (paths containing `teardown`) are allowed on Pages so pattern research can ship with the site.
Cloudflare Access (owner-only) is **not yet enabled** on this account: open Zero Trust in the Cloudflare dashboard → pick a team name → Free plan, then add a self-hosted Access application for `physics-playground-pwa.pages.dev` with an "Emails: owner" allow policy. The API token also needs `Access: Apps and Policies: Edit` to automate this.
