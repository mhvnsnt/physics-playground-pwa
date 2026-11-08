# References

This is the owner's reference list, grouped the way he gave it. Each item
has one line on what it feeds into **in this app**: physics,
jiggle/soft-body, character creator, posing, camera, start flow, mobile
perf, or the asset pipeline. Where the repo already cites the item, the line
gives the file. If it isn't clear what an item feeds into, the line says
**general reference**. Nothing here is a claim about how the reference works
inside.

Rule for every game and app below (`AGENTS.md`, `WORKING-METHOD.md`): use it
to study patterns and measure behaviour only, then rebuild in our own code.
Never copy assets, code, characters, logos or dialogue from it.

Checked against `main` @ `ce4a27a` (2026-11-04). "Cited in code" means the
name shows up in app code (`index.html`, `*.js`, `lab/`, `content/*.json`),
not only in `docs/`.

## Sandboxes / creators
| Reference | Informs | In repo |
|---|---|---|
| Honey Select 2 | Character creator and posing: Studio-style pose, lights and render | Cited in `lab/lab-expansion.js` (studio row, "pattern") |
| Koikatsu Party | Character creator, posing (Maker + Studio timeline/camera slots), start flow | Cited in `lab/lab-expansion.js`, `lab/lab-gamestart.js`, `lab/lab-all-menus.js`; `docs/teardown-koikatsu-party.md` |
| VR Kanojo | General reference. Plausibly up-close camera and interaction framing. | Not cited |
| VR Paradise | General reference. Plausibly interaction and camera in a sandbox scene. | Not cited |

## Games
| Reference | Informs | In repo |
|---|---|---|
| Witcher 3 | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Witcher 2 | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Kingdom Come: Deliverance | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Succubus | General reference. Note that `content/models.json` has a separate model entry `examples/succubus/Succubus.glb`, so don't mix the two up. | Model entry only |
| Mass Effect Legendary Edition | Menus: the relationships/affection screen pattern | Cited in `lab/lab-menus-v5-world.js` and `lab/lab-menus-v6-world.js` (`pattern: 'Mass Effect'`) |
| Catherine | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Blue Reflection: Second Light | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Lust from Beyond | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Eternum | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Sugar Service | Life-sim systems: job, money and housing upgrades | Cited in `lab/games-research-systems.js` (not loaded by the app yet) |
| Omega Factorial Omega | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Harem Hotel | Life-sim systems: day clock and action points, job/money/housing | Cited in `lab/games-research-systems.js` (not loaded yet) |
| Once in a Lifetime | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Lust Harem | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Castaway Harem | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Summertime Saga | Life-sim systems: day clock and action points | Cited in `lab/games-research-systems.js` (not loaded yet) |
| Breeders of the Nephilim | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Mirror | General reference | Not cited (the word "mirror" in code is unrelated) |
| HuniePop | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| HuniePop 2: Double Date | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Fear & Hunger 2: Termina | General reference | Not cited in code |
| FreshWomen Season 1 | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Summer Clover | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| With Your Coworker | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Isekai: Waifu Love and Sex Second Base | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| NSFW Solitaire 69 | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Sexy Airlines EVO | General reference | `docs/nsfw-games-catalog-2026-11-03.md` only |
| Lustflame Bonsai | General reference | Not cited |
| House Party | General reference. Plausibly a 3D sandbox with physics props and a world. | Not cited |
| Skyrim SE | Start flow and menus: SkyUI-style list panels (animation library), first-launch pattern | Cited in `lab/lab-gamestart.js`, `lab/lab-mainmenu-v2.js`, `lab/lab-menus-v6-world.js` (`SkyUI`); `docs/teardown-skyrim-se.md` |
| Fortnite | Start flow (Lyra pattern), Locker-style save/outfit organisation, NPC ambient behaviour | Cited in `lab/lab-gamestart.js`, `lab/lab-animlib.js`, `lab/gameplay-world.js`; `docs/teardown-fortnite-lyra.md`, `docs/game-start-flows.md` |
| Street Fighter 6 | Character select idles, fight systems (Drive, frame data) | Cited in `lab/lab-expansion.js`, `lab/lab-livemenu.js`, menus v5/v6 |
| Ghost of Tsushima | Camera (photo mode, wind/time), minimal HUD | Cited in `lab/lab-expansion.js` (hud and camera rows) |
| Genshin Impact | Character screen with a live idle | Cited in `lab/lab-expansion.js`, `lab/lab-livemenu.js` |
| Sims 4 | Character creator, start flow (ready-made household), life-sim needs, gallery-style saves | Cited in `lab/lab-gamestart.js`, `lab/lab-expansion.js`, `lab/lab-animlib.js`, `lab/lab-menus-organized.js`; `docs/teardown-sims4.md` |
| Tekken 8 | Select/heat idles, fight systems, Tekken-style segmented model view | Cited in `lab/lab-inspect.js`, `lab/lab-expansion.js`, `lab/lab-livemenu.js` |
| WWE | General reference. Plausibly grapple and ragdoll physics plus a character creator. | Not cited |
| Last of Us Part II | General reference. Plausibly animation blending and camera. | Not cited |
| Stardew Valley | Life-sim day clock and energy, multiple save slots | Cited in `lab/lab-expansion.js`, `lab/lab-animlib.js` |
| Persona 5 | General reference. Plausibly menu style. | Not cited |
| Tomodachi Life: Living the Dream | Life-sim personality, apartment and check-ins | Cited in `lab/lab-expansion.js`, `lab/lab-menus-v4-*.js`, `lab/lab-menus-v5-world.js` |

## Tools
| Reference | Informs | In repo |
|---|---|---|
| Ren'Py | General reference (a visual-novel engine). `AGENTS.md` names it as an allowed open-licensed base. | **Not used** |
| Godot | Menu/HUD layout structure (MIT kits), character-body depenetration pattern | Pattern cited in `lab/lab-cleanui.js`, `lab/lab-menus-v3-scaling.js`, `lab/lab-menus-v6-world.js`. **No Godot code** |
| Jolt Physics | Physics: depenetration and soft-body slider patterns | Pattern label only (`lab/lab-menus-v5/v6-world.js`). **Not vendored.** Rapier is the physics engine in use. |
| Three.js | All 3D: renderer, GLTF/FBX loading, OrbitControls camera | **Used.** `vendor/three/` (three.min.js, GLTFLoader, FBXLoader, OrbitControls, RGBELoader, fflate), `lab/lab.js`, `model-viewer.js` |
| OPL2 | General reference (FM synth audio). Audio in the app today is ZzFX (`vendor/zzfx/`). | Not used |
| Blender | Asset pipeline: the source `.blend` is ground truth, headless export, Rigify, wiggle bakes | **Used offline.** `tools/blender5/`, `tools/blender-5.2.0/` (split archive), `docs/BLENDER5-STACK.md` |
| Unreal Engine | Separate lane (Lyra, UE-Only licence, `mhvnsnt/UnrealEngine`). Start-flow timing pattern. | Pattern only. README says **no Unreal files in this repo** |
| MediaPipe | Face tracking and mocap (Face Landmarker, 52 blendshapes) | **Used.** `vendor/mediapipe/`, `lab/core/face-landmarker.js`, `lab/lab-face.js`, `lab/lab-mocap.js` |
| ffmpeg | Asset pipeline: video download, frame extraction for mocap/study | **Used offline.** `tools/mdown/`, `tools/video-study/`, `tools/video-downloader/` |
| yt-dlp | Asset pipeline: video download (the FDown route) | **Used offline.** `tools/mdown/download.py`, `tools/video-downloader/`, `lab/lab-videodownloader.js` |
| OpenCV | Mocap and video study: tracking, frame analysis | **Used offline.** `tools/mdown/track.py`, `tools/video-study/` |
| CMU (mocap) | Animation library source (mocap clips) for posing and animation | Named once in `lab/lab-menus-v6-world.js` |
| Quaternius | CC0 test characters and animations, for rig and e2e tests | **Used.** `examples/quaternius/`, `e2e/local.mjs`, `model-viewer.js` |
| Mixamo | Rig mapping (Mixamo bone names), clip retargeting | **Used (bone mapping).** `lab/core/rig.js`, `lab/lab-ragdoll.js`, `tests/rig.test.mjs` |
| meshopt | Mobile perf: GLB compression and decode | **Used.** `vendor/three/meshopt_decoder.mjs` (in the `sw.js` shell), `model-viewer.js` `setMeshoptDecoder` |
| KTX2 | Mobile perf: GPU texture compression | **Partial.** `.ktx2` is accepted by device import (`local-models.js`, `index.html`), but **no KTX2Loader or Basis transcoder is vendored** |
| XPBD | Soft-body and jiggle solver | **Used.** `lab/core/xpbd.js` (soft-body default), `tests/xpbd.test.mjs` |
| Draco | Mesh compression. **Off by design:** no decoder is vendored, so prefer meshopt. | Detected and warned about in `lab/lab-glbimport.js`; disabled in `tools/blender5/bake_and_export.py` |
| gltfpack | Asset pipeline: meshopt compression after export | **Used offline.** `tools/optimization-wiring/scripts/glb_optimize.py`, `tools/blender5/bake_and_export.py` |
| PySceneDetect | Video study and mocap: splitting clips into shots | **Used offline.** `tools/video-study/`, `tools/optimization-wiring/scripts/scene_split.py` |
| Wiggle Bones | Jiggle: secondary-motion bakes in Blender that the JS mirrors | **Used offline.** `tools/wiggle-bones/wiggle_2.py` (GPL), `lab/physics-rugged.js` (not loaded yet) |
| MPFB | Character creator: base human mesh and 48-bone template | **Used.** `lab/core/humanoid.js`, `lab/lab-menus-organized.js`, `tools/blender5/face/arkit_shapes.py` |
| Daz Studio | Character creator and morphs (Daz-origin models and morph names) | Referenced in `lab/lab-morph.js`, `content/models.json`, `content/profiles/kiriko.json` |
| Diffeomorphic | Asset pipeline: Daz → Blender import | Not cited in code |
| GNM Studio/FaceCap | Face: avatar with 52 morphs (pattern) | Named in `lab/lab-expansion.js` |
| MetaHuman | Face-control density (pattern only) | Named in `lab/lab-expansion.js` |
| FLAME | General reference (a parametric face model) | Not cited |
| VRM/Perfect Sync | Face: VRM/Perfect Sync blendshape naming | **Used.** `lab/core/face.js`, `lab/lab-face.js`, `tests/face.test.mjs` |
| ARKit 52 | Face: the 52-blendshape set behind expressions, visemes and mocap | **Used.** `lab/core/face.js`, `lab/lab-face.js`, `tests/face.test.mjs` |
| Live Link Face | Face mocap capture (ARKit-52) | Named in `lab/lab-expansion.js` |
| Rokoko | Video mocap with foot lock (pattern) | Named in `lab/lab-expansion.js`, `tools/mdown/watch.py` |
| SheepIt | Asset pipeline: free distributed Blender render farm | Not cited |
| AnatomyTOOL | Character creator: anatomy layers and measurements | **Used.** `lab/lab-anatomy.js`, `lab/lab-anatomy-layers.js`, `docs/anatomytool-*.json` |
| qwenGPU | Asset pipeline: GPU route | `tools/qwengpu/qwengpu_reference_demo.py` |
| Kaggle | Asset pipeline: free GPU for renders | `tools/optimization-wiring/gpu/kaggle_gpu_check.py`, `render_on_gpu.py` |
| Colab | Asset pipeline: free GPU (fallback) | `tools/optimization-wiring/gpu/` |
| FDown | Asset pipeline: the video-download pattern (no FDown code) | Cited in `tools/mdown/download.py`, `lab/lab-videodownloader.js`; `AGENTS.md` |
| mdown | Asset pipeline: the repo's download, watch and track tool | **Used.** `tools/mdown/` |
| SmutBase | Asset pipeline: the source of collected models (one at a time, never in parallel) | Source URLs in `content/models.json`, `lab/lab-live-minis.js`, `lab/lab-menus-organized.js` |
| Sketchfab | Asset pipeline: model source | Source in `content/on-disk-models.json`, `content/animation-library.json` |
| Vercel | General reference (hosting). Deploys go to Cloudflare Pages. | Not used |
| GitHub | Repo, CI (`.github/workflows/ci.yml`), deploy trigger | **Used** |
| Aura AI | The Unreal lane's AI helper. README says there's **no Linux installer**. | Not used in this repo |
| Prisma 3D | Posing and camera: a phone viewer UX pattern (public patterns only) | Pattern in `lab/lab-original-viewer.js` |
| Cobalt | General reference (media downloader). Plausibly the asset/video pipeline. | Not cited |
| gallery-dl | General reference (image/gallery downloader). Plausibly the asset pipeline. | Not cited |
| Playwright | e2e testing and visual proof | **Used.** `e2e/smoke.mjs`, `e2e/nav.mjs`, `e2e/local.mjs`, `.github/workflows/ci.yml` |
| Steam | General reference (where reference games are owned and played) | Not cited in code |
| itch.io | General reference (adult and indie game discovery) | Not cited in code |

## Lists
These are discovery lists for finding reference games. They inform research
scope only and nothing in the app.

| Reference | Informs | In repo |
|---|---|---|
| LEWDzone | General reference (discovery list) | Not cited |
| fap-nation | General reference (discovery list) | Not cited |
| Steam Adult Only curator | General reference (discovery list) | Not cited |
| The Porn Dude | General reference (discovery list) | Not cited |
| SteamDB adult charts | General reference (discovery list) | Not cited |
| Steam250 adult ranking | General reference (discovery list) | Not cited |
| GG.deals NSFW list | General reference (discovery list) | Not cited |
| G2A | General reference (storefront) | Not cited |

## Already in use in the repo (summary)
- **Runtime, vendored:** Three.js (`vendor/three/`), meshopt decoder,
  fflate, Rapier (`vendor/rapier/`), MediaPipe (`vendor/mediapipe/`),
  Matter.js, Hammer.js, marked, lil-gui, ZzFX. Our own XPBD is in
  `lab/core/xpbd.js`. ARKit-52 and VRM naming are in `lab/core/face.js`.
  Mixamo, Rigify and ARP mapping are in `lab/core/rig.js`. MPFB is in
  `lab/core/humanoid.js`.
- **Test and CI:** Playwright (e2e) and GitHub Actions. Deploy uses
  Cloudflare `wrangler@3`.
- **Offline tooling:** Blender (`tools/blender5/`), gltfpack, Wiggle Bones,
  ffmpeg, yt-dlp, OpenCV, PySceneDetect, Kaggle/Colab GPU scripts, qwenGPU.
- **Named as a pattern only (not wired):** Jolt, Godot, Unreal, MetaHuman,
  Live Link Face, Rokoko, GNM/FaceCap, Prisma 3D, CMU.
- **Not used:** Ren'Py, OPL2, Diffeomorphic, FLAME, SheepIt, Vercel, Cobalt,
  gallery-dl. KTX2 is only half there: files are accepted, but no decoder is
  vendored. Draco is off on purpose.
