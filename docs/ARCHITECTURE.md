# Architecture: Western Heart Dev Sandbox

This is a static, framework-free PWA. Vendored libraries are three.js r147 (UMD), Rapier (lazy-loaded), Matter.js (archive only) and marked. There is no build step: `index.html` loads plain scripts in order, and `sw.js` precaches them.

## Shell
| File | Role |
|---|---|
| `index.html` | Tab panels: Models (default), Lab, Library, Archive (legacy 2D demos + drills), About. The bottom nav switches tabs; `[data-goto]` links and back buttons reuse the same handler (`app.js`). |
| `app.js` | Tab switching, header section name, legacy Matter.js demos. |
| `model-viewer.js` | Models screen: model chips, loading via GLTFLoader/FBXLoader with a LoadingManager URL map, auto-restore, clip player, procedural idle. Exposes `window.__viewerTest`. |
| `local-models.js` | Device-only loader: File System Access API, `<input>` fallback, drag-drop. Stores in IndexedDB `wh-local-models`. "Test in Lab" hands the file to `PhysicsLab.importFile`. |
| `sw.js` | Offline cache. **Bump the version string whenever files change.** |

## Lab (`lab/`)
`lab/lab.js` is the controller. It owns one three.js renderer, scene and camera, plus a model cache, and drives a single `update(dt)` loop. Each lab registers itself as `PhysicsLab.labs[id] = { title, hint, enter(ctx), exit(), buildControls(el), update(dt) }` and optionally `_state()` for tests. Order and titles live in `Lab.order` and `Lab.titles`.

| Lab | File | Core |
|---|---|---|
| Model Inspector | `lab-inspect.js` | stats, clips, Tekken-style segmented parts, restore report |
| Jiggle | `lab-jiggle.js` | size-adaptive chest/glute/thigh/belly springs |
| Soft body | `lab-softbody.js` | `core/xpbd.js` (Verlet/XPBD switch) |
| Fluid | `lab-fluid.js` | particles |
| Ragdoll | `lab-ragdoll.js` | Verlet or Rapier (`core/rapier-loader.js`) |
| Face / Visemes | `lab-face.js` | `core/face.js` (ARKit-52, audio → visemes) |
| Rig & IK | `lab-rig.js` | `core/rig.js` (semantic roles, two-bone IK) |
| Moveset Viewer | `lab-moveset.js` | `core/moveset.js`, `content/movesets/*.json` |
| Fight & AI | `lab-fight.js` | `core/fight-ai.js` (deterministic 60 Hz sim, AI styles, `batch()` harness) |
| Capture | `lab-capture.js` | `core/capture.js` (PNG / WebM / MP4) |

## Model pipeline (every load and import)
1. `core/model-restore.js` `restore()`: materials (via `core/model-prep.js`), skin-weight renormalization, bind fixes, culling, morph count, bone roles, and **edge-stretch detection** (relative to the median scale) with a guarded re-bind fix. The report is stored in `obj.userData.restoreReport`.
2. `normalizeScale` (lab.js): about 1.7 m tall, standing on the ground.
3. `prepModel`: snapshot of the rest pose. `Lab.restoreModel` / `Lab.restoreObject` reset it.
4. No real clip? `ModelPrep.IdlePose` gives a procedural relaxed idle. It works with flattened rigs.

## Tests
- `tests/*.test.mjs`: `node --test tests/` (pure cores, using three from `vendor/`).
- `e2e/smoke.mjs` (all labs), `e2e/nav.mjs`, `e2e/local.mjs`: Playwright against `python3 -m http.server 8123`.
- CI: `.github/workflows/ci.yml` (syntax, JSON, manifest, no-deletion, unit, e2e plus screenshot artifacts). Deploy: `deploy.yml` (Cloudflare Pages, wrangler@3).
