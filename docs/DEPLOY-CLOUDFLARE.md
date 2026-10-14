# Deploying to Cloudflare Pages

GitHub Pages stays the default; this adds a parallel Cloudflare Pages target.

1. `npx wrangler login` (once), then `npx wrangler pages deploy . --project-name physics-playground`.
2. Or connect the repo in the Cloudflare dashboard: framework preset **None**, build command empty, output dir `.`.
3. `_headers` sets SW no-cache, long-cache for `vendor/` and `examples/`, CORS on model files so Western-heart can load them cross-origin.
4. Pages caps single files at 25 MiB. Scarlett.glb is ~20.7 MB (OK). Larger future models should go to R2
   (`npx wrangler r2 bucket create pp-models`) and be referenced by URL in `content/models.json`.

Optional CI deploy: add repo secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`, then a workflow step
`npx wrangler pages deploy . --project-name physics-playground` (not enabled here; needs the user's account).
