# Physics / Sandbox / Kinetic Pull-In Catalog — for Physique Lab

Date: 2026-11-02. Inventory and integration prep only.
Nothing in this catalog is claimed as wired, tested, or landed in a repo.
No model files, videos, cookies, or keys were copied anywhere public.
No push was made from this catalog — the main agent does the repo landing
step with its own approvals.

## The name mystery, solved from files actually read

- There is NO public mhvnsnt repo literally named "kinetic sandbox",
  "rod", "funnel", or "sultuff" (checked: all 48 public repos, 2026-11-02).
  "Sultuff" is treated here as a voice-transcription artifact for "stuff" —
  it does not appear as a repo, file, or term in any repo read below.
- "Rod and funnel" is NOT a separate mhvnsnt repo. It is already inside
  Physique Lab, as a port. Proof, read directly:
  - `physics-playground-pwa/lab/lab-funnel.js`, header: "Full port of
    Funnel-and-rod-fully-interactive-physics-biomechanics-simulator- as a
    SANDBOX (the React original was one locked scene)".
  - That file ports `SoftFunnel.tsx` (per-vertex mass-spring to rest pose,
    elastic-plastic yield, tearing past tearingThreshold, volume
    preservation, cylinder collision), `HardCylinder.tsx` (the draggable
    ROD: gravity fall + floor bounce -0.4, friction 0.8 when released),
    `DeformableEnvironment.tsx` (SDF floor indentation), and the
    `physicsStore.ts` parameter set, with defaults listed in the file
    (stiffness 0.15, damping 0.85, plasticityLimit 0.5,
    volumePreservation 0.7, surfaceGrip 0.8, hyperElasticity 0.5,
    structuralShield 0.5, tearingThreshold 1.25, cylinderRadius 0.35,
    funnelBaseRadius 0.5, fluidMode off, gravity -9.8).
  - `physics-playground-pwa/lab/lab.js` registers the lab order:
    `['inspect', 'jiggle', 'softbody', 'fluid', 'ragdoll', 'face',
    'morph', 'rig', 'moveset', 'fight', 'funnel', 'autonomic']`, with
    title "Funnel Sandbox" for `funnel`.
- "Kinetic sandbox" as a separate thing also appears in the headers of
  Physique Lab's other labs, which say they are ports of a repo called
  `physics-sandbox-playground`:
  - `physics-playground-pwa/lab/lab-softbody.js`: "Port of the XPBD
    deformable-mesh engine of physics-sandbox-playground (distance /
    bending / volume constraints) and the mass-spring soft-body of the
    funnel-and-rod sim".
  - `physics-playground-pwa/lab/lab-ragdoll.js`: "Port of the
    active-ragdoll + character-rig systems of physics-sandbox-playground
    (PhysicsRigGenerator capsule ragdolls, RigAnalyzer semantic bone
    discovery, PhysicsAnimationBridge bone arbitration)".
  - `physics-playground-pwa/lab/lab-fluid.js`: "Port of the fluid /
    viscous-material systems of physics-sandbox-playground
    (WaterDropletSystem, viscous projectiles, surface wetness + splats)".
  - That source repo was NOT found as an mhvnsnt public repo in the
    48-repo list, and its owner/URL is not stated in those headers.
    Do NOT invent an owner for it. The ports already in Physique Lab
    are the usable form of it for this project.

## Term search — exactly where each word appears, or that it does not

Searches were run on the files actually cloned/read. Vendor bundles
(three.min.js, matter.min.js) are excluded from the claims below.

### ragdoll-wrestler (cloned in full, shallow, 20 MB, read)
- `rod`: DOES NOT APPEAR (outside vendor bundles).
- `funnel`: DOES NOT APPEAR.
- `kinetic`: DOES NOT APPEAR.
- `sandbox`: only in the sense that the repo IS a playground PWA;
  no file or system is named "sandbox".
- `ragdoll`: YES — `app.js` `buildRagdoll()` (line 141, Matter.js
  ragdoll scene: bodies joined by constraints, tap spawns a ball,
  hold grabs + flings, drag pulls limbs), and
  `content/drills/04-ragdoll-lab.md` (Blender Ragdoll Kitten drill).
- `jiggle`: YES — `app.js` scene id `tower`, name "Jiggle Tower"
  (line 254, `buildTower()` line 170), and
  `content/drills/02-jiggle-bone-lab.md` (Wiggle 2 spring drill).
- `softbody`: YES, as a drill only — `content/drills/03-cloth-softbody-
  rigidbody.md` and `content/drills/07-softbody-deformation-lab.md`
  (Blender cloth/soft-body/corrective-smooth practice, not PWA code).
- `fluid`: DOES NOT APPEAR as a system (no fluid lab in this repo).
- `touch` / `orbit`: YES, and this is the repo's best reusable piece —
  `app.js` lines 308-452: Hammer.js gestures on the Matter canvas
  (tap, double-tap shockwave in a 320 ms window, press-hold grab,
  pan drag, pinch zoom, 2-finger pan camera, horizontal swipe next
  scene), and `model-viewer.js`: Three.js OrbitControls r147 UMD,
  1-finger rotate, 2-finger dolly + pan, with Hammer.js explicitly
  NOT attached there. This is the closest existing match to the
  Prisma-like tap/rotate/pinch interaction Physique Lab wants.

### M-Hero-Simulator (cloned in full, shallow, 58 MB, 240 files, read)
- Public repo name is actually `M-Hero-Simulator-` (trailing dash);
  cloning `M-Hero-Simulator` (no dash) failed with an auth prompt,
  which is a name error, not a private repo.
- `rod`: DOES NOT APPEAR. `funnel`: DOES NOT APPEAR.
  `kinetic`: DOES NOT APPEAR. `sandbox`: DOES NOT APPEAR as a system
  name (the repo is described as "open world sandbox" in the public
  list, but no sandbox system file exists under that name).
- `jiggle`: DOES NOT APPEAR. `softbody`: DOES NOT APPEAR.
  `fluid`: DOES NOT APPEAR.
- `ragdoll`: YES, but small — `src/physics/FighterStyle.ts` line 9
  comment ("overwrites the generic ragdoll"), and `src/game.ts`
  line 888: "Active Ragdoll: Spring system instead of rigid joints",
  `applyActiveRagdoll()` at line 889, ragdolling unlock at line 1631,
  applied at line 1988, and a procedural-ragdoll fallback at line 2584.
  `src/game.ts` is 3,030 lines and is the real engine file.
- `physics` (the actual system, small helpers, each 13-32 lines):
  - `src/physics/BalancePolish.ts` — center-of-mass drift check,
    stagger-step recovery impulse on the pelvis body.
  - `src/physics/FootPlantIK.ts` — grip-limit foot-slide damping.
  - `src/physics/GrappleMatrix.ts` — Rapier spherical impulse joint
    for a slam, removed after 600 ms.
  - `src/physics/JointMotors.ts` — torque coupling, stamina sag.
  - `src/physics/PoseTuneEngine.ts` — per-bone slider offsets,
    applied at peak strike phase (the apply function itself is
    mostly a comment; the Gaussian weight is computed, not applied
    to a rig in the code shown).
- `touch` / `orbit`: YES — `src/App.tsx` lines 10-54:
  `MobileGamepadOverlay` with nipplejs (package.json: `nipplejs`
  ^1.0.4) left joystick for move, right joystick for camera orbit,
  plus touch-button combat pads; `src/game.ts` uses Rapier 3D
  (`@dimforge/rapier3d-compat` ^0.19.3 in package.json) and
  `three-mesh-bvh` for collision.
- Other reusable-adjacent systems: `src/facs.ts` (face system),
  `src/customization/` (morphs, facepaint, accessories, sockets —
  `src/game.ts` `CharacterRigCustomizer.attachCustomizationPiece`
  attaches a GLB part to a named bone socket), `public/models/`
  (RobotExpressive.glb + accessories/footwear/gloves/hair/hoods/
  masks/wristbands — DO NOT copy these into Physique Lab without
  checking each file's licence; they were not licence-checked here).
- Prototype-only / messy, do NOT copy blindly: the repo root has
  ~50 `patch_*.cjs` / `fix_*.cjs` one-off patch scripts
  (patch_game_*.cjs, patch_rapier.cjs, patch_open_world.cjs,
  patch_nipple.cjs, fix_bvh.cjs, fix_haptics*.cjs, etc.). These read
  as generated repair scripts, not a clean module. Any pull-in from
  this repo must take the named `src/` files only, not the patch
  scripts, and must be re-tested against Physique Lab's own Rapier
  loader (note: Physique Lab's funnel lab already rejected wiring
  rigid balls through its shared Rapier loader because Rapier bodies
  need a world owned by the lab lifecycle).

### ConcreteDragon (PARTIAL read only — do not claim a full read)
- Clone did NOT finish: GitHub repo size is 287,794 KB; local clone
  reached only ~75 MB before it was stopped for this catalog. All
  claims below are from the README + top-level listing via GitHub
  reads, NOT from a full code read.
- What it is: a Godot 4 mobile street brawler ("Tap. Beat them down.
  Next enemy walks in. Every KO different."), live service with
  seasons/battle pass, by Orion Enterprises LLC. Top level:
  `game/` (Godot project), `game-3d/`, `assets/`, `docs/`,
  `jam/`, `tools/`, README, ART_DIRECTION.md, LICENSE.md.
  The Godot project lives in `game/` per its README.
- `ragdoll`: only as a concept — "ragdoll KOs" in the public
  description. No ragdoll code file was verified in this partial
  read, so no file path is claimed for it.
- `rod`, `funnel`, `kinetic`, `sandbox`, `jiggle`, `softbody`,
  `fluid`: NOT verified in this partial read. Do not claim them.
- Reusable for Physique Lab: CONCEPT ONLY, not code — tap combat
  pacing, KO variation, mobile-first tap controls, and the
  no-store-first publishing notes (`docs/PUBLISHING.md`,
  `docs/monetization/monetization-plan.md`). The Godot project
  itself does not drop into a Three.js PWA, and its game assets
  are Orion Enterprises' — do not copy them.
- Status: prototype/game, incomplete inventory. Re-clone fully
  before any code pull-in from this repo is claimed.

### western-heart (API/MCP read only, NOT cloned in full)
- Top level includes `lab/` (README.md, docs/, game/, skeleton/,
  source_assets/, tests/, tools/), `moveset-library/`,
  `anims/`, `arenas/`, `assets/`, `customization/`, `game/`,
  `prototype/`, `roster/`, `stages/`, `tools/`, plus very large
  docs (CANON.md, WORKLOG.md).
- `lab/README.md` (read in full): a Godot 4 Tekken-3 teardown slice,
  NOT a PWA physics library. Milestone 1: `lab/skeleton/
  canonical_skeleton.json` (WH-Canonical-22, Mixamo-compatible),
  `lab/skeleton/retarget_maps.json` (Tekken 3 rigid / Mixamo 49 /
  13-bone Rigify-style pantera rig → canonical),
  `lab/tools/t3_to_gltf.py` (KMD → rigid-skinned GLB, 11 combat
  clips), `lab/tools/rig_check.py` + `lab/tests/test_rig_check.py`
  (bones/weights/mesh/animation agreement check, catches cm-scale
  Mixamo idle stretch ×21). Honest gaps stated in that README:
  only King has a decoded stance pose, ~43% of KMD faces reference
  undecoded seam vertices, clips are authored not decoded, textures
  not applied.
- Milestone 2: `lab/tools/export_moves.py` + `lab/game/scripts/
  move_table.gd` (`MoveTable`, 60 fps frame data from T3 rows).
  Milestone 3: playable 1v1 Godot slice (Pantera vs King).
- Reusable for Physique Lab: the CANONICAL SKELETON + RETARGET MAP
  concept and the rig-check idea (bones/weights/feet-on-floor),
  and the move-table frame-data math — as a SPEC to re-implement
  in the PWA's universal-skeleton map, not as Godot code to copy.
  Western Heart's own models/moves already feed Physique Lab via
  `content/models.json` + `content/profiles/` + movesets; that
  channel is separate from this pull-in and is not re-claimed here.
- `rod`, `funnel`, `kinetic`: NOT verified as systems in
  western-heart's lab track in this read. Do not claim them.

### NightSkyEngine / Lyra / SchwarzerblitzEngine (API top-level + README only, NOT cloned)
- NightSkyEngine: Unreal Engine 5.7 fighting-game framework
  (2D/2.5D), GGPO netcode plugin, CommonLoadingScreen. Top level:
  `Source/`, `Content/`, `Config/`, `Plugins/`, `NightSkyEngine.
  uproject`. Reusable: Unreal fighting-framework patterns + GGPO
  reference ONLY — it is a full UE project, not a PWA lab, and
  needs UE 5.7 on a high-end machine.
- Lyra: Epic's UE5 starter game (Manny/Quinn mannequins, Expanse /
  Convolution modes). Reusable: the Manny/Quinn skeleton is
  ALREADY Physique Lab's canonical Unreal retarget target — no
  code pull-in needed, just the retarget reference.
- SchwarzerblitzEngine: 2016-2020 3D fighting engine, BSD-3 code,
  custom Irrlicht + SFML 2.3.2, Windows-only, DirectX .x skeletal
  meshes only, >5000 triangles may not hold 60 fps on old systems,
  README itself calls the code "ugly" and unrefactored. Assets
  (characters/stages/music) are NOT redistributable per its own
  licence notes. Verdict: STUDY ONLY. Do not wire this engine into
  Physique Lab or Unreal work.

### physics-playground-pwa (Physique Lab v18, MCP read — already the target)
- Already contains, so NOTHING needs pulling in for these:
  funnel lab (`lab/lab-funnel.js`, rod + soft funnel + fluid pool
  inside the funnel), softbody lab (`lab/lab-softbody.js`, XPBD /
  verlet blob, stiffness 12 / damping 0.12 / pressure 0.8),
  ragdoll lab (`lab/lab-ragdoll.js`, semantic-bone verlet ragdoll),
  fluid lab (`lab/lab-fluid.js`, 400-particle water/slime),
  jiggle lab (Verlet rope, categories breast/butt/thigh/belly/hair/
  tail/skirt), fight lab, moveset lab, face lab, morph lab, rig lab.
- What is NOT yet in Physique Lab from the repos above:
  ragdoll-wrestler's Hammer.js touch-gesture layer, M-Hero's
  nipplejs twin-joystick + camera-orbit overlay, M-Hero's
  BalancePolish / FootPlantIK / GrappleMatrix / JointMotors
  helper concepts, western-heart's canonical-skeleton retarget
  map concept, and ConcreteDragon's tap-KO pacing concept.

### blend-physics-playground (MCP read)
- README + verified file: `scripts/setup_jiggle_bones.py` — run in
  Blender, Pose Mode, selected bone chain root→tip; enables
  Wiggle 2 on scene + armature, ramps stiffness 800 → 60 and
  damping 3.0 → 0.4 root→tip, base bone locked stiff. This is the
  Blender-side jiggle recipe Physique Lab's PWA jiggle lab mirrors.
- Also in the repo per its README (not re-read file-by-file here):
  `addons/wiggle_2_ultimate.py` (Wiggle 2 addon),
  `scripts/build_demo_scene.py` (5-bone chain demo .blend),
  `tools/bone-physics/` (Gravity Collider addon, GPL-3.0),
  `practice/` drills, `terabox/` notes. These are Blender-side
  only — they do not go into the PWA as code.

## What is reusable, what is prototype-only

REUSABLE (adapt, don't copy verbatim):
1. ragdoll-wrestler touch layer — Hammer.js tap / double-tap /
   press-hold grab / drag / pinch / 2-finger pan / swipe, and
   OrbitControls 1-finger rotate / 2-finger dolly-pan. Closest
   existing match to the phone interaction Physique Lab wants.
2. Physique Lab's own funnel/rod system — already landed; extend
   it (extra rods, soft spheres, rigid balls, gravity slider are
   already in-lab per the funnel header), don't re-port it.
3. M-Hero active-ragdoll spring idea + Rapier helpers
   (BalancePolish, FootPlantIK, GrappleMatrix, JointMotors) —
   as small, re-tested PWA modules, NOT as the whole game.ts.
4. Western Heart canonical-skeleton + retarget-map concept —
   as an addition to Physique Lab's universal-skeleton map.
5. blend-physics-playground Wiggle 2 recipe — Blender-side only,
   already the documented recipe; keep as the Blender reference.

PROTOTYPE-ONLY / DO NOT WIRE AS-IS:
- M-Hero's ~50 root `patch_*.cjs` / `fix_*.cjs` scripts.
- M-Hero's `PoseTuneEngine.applyToRig` (weight computed, rig
  application not shown) and any untested `src/game.ts` block.
- ConcreteDragon's Godot project + Orion assets (partial read,
  game-owned assets, wrong engine for the PWA).
- SchwarzerblitzEngine whole (Windows-only, .x only, unrefactored,
  non-redistributable assets).
- NightSkyEngine / Lyra whole projects (full UE projects, not labs).
- Quaternius FBX practice bodies in ragdoll-wrestler
  (`examples/quaternius/*.fbx`) — CC0 practice bodies only, and
  already rejected by Jay as collection models; do not reintroduce
  them as Physique Lab characters.
- Any TeraBox-referenced file in ragdoll-wrestler
  (`content/models.json` entries with source "terabox", e.g.
  AssistedCutter / BrainBuster wrestling-move FBX) — referenced,
  not bundled, not verified here.

## Wiring order (UI-first, smallest reusable system first)

1. Phone touch layer first (user sees it first): adapt
   ragdoll-wrestler's Hammer gesture set + OrbitControls touch
   mapping into Physique Lab's lab pointer routing
   (`lab/lab.js` capture-phase claim model). One lab at a time,
   jiggle lab first, with a measured test (tap = spawn/poke,
   hold = grab, pinch = zoom, swipe = next lab/scene).
2. Funnel/rod extension second (already in-lab): expose the
   existing funnel lab's spawn/gravity/aperture controls in the
   phone UI; do not re-port the React original.
3. Ragdoll helpers third: port BalancePolish + FootPlantIK as
   small PWA modules into the existing ragdoll lab; test on a
   real model, not the procedural fallback.
4. Retarget map fourth: add western-heart's canonical-skeleton
   mapping as data (not Godot code) to the universal-skeleton map.
5. Blender lane fifth: keep blend-physics-playground's Wiggle 2
   recipe + Gravity Collider as the documented Blender steps;
   no PWA code changes for this step.
6. Unreal lane last: NightSkyEngine / Lyra only as retarget +
   framework references; no engine code is pulled in at this stage.
7. ConcreteDragon: NO wiring step until a full clone + licence
   check is done. Concept notes only.

## Landing list — exactly what goes to mhvnsnt/physics-playground-pwa

The main agent does this landing with its own approvals.
This catalog does NOT push anything itself.

LAND — exactly 1 new file:
1. `docs/physics-sandbox-kinetic-pullin.md` — a copy of this
   catalog, with the local `/tmp/pullin` clone paths removed
   (they do not exist in the repo) and no model files, videos,
   cookies, or keys included. Docs only.

DO NOT LAND (explicitly excluded):
- Any file from `/tmp/pullin/` clones (ragdoll-wrestler,
  M-Hero-Simulator, ConcreteDragon partial) — these are
  inventory sources, not Physique Lab code.
- Any `.fbx` / `.glb` / `.blend` model or asset file from any
  of those repos, including `ragdoll-wrestler/examples/
  quaternius/*.fbx`, `M-Hero-Simulator/public/models/*`, and
  any ConcreteDragon `assets/` file.
- Any `patch_*.cjs` / `fix_*.cjs` script from M-Hero-Simulator.
- Any Godot project file from western-heart `lab/game/` or
  ConcreteDragon `game/`, and any Unreal project file from
  NightSkyEngine / Lyra / SchwarzerblitzEngine.
- Any TeraBox-referenced file, any private reference photo,
  and any credential, cookie, or key material.
- No code file is landed verbatim from another repo in this
  step. The reusable systems in "Wiring order" above are
  ADAPTATIONS to be written and tested as new Physique Lab
  code in a later step, each as its own file + approval —
  they are NOT part of this landing list.

ALREADY IN THE REPO (no landing needed):
- `lab/lab.js` (lab order incl. funnel), `lab/lab-funnel.js`
  (rod + soft funnel), `lab/lab-softbody.js`, `lab/lab-ragdoll.js`,
  `lab/lab-fluid.js`, and the existing jiggle/fight/moveset/face
  labs. Landing this catalog must not duplicate or overwrite them.
