# TOOLCHAIN — the tools this repo actually uses

Verified from the repo on 2026-12-04. Only tools the repo itself shows are listed as in use; anything else is marked as such.

## Runtime / product

| Tool | State | Evidence |
|---|---|---|
| Plain static web (HTML/CSS/JS, no build step) | In use | Root is served as-is: `index.html`, `app.js` (22,827 B), `lab.js`, `model-viewer.js`, `styles.css`. No `package.json` at root, no bundler config. |
| PWA shell | In use | `manifest.json`, `sw.js` (service worker), `icons/` at root. |
| Node.js 20 | In use (CI/test only) | Both workflows pin `actions/setup-node@v4` with node-version 20. Tests run with the built-in runner: `node --test tests/`. |
| Playwright 1.57.0 + Chromium | In use (e2e) | Installed per CI run (`npm i --no-save --no-package-lock playwright@1.57.0`), drives `e2e/smoke.mjs` and `e2e/nav.mjs`. Not a project dependency — there is no package.json to hold it. |
| GitHub Actions, self-hosted runner | In use | `ci.yml` and `deploy.yml` both `runs-on: self-hosted`. |
| Wrangler 3 (Cloudflare Pages) | In use (deploy) | `deploy.yml` runs `npx --yes wrangler@3 pages deploy`; `wrangler.toml` at root. |
| Vercel | Config present, pipeline not verified | `vercel.json` (130 B) at root; no workflow deploys there. |
| Git LFS | In use (deploy checkout) | `deploy.yml` checks out with `lfs: true`. |

## Content / 3D pipeline

| Tool | State | Evidence |
|---|---|---|
| Blender 5.2.0 LTS | In use (offline, measurements & model work) | `README.md` method section: measurements taken in Blender 5.2.0 LTS from original mesh vertices; `docs/BLENDER5-STACK.md`. Not run in CI. |
| GLB (glTF binary) | In use (served format) | Served models are `.glb` in-repo (e.g. `examples/adri/Adri.glb`); registry in `content/models.json`, generated JS in `content/models-data.js`. |
| GitHub Releases | In use (big source files) | Source blends too big for the tree are staged as release assets (e.g. `adri-source-20261126`, per PR #305). |

## Not present (verified absent at root, 2026-12-04)

- No `package.json`, lockfile, or bundler — do not add one casually; the no-build static shape is the current architecture (see `docs/ARCHITECTURE.md`).
- No TypeScript config, no linter config at root.
- No test framework beyond Node's built-in `node --test` and the Playwright e2e scripts.

## Rules

- Pin what CI installs (Playwright is pinned to 1.57.0 — keep pins exact when you touch them).
- A tool joins this list when the repo shows it in use, not when a plan doc proposes it. `docs/` holds many research and stack docs (`STUDIO-STACK.md`, `toolchain-verification-2026-11-04.md`); those are studies, not proof of use.
