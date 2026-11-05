# Handoff: read this first

For the next agent picking up `mhvnsnt/physics-playground-pwa`. Written
2026-11-04 against `main` @ `ce4a27a`. Every path below was checked in
that tree. When code and an older doc disagree, trust the code and fix the
doc. The 2026-11-02 handoff is kept word for word at the bottom.

References and what each one informs: [`docs/REFERENCES.md`](REFERENCES.md).

## 1. What the app is

**Physique Lab** (repo name *Physics Playground*) is a phone-first 3D
physics sandbox. It runs as a static PWA with no build step and no
framework. You load a rigged character (GLB/FBX) and poke it, jiggle it,
pose it, and simulate soft body, ragdoll, fluid and face in a three.js
scene, with glass menus over a live world. It's private and for the owner's
personal use only. Model files never go to a public repo.

- Live target: https://physics-playground-pwa.pages.dev (Cloudflare Pages).
  Nothing new has deployed since the guard started failing (see §5).
- Owner: Jay. Keep replies to him short and plain, with visuals first
  (see §6 and `AGENTS.md`).

## 2. Architecture map

### Boot order (`index.html`, plain `<script>` tags in this order)
| File | Role |
|---|---|
| `lab/lab-perf-boot.js` | Loads first. Boot shell `#plBootShell` (hidden on first viewer frame, 8 s cap), WebGL check, **lazy-load groups** (`GROUPS`: `demos`, `lab-menus`, `menus-legacy`, `physics`, `face`, `anatomy`, `scaling`, `extras`), `window.PerfLoad`, pixel-ratio cap 1.5 (`__perfPixelRatio`). |
| `vendor/matter-js`, `vendor/hammerjs`, `vendor/marked` | 2D archive demos, gestures, and the markdown drill reader. `app.js` exits early if Matter or Hammer is missing. |
| `vendor/three/three.min.js`, `fflate.min.js`, `GLTFLoader.js`, `OrbitControls.js` | 3D core. `meshopt_decoder.mjs` is in the `sw.js` shell, and `model-viewer.js` sets it on the GLTF loader. Also vendored: `FBXLoader.js`, `RGBELoader.js`. |
| `content/models-data.js` + `lab/lab-models-shim.js` | Model registry (`window.MODELS_DATA`). It mirrors `content/models.json`, which has 52 entries at `ce4a27a`, and no generator script is in the repo. |
| `content/props-data.js`, `content/scenes-data.js` | Prop and scene registries (twins of `props.json` and `scenes.json`). |
| `app.js` | Tab switching (`.tab-btn`/`.tab-panel`, `[data-goto]`), toast, and the legacy Matter.js demos (ragdoll/tower/orbit) plus drills. |
| `lab/core/rig.js`, `lab/core/model-prep.js`, `lab/core/model-restore.js` | Bone-role mapping and two-bone IK, material prep, restore (skin renormalize, bind fixes, edge-stretch detect). |
| `model-viewer.js` | Models tab. Model chips, GLTF/FBX loading, clip player, procedural idle. Exposes `__viewerTest` and `__viewerReady`. |
| `local-models.js` | Device-only import (File System Access, `<input>`, drag-drop) into IndexedDB `wh-local-models`. Never uploaded. |
| `lab/lab-world-save.js` | Save slots in localStorage (`saveToFirstEmpty`, `readSlots`, `loadSlot`). |
| `lab/lab.js` | Lab controller. Owns one renderer, scene and camera (OrbitControls), plus `MODELS`, `Lab.order` (45 ids, `menusv6` first) and `Lab.titles`. Has `refreshPicker()` for labs that load lazily. Labs register as `PhysicsLab.labs.<id> = { title, hint, enter, exit, update, onPointer*, buildControls }`. |
| `lab/lab-boot.js` | Older boot screen, main menu and favorites box. It's hidden when the v2 menu loads. |
| `lab/lab-mainmenu-v2.js` | **The current start flow.** `#pl2-root` is `position:fixed; inset:0; z-index:9999`. Its screens are `#pl2-screen-boot` ("Tap to start" / "Go to the app"), then `menu` (Play, Character Select, Studio, World, Settings, Saves), then `select`, `hud`, `settings`, `saves`, `pause`. The selected character is kept in localStorage `physiqueLabSelectedCharacter`, and the HUD default is Kiriko. API: `window.PhysiqueLabMainMenuV2`. |
| `lab/lab-glass-entry.js` | Sends the Lab tab into Live World v6 once per session. |

### Lazy groups (in `lab/lab-perf-boot.js`)
Opening the Lab tab loads `lab-menus` (`lab-menus-v5-world.js`,
`lab-menus-v6-world.js`) and `physics` (`core/xpbd.js`, `core/moveset.js`,
jiggle, softbody, fluid, ragdoll, `lab-rapier-bridge.js`,
`core/rapier-loader.js`, morph, inspect, rig, moveset, fight,
`core/fight-ai.js`, exertion, bulge, biomech), then calls `refreshLabPicker()`.
`face`, `anatomy`, `scaling` and `extras` only load when something calls
`PerfLoad.loadGroup(name)`. `menus-legacy` (v3/v4) is never loaded on
boot.

### Systems → files
| System | Files |
|---|---|
| Jiggle | `lab/lab-jiggle.js`; Verlet rope defaults stiffness 60 / damping 1.4 (README); profiles `content/profiles/*.json` (never auto-applied) |
| Soft body | `lab/lab-softbody.js` + `lab/core/xpbd.js` (XPBD default, Verlet switch; stiffness 12 / damping 0.12 / pressure 0.8) |
| Ragdoll / rigid | `lab/lab-ragdoll.js`, `lab/lab-rapier-bridge.js`, `lab/core/rapier-loader.js`, `vendor/rapier/rapier.mjs` |
| Face | `lab/core/face.js` (ARKit-52, audio → visemes), `lab/core/face-landmarker.js` + `vendor/mediapipe/` (`face_landmarker.task`, wasm), `lab/lab-face.js`, `lab/lab-faceparams.js`, `lab/lab-mocap.js` |
| Rig / posing / IK | `lab/core/rig.js`, `lab/core/humanoid.js`, `lab/lab-rig.js`, `docs/ik-retarget-map.json` |
| Morph / creator | `lab/lab-morph.js`, `lab/lab-anatomy.js`, `lab/lab-anatomy-layers.js` |
| Moveset / fight | `lab/core/moveset.js`, `content/movesets/*.json` (+ `index.json`), `lab/lab-fight.js`, `lab/core/fight-ai.js` |
| Capture | `lab/core/capture.js`, `lab/lab-capture.js` (`.cap-btn[data-cap="snap"]`) |
| World / menus | `lab/lab-menus-v6-world.js` (current), `lab/lab-menus-v5-world.js` |
| GLB import check | `lab/lab-glbimport.js` (warns on Draco, checks for Meshopt) |
| Offline | `sw.js`: shell-only precache, GLBs never precached |
| Headers | `_headers`: `sw.js` no-cache, `/examples/*` 7-day immutable + CORS, `/vendor/*` 30-day |

### Content and assets
- Models: `examples/<slug>/<File>.glb`. Props: `examples/props/`. CC0 FBX:
  `examples/quaternius/`. Animation-library GLBs: `content/animations/`.
- Device-only intake (names only): `content/on-disk-models.json`. Rig
  status: `content/character-rig-status.json`.
- How assets get built and served: `ASSET-PIPELINE.md` and
  `docs/MODEL-STATUS.md` (open PR #46, not on `main` yet).
- Offline tooling: `tools/blender5/` (headless Blender scripts,
  validate/export), `tools/intake_check.py`, `tools/glb_match_check.py`,
  `tools/mdown/` and `tools/video-downloader/` (yt-dlp + ffmpeg),
  `tools/video-mocap/`, `tools/video-study/` (OpenCV, PySceneDetect),
  `tools/wiggle-bones/`, `tools/optimization-wiring/`,
  `tools/blender-5.2.0/` (split Blender archive).

## 3. Run locally

```bash
# from the repo root
python3 -m http.server 8123 --bind 127.0.0.1     # open http://127.0.0.1:8123/
node --test tests/                               # unit + syntax tests (Node 20)
```
Add `?nosw` or clear site data when the service worker serves stale files.

The full repo clone is about 618 MB because of the GLBs and the Blender
archive. A plain checkout can time out. For doc and code work, use a sparse
checkout that skips binaries:
`git sparse-checkout set --no-cone '/*' '!*.glb' '!*.blend' '!/tools/blender-*/'`.
Sparse-skipped files are not deleted in commits.

### e2e with Playwright (this sandbox)
Playwright 1.48.2 and Chromium 1140 are already in `/workspace/work/pw`. CI
pins `playwright@1.57.0`.
```bash
export PLAYWRIGHT_BROWSERS_PATH=/workspace/work/pw/browsers
export PLAYWRIGHT_DISABLE_FORCED_CHROMIUM_PROXIED_LOOPBACK=1
export NODE_PATH=/workspace/work/pw/node_modules
# after a sandbox restart: bash /workspace/work/pw/setup.sh (installs the atk/xcomposite libs)
python3 -m http.server 8123 --bind 127.0.0.1 >/tmp/http-8123.log 2>&1 &  SRV=$!
node e2e/smoke.mjs http://127.0.0.1:8123/ shots
node e2e/nav.mjs shots
node e2e/local.mjs shots
kill $SRV        # stop only YOUR server, by PID — never pkill
```
- `e2e/smoke.mjs` already launches Chromium with
  `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`, at a
  390×844 viewport, mobile, with touch. Keep `--use-angle=swiftshader` in any
  new script, because there's no GPU here.
- `e2e/chain.test.mjs` and `e2e/real-systems.test.mjs` are **not** run by
  CI.
- `/workspace/work/pw/run.sh` serves `/workspace/work/western-heart` on 8765
  and ends with `pkill -f "http.server 8765"`. That's a different project
  and a pattern this repo doesn't allow (§6). Don't copy it.

## 4. CI (`.github/workflows/ci.yml`)
- `test`: `node --test tests/`, plus a **no-deletions guard** on PRs
  (`git diff --diff-filter=D origin/<base>...HEAD` must be empty).
- `e2e`: Playwright Chromium, then `smoke.mjs`, `nav.mjs` and `local.mjs`
  against `http.server 8123`, with screenshots uploaded as `e2e-screenshots`.

## 5. Deploy pipeline (Cloudflare Pages)
`.github/workflows/deploy.yml` runs on every push to `main` (or by manual
dispatch):
rsync the repo into `dist/` minus `.git .github node_modules e2e tests dist
private/ *teardown* *ripped* assets-private/`, then run a case-insensitive
guard (`find dist -ipath '*teardown*' -o -ipath '*private*'`), then
`npx wrangler@3 pages deploy dist --project-name physics-playground-pwa`.
It needs the repo secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
Cloudflare Access isn't enabled yet (`docs/DEPLOY-CLOUDFLARE.md`).

**Known failures on `main` (all runs on 2026-11-04 failed, e.g. CI 41946113275
and deploy 41946113093 on `17947a5`):**
1. **Staging safety check.** `local/` isn't in the rsync excludes (it has
   `local/hold-none-gre-teardown/`, `local/lyra-mobile/.../Private/...`), and
   `docs/own-character/TEARDOWN.md` gets past the case-sensitive
   `*teardown*` exclude. The guard catches these and fails the job before
   wrangler runs. The fix is an allowlist build. Open PRs #41 and #45 both
   attempt it. `docs/teardown-*.md` are excluded by name.
2. **e2e boot overlay.** `#pl2-screen-boot` in `#pl2-root` (fixed, inset 0,
   z-index 9999) covers the Lab tab. `smoke.mjs` never taps "Tap to start" or
   "Go to the app" (`#pl2-boot-app`), so the CI log times out at
   `e2e/smoke.mjs:46` waiting for `.cap-btn[data-cap="snap"]`. PRs #41 and #45
   add a startup-aware entry.
3. **Unit test.** `tests/gameplay.test.cjs` requires `../stage/lab/gameplay-*.js`,
   but there's no `stage/` directory. The files are at `lab/gameplay-*.js`.
   The result is 539 passed, 1 failed.
4. **11 GLBs over 25 MiB** (Pages' per-file limit). The biggest are
   `examples/adri/Adri.glb` (85 MB), `melanie/Melanie.glb` (80 MB),
   `rahkasa/Rahkasa.glb` (51 MB), `kasumi/Kasumi.glb`, `conduit/Conduit.glb`,
   `kiriko/Kiriko_full.glb`, `daldri/Daldri.glb`,
   `qhala/Qhala_complete.glb`, `astra/Astra.glb`, `kiriko/Kiriko.glb` and
   `props/milking_machine_v1.03.glb`. They have to be left out of the dist
   or hosted elsewhere (e.g. R2) before they can count as served live.

## 6. Owner rules (non-negotiable)
- **Short replies.** Plain words, visuals first, no walls of text. More in
  `AGENTS.md`.
- **Ground truth is the source `.blend`, opened clean in Blender.** Never
  byte-extract meshes or textures from a shipped GLB. A GLB is a derivative.
- **Never re-export skeletons.** Graft new meshes onto the shipped skeleton.
  Rig maps, jiggle chains, movesets and retargeted clips depend on its bone
  names and order.
- **Never `pkill`, or kill processes you didn't start.** Stop your own by PID.
- **Don't claim visuals you haven't seen.** Open the screenshot or render
  first. A script that ran isn't proof.
- **PRs must not delete files.** CI enforces this.
- **`sw.js` cache bump.** Any change to the app shell or registry raises
  `const CACHE = 'physics-playground-vNN'` by one (it's `v56` on `main`;
  #45 claims v57) and puts a header comment entry at the front (label,
  date, what changed, what the previous version was). Skip a number a
  sibling branch took, and say so in the comment. Docs-only PRs don't bump.
- **Never merge other agents' PRs.** Merge on green only for your own PR
  that fixes a first-run problem. Everything else opens as a draft and Jay
  merges it.
- Personal, private use only. Licensed sources go in
  `docs/THIRD-PARTY-LICENSES.md`. Games are for studying patterns only. No
  game assets, code or dialogue (`AGENTS.md`, `WORKING-METHOD.md`).

## 7. Open work (PRs at 2026-11-04 19:10 CST)
| PR | State | What |
|---|---|---|
| #19 | open | NO-DATA-LOSS rules + deletion guard |
| #20 | open | AGENTS.md anti-clobber laws |
| #41 | draft | CI: startup-aware E2E entry + deploy allowlist |
| #42 | draft | Qhala → Live World v6 readiness-gated flow (v47) |
| #43 | draft | Bright-menu Qhala → Live World v6 handoff (v47) |
| #44 | draft | Start-flow research (`docs/research/START-FLOW-2026-11-03.md`) |
| #45 | open | Deploy + CI fix: public-dist allowlist, boot-overlay e2e entry, cache v57 |
| #46 | draft | `ASSET-PIPELINE.md` + `docs/MODEL-STATUS.md` |

#41, #42, #43 and #45 overlap: two deploy/e2e fixes, and two Qhala handoffs
that both claim v47 while `main` is already at v56. One of each pair should
land and the other should close. Jay decides.

## 8. Known bugs and gaps
- Deploy and CI are red (§5). Nothing new reaches the live site.
- Seven favorites are served in the registry but still wired as device-only
  in the menu, including the default Kiriko (`FAVORITES` in
  `lab/lab-mainmenu-v2.js` and `lab/lab-boot.js`). See #46. The 7-day
  immutable `_headers` rule means a replaced GLB has to ship under a new name.
- `lab/gameplay-*.js` (touch, haptics, pushout, switch, physics, preview,
  save, senses, world, blend), `lab/physics-rugged.js`,
  `lab/games-research-systems.js` and `lab/clean-ui.js` aren't loaded by
  `index.html` or any `PerfLoad` group. They're staged, not landed.
- `lab/lab-mainmenu-v2.js` is loaded twice: in `index.html` and in the
  `extras` group.
- Stale docs: `README.md` (says 12 labs and lists Pond and Ryusan as models)
  and `docs/ARCHITECTURE.md` (says `sw.js` precaches every script, titled
  "Western Heart Dev Sandbox"). The 2026-11-02 handoff below says to add new
  labs to `sw.js`. Today the lab goes in a `PerfLoad` group in
  `lab/lab-perf-boot.js`, because `sw.js` only precaches the shell.
- Scarlett/Madelyn texture and rig notes from 2026-11-02 still apply (below).

## 9. On hold: Pond and Ryusan
**No asset work on Pond or Ryusan**: no downloads, grafts, exports, renders
or registry changes. Their existing repo entries (e.g.
`content/movesets/pond.json`, `content/movesets/ryusan.json`) stay as they
are and must not be deleted. The pond-graft request was declined on
2026-11-04 because the source character is a minor.

---

## Previous handoff (2026-11-02, kept unchanged)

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
