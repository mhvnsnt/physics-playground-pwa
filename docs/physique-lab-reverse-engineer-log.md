# Physique Lab — Reverse-engineer / own-version log
Private project log, ready to go into the repo as docs only.
Updated: 2026-11-02

## What this log is, and what it is NOT
- This log records TOOLS, PLANS, ACCESS STATUS, and OWN-BUILD SPECS only.
- It does NOT contain, and must never be used to carry: model files, paid
  assets, textures, downloaded videos, private references/photos, cookies,
  passwords, keys, or any other person's private material.
- "Reverse engineer our own version" in this project means: build a fresh
  version that does the same JOB, from public docs and public behaviour.
  It does NOT mean copying a paid tool's code, assets, animations,
  textures, or game files. If a spec would need a paid asset to copy,
  it stops at that boundary and is marked NOT COVERED.

## Rule the user set, 2026-11-02
- Do NOT buy paid items yet. User will get the paid thing later, when
  he has money.
- For now, for every paid item: (1) wire up a free equivalent that does
  the same job, AND (2) build our own version to fill any gap left.
- Free-first, make-own-first, private use only, nothing in a public repo
  except tools, settings, pipeline, and docs like this log.

## A. Paid items — free equivalent + own version (not bought yet)

| Paid item (price as shown, do not guess if not shown) | Free equivalent wired / to wire | Own version to build (from public behaviour only) | Status |
|---|---|---|---|
| Hyper Routine NPC Framework v4, Fab, $169.99 shown | Unreal built-in Mass + StateTree + Smart Objects + World Partition | Own schedule table + routine states (clock -> schedule -> needs -> walk to Smart Object -> use -> mood/relationship change -> save) | Plan written in life-sim-wireup/, NOT RUN — Unreal not installed here yet |
| Wise Feline Utility AI, Fab, price not shown | Unreal StateTree + own scoring on top of it | Own scoring system: score each possible action by need, feeling, and time since last action, highest wins | Plan only, NOT RUN |
| Hyper Global Save System v4, Fab, price not shown | Unreal built-in SaveGame, per-actor small records | Own save/load: class + position + custom data, keyed by ID, destroy-and-respawn on load; bigger streamed-world save spec later | Plan only, NOT RUN |
| inZOI, ~$39.99 Early Access shown | Study only — no free clone claimed | None — reference only, no assets or code taken | Study only |
| Nicki Minaj Character Low-poly, CGTrader, $9.90, rigged | Free Sketchfab Nicki Minaj (divilifestudio, rigged, UE4 skeleton) — download blocked on Sketchfab sign-in, see Access below | Own MPFB slider character in that build range, Rigify rig, phone version | Free download pending sign-in; own build plan only |
| VIII 3D Plus-Size Female, Superhive, $19 | Free CGTrader Toon Female Big Plus Size (free, rigged, no textures in free version) | Own MPFB slider preset for plus-size, plus own materials for the free base | Plan only |
| Everyday Outfit Plus-Size Jeans, Superhive, $29, clothed not bare base | Free CGTrader plus-size above + free Camille base (ArtStation, free, fully rigged) | Own slider preset + own outfit built on the bare base, not taken from the paid outfit | Plan only |
| Plus sized Cartoon African Female, Patreon ElegantMeshStudio, price not shown | Free CGTrader plus-size + Camille base | Own slider preset, own materials | Plan only |
| GloRilla Little You, price discrepancy $14.99 snippet vs $0 page shown | No free rigged equivalent found | Own MPFB build from private references only, private only | Own build plan only, 0 rigged found |
| Sexyy Red Little You, $14.99, print only | No free rigged equivalent found | Own MPFB build from private references only, private only | Own build plan only, 0 rigged found |
| Cardi B CGTrader, $9.95, print only, bust only per user correction | No free rigged equivalent found | Own MPFB build, full body, private only | Own build plan only |
| Tripo paid auto-rig, price not shown | Mixamo (free with Adobe ID, humanoid only), AccuRIG, Rigify (Blender built-in) | Own Rigify rig + weight-paint fixes, no Tripo rig copied | Plan only |
| Yarn Spinner+ extras, price not shown | Yarn Spinner free (Unreal version, UE 5.4+) | Own dialogue variables + SaveGame wiring for friendship scores | Plan only, dialogue pick = Yarn Spinner, not Ink |
| GoE Character Creator Base, $99.99 single / $129.99 bundle shown | MPFB (free, CC0 core) + Blender Studio bases (CC0) | Own MPFB slider presets + Rigify + ARKit-52 shape keys | Plan only |
| Marvelous Designer, $39/mo or $280/yr shown | Blender cloth + dForce in Daz Studio (free app) for drape tests | Own cloth bake + low-res cloth for real-time, pattern ideas only, no paid patterns copied | Plan only, only when pattern cloth is actually needed |
| Decimator (Daz plug-in), price not verified | Blender Decimate for phone LODs | Own LOD steps: hero <=50k tris, 1K textures, same skeleton | Plan only |
| Blender Silhouette Viewer add-on, $2.24 shown | Blender MeasureIt (built-in, free) + own silhouette overlap | Own silhouette overlap method | Add-on not bought, not required |
| PureRef, pay-what-you-want ($0 download, $5 suggested) | BeeRef (GPL, free, open) | Own ranked board in taste-board.md, links + notes only | Board delivered, tools NOT RUN yet |

## B. What we can actually access and wire right now
- SmutBase (smutba.se): browsing and project pages work without an account.
  Download buttons are visible signed out; whether a download actually
  completes signed out is NOT yet proven — test a small file first.
  No bulk scraping, no gate bypass. Lists delivered, downloads running
  for the 13 pre-approved models and for the 4 new Melanie-like models.
- MPFB system assets, Blender Studio bundle, GoldenThumbs base: already
  local, verified, in local-models/primaries/, NOT in a public repo.
  These are the free bases the own-builds start from.
- Unreal Engine newest found in search: 5.8 (June 17, 2026, patches
  5.8.1/5.8.2). Linux binaries via unrealengine.com/linux, or source
  via Epic GitHub with an Epic-linked account. NOT installed here yet.
  This VM has 147 GB free disk, 7.7 GB RAM — Blender headless work is
  realistic here; a full Unreal Editor is heavy on 7.7 GB RAM and must
  be tested, not assumed.
- Blender newest found in search: 5.2 LTS (July 2026, support to 2028).
  Official Linux tarball from blender.org, install under ~/workspace
  or ~/opt so it survives VM restarts. NOT installed here yet.
- Visual eye tools (top 10, local-first): CLIP/OpenCLIP, SigLIP 2,
  DINOv2, MediaPipe Pose + Face, RTMPose, SAM 2/3, FAISS + Qdrant,
  Blender MeasureIt, Silhouette Viewer + overlap, PureRef/BeeRef.
  Research delivered, taste board delivered, scores all null until
  a preview is actually measured. NOT RUN yet.

## C. What we CANNOT access yet — blockers, plainly
- Sketchfab downloads: BLOCKED on sign-in. Download dialog offers
  Google, Epic, Facebook, Twitter, Apple, SSO, email. User authorized
  Sign in with Google first, GitHub as fallback, Gmail on file.
  A secure login card was shown in chat; the browser task is waiting
  on that login, and the user was also offered live-browser takeover
  to sign in himself. No Sketchfab file is downloaded or wired yet.
- Aura AI (Unreal path): Google sign-in step was waiting on a code.
  User provided a g.co code and it was sent to the Aura task; the
  task now shows completed in the browser list, but no signed-in
  result report has been delivered yet — do NOT claim Aura is signed
  in until that report lands.
- Daz 3D: login REJECTED. daz3d.com shows email + password only, no
  Google button. Saved Gmail login was rejected by Daz. Daz needs its
  own account/password, or a new Daz account registered. Nothing
  bought, no installer downloaded. Genesis 8/9 Starter Essentials
  verified shown free, without signing in.
- BlendSwap anthro (primaries #10): download needs a BlendSwap
  sign-in, not bypassed.
- SmutBase download endpoint sign-in: not verified by a completed
  download yet — the running download tasks must prove it.

## D. Models and props — wiring status at log time (lists only unless noted)
- 13 SmutBase pre-approved: download task running, no result yet.
- 15 props + 10 environments + 20 models (SmutBase): lists delivered
  and approved, downloads/wiring not started.
- 15 diversity (SmutBase only): list delivered and approved, 3 repeats
  (Chun-li Summer, original Kiriko, Daldri), 12 truly new, downloads
  not started.
- 5 extra Black/dark-skin: list delivered, all kept, Tanya kept.
- 25 new total (5 like Melanie + 10 taste-matched + 10 more):
  5 like Melanie list delivered below, other two batches still running.
- 30 adult props + 20 new anal/rectal props (10 overlap, 20 truly new):
  lists delivered, downloads/wiring not started.
- Sketchfab set (4) + free Sketchfab Nicki/Megan: approved, blocked
  on sign-in above.
- Western Heart six + Scarlett + Madelyn: repo location of the six
  GLBs unresolved from the public deploy check; stand-in scene only
  until the real files are pulled over.

## E. 5 like Melanie — delivered list (extra, NOT a replacement)
MsLewd has only 1 project on SmutBase in total — Melanie herself —
so 0 of these 5 are by MsLewd. All 5 are similar, picked by preview
look (silhouette, proportions, feel), tags reported exactly, and
thick/curvy wording is NOT claimed where a page does not say it.
Tanya stays. These 5 are extra on top of the previous 5 extra.
1. Sheva Alomar — Trunks_MS — https://smutba.se/project/affd62a4-5c29-4603-b579-f98a7c91e8c0/ — CC BY-NC-ND, Blender 4.5, main 144.63 MB + textures 692.17 MB — download task started, main file first, textures held
2. Bangalore, Apex Legends — xzCrystal3D — https://smutba.se/project/e09f74b3-a9c8-4b6e-8e26-c4f7763829cc/ — CC BY-NC-ND, Blender 3.0, 303.5 MB, body-morph shapekeys
3. Lifeline, Apex Legends — Jucypook — https://smutba.se/project/f3e9b667-04e6-4907-bdb0-79e2c5ba7262/ — CC BY-NC-ND, Blender 2.9, 78.61 MB update file, jiggle bones via Spring Bones
4. Astra, Valorant — foxxo7D — https://smutba.se/project/eac7dd0a-873b-4f16-9da0-b7cdac399445/ — CC BY-NC-ND, Blender 3.2, main 13.2 MB + textures 163.85 MB, Rigify required
5. Kiriko Blacked thick/curvy — SultryRenders — https://smutba.se/project/7ab30c08-4df9-446f-a256-db30c6bfe71e/ — CC BY, Blender 5.1, Rigify, 198.97 MB — CORRECTION: this project ID is already the favorite original Kiriko in the list, so it is a repeat/variant, NOT a 5th new model. Truly new from this batch = 4 (items 1-4). Do not re-download it as new.

## F. What "wired up 100%" means for an item in this log
1. File here, locally, verified (name, size, format, Blender version).
2. Bare base checked in the file, rig checked, no blocky/clothed-only fail.
3. Lighter phone version (hero <=50k tris, 1K textures, same skeleton).
4. Shared bone map + shared physics profile applied, one system per chain.
5. Scene test with movement, measured (frequency, settle, squash/volume,
   no clipping), preview shown to the user for confirmation.
6. If any step is not done, the item is marked NOT DONE for that step —
   a list, a plan, or a still picture is never presented as wired.
