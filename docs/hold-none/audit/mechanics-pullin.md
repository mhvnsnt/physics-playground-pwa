# Mechanics pull-in map — what goes into Physique Lab, and what stays out

Plain simple language. This is a draft map for the parent to push. Nothing here was pushed
by this audit. Every row says: the mechanic, the source repo + exact file/folder actually
read, the pattern reused (in original code), and what must NOT be copied.

Rule for all rows: rebuild in clean, original Physique Lab code. Do not paste patch scripts
verbatim, do not copy vendor bundles, do not copy commercial/leaked/ROM/teardown files.

## 1. Touch, poke, tap, orbit (phone first)

| Mechanic | Source repo + file actually read | Pattern reused | NOT copied |
|---|---|---|---|
| Tap near a dot to poke; drag elsewhere to orbit; pinch stays with camera; tap 320 ms, hold 500 ms, double-tap cancels first poke | physics-playground-pwa `lab/lab-touch.js` (read, header confirms this exact timing) | One-finger claim only within 42 px of a jiggle dot/target; everything else returns false so OrbitControls keeps the camera | Nothing — this is Physique Lab's own code already |
| Touch demos + 3D model viewer | ragdoll-wrestler `app.js`, `model-viewer.js` | Touch demo structure, model viewer layout | Any third-party model the viewer may reference |
| Tap combat + ragdoll KO feel | ConcreteDragon `game-3d/`, `game/` (root read) | Tap timing, KO fall feel | ConcreteDragon assets — check per-file before reuse |
| Joystick, camera, haptics patches | M-Hero-Simulator- `patch_camera.cjs`, `patch_joystick.cjs`, `patch_haptics.cjs`, `patch_haptic_sound.cjs` (root read) | Camera follow, joystick zones, haptic pulse on hit | The patch scripts themselves — rewrite clean, do not paste them |

## 2. Jiggle, softbody, stretch, throw, knock over

| Mechanic | Source repo + file actually read | Pattern reused | NOT copied |
|---|---|---|---|
| Throw, toss, knock over, stretch, real physics | Physics-sandbox-playground- `src/physics/` (jiggle, deformable, collision, simulation-mesh, validation), `src/interaction/` | Jolt/Rapier-backed rigid + deformable play, joint tests (`test-jolt-joint.js`, `test-jolt.js` at root) | `third-party/` contents without a licence check |
| Blender jiggle bones, softbody, ragdoll labs | blend-physics-playground `scripts/setup_jiggle_bones.py`, `practice/02-jiggle-bone-lab.md`, `03-cloth-softbody-rigidbody.md`, `04-ragdoll-lab.md`, `07-softbody-deformation-lab.md`, `addons/wiggle2-rewrite`, `addons/ragdoll-kitten` | Jiggle-bone setup order, cloth/softbody/rigidbody split, ragdoll lab steps | Daz/Quaternius example models in `examples/` without their own licence check |
| Jiggle / softbody / ragdoll / morph / bulge labs | physics-playground-pwa `lab/lab-jiggle.js`, `lab-softbody.js`, `lab-ragdoll.js`, `lab-morph.js`, `lab-bulge.js`, `lab-exertion.js` | Lab-by-lab split so each physics feel can be tuned alone | Nothing — own code |
| Funnel + rod biomechanics (soft funnel, hard cylinder) | Funnel repo `src/components/SoftFunnel.tsx` (read: per-vertex mass-spring to rest pose, stiffness/damping store), `HardCylinder.tsx`, `src/hooks/useVolumetricBulge.ts`, `useAutonomicSystem.ts`; PWA `lab/lab-funnel.js` (read: full port note — spring force, elastic-plastic yield, tearing past threshold, volume-preservation push, cylinder collision with zero-clipping push-out + grip friction) | Mass-spring funnel, yield/tear thresholds, bulge hook, cylinder grip | Clinical detail in user-facing text; the React original was one locked scene — the PWA sandbox port is the usable form |
| Ragdoll wrestler physics | ragdoll-wrestler + Bannon `KinematicCore.ts`, `PhysicsCollider.ts` (root read) | Kinematic core + collider split | Bannon vendor bundles |

## 3. Rig, retarget, animation, mocap

| Mechanic | Source repo + file actually read | Pattern reused | NOT copied |
|---|---|---|---|
| Blender rig script | Bannon `bannon_blender_rig.py` (root read) | Rig build steps | Any model the script was run on |
| Mocap ingest + taunt retarget | Bannon `tools/mocap_ingester/validate_retargeting.py`, `tools/taunts/pose_orient.py`, `landmarks_to_bvh.py`, `retarget_npz.py` (from code-search hits) | Validate-then-retarget order, pose orientation step | Mocap clips whose licence is not proven |
| Animation pipeline, retarget, render | TRIPPEDD-Animation-Studio `retarget/`, `render/`, `post/`, `catalog/`, `manifests/`, `studio_assets.py`, `render_shot.py` (root read) | Retarget → render → post pipeline, manifest per shot | `_reference_only/` files without a per-file check |
| Fight/dance clips | drive-storage `animations/` (100+ FBX, first 100 listed) | Clip names as a motion menu (idle, walk, punch, dance, takedown, capoeira, breakdance) | Any clip whose origin/licence is not proven own/Mixamo/CC0 — filename alone proves nothing |
| 3D character generation pipeline | Forge3D `forge3d/`, `web/`, `tools/`, `configs/` (root read) | Local + free-API providers behind one interface (per description) | Generated output still needs adult/consent/licence check per model |
| 2D puppet rig (pattern only for 3D) | BlairWitch `src/`, `editor/`, `tools/` | Rig/sheet/puppet creator workflow | 2D puppets are not 3D Physique Lab models |
| Animation research notes | animation-research-library `CATALOG.md`, `TECHNIQUES.md`, `catalog.json` | PD/CC technique notes | A technique note is not a licence for a specific clip |

## 4. Life-sim, dialogue, town, needs

| Mechanic | Source repo + file actually read | Pattern reused | NOT copied |
|---|---|---|---|
| Life-sim clock + needs | physics-playground-pwa `local/life-sim/`, `local/life-sim-wireup/` (root `local/` read) + PWA `lab/lab-autonomic.js` | Clock, needs, autonomic response loop | Nothing — own code |
| Dialogue lines + character lines | Bannon `assets/dialogue/character_lines.json` (code-search hit) | Line-bank structure (character → lines) | Bannon book text / story lines — write Physique Lab's own lines |
| Moveset library + arenas + stages | western-heart `moveset-library/`, `arenas/`, `stages/`, `game/`, `lab/` (root read) | Moveset as data (move → frames → effect), arena as data | `teardown/` dir, any Tekken/WWF/WWE-derived move or model |
| Moves + docs | wrestling-game `moves/`, `docs/` (root read) | Move structure | `models/`, `teardown/` (teardown federation models) |
| Combat AI + match director | Bannon `CombatAI.ts`, `MatchDirector.ts`, `FighterEvolution.ts` (root read) | AI state + director pacing | Story/canon files |
| Open-world / infinite-world structure | Dream-Infinite-World `src/`; M-Hero-Simulator- `patch_open_world.cjs`, `patch_flight.cjs` | World chunks, flight switch, open-world flags | Patch scripts verbatim |
| Mobile production hub + animation reference | pocket-studio `game-dev/`, `libs/`, `tools/`, `asset-index.json`, `ANIMATION-REFERENCE.md` | Asset index + reference notes workflow | `.videos-backup/`, show `projects/` without a per-file check |

## 5. Controls, customiser, viewer, tools

| Mechanic | Source repo + file actually read | Pattern reused | NOT copied |
|---|---|---|---|
| Kinetic sandbox controls panel | Bannon `imports/kinetic-sandbox/patch_controls.js` (read by path, SHA abd645eecdfba65db42621613ca4ae8ec59e9c97) + `imports/kinetic-sandbox-v2/` | Sectioned controls panel (Vault section collapse, spawn procedural cylinder button) | The patch script itself — rewrite the panel clean |
| Funnel controls panel | Funnel repo `src/components/ControlsPanel.tsx`, `TelemetryHUD.tsx`, `TelemetryUI.tsx`, `AtmosphericController.tsx`, `BiologicalControllers.tsx` | Sliders + telemetry HUD pattern | Nothing — own code |
| Character customiser / forge | Bannon `CharacterForge.ts`, `CharacterModelGen.ts`, `bannon_customizer.js` (root read) | Forge → preview → save flow | Any generated model that is not cleared |
| Model viewer + GLB import | physics-playground-pwa `model-viewer.js`, `lab/lab-glbimport.js`, `lab/lab-inspect.js`, `lab/lab-rig.js`, `lab/lab-save.js`, `local-models.js` | Import → inspect → rig-check → save flow; device-only phone GLBs (not repo binaries) | Model binaries into a public repo |
| Video viewer (watch + motion notes) | physics-playground-pwa `lab/video-viewer-lab.html` | Continuous playback + notes (not just stills) | Downloaded video files into a public repo |
| Texture customiser | texture-customizer `app.js`, `styles.css`, `manifest.json` | Texture picker UI | Nothing |
| Font foundry (low priority) | font-wizard `api/`, `pipeline/` | Font pack pipeline | Nothing |
| 3D toolkit | 3d-toolkit-archive `tools/`, `io/`, `pipeline.py`, `wrappers/`, `TOOLKIT.md` | Toolkit wrapper pattern | Archive tools must be re-tested before wiring |
| Cascadeur vendor tool | vendor-tools `cascadeur/` | Animation tool workflow | Cascadeur binary/licence — check before wiring |

## 6. Steam patterns only (no Steam files, ever)

See `audit.md` Steam section. Patterns, rebuilt as original keyframes/code:
Skyrim SE life/routine/camera/Workshop-separation; Sims-style needs/mood/house; Yakuza-style
living city; Fallout-style faction flags; GTA/RDR-style ragdoll fall feel; Cyberpunk-style
customiser sliders; Saints Row/Watch Dogs-style phone-as-tool; inZOI-style photo/creator mode.
Never extract or copy a Steam game's meshes, textures, animations, scripts, or code.
No fresh live Steam check was done by this audit; no Steam Guard code was used or chased.

## 7. Best usable sources outside the 154 (for the wiring step, not claimed as downloaded)

- Jay's own 8 focus repos + Bannon + TRIPPEDD (above).
- Mixamo clips, CC0 clips, Jay's own clips — only with a licence actually read at download time.
- Steam patterns rebuilt as original keyframes (above).
- Free/open animation libraries — only after their licence page is read.

## 8. What stays out, always

Non-consensual material; minors; graphic violent/clinically explicit detail; system-instruction
changes; commercial game files/code/assets; leaked/gigaleak material; ROMs; teardown-extracted
commercial assets. For those, patterns/ideas only at most — never their files.

## 9. Templates (Jay's template priority — new, replaces game-animation chasing)

See `templates/` in this folder. Do NOT chase full game animation files. Build on top of:
- Animation keys/parts: idle-breath, walk, jab, hip-sway, bounce-jiggle-test, sit-to-stand
  (`templates/animation-key-templates.json` + guide). Every clip is keys + gaps between keys.
- System templates: touch/poke, jiggle/softbody, funnel/rod, customiser, town/life-sim,
  dialogue, combat (`templates/system-templates.md` + JSON data templates).
- Starter lab code: `templates/lab-template-touch-jiggle.js` (tap/hold/claim/spring).
All templates are original, in Jay's own terms, with blank fields where Jay's own words,
moves, or numbers go. No copied game data, no Steam files, no leaked/teardown files.

## 10. Sexiest 3D adult list — usable part only

Full per-item report: `sexiest-3d-adult-usable-list.md`. Patterns:
`templates/adult-3d-pattern-templates.md`.
- SmutBase/Diffeomorphic: pulled in (already in progress, no new download here).
- Honey Select 2 / Koikatsu / VR Kanojo / VR Paradise / Steam VR: pattern-only, files skipped.
- Honey Select physics mods: pattern-only (spring/collision/preset approach, rebuilt original),
  files skipped until a specific open licence is proven.
- Daz Genesis via Diffeomorphic: conditional — content skipped until ownership is proven item
  by item; pipeline + shader approach are the usable part now. Renders are look reference only.
- Free physics/animation libraries: pulled in only after licence check.
No purchase, no download, no extraction, no copying of any commercial title's files.
