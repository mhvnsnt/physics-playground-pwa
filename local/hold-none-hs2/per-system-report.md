# Per-system report — Honey Select 2 / Koikatsu modding, pulled into Physique Lab

How to read this: **Pulled in as original code** means the idea was rebuilt
from scratch as Physique Lab code in this folder. **Pattern only** means the
shape of the idea is documented, but no working code from the other system
was used or copied. **Skipped** means it was left out on purpose, with the
reason given. Nothing here is a game file, a mod file, or copied mod code.

| System (HS2 / Koikatsu concept) | Status | What is here |
|---|---|---|
| BepInEx plugin framework concept | Pulled in as original code | `plugin-loader.js` — register, load order with `loadAfter`, enable/disable, hooks, safe failure (one bad plugin is recorded, the rest keep running). Test: `test/plugin-loader.test.js`. |
| KKAPI / HS2API core API concept | Pattern only, partly pulled in | No copied API. The hook names in `plugin-loader.js` (`onCharacterLoad`-style hooks) and the maker/studio data shapes are the Physique Lab equivalent: a small, named place for character/maker/studio hooks. A full KKAPI-sized API surface is still open — see the gap list in `better-than-hs2-koikatsu.md`. |
| Sideloader zipmod loading concept | Pulled in as original code | `mod-manager.js` — overlay list from manifests, base files never overwritten, conflict report with a named winner. Zip files themselves are listed, not unpacked or executed, in this version. |
| KKManager scanning / updating concept | Pulled in as original code | `mod-manager.js` `scan()` + `checkUpdates()` — lists mods, checks versions against a user-supplied catalogue, reports updates. No download, no repack mirror, by design. |
| Character maker mechanics | Pulled in as original code | `character-maker/schema.json` + `maker.js` + `maker-ui.html` — sliders, morphs, clothing unlock, cross-combine (any unlocked piece in its own slot). Card format is original: `physique-lab-card-v1`. |
| Studio enhancements | Pulled in as original code | `studio/pose-templates.json` + `studio.js` — pose templates, per-part overrides, camera, lighting, scene save/load (`physique-lab-scene-v1`). |
| File structure pattern | Pulled in as original code | `file-structure.md` — `mods/` for zipmods, `plugins/` for modules, `chara/` for original cards, `studio/scenes/` for scenes. |
| HF-Patch setup | Skipped with reason | HF-Patch patches a commercial game the user owns. That is a separate, user-confirmed step for his own owned game only. It is not part of this pull-in, and no patch, game file, or repack build was downloaded or assumed. |
| Better Repack full game builds | Skipped with reason | Out of scope and forbidden by the task. No repack build was downloaded. |
| HS2 / Koikatsu game files, assets, or character cards | Skipped with reason | Commercial game material. Only patterns and templates were used; the card format here is original and incompatible by design. |
| Actual HS2 / Koikatsu mods (copied code) | Skipped with reason | Copying mod code would not be original Physique Lab code. All code here was written fresh for this task. |

## What was NOT done (honest limits)

- No live test in a game, in Blender, or on a phone. Tests are Node unit
  tests only (see below).
- No zip unpacking, no mesh rendering, no physics. The maker validates
  data; the studio saves scene data. Rendering and jiggle/softbody physics
  belong to the main Physique Lab app, not this modding layer.
- No download, update-install, or store feature. The manager reports
  updates; installing one is a separate user-confirmed step.
- No HF-Patch, repack, or game-ownership claim. Jay's ownership of HS2 /
  Koikatsu was not assumed or verified in this task.

## Tests

Run from this folder: `node --test test/` — all tests must pass.
`node --check` was also run on every `.js` file.
