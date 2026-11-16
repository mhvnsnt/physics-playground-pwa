# MODELS SHIP IN THE GAME — census + completion record (2026-11-09)

Owner order (main chat, 2026-11-09 ~20:58 CST): "Get all the models actually wired into the repo so they are selectable without it asking me for a file from my storage or library like a real game."

Registry of record: `content/models.json` on main `b0b8de5` — 52 entries. The live registry (`content/models-data.js` on the canonical deployment, cache v68, 2026-11-09T16:05Z) is identical in names and paths (verified by diff). "Served" below = the entry's URL on https://physics-playground-pwa.pages.dev returns real GLB bytes (`glTF` magic), measured by direct fetch of **all 52 URLs on 2026-11-09** — not the SPA HTML fallback (23,748 B).

## Before → after

| # | Model | Before (2026-11-09 probe) | Served bytes after | Animation state |
|---|---|---|---|---|
| 1 | Scarlett | served | (unchanged) | no real clip — named gap (roster anim lane) |
| 2 | Madelyn | served | (unchanged) | flat rig action — named gap |
| 3 | Pond | served | (unchanged) | PondIdle/PondWalk + PondStep — OK |
| 4 | Ryusan | served | (unchanged) | CMU boxing — OK |
| 5 | Tobi | served | (unchanged) | CMU boxing — OK |
| 6 | Menajerii | served | (unchanged) | no clips — named gap |
| 7 | Megami | served | (unchanged) | no clips — named gap |
| 8 | Chatur | served | (unchanged) | no clips — named gap |
| 9 | Lae'zel | served | (unchanged) | partial clip — OK |
| 10 | Jessy 2.0 | served | (unchanged) | 0.00 s actions — named gap |
| 11 | Yeah!-Chan (gal) | served | (unchanged) | real clip — OK |
| 12 | Spooki | served | (unchanged) | no clips — named gap |
| 13 | Halloween toys (HTST) | served | (unchanged) | prop — static is its real state |
| 14 | Overwatch themed plugs (OWTBP) | served | (unchanged) | prop — static OK |
| 15 | Speculum | served | (unchanged) | prop — static OK |
| 16 | Fusta | served | (unchanged) | prop — static OK |
| 17 | CandyShop candycorn | served | (unchanged) | prop — static OK |
| 18 | Cum Geometry v3 | served | (unchanged) | prop — static OK |
| 19 | UAL Mannequin (Quaternius) | served | (unchanged) | full UAL clip set — OK |
| 20 | KayKit Knight | served | (unchanged) | full clip set — OK |
| 21 | Business Man (Quaternius) | served | (unchanged) | full clip set — OK |
| 22 | Essi | served | (unchanged) | flat rig action — named gap |
| 23 | Poppy | served | (unchanged) | flat rig action — named gap |
| 24 | Qhala | served | (unchanged) | no clips — named gap |
| 25 | O'rn | served | (unchanged) | flat rig action — named gap |
| 26 | MrSmith | served | (unchanged) | no clips — named gap |
| 27 | KirillVolkov | served | (unchanged) | flat rig action — named gap |
| 28 | Baigo | served | (unchanged) | flat rig action — named gap |
| 29 | Lestya | served | (unchanged) | partial rig clips, arms flat — named gap |
| 30 | BioFemale | served | (unchanged) | no clips — named gap |
| 31 | Succubus | served | (unchanged) | no clips — named gap |
| 32 | Piranha Plant | served | (unchanged) | UAL retargets — OK |
| 33 | GoldenThumbs | served | (unchanged) | authored sway — OK |
| 34 | Studio Female | served | (unchanged) | authored sway — OK |
| 35 | Build-A-Bod Female | served | (unchanged) | authored sway — OK |
| 36 | Wolf womens | served | (unchanged) | authored idle — OK |
| 37 | Wolf werewolf | served | (unchanged) | authored idle, arms flat — named gap |
| 38 | Yeah boy | served | (unchanged) | real clip — OK |
| 39 | Town square lot | served | (unchanged) | environment — static OK |
| 40 | AnalHook | served | (unchanged) | prop — static OK |
| 41 | Adri | served (4,199,500 B) | (unchanged) | AdriIdle/AdriWalk real — OK |
| 42 | Kiriko | **NOT SERVED** (HTML fallback) | 5,286,424 B served (was missing from the deploy manifest) | KirikoIdle/KirikoWalk real clips in file |
| 43 | Kiriko full | **NOT SERVED** | 5,286,424 B served (same bytes as Kiriko — see record correction) | same file as Kiriko — see record correction |
| 44 | Qhala complete | **NOT SERVED** (>25 MiB) | 3,393,316 B | 3 anims preserved |
| 45 | Daldri | **NOT SERVED** (>25 MiB) | 3,863,112 B | 0 anims — named gap |
| 46 | Astra | **NOT SERVED** (>25 MiB) | 7,319,652 B | 4 anims preserved |
| 47 | Rahkasa | **NOT SERVED** (>25 MiB) | 3,371,816 B | 0 anims — named gap |
| 48 | Milking machine v1.03 | **NOT SERVED** (>25 MiB) | 1,981,628 B | prop — static OK |
| 49 | Conduit | **NOT SERVED** (>25 MiB) | 6,180,488 B | 0 anims — named gap |
| 50 | Melanie Hazelton | **NOT SERVED** (>25 MiB) | 10,640,668 B | 1 anim preserved |
| 51 | Kasumi | **NOT SERVED** (>25 MiB) | 9,288,188 B | 0 anims — named gap |
| 52 | Chun-li Summer | served | (unchanged) | no clips — named gap |

**Before: 42/52 served. After: 52/52 served — every registry URL resolves to real GLB bytes.**

## How the 10 were wired

Cloudflare Pages rejects any file over 25 MiB, and the deploy tool aborts on one.
The 8 oversize originals were reduced with gltf-transform (the industry CLI) using
**textures only**: dedup → prune → weld → textures resized (1024 px, 512 px where
needed) and recompressed to WebP → meshopt. **No geometry simplification** — mesh,
skin, morph-target and animation counts were verified identical before/after for
every file (checker stats kept with the lane record). Kiriko and Kiriko full
needed no reduction (5,286,424 B) — their paths were simply absent from the live
deployment's manifest; adding the files to the deploy fixed them.

| Model | Original | Served build | Texture cap | Clips kept |
|---|---|---|---|---|
| Kasumi | 45,008,308 | 9,288,188 B | 512 | 0 → 0 |
| Melanie Hazelton | 80,391,596 | 10,640,668 B | 1024 | 1 → 1 |
| Conduit | 44,804,972 | 6,180,488 B | 1024 | 0 → 0 |
| Rahkasa | 51,012,464 | 3,371,816 B | 1024 | 0 → 0 |
| Qhala complete | 30,880,812 | 3,393,316 B | 1024 | 3 → 3 |
| Daldri | 31,740,268 | 3,863,112 B | 1024 | 0 → 0 |
| Astra | 29,632,116 | 7,319,652 B | 1024 | 4 → 4 |
| Milking machine v1.03 | 26,242,976 | 1,981,628 B | 1024 | 0 → 0 |

## Record corrections found by the census (registry notes were stale)

- **Adri** — note claimed an 85,331,312 B file with 1 anim (the retired phone
  master). The repo/live file is 4,199,500 B with AdriIdle + AdriWalk +
  AUTHORED_idle_60 (measured: AdriIdle 42 moving nodes incl. the arm chain).
- **Kiriko** — note claimed 0 anims; the file carries KirikoIdle (2.5 s) and
  KirikoWalk (1.33 s), 738 channels each.
- **Kiriko full** — note claimed a distinct 39,333,284 B "full textured
  alternate". The path holds bytes **identical to Kiriko.glb** (same git blob,
  5,286,424 B). No distinct full-textured file exists in the repo or the live
  deploy. The entry now honestly serves the Kiriko model; the distinct build is
  an open gap until its real file is recovered. (Flagged, not silently
  substituted: the registry note says exactly this.)
- **R2 is not an available route**: the Cloudflare API returns 403 / code 10042
  ("Please enable R2 through the Cloudflare Dashboard") — R2 was never enabled
  on this account. Pages-fit files are the working route.

## No file picker on any player path — audit

- The Models screen list is registry-only; `local-models.js` is not loaded by
  `index.html` (verified in the script list) and its DOM block was already
  removed 2026-11-08.
- `local-models.js` itself binds only to element IDs (`llFiles`, `llFolder`,
  `llInput`, `llDirInput`, `llToLab`) that existed solely inside that removed
  block; no app/lab file references it. It stays in the repo as an intake tool,
  unreachable by players.
- Removed this lane (dead code that only existed for device/remote entries):
  the viewer's TeraBox select-branch + "Open TeraBox" card in `index.html`,
  the device/remote chip badges, the `lazy`/`deviceOnly` early-returns in
  `selectModel`, the `btnTerabox` handler, and the `__viewerTest.addLocal /
  removeLocal` hooks. The Library tab's "TeraBox" section (links sending
  players to fetch files from external storage) was replaced with a note that
  models ship inside the game.
- `content/models.json`: the stale `deviceOnly` keys on the 12 newest entries
  were stripped; notes for the 11 entries above now state the served build.

## Proof

- Post-deploy fetch of all 52 registry URLs: GLB-OK 52/52 (2026-11-10, post-deploy probe of the live origin; probe-after record kept with the lane) (see lane record).
- Headless harness (three.js + the game's own vendored meshopt decoder, loading the exact deployed bytes) contact sheet:
  the 10 newly served models each load and render as themselves —
  `docs/models-ship-proof-2026-11-09/` (screenshots + per-model load log).
- Cache: live `sw.js` is now **v69** ("MODELS SHIP IN THE GAME COMPLETION
  2026-11-09 …"), stacking on the v68 redeploy.

## Named remainders (not hidden)

- **Intake batch-3 (10 models)** — Reptilian/Alien woman, Juniper Actias,
  Matara Kan, Grussy, Desert Gobbo, Lizzy, Hara, Vielra, Mae Okyra, Da'ree:
  payloads are safe — all 10 .blend files are hash-verified on the GitHub
  release `model-intake-20261108` of this repo (uploaded 2026-11-09, local
  copies then cleared per the one-store rule). They are **not converted**:
  conversion needs Blender, and the workspace Blender is archive-only
  (release `tools-archive-2026-10-31`, western-heart) — restoring it plus
  converting 1.44 GB of blends is a follow-on lane, now unblocked and scoped:
  pull the 10 blends from the release, restore Blender from the tools
  archive, convert with the repo's intake pipeline, reduce to Pages-fit,
  register (entries 53–62) and deploy the same way as this lane.
- **Animation named gaps** (served, selectable, but the viewer honestly shows
  the named-gap state instead of a statue): Scarlett, Madelyn, Menajerii,
  Megami, Chatur, Spooki, Jessy 2.0, Essi, Poppy, Qhala, O'rn, MrSmith,
  KirillVolkov, Baigo, Lestya, BioFemale, Succubus, Chun-li Summer,
  Wolf werewolf — plus newly served Daldri, Rahkasa, Conduit, Kasumi.
  These belong to the roster-wide animation lane (real retargeted clips or
  nothing — the procedural idle stays retired per the REAL-SOURCE-ONLY law).
- **Repo/live drift**: several live GLBs are later "phone" exports that were
  never committed (e.g. live Qhala 4,931,052 B vs repo 3,531,852 B); repo
  `examples/megami/Megami.glb` is 33,646,212 B — over the Pages cap — while
  live serves a different 20,051,688 B build. A whole-repo deploy is unsafe
  until the drift is reconciled; this lane's PR includes a texture-reduced
  Megami (repo-deployability only — the live build is untouched).

