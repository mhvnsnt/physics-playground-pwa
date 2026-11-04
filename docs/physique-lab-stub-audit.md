# Physique Lab — Stub / Unwired / Empty Audit

Repo: `mhvnsnt/physics-playground-pwa` (Physique Lab, static framework-free PWA, no build step).
Audit base: HEAD `074a91e7f83b343cffc7d0cba6d7c8093da8cde3` ("Physics/sandbox/kinetic pull-in catalog"),
which already includes the gesture landing (`bbd4579`) and the full-stack doc landing (`d3da2d`).
Method: repo tree listed via the GitHub connector (78 files in the tree listing, plus
`docs/physics-sandbox-kinetic-pullin.md` landed after that listing), then key files read in full:
`index.html`, `app.js`, `model-viewer.js`, `local-models.js`, `sw.js`, `lab/lab.js`,
all `lab/lab-*.js`, all `lab/core/*.js`, `content/models.json`, `content/models-data.js`,
`docs/ROADMAP.md`, `docs/HANDOFF.md`, `docs/ARCHITECTURE.md`, `docs/STUDIO-STACK.md`,
`docs/BLENDER5-STACK.md`, `docs/FUNNEL-PORT-MAP.md`, `docs/TOP50-PULLINS.md`,
`tools/blender5/*`, `tests/*`, `e2e/smoke.mjs`, and every `examples/<name>/` directory listing.
Repo-scoped code search for the literal words TODO / stub / placeholder returned 0 hits
(search index reported incomplete, so that 0 is NOT treated as proof — everything below
is from reading the files, not from keyword search alone).

**Count: 28 stub / unwired / empty items.** Nothing below is claimed as fixed.
"Claim" = what the repo/docs say or imply. "Actual" = what the file contents show.
Order is UI-first: what Jay sees first, then the labs, then the pipelines, then the
platform (Unreal/Aura) that is entirely absent.

## What IS actually in the repo (so the gaps below are not overstated)

- 8 shipped GLB characters, verified present with sizes in `examples/`:
  Scarlett 20.7 MB, Madelyn 6.8 MB, Pond 7.05 MB, Ryusan 2.12 MB, Tobi 4.12 MB,
  Menajerii 13.9 MB, Megami 19.5 MB, Chatur 2.36 MB. The six Western Heart fighters
  ARE in the repo — an earlier public-deploy check that returned HTML for them
  was a deploy problem, not a repo absence. Do not claim they are missing from the repo.
- 12 labs registered in `lab/lab.js` `Lab.order`:
  inspect, jiggle, softbody, fluid, ragdoll, face, morph, rig, moveset, fight,
  funnel, autonomic. Funnel-and-rod is already in the repo as `lab/lab-funnel.js`
  (SoftFunnel + HardCylinder rod), per `docs/FUNNEL-PORT-MAP.md` and `lab/BUILD_NOTES.md`.
- Real movesets: `content/movesets/*.json` for the six Western Heart fighters
  (Pond 123 KB, Ryusan 35 KB, Tobi 156 KB, Menajerii 29 KB, Megami 52 KB, Chatur 56 KB).
- Capture bar works: `lab/lab-capture.js` loads AFTER `lab/lab.js` in `index.html`,
  and `Lab.ctx` is assigned at `lab/lab.js:185`, so the bar's early-return guard
  does not kill it. This was checked, not assumed — it is NOT listed as a stub.
- Fight AI batch harness exists: `lab/core/fight-ai.js:97` `batch()` and
  `lab/lab-fight.js:181` runs 200 sims. That part is wired.

## UI-first gaps (what Jay sees first)

### 1. No front door — no root README.md
- Claim: none. A new visitor lands on `index.html` with no repo-level README.
- Actual: root listing has `WORKING-METHOD.md`, `_headers`, `app.js`, `index.html`,
  `sw.js`, etc., but no `README.md`. The only README in the repo is
  `tools/blender5/README.md`. The earlier UX audit finding ("no root README/front door")
  is still true at this HEAD.
- Finish: write a root README: what Physique Lab is, how to open it, Models/Lab/
  Library/About, how to load a local model, and links to the docs below. One file,
  no code change.

### 2. Gesture + almost-VR demo is landed but NOT wired into the app
- Claim: `lab/gesture-vr-demo.html` (26 KB, commit `bbd4579`) is "the gesture layer".
- Actual: it is a standalone page. It is NOT in any `<script>` tag or link in
  `index.html`, NOT in `Lab.order`, and NOT in the `sw.js` precache list. A user
  opening the app normally never sees it unless they type the path by hand.
- Finish: add a visible entry point (Models/Lab nav or About link) to
  `lab/gesture-vr-demo.html`, add it to `sw.js` (see item 23), and keep its
  stand-in warning banner intact until a real model replaces the canvas figure.

### 3. Gesture engine is NOT merged into the real Three.js lab
- Claim: drag/pinch/swipe/tap/gyro/WebXR are "wired".
- Actual: the demo re-implements gesture behaviour by hand on a 2D canvas
  stand-in figure. The real lab still uses Three.js OrbitControls owning the
  camera (`lab/lab.js` touch model: labs claim a gesture by returning true from
  `onPointerDown`). The demo's own wiring doc says merging must follow that
  claim rule and replace the canvas stand-in with a real loaded model.
  Phone touch, pinch, swipe, gyro, WebXR and cardboard were NOT tested here
  (no phone sensors/headset on this Linux VM) — that test list is still owed.
- Finish: port the demo's gesture set into `lab/lab.js`'s claim model, lab by
  lab, jiggle first; then re-test the same gesture list on Jay's Android phone,
  normal mode first, cardboard tap zones second.

### 4. No demo with a real new model and real animations
- Claim: "demos with real models" (Jay's 2026-11-02 ask).
- Actual: the only characters in the repo are the 8 GLBs above. No Adri, Kiriko,
  Qhala, Daldri, Conduit, Melanie, Videl, Da'ree, Nico Robin, Amethyst, or any
  SmutBase download is in `examples/`. The gesture demo figure and the earlier
  rubber-ball / stand-in scene videos are NOT real models and must not be
  presented as such. Real Western Heart movesets exist (see above), but no demo
  page in the repo shows a new model performing them.
- Finish: land one verified model (Kiriko test-first per the existing plan,
  then Adri, Qhala) through the full intake checklist, then record a real
  moving demo from the lab. This is blocked on downloads, not on code.

### 5. Projects save/load is missing
- Claim: `docs/ROADMAP.md` "Next #4: Projects".
- Actual: no scene save/load exists. The only "save" in `lab/lab.js` is 3
  in-memory camera bookmarks (`saveSlot`, lines ~441-502) and the device-only
  local-model store in `local-models.js` (IndexedDB `wh-local-models`, never
  uploaded or committed). No IndexedDB scene save, no JSON/zip export/import,
  no asset library browser.
- Finish: implement ROADMAP #4 exactly: scene → IndexedDB, JSON/zip export +
  import, asset library browser. Then add e2e cover for it.

### 6. Editor-grade UI is missing
- Claim: `docs/ROADMAP.md` "Next #3: Editor-grade UI".
- Actual: no outliner (scene tree), no properties panel, no Object/Pose/
  Physics/Animate mode switcher, no HUD. The lab has a picker + bottom-sheet
  controls only. This is a documented next step, not a hidden stub — but it is
  unwired, and the app should not be described as "editor-grade" until it lands.
- Finish: build it in ROADMAP order after Projects, reusing the three.js
  editor / Babylon inspector / Blender patterns the roadmap names.

### 7. Secure hosting is NOT enabled — blocks private Western Heart assets
- Claim: `docs/ROADMAP.md` "Next #1: Secure hosting".
- Actual: `docs/HANDOFF.md` states Cloudflare Access (Zero Trust) "is not
  enabled on the account yet" and deploy needs repo secrets
  `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. `deploy.yml` excludes
  `private/`, `assets-private/` and `*teardown*` and fails if they slip through,
  and HANDOFF says none may be added until Access protects the site.
- Finish: enable Cloudflare Access (owner-only), add the two secrets, verify
  a deploy, THEN add private Western Heart assets. Do not add private assets first.

### 8. Western Heart originals / creation suite / practice mode are missing
- Claim: `docs/ROADMAP.md` "Next #2: Western-heart integration".
- Actual: only the 6 pre-fix fighters are in (see item 11). The original
  characters (pantera, demonio, …), the creation suite
  (`packages/creation-suite`, create-fighter customization), the moveset
  library beyond the six, and practice mode are NOT in this repo.
  This is also gated on item 7 (teardown-derived content is skipped until
  secure hosting is done, per ROADMAP).
- Finish: after item 7, pull the originals + creation suite + practice mode
  in that order, licensed/original content only.

## Model / physics gaps

### 9. Scarlett and Madelyn skin textures are broken
- Claim: the first two Models-tab characters.
- Actual: `docs/HANDOFF.md` "Known state": Scarlett's GLB base-color textures
  are grayscale, Madelyn's are black/transparent. The fix is stated as
  "Re-export from Blender with baked base color" and "The owner does this."
  It has not happened in this repo at this HEAD.
- Finish: Blender re-export with baked base color for both GLBs, replace the
  files in `examples/scarlett/` and `examples/madelyn/`, re-verify in the viewer.

### 10. Scarlett and Madelyn have no physics profiles
- Claim: per-fighter profiles drive the jiggle/softbody labs.
- Actual: `content/profiles/` contains only pond, ryusan, tobi, menajerii,
  megami, chatur (6 files). `content/models.json` gives Scarlett and Madelyn
  no `profile` field at all, while all six Western Heart fighters have one.
  The two heaviest/first models therefore run on lab defaults, not on a profile.
- Finish: measure and write `content/profiles/scarlett.json` and
  `content/profiles/madelyn.json` using the same measured-test method as item 28.

### 11. Five Western Heart fighters need a defect refresh (pre-fix imports)
- Claim: "Western Heart six" are in.
- Actual: `content/models.json` notes, verbatim in substance:
  - Pond: "Pre-fix import: WH fix lane re-rig in progress (cone-face/crushed-arm
    audit flags) — refresh pending."
  - Ryusan: "DEFECT FLAG: 0 embedded textures in current game-loaded file —
    WH fix lane is baking intake textures; refresh pending."
  - Tobi: "Pre-fix import: seam-split verts flagged by WH audit — refresh pending."
  - Menajerii: "DEFECT FLAG: 0 embedded textures … (owner-flagged 2026-10-23:
    Vixen missing textures fully) — refresh pending."
  - Megami: "Owner flag: clothing textures incomplete in source — WH fix lane;
    refresh pending."
  - Chatur only: "WH audit verdict on this rig: OK."
- Finish: refresh each of the five from the Western Heart fix lane, re-verify
  texture count + tri count + rig, and update `content/models.json` notes.
  Do not present the pre-fix files as final.

### 12. Morph targets are stripped from shipped GLBs — Morph/face fall back to bones
- Claim: Morph Studio and Face lab are full ARKit-52 systems.
- Actual: `lab/lab-morph.js` header states it plainly: "Shipped GLBs currently
  carry NO morph targets (stripped for size; meshopt re-exports keep them) —
  then the Studio falls back honestly to bone-scale equivalents for the body
  groups (chest / hips / waist)". `lab/BUILD_NOTES.md` says the same for Face:
  "our GLB exports strip them, so a note explains bone posing is the live path."
  So ARKit-52 morph control only works on a model that actually carries morphs;
  on every shipped GLB it is bone posing only.
- Finish: re-export at least one hero GLB with morphs kept (meshopt re-export
  path the header names), verify ARKit-52 coverage in the Face lab, and record
  the coverage per model. Until then, describe Face/Morph as "bone fallback on
  shipped GLBs".

### 13. Softbody applied to a loaded character is NOT verified
- Claim: a softbody lab exists.
- Actual: `lab/lab-softbody.js` simulates a standalone icosahedron blob
  (detail 5, 362 verts, verlet + XPBD switch, volume-pressure term). It does
  NOT apply softbody to a loaded character mesh. The full-stack wiring doc
  says the same: applying softbody to a loaded character is NOT VERIFIED yet.
- Finish: implement the proxy-cage path (low-poly cage + XPBD + volume target,
  per the anatomy research) on one real character, measure volume change at
  max squash (target within ±10% per the visual-tests plan), and only then
  claim "character softbody".

### 14. Cloth physics on clothing meshes is missing
- Claim: `docs/ROADMAP.md` "Next #5: Physics additions".
- Actual: no XPBD distance+bending cloth on any clothing mesh in the repo.
  The funnel/softbody labs do not dress a character.
- Finish: implement ROADMAP #5 cloth on one clothed character, measured
  against the visual-tests stretch/recover test (pull to 120%, recover,
  permanent elongation ≤5%).

### 15. Hair-strand physics is missing
- Claim: ROADMAP #5, and jiggle categories include hair.
- Actual: jiggle hair is a verlet rope on hair bones where they exist; there
  is no XPBD hair-strand system (chains on strand geometry) in the repo.
- Finish: implement ROADMAP #5 hair strands on one long-haired character,
  measured with the pendulum/free-decay test.

### 16. Active-ragdoll motors are missing
- Claim: a ragdoll lab exists.
- Actual: `lab/lab-ragdoll.js` builds verlet point masses (or Rapier via
  `lab/core/rapier-loader.js`) and re-poses real bones from particles, with
  Drop / Pin hips / Walk toggles. There are no joint motors driving a
  character to stand, walk, or recover — ROADMAP #5 lists "active-ragdoll
  motors" as still to do, and the M-Hero helper concepts (BalancePolish,
  FootPlantIK, GrappleMatrix, JointMotors) from the pull-in catalog are
  concepts only, not ported code.
- Finish: port BalancePolish + FootPlantIK as small, re-tested PWA modules
  into the ragdoll lab (pull-in catalog wiring order step 3), test on a real
  model, not the procedural fallback dummy.

## Watcher / viewer / photo gaps (0% in-repo)

### 17. Video watcher is 0% wired
- Claim: paste a link → time-stamped motion notes for Physique Lab.
- Actual: no watcher code exists in the repo. Repo-scoped searches for
  "watcher" in the files read returned nothing, and no file in the tree is a
  watcher, downloader, or yt-dlp/ffmpeg wrapper. The watcher design lives
  only in workspace docs (`physique-lab-video-watcher-design.md`), not in
  the repo. The Facebook reel test also produced no file and no motion data.
- Finish: implement the watcher per that design (continuous playback notes,
  not stills), starting with a local-upload test, then a public non-gated clip.
  Do not claim motion data from the Facebook reel — none was measured.

### 18. Real video viewer (continuous 60 Hz+) is NOT in the repo
- Claim: a viewer that watches a whole video continuously, not frame stills.
- Actual: no viewer lab, no `requestVideoFrameCallback` code, and no video
  lab in `Lab.order`. The viewer design is workspace-only
  (`physique-lab-real-video-viewer-design.md`). The capture bar (item: verified
  working, see above) records the lab canvas — it is not a video viewer and
  does not analyse a video.
- Finish: build the viewer lab per that design (PWA `<video>` + canvas lab,
  continuous frame callback, schema `physique-lab.physics-notes/1`), bump
  `sw.js` for it, and test with a real clip at 60 Hz.

### 19. Photo-to-model / photo-to-fighter import is NOT in the repo
- Claim: photo-to-fighter backends were discussed for Western Heart.
- Actual: no photo import code was found in the app/lab code read, and no
  photo UI exists in `index.html`. Any stub backends discussed earlier live
  outside this repo and are not wired into its UI. The Face lab works on a
  loaded model's morphs/bones only.
- Finish: either wire a real photo path (MediaPipe Face Landmarker
  on-device, per the face research, as capture path A) or explicitly mark
  photo import as out of scope for this repo. Do not present the face lab
  as a photo importer.

## Pipeline / tool gaps

### 20. Blender lane is scripts-only and unrun on this VM
- Claim: `tools/blender5/` is "the Blender side".
- Actual: the folder holds 5 files only: `README.md`, `TOOLCHAIN.md`,
  `bake_and_export.py`, `funnel_setup.py`, `validate_gltf.py`. Blender itself
  is NOT in the repo and NOT installed on this Linux VM. `tools/blender5/
  README.md` says Blender 5.2.3 "lives in the `tools-archive-2026-10-31`
  release on mhvnsnt/western-heart" and must be pulled back, and
  `validate_gltf.py` needs a validator binary (`$GLTF_VALIDATOR` → staged →
  PATH) that is not in the repo. The scripts' bake/export/validate path has
  therefore not been run end-to-end here.
- Finish: pull Blender 5.2.3 back per the README, install it in workspace
  (not in the repo), run `funnel_setup.py` → `bake_and_export.py` →
  `validate_gltf.py` on a real file, and record the run. Until then the
  Blender lane is documented, not executed.

### 21. Offline asset optimizer tool is missing
- Claim: `docs/ROADMAP.md` "Next #7: Offline asset tools".
- Actual: no `tools/optimize.mjs` exists. `tools/blender5/README.md`
  documents a `gltfpack` / glTF-Transform `optimize` step, but no script
  in the repo performs weld/prune/quantize/texture-resize before a model
  is committed. The `tools/` tree has only `tools/blender5/` (5 files).
- Finish: add `tools/optimize.mjs` (glTF-Transform MIT + meshoptimizer CLI,
  per ROADMAP), run it on one GLB, and record before/after size + tri count.

### 22. Top-50 pull-ins: 42 of 50 are documented-only, 3 are purchase-gated
- Claim: `docs/TOP50-PULLINS.md` lists 50 industry pull-ins.
- Actual: status counts from that file: 11 PIPELINE-ADDED, 42 STUDY/
  DOCUMENTED, 3 PURCHASE-GATED (Auto-Rig Pro ~$50, FACEIT ~$78, FLIP Fluids
  ~$79, per `tools/blender5/TOOLCHAIN.md` — prices to verify at checkout,
  nothing bought). "STUDY/DOCUMENTED" means researched and written down,
  not wired into code. Do not describe the top-50 as wired.
- Finish: work the STUDY/DOCUMENTED list in the file's own order, one item
  at a time, changing its status only when code/docs in the repo actually
  use it. Purchase-gated items need Jay's separate purchase decision each.

### 23. `sw.js` cache is still v18 and does not include the new demo
- Claim: `sw.js` precaches the app for offline use, and `docs/HANDOFF.md`
  says "Always bump the `sw.js` version" when files change.
- Actual: `sw.js` still says `physics-playground-v18`. The gesture demo
  (`lab/gesture-vr-demo.html`) and the new docs are not in its ASSETS list,
  so an offline user on the old cache never gets the demo, and a user on
  the new cache still fetches it live-only. (Docs are not precached by
  design; the demo is a lab page, so it belongs in the list.)
- Finish: bump the cache (v18 → v19 for the next release that includes the
  demo), add `lab/gesture-vr-demo.html` to ASSETS, and verify offline load
  after a cache clear. Do not bump the version without the asset change,
  or the bump is cosmetic.

### 24. `docs/ASSET_SOURCES.md` is missing despite the repo's own rule
- Claim: `docs/HANDOFF.md` rules: "model sources go in `docs/ASSET_SOURCES.md`"
  and "Each third-party asset or library goes in `docs/THIRD-PARTY-LICENSES.md`".
- Actual: `docs/THIRD-PARTY-LICENSES.md` exists (1,216 bytes), but
  `docs/ASSET_SOURCES.md` does NOT exist in the docs tree (verified by a
  failed `get_file_contents` at this HEAD). Model sources currently live
  only in `content/models.json` notes.
- Finish: create `docs/ASSET_SOURCES.md` from `content/models.json` notes +
  Western Heart intake records, one row per model, then keep it updated on
  every model landing.

### 25. No `.gitignore` at root
- Claim: none — but every landing plan assumes one exists before watcher/
  model work lands (watcher downloads, local models, and private files must
  not be committed by accident).
- Actual: verified absent at this HEAD (failed `get_file_contents`).
  There is no ignore file to stop a local model, video, cookie, or key
  from being committed by a future snapshot push.
- Finish: add a root `.gitignore` covering local models, downloaded videos,
  private refs, and credentials, BEFORE any further model/video landing.
  This is a safety file, not a content change, and it must not be skipped
  because "everything goes to the repo" — it controls WHAT goes to the repo.

### 26. Quaternius practice models are auto-added to the lab model list
- Claim: Jay rejected Quaternius models as collection characters.
- Actual: `lab/lab.js:170` still pushes `Warrior` and `Rogue` (CC0 Quaternius
  FBX, files verified present in `examples/quaternius/` alongside Cleric,
  Monk, Ranger, Wizard) into the lab's model list for every user. The
  pull-in catalog explicitly says Quaternius practice bodies are "already
  rejected by Jay as collection models; do not reintroduce them as Physique
  Lab characters."
- Finish: Jay decides — either remove the two auto-adds, or keep them
  explicitly labelled "practice bodies only, not collection characters"
  in the UI. Do not silently keep them as if they were approved characters,
  and do not delete the files without that decision (they are CC0 practice
  assets, not the rejected collection models, but the label matters).

## Measurement / test gaps

### 27. Unreal Engine + Aura AI: zero presence in the repo — NOT DONE
- Claim: none in the repo. (This is the platform gap; the full plan is in
  `unreal-aura-wiring-plan.md`, companion to this audit.)
- Actual: repo-scoped reads of the app/lab/core code found ZERO mentions
  of Unreal, Aura, Manny, Quinn, or IK Retargeter. No `.uproject`, no Unreal
  export script, no Aura output, no Unreal physics profile. Aura was signed
  in on 2026-11-02 (see the plan file) and then never used on any project,
  and no Aura work has ever been shown to Jay.
- Finish: see the companion plan. The two unblocking questions are in that
  file and in the report. Until they are answered, every Unreal/Aura step
  in this repo is NOT DONE, and must be labelled as such.
- Note (2026-11-02 ~16:58, parent context): Jay's engine fork
  `mhvnsnt/UnrealEngine` (EpicGames fork, release branch) exists OUTSIDE
  this repo. That does not change this item: this repo still contains no
  Unreal files, and the fork is engine source, not a game `.uproject`.

### 28. Physics profiles are unmeasured defaults, and key labs have no tests
- Claim: profiles drive jiggle/softbody, and CI is green.
- Actual: `content/profiles/*.json` are build-derived defaults, not measured
  values (stated in the full-stack wiring doc and consistent with the
  models' "pre-fix" notes). The visual-tests plan (pendulum/free-decay,
  bounce/impact, stretch/recover, contact, multi-frequency chains, with
  ±20% frequency / ±25% amplitude / ±30% settle tolerances) lives only in
  workspace docs, not in the repo. Unit tests cover capture, face, fight,
  model-restore, moveset, rig, syntax, xpbd — there are NO unit tests for
  jiggle, softbody, fluid, funnel, or autonomic. The e2e smoke registration
  check lists only jiggle, softbody, fluid, ragdoll, face, rig, moveset —
  it does not check morph, fight, funnel, or autonomic registration.
- Finish: run the 5 visual tests on one real character, lock its profile
  only when the same impulse matches in two engines within tolerance,
  add unit tests for the five untested labs, and extend the e2e
  registration check to all 12 labs + the gesture demo.

## Items checked and NOT counted as stubs (to avoid inflating the count)

- Capture bar (`lab/lab-capture.js` + `lab/core/capture.js`): works as
  written; loads after `lab/lab.js`; PNG snapshot + 60 fps MediaRecorder.
- Fight AI batch harness: implemented (`core/fight-ai.js` `batch()`).
- Funnel/rod port: complete in-repo (`lab/lab-funnel.js`, `lab/lab-autonomic.js`,
  `docs/FUNNEL-PORT-MAP.md`), with documented reductions only (environment
  presets visual-only, WGSL spatial hash documented-not-executed, Doppler
  shift not ported, mesh-split-on-tear not ported, message-queue not ported,
  workers on main thread). Those reductions are documented in the port map,
  not hidden stubs, so they are not counted separately here.
- Rapier: vendored (`vendor/rapier/rapier.mjs`, 4.3 MB) and loaded by
  `lab/core/rapier-loader.js` (792 bytes, singleton loader). The funnel
  lab deliberately does NOT route its balls through it (per-lab world
  lifecycle, documented in `docs/BLENDER5-STACK.md` #4) — that is a design
  decision, not a stub.
- Three.js r147 UMD, OrbitControls, FBX/GLTF loaders, meshopt decoder:
  all vendored in `vendor/three/` and referenced by the app.
- Local-model loader: implemented, device-only (IndexedDB), with File
  System Access / input / drag-drop fallbacks in `local-models.js`.
