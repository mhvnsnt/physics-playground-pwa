# Prototypes pull-in — Physique Lab

Plain simple language. Private, adults-only, consensual Physique Lab.
Nothing here was pushed to GitHub by this job — the parent pushes.

## The rule for this whole file

**PROTOTYPE means prototype.** Every file below is labelled PROTOTYPE in its
own header. A prototype is an early try: it shows the idea works in a small
test, but it is NOT finished, NOT phone-tested (unless the row says so),
NOT Blender-tested, NOT Unreal-tested. Never present one as finished.

**Nothing was copied verbatim from Jay's repos in this job.** The wired files
are original rebuilds of the PATTERNS in those repos (the same idea, new code,
in this folder). That matters because some of those repos hold patch scripts,
vendor bundles, or third-party content that must not be pasted wholesale.
Sources below are identified from the earlier repo audit listings in
`../audit/` (root + subfolder listings, 154-repo search) and the mechanics
map in `../audit/mechanics-pullin.md`. Repo code itself was NOT re-downloaded
or cloned in this job — before pushing any of this, the parent should
root-read the named repo file and confirm the pattern match.

## Wired prototypes (original rebuilds, tested in Node here)

| # | Prototype wired here | Source repo + file (pattern only) | Status | What works (tested) | Still prototype (not done) |
|---|---|---|---|---|---|
| P1 | `prototype-spring-jiggle.js` — one spring-damper jiggle point | Funnel repo `src/hooks/useVolumetricBulge.ts` (mass-spring to rest pose) + physics-playground-pwa `lab/lab-jiggle.js` | PROTOTYPE | Poke settles back, decays, stays finite (600 steps, 60 fps) | Full softbody/cloth solver; skinned-mesh driving; phone + Unreal tuning |
| P2 | `prototype-touch-claim.js` — tap/hold/drag + 42 px claim | physics-playground-pwa `lab/lab-touch.js` (via mechanics map: 42 px claim, tap 320 ms, hold 500 ms) | PROTOTYPE | Claim radius edge (42 px in, 43 px out), tap/hold/drag/press classes | Real phone touch screen; multi-touch; haptics |
| P3 | `prototype-mocap-validate.js` — validate BEFORE retarget | Bannon `tools/mocap_ingester/validate_retargeting.py` (validate-then-retarget order) | PROTOTYPE | Good clip passes; NaN, wrong joint count, bad fps all rejected; joint mapping | BVH/FBX reading; real retarget; licence check per clip (still manual) |
| P4 | `prototype-pipeline.js` — retarget -> render -> post runner | TRIPPEDD-Animation-Studio `retarget/`, `render/`, `post/`, `manifests/` (manifest per shot) | PROTOTYPE | Steps run in order; failure stops the pipeline and names its step; manifest records | Real Blender render, ffmpeg encode, GLB export behind each step name |
| P5 | `blender/rigify-jiggle-setup.py` — Rigify + jiggle chain table | blend-physics-playground `scripts/setup_jiggle_bones.py` + `addons/wiggle2-rewrite` listing | PROTOTYPE | `--selftest` passes (chain presence check); `py_compile` passes | Everything in Blender: Rigify generate, Wiggle 2 properties for 5.2, real armature |
| P6 | `blender/mhx-rig-check.py` — MHX bone-name table + check | Diffeomorphic/MHX naming pattern (via blend-physics-playground addons context) | PROTOTYPE | `--selftest` passes: 100% on a full MHX list, under 20% on a 2-bone list | Diffeomorphic install, DAZ import, table confirmed against the real add-on version |
| P7 | `yarn-runner.js` — Yarn-pattern dialogue runner | Yarn Spinner's node/choice/variable/command shapes (general pattern, not a repo file) | PROTOTYPE (gap-filler, not a repo prototype) | Line/choice/set/jump/if-gate test passes; variable remembered | Full Yarn: markup, functions, smart variables, translation line IDs |
| P8 | `smart-objects.js` — find/claim/use/release slots | Unreal Smart Objects pattern (see communities-pullin.md) + town/life-sim needs in physics-playground-pwa `local/life-sim/` | PROTOTYPE (gap-filler) | Nearest free slot, claim blocks others, owner-only release, tag filter | Unreal SmartObjectComponent + StateTree tasks in the Editor |

Run the prototype tests: `node --test prototypes.test.js`
Result on 2026-11-02 on this VM: 5 prototype tests pass, 0 fail.
Full local suite (prototypes + yarn/smart/mediapipe/retarget/GLB/HS2-adapter):
12 pass, 0 fail, 1 skipped (Rapier node:test version — see tools-wiring.md;
the standalone Rapier script passed separately).

## Other prototype candidates — assessed, NOT wired as code here

These are worth pulling in later, but only as clean rebuilds, and only after
the named file is root-read. Do not paste them.

| Repo / prototype | What could help | Why it is not wired code yet |
|---|---|---|
| Physics-sandbox-playground- `src/physics/` (AbstractRigidBody, PhysicsBackendRunner), `src/interaction/`, `src/character/rig+pose+runtime`, `unreal-plugin/PhysicsSandboxBridge` | Throw/toss/knock-over/stretch feel; Jolt/Rapier-backed play; Unreal bridge shape | Needs a per-file read + licence check on `third-party/`; the phone solver here is Rapier (tool 11), not a copy of this code |
| Physics-sandbox-playground- `src/tests/` (`test-jolt-joint.js`, `test-jolt.js`) | Joint tests for the physics feel | Jolt vs Rapier choice not settled for the phone lab; test the feel first, then port the joint cases |
| blend-physics-playground `practice/02-jiggle-bone-lab.md`, `03-cloth-softbody-rigidbody.md`, `04-ragdoll-lab.md`, `07-softbody-deformation-lab.md`, `scripts/build_demo_scene.py`, `scripts/build_scarlett_stage.py`, `scenes/scarlett_playground.blend` | Lab-by-lab split (jiggle vs cloth vs ragdoll, kept separate so each feel can be tuned alone) | Lab notes, not code; the split is already the shape of the PWA labs — rebuild each lab, don't copy the demo scenes or example models |
| blend-physics-playground `addons/blenrig`, `addons/daz-importer`, `addons/vrm-addon`, `addons/ragdoll-kitten` | Rigging + import + ragdoll helpers in Blender | Each add-on needs its own licence + Blender 5.2 check; none was run here |
| Bannon `bannon_blender_rig.py`, `CharacterForge.ts`, `CharacterModelGen.ts`, `bannon_customizer.js` | Rig build steps; forge -> preview -> save customiser flow | Customiser flow is already rebuilt in HS2 maker form (`../hs2-modding/character-maker/`); rig script needs a Blender run + per-file check |
| Bannon `tools/mocap_ingester/landmarks_to_bvh.py`, `retarget_npz.py`, `tools/taunts/pose_orient.py` | Mocap ingest + pose orientation + retarget steps | P3 covers only the validate step; the ingest/retarget steps need real clip files + licence reads first |
| Bannon `imports/kinetic-sandbox/patch_controls.js`, `imports/kinetic-sandbox-v2/` | Sectioned controls panel (collapsible sections, spawn buttons) | It is a PATCH script (edits another project in place). Pull the panel layout as a pattern; never paste the patch |
| Bannon `CombatAI.ts`, `MatchDirector.ts`, `FighterEvolution.ts`, `KinematicCore.ts`, `PhysicsCollider.ts` | Combat AI states + match pacing + collider split | Needs per-file read; story/canon files in the same repo are NOT pulled |
| Bannon `assets/dialogue/character_lines.json` | Line-bank shape (character -> lines) | Shape only — write Physique Lab's own lines, never Bannon's book/story lines |
| M-Hero-Simulator- `patch_camera.cjs`, `patch_joystick.cjs`, `patch_haptics.cjs`, `patch_haptic_sound.cjs`, `patch_open_world.cjs`, `patch_flight.cjs` | Camera follow, joystick zones, haptic pulse, open-world flags | All PATCH scripts. Ideas only (camera/joystick/haptics/open-world), rewritten clean — P2 already carries the touch half |
| ragdoll-wrestler `app.js`, `model-viewer.js` | Touch demos + 3D model viewer layout | Same family as the PWA viewer; viewer flow already exists — reuse the layout, not any third-party model it referenced |
| TRIPPEDD-Production-studios- `production/`, `tools/`, `ai-body-replace/`, `docs/BUILD-MAP-FREE-VERSIONS.md` | Production pipeline + free-version build map | Show character files are NOT cleared; pipeline patterns only until a file is individually cleared |
| pocket-studio `game-dev/`, `libs/`, `tools/`, `asset-index.json`, `ANIMATION-REFERENCE.md` | Mobile production hub + asset index + animation reference workflow | Asset index idea is good for the phone lab; `.videos-backup/` and show `projects/` are NOT pulled without per-file checks |
| Forge3D `forge3d/`, `web/`, `tools/`, `configs/` | Local + free-API character generation behind one interface | Generated output still needs a per-model adult/consent/licence check before it enters Physique Lab — generation is not clearance |
| BioMechania `src/`, `base-game/`, `godot/`, `server/`, `roster/`, `tools/`, `scripts/` | Biomechanics game structure (roster, systems, server shape) | Check `third_party/` per-file before copying anything from it; structure pattern only |
| 3d-toolkit-archive `tools/`, `io/`, `pipeline.py`, `wrappers/`, `TOOLKIT.md` | Toolkit wrapper pattern (one interface, many tools) | Archive tools must be re-tested before wiring — none was run here |
| western-heart `moveset-library/`, `arenas/`, `stages/`, `game/`, `lab/`; wrestling-game `moves/`, `docs/` | Moveset as data (move -> frames -> effect); arena as data | `teardown/` dirs and any Tekken/WWF/WWE-derived move or model are NEVER pulled |
| texture-customizer `app.js`, `styles.css`, `manifest.json` | Texture picker UI shape | Low priority; UI pattern only |
| BlairWitch `src/`, `editor/`, `tools/` | 2D puppet rig/sheet creator workflow | Pattern only for 3D — 2D puppets are not Physique Lab models |
| animation-research-library, animation-techniques-archive | Public-domain / Creative Commons technique notes | Notes only — a technique note is not a licence for a specific clip |

## Skipped — never pulled, with reason

| Repo group | Reason |
|---|---|
| All `cn-gigaleak-*` repos (36 in the audit) | Leaked production material — patterns only at most, never files |
| All `teardown-*` repos (11 in the audit) | Teardown-extracted commercial material — never files |
| `chimera-rom-*` (ROMs) and any emulator ROM repo | ROMs — never |
| Any repo holding commercial game files/code/assets or repack builds | Owning a game does not transfer its files; personal use does not make copying them into another project lawful, and rebranding does not change that |
| `AshLane-prototype` (retired) | Retired; active work moved to AshLanev2 per its description — reference only |
| Private/personal repos (agent memory, identity maps, backups) | Not game material; do not wire agent or personal files into the game |
| Drive-storage / google-drive-repo animation clips by filename alone | A filename proves nothing about licence — clip names are a menu idea only until the licence is read at download |
| blend-physics-playground `examples/` (Daz/Quaternius content) | Example models need their own licence check; scripts only, models not pulled |

## What "wired 100% of the usable part" means here, honestly

The usable part that could be wired WITHOUT Blender, WITHOUT Unreal Editor,
and WITHOUT a phone in this job is wired and tested: the spring, touch,
validation, pipeline, dialogue, smart-slot, pose-map, retarget-map, GLB
inspect/shrink, and HS2-adapter code in this folder, with passing tests.
The usable part that NEEDS Blender, Unreal, or a phone is NOT wired yet —
it is listed as a gap in tools-wiring.md with the exact next step. Claiming
more than that would be faking it.
