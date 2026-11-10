# Megami — Western Heart update + real clips in the playable Models viewer (2026-11-10)

Owner asks this lane answers (main chat, 2026-11-10): "pick up the new work", "make sure ur landing
ur work in the repo", "wiring it all up — stop holding stuff hostage", and "update Megami from
Western Heart and physics playground repo work".

## Who/what "Megami" is (resolved from repo evidence, not guessed)

Megami is a **character**: the Western Heart fighter Megami (source model: the SmutBase "Parvati"
commission), registered here as Models entry #7 (`content/models.json`, profile `megami`,
moves `content/movesets/megami.json`). Western Heart evidence:

- `western-heart/game/js/assets.js:489` — `megami: '../roster/parvati/attires/attire1/model-rigged.glb'`
  is the file WH's game loads today.
- WH PR #1694 (merged 2026-11-09, `de2aff44`) landed that file as the owner-accepted Parvati v4
  base-fix + black gauntlets (42,298,953 B, sha256 `907d0079…d29b5`), record
  `docs/handoffs/PARVATI-V4-ATTIRE1-LANDING-2026-11-09.md`.
- Other Megami lanes in WH are NOT taken here, deliberately: the Angel variant body v4/v5
  (`customization/profiles/megami-angel.json`, 59 MB on draft release `megami-pilot2-20261108`;
  v5 still awaiting the owner's dial), the GNM face (owner "face hold", PR #1701/#1702 do-not-merge),
  the lash v7 merged build (release `megami-lashfix-v7-20261110`, "preservation only"), the default
  attire2 Roses & Bows composition (`customization/profiles/megami.json`, single-GLB export still
  pending in WH). Those need an owner ruling on which variant the Physique Lab Megami should be.

## What was broken (measured on the shipped bytes)

1. **Runtime gate**: the Models viewer showed Megami as a named gap ("no real full-body animation
   yet") — 0 clips in the served file. Runtime census through the game's own loader + AnimStack
   gate: `docs/megami-wh-update-proof-2026-11-10/runtime-census-before-2026-11-10.json`.
2. **The mesh itself was destroyed** since PR #104 (`dcf0ea7`, "Megami drivable rebuild"). That
   build ran gltf-transform meshopt (KHR_mesh_quantization) and then an "inverse-bind repair" that
   recomputed every IBM from node worlds, forcing K = JointWorld × IBM = I. With quantized skinned
   meshes the per-mesh dequantisation frame lives in K, so every mesh collapsed into its normalised
   [-1,1] box (positions ±32767 int16, identity node, IBM Hips T (0,-0.95,0) S 1 on all 24 skins).
   PR #160's Pages-fit reduction (`e1ea9eb`) carried the same geometry. It stayed unseen because the
   no-statue gate hid her. Before/after stills, same harness camera:
   `docs/megami-wh-update-proof-2026-11-10/before-after-bind-harness.png` (left = served e1ea9eb,
   right = this build); PR #104 bytes alone: `harness-pr104-dcf0ea7-bind.png`; the 2026-11-02 v18
   file renders whole (`harness-v18-nov2-bind-reference.png`), so the regression is PR #104.
   The PR #104 geometry is not recoverable from its own bytes (the quantisation frames were
   overwritten) and its upstream sources (`_smutbase6-fix-20261102/...`) are not on this box.

## The fix (one cohesive piece)

`examples/megami/Megami.glb` is now WH's in-game Megami with real retargeted clips:

| step | tool | result |
|---|---|---|
| source | WH `roster/parvati/attires/attire1/model-rigged.glb` @ WH main `fb21d043` | 42,298,953 B, sha256 907d0079…, 10 meshes, 469-joint Diffeomorphic/MHX rig, 474 morphs, 41 textures (all 1024 px) |
| decode | `tools/glb_meshopt_decode.mjs` (gltf-transform 4.5.1 + meshoptimizer) | plain floats for Blender (its importer has no meshopt lib here) |
| retarget | Blender 5.2.0 LTS `tools/retarget_ual_generic.py` + **new** `tools/retarget_configs/megami_wh_attire1.json` | MegamiIdle (61 keys) + MegamiWalk (33 keys) from Quaternius UAL `Idle_Loop`/`Walk_Loop` (CC0, `content/animations/ual_standard.glb`) — every key is donor data, nothing hand-posed |
| reduce | gltf-transform dedup → prune → webp → meshopt | 18,599,820 B (< 25 MiB Pages cap), sha256 `bd406970…34fd9` |

Config specifics (all measured, see the `_doc` field in the config): the MHX rig keeps Mixamo-named
FK bones, but the weighted `*.twk` deform bones hang off bend/twist helpers, and `shin.bend.*` /
`forearm.bend.*` are children of the UPPER limb bone — they are keyed explicitly from DEF-shin /
DEF-forearm or knees and elbows never bend in the skin. `Hips` (rest dir 165.5° from DEF-hips) and
the feet/toes use delta mode: with swing mode the toe joint rose +4.0 cm off the floor in idle.

Preserved vs source (measured): triangles 516,068 = 516,068, per-material triangle counts identical
(two identical-parameter material pairs merged by dedup), 474 morph names identical — all 56 morphs
used by `docs/face-tongue/mappings/megami.json` are present. Skins 7 = 7 (quantisation frames
carried in IBMs, K constant per skin, checked by the test). Images 41 → 30: dedup merged byte-identical
images only (incl. two 2×2 placeholders); no texture was resized (all source textures are already ≤1024 px).

Grounding, deform foot/toe joints vs bind (toe 0.017 m, ankle 0.124 m): idle toe 0.011–0.012,
ankle 0.117–0.118; walk lowest toe 0.016–0.051 per frame (heel-strike/toe-off), ankle 0.122–0.167.

## Wired into the playable build

Same registry path, so the real player route picks it up with no new code: index.html → "Go to the
app" → Models tab → Megami row → viewer plays MegamiIdle; the clip menu offers MegamiWalk.
Registry notes updated in `content/models.json` + `content/models-data.js`; `sw.js` cache v70 → v71.

## Tests

- `tests/megami-model.test.mjs` (node --test, decodes the shipped bytes with the game's own vendored
  meshopt decoder): Pages cap; 474 morphs; K = JW×IBM constant per skin; bind-pose body spans floor →
  above head (fails on both the e1ea9eb and dcf0ea7 files — negative controls run); both clips move
  arms/thighs and the MHX shin.bend helpers; clips evaluated with THREE.AnimationMixer keep feet
  within 1.5 cm of bind height (fails on the swing-foot first bake — negative control run).
- Runtime: `tools/runtime-census/census.mjs` (every registry model through GLTFLoader + meshopt +
  ModelPrep.realClips + AnimStack.build — the viewer's exact gate), `viewer-ui-proof.mjs` (real
  player path screenshots), `bind-harness.mjs` (same-camera before/after stills).
- Pre-existing failures NOT from this lane (unchanged): `tests/biology-wiring.test.mjs` hard-codes
  "cache v67"; `tests/gameplay.test.cjs`, `tests/roster/roster-patterns.test.mjs`,
  `tests/toolchain/studio-v1.test.mjs` import paths that do not exist; 5 invalid JSON docs
  (`docs/pond-fix/*_before.json`, `docs/qhala-complete/inventory_*.json`, a video469 csv.json).

## Proof (`docs/megami-wh-update-proof-2026-11-10/`, SHA256SUMS inside)

Headless Chromium (SwiftShader) driving the real app at 390×844: `viewer-megami-idle-a/b.png`,
`viewer-megami-walk-a/b.png`. Harness: `harness-bind-idle-walk-sheet.png` (bind / idle front /
idle side / walk side ×2). These are runtime frames, not Blender renders. A phone/desktop check of
the deployed preview is still owed.

## Honest labels / what this does NOT do

- STAND-IN MOTION: UAL Idle/Walk is a generic CC0 mannequin gait — not a feminine gait, no hip sway
  authored from a female mocap source. The owner's feminine-gait / hip-sway order needs a real
  female walk source (e.g. the repo's held mocap or a licensed female walk) through the same tool.
- Lost vs PR #104: its extra Eye_L/Eye_R joints (this rig has its own `eye.L`/`eye.R` + full Daz
  face bones incl. `lowerJaw`), and its "HD body" — which never rendered. Morph names are identical.
- Hair is WH attire1's own hair (bun), not the Flora hair of WH's attire2 profile.
- No jiggle/soft-tissue/self-collision change in this lane.

## Other runtime-census findings (named, not fixed here)

Characters still at the named-gap state (0 real arm-moving clips) in the census: Daldri, Rahkasa,
Conduit, Kasumi, Vielra, Mae Okyra, Da'ree, Wolf werewolf (arms flat). Boned props with no clip
(HTST, Fusta, AnalHook, Milking machine) are hidden by the same gate instead of shown static. The
census doc `docs/models-ship-census-2026-11-09.md` animation column is stale: Scarlett, Madelyn,
Menajerii, Chatur, Jessy, Spooki, Essi, Poppy, Qhala, O'rn, MrSmith, KirillVolkov, Baigo, Lestya,
BioFemale, Succubus, Chun-li all pass the gate with real Idle/Walk on main now.

Batch-3 blocker: the 7 "nonstandard" blends (`BLENDER17-01v0502` header,
`docs/models-ship-intake-2026-11-10.md`) carry the Blender 5.x file-header format (version 502 =
Blender 5.2) — they were tried only in 4.2/3.6. Blender 5.2.0 LTS is on this box at
`/workspace/dcc/blender-5.2.0-linux-x64/` (hypothesis, not yet tested on those files).

## Branch preview (Cloudflare Pages, not production)

- Deployed 2026-11-10 ~06:58 CST from commit 8ae036af with `wrangler pages deploy --branch megami-wh-update-20261110` (production `main` was not touched).
- Alias: https://megami-wh-update-20261110.physics-playground-pwa.pages.dev (immutable: https://c44465f1.physics-playground-pwa.pages.dev)
- Read back: the served `examples/megami/Megami.glb` sha256 is `bd406970…2d34fd9` (matches the repo), and `sw.js` reports cache v71.
- Runtime proof against the live preview (`tools/runtime-census/viewer-ui-proof.mjs`, headless Chromium): the header reads "Megami — 30 meshes, 2 clips", the clips are [MegamiIdle, MegamiWalk], there were 0 console errors, and the frames are `preview-megami-idle-a.png` and `preview-megami-walk-b.png`.
- Desktop check: open the alias, tap "Go to the app (no menu)", go to the Models tab, tap Megami, then set the clip menu to MegamiWalk. On first load, hard-refresh so the v71 service worker takes over.

## Superseded as the default (2026-11-10 ~08:30 CST)

This build is kept, unchanged, as the registry variant **"Megami (Parvati attire and face)"** (owner t71). The entry named "Megami" is now the default look; see docs/megami-default-look-2026-11-10.md.
