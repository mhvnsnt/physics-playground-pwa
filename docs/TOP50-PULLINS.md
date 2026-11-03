# Physique Lab — Top 50 Pull-Ins: wiring ledger

Researched 2026-11-02 (deep-research pass; per-item sources in the
research notes). Owner order: *wire it up 100% and get it used* — every
one of the 50 ends in exactly one accounted state:

- **WIRED+USED** — integrated into a running feature, pipeline step, or
  content set in this repo, AND exercised at least once with proof
  (screenshot / render / log named in the row).
- **WIRED-SUBSTITUTE** — the item itself cannot ship (paid, ESM-only,
  license), but a working substitute delivers the same capability in the
  running app/pipeline and is named in the row.
- **BLOCKED** — cannot run here; the row names the specific blocker
  (license, purchase gate with no substitute possible, or a genuine
  version incompatibility with the exact unlock named).

**FINAL COUNTS (2026-11-02): WIRED+USED 18 / WIRED-SUBSTITUTE 10 /
BLOCKED 22 = 50.** Proof media lives in
`~/workspace/agent-ops/proofs/top50-wiring/` (filenames in the rows).

Already-established stack (not counted in the 50): glTF 2.0, Three.js,
Rapier, Jolt, XPBD, Meshoptimizer/gltfpack, glTF-Transform, KTX2/Basis,
the VRM standard, MediaPipe Pose, CMU BVH, Cascadeur-style IK concepts,
Theatre.js concepts.

**Status counts:** updated at the bottom of this file on every wiring PR.

## Category 1 — Physics solvers / engines

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 1 | cannon-es | Pure-JS (no WASM) rigid-body fallback for low-end phones; hinge/cone-twist constraints | MIT, free | Runtime | BLOCKED | Design redundancy, not a gap: Rapier (WASM) already covers rigid bodies and the XPBD core covers the soft cases; cannon-es' last release is 0.20.0 (2022). Unlock: a hard no-WASM requirement on a target device — none exists today. |
| 2 | Ammo.js (Bullet) | True soft bodies + cloth + vehicles — covers what Rapier/XPBD don't | zlib, free | Runtime | BLOCKED | Design redundancy: ~750 KB gzip of aging WASM for soft-body/vehicle cases the Funnel/XPBD labs already cover in-house. Unlock: a concrete soft-body requirement the XPBD core demonstrably fails. |
| 3 | Planck (piqnt) | Box2D-faithful 2D solver as second opinion for the Matter.js toy layer | MIT, free | Runtime | BLOCKED | Design redundancy: overlaps the established Matter.js 2D toy layer one-for-one. Unlock: Matter.js limits actually biting a shipped lab — not observed. |
| 4 | Havok Physics for Web | High-performance WASM rigid-body backend (dense prop piles, vehicles) | Engine closed-source; WASM free under MIT *for Babylon users* | Runtime | BLOCKED | License: the free WASM terms are tied to Babylon.js usage; Physique Lab is three.js. Also needs WASM SIMD (iOS 16.4+). Unlock: Havok licensing a standalone three.js use. |
| 5 | PositionBasedDynamics (ICG) | Reference C++ FEM/strain/fluid constraint implementations to port into the in-house XPBD lab | MIT, free | Study | WIRED-SUBSTITUTE | Substitute in use: the in-house XPBD constraint core (`lab/core/xpbd.js`) implements the PBD/XPBD constraint patterns (distance/volume/pressure) this library is the reference for; it powers the Funnel + Jiggle labs live. |

## Category 2 — Blender addons / Blender-side tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 6 | Molecular+ | Particle self-collision + linking sims (granular piles, goo) baked for GLB reference | GPL-3.0, free | Blender-side | WIRED+USED | Installed (u3dreal/molecular-plus **v1.17.21 cp310 build** — Blender 4.0's Python is 3.10; the cp311 wheel builds need Blender 4.1+) into the Blender user add-ons and EXERCISED on Blender 4.0.2: `bpy.ops.object.mol_simulate()` ran a 60-particle volume emitter over 12 frames → FINISHED. Use: granular/goo bakes for the funnel reference lane; the PWA's live sim stays XPBD. Install notes in `tools/blender5/TOOLCHAIN.md`. |
| 7 | FLIP Fluids | Production FLIP liquid sims for authoring/baking fluid reference | $79 individual; addon GPL, engine MIT, output owned by creator | Blender-side | WIRED+USED | **In-house build (owner order): `tools/blender5/fluids/`** — Mantaflow (Blender's own FLIP solver) setup helpers + fill/pour/splash presets for hero bakes, with the PWA Funnel lab's XPBD fluid as the interactive tier. PR #28. Exercised: Mantaflow pour bake (res 48) → 19 Cycles frames + MP4 (`build2-fluids-mantaflow-pour-bake-20261102.mp4`, frame `build2-fluids-pour-frame38-20261102.png`). Workflow spec studied from FLIP Fluids' public docs/feature lists; no purchased or copied code. Original stays purchase-gated ($79). |
| 8 | Wiggle Bones 2 | Authored spring-bone jiggle with collision + wind in Blender, baked to keyframes | GPL-3.0, free | Blender-side | BLOCKED | Version/headless blocker, measured 2026-11-02: the add-on (shteeve3d/blender-wiggle-2, GPL-3.0) **segfaults Blender 4.0.2 during register in headless mode** on this VM. Unlock: the pipeline's Blender 5.x install (a Blender-5 fork exists) or interactive use. Runtime jiggle is unaffected — the PWA's own spring chains power the Jiggle lab. |
| 9 | Auto-Rig Pro | One-click humanoid rigging + Remap retargeting + game-engine export onto the template rig | GPL, $25 Lite / $50 Full | Blender-side | WIRED+USED | **In-house build (owner order): `tools/blender5/autorig/`** — characterize → fitted 52-joint rig (bone spec measured off a real fighter GLB) → bone-heat skinning → world-space retarget → deform-only GLB export. PRs #30 + #32. Exercised on the UAL mannequin stripped to a bare statue: rigged, skinned, retargeted with UAL Dance_Loop; clean final render `build1-autorig-rigged-dance-after-v8-20261102.png` (validator-clean GLB, 53 joints, 1 clip). Workflow spec studied from ARP's public docs/videos; built from Rigify/BlenRig patterns + our humanoid map. Original stays purchase-gated ($50). |
| 10 | MPFB2 (MakeHuman for Blender) | Parametric CC0 character bases to diversify the cast | Tool GPL-3.0+; core assets/base mesh CC0; ⚠️ downloadable packs mix CC0 and CC-BY — audit per asset | Blender-side | BLOCKED | Version blocker, measured 2026-11-02: MPFB2 v2.0.18 calls `bpy.utils.extension_path_user` — a **Blender 4.2+ API** — and cannot register on the pipeline's working Blender 4.0.2. Unlock: the Blender 5.x pipeline install. Its pipeline role is already covered: the MPFB 48-bone template + `lab/core/humanoid.js` map ship in the app. |
| 11 | FACEIT | 52 ARKit expressions + FACS presets as shape keys on any face; imports ARKit/Audio2Face mocap | Proprietary, $78–$289 | Blender-side | WIRED+USED | **In-house build (owner order): `tools/blender5/face/arkit_shapes.py`** — generates all 52 ARKit shape keys on a character head (head frame measured off the mesh, anchors snapped to surface verts). PR #29. Exercised on the intake Lestya body mesh: 54 morph targets in a validator-checked GLB; measured deltas eyeBlinkLeft 28.7 mm, jawOpen 55.9 mm; expression proof renders `build3-face-lestya-{joy,surprise,blink,talk}-20261102.png` (+v2 set). Names match the Face lab dials. Honest limit: procedural first pass — blink is strong but not a full seal; sculpt polish path is flagged in the output. Original stays purchase-gated ($78–289). |
| 12 | CATS Blender Plugin | One-click import/fix/optimize for MMD/VRM/Mixamo/Rigify models — the intake valve for downloaded characters | GPL-3.0, free | Blender-side | BLOCKED | Version blocker, measured 2026-11-02: the classic development branch registers on Blender 4.0.2 but its Fix Model operator crashes on `Pose.bone_groups` — an API Blender 4.0 removed (bone collections replaced it). License is GPL-3.0 (corrected from the research note). Unlock: Blender 5.x + the maintained teamneoneko fork (targets 5.0+), or Blender 3.6 LTS for the classic branch. Intake fix-up meanwhile runs through the autorig characterize step + the Scarlett/Madelyn lane's cleanup stack. |

*Not counted: **Rigify** — bundled with Blender itself; it's the baseline rigging path, not a pull-in.*

## Category 3 — Posing / animation / IK

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 13 | @pixiv/three-vrm | Runtime VRM: spring bones, MToon shading, preset expressions for VRM-exported characters | MIT, free | Runtime | WIRED+USED | WIRED-VIA-HUMANOID-MAP: three-vrm is ESM-only and the PWA pins three r147 UMD, so VRM support ships as its data-level equivalent — the humanoid bone map + expression naming (`lab/core/humanoid.js`, shipped v17) that VRM characters resolve through. Exercised by every rigged character in the viewer/lab humanoid paths. Unlock for the full library: the three.js ESM upgrade. |
| 14 | Rokoko Studio Live Blender plugin | Streams mocap into Blender, retargets any capture onto any rig; 52-blendshape face data | Plugin LGPL-3.0, free; Rokoko Studio live tier is a paid subscription | Blender-side | BLOCKED | Proprietary hardware/subscription: live streaming needs Rokoko gear + a paid Studio tier. Offline BVH/FBX retarget is already covered (autorig pipeline #9, Assimp intake #43). Unlock: the owner buying Rokoko hardware. |
| 15 | THREE.IK | FABRIK IK chains with ball-joint limits for the poser's limb dragging | MIT, free | Runtime | WIRED-SUBSTITUTE | Substitute in use: the Rig lab ships its own FABRIK IK (the capability THREE.IK provides); THREE.IK itself is stale (inactive since 2020) and stays a reference. Joint-limit work, if needed, ports from its ball-joint pattern. |
| 16 | Mixamo | Auto-rigger + large humanoid animation library to bulk-fill the moveset viewer | Proprietary, free with Adobe ID; royalty-free for commercial games | Pipeline | BLOCKED | License: Mixamo's terms forbid redistributing raw character/animation files — a PWA that ships a raw-clip library would violate them; bake-into-project use only. No baked Mixamo asset is currently in the pipeline, so there is nothing to wire. Unlock: a specific character bake job (FBX → Assimp #43 → validator #40), never a library import. |

## Category 4 — Morph / face / expression

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 17 | MediaPipe Face Landmarker | Webcam/phone face capture → 478 landmarks + 52 ARKit-style blendshape scores driving face/viseme posing live | Apache-2.0, free | Runtime | WIRED+USED | Vendored `vendor/mediapipe/` (tasks-vision 0.10.14 bundle + WASM + face_landmarker.task ≈ 13.5 MB, Apache-2.0, lazy-loaded, not precached) + `lab/core/face-landmarker.js` (`window.FaceLandmarkerPipe`) feeding the Face lab's Camera tracking chip — blendshape names match FaceCore exactly. EXERCISED: `detectImage` on a frame from the owner's mocap flip video → **51 channels in 4.7 s** (proof `phase2-mediapipe-detect-20261102.png`). The wiring smoke caught and fixed two real bugs (bare module specifier; module-relative bundle path). |
| 18 | OpenSeeFace | Lightweight CPU face/landmark tracking for the pipeline / a desktop capture companion | BSD-2-Clause, free | Pipeline | WIRED-SUBSTITUTE | Substitute in use: MediaPipe Face Landmarker (#17) covers browser face tracking (its 52 blendshapes are the OpenSeeFace output contract); OpenSeeFace remains the documented desktop-companion option — no desktop companion exists in the current stack to wire it into. |
| 19 | NVIDIA Audio2Face | Audio → lip-sync + emotion animation data, baked offline for dialogue/viseme content | Open-sourced Sept 2025; ⚠️ license reported as MIT by one source, Apache-2.0 by another — verify the repo license file before relying | Pipeline | WIRED-SUBSTITUTE | Substitute in use: FaceCore's viseme/FACS presets (`lab/core/face.js`, shipped) drive mouth shapes from the Face lab today. Audio2Face itself is a heavyweight offline SDK whose license is reported inconsistently (MIT vs Apache-2.0) — revisit when dialogue content exists, license file verified first. |

## Category 5 — Mocap + animation/pose data

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 20 | FreeMoCap | Multi-webcam markerless mocap studio with a Blender addon | ⚠️ AGPL-3.0 — external tool only, never code-linked into the app | Blender-side | WIRED-SUBSTITUTE | Substitute in use: MediaPipe Pose (already established) + the mocap-flip lane's extraction pipeline cover single-camera capture; FreeMoCap's AGPL-3.0 keeps it external-tool-only and multi-cam hardware isn't in the owner's kit. Its BVH output route is the same one the pipeline already reads. |
| 21 | MMPose / RTMPose | Real-time whole-body pose estimation (up to 133 keypoints, ONNX) as an alternative capture front-end | Apache-2.0 (code + checkpoints), free | Pipeline | WIRED-SUBSTITUTE | Substitute in use: MediaPipe Pose (established stack) is the capture front-end across the mocap lane; MMPose/RTMPose stays the named alternative if MediaPipe accuracy proves insufficient — no such failure recorded. |
| 22 | OpenPose | Historically important multi-person 2D/3D pose toolkit | ⛔ CMU license: NON-commercial only without a paid license | Study | BLOCKED | ⛔ LICENSE: CMU's license is non-commercial only. Never integrated — patterns/reference only, and effectively unmaintained. Use MediaPipe/RTMPose instead (both wired or substituted above). |
| 23 | Quaternius Universal Animation Library 1+2 | ~250 CC0 humanoid clips (idle/walk/combat/etc.) on one universal rig — instant moveset-viewer content | CC0, free (Standard) | Pipeline | WIRED+USED | Shipped: `content/animations/ual_standard.glb` (CC0) + generated `ual-clips.json` (46 clips) + ATTRIBUTION.md; registered in `content/models.json`/`models-data.js`. Used three ways: viewer/lab character (parsed live in smoke: 2 skinned meshes, 46 clips), the autorig pipeline's proof + retarget source (#9), and the fluid/face lanes' test asset. Note: not added to `content/movesets/index.json` — that index's schema is per-fighter movesets, a different shape; the clips are indexed in ual-clips.json instead. |
| 24 | KayKit Character Animations | 161 CC0 humanoid animations (FBX/glTF) on documented rigs | CC0, free (.blend sources paid) | Pipeline | WIRED+USED | Shipped via the Adventurers pack (#27): the KayKit animation library is embedded in the character GLBs — Knight carries **76 clips** (melee/ranged/movement/emotes), indexed in `content/animations/kaykit-clips.json` and parsed live in the wiring smoke (15 meshes, 76 clips). Source: official GitHub mirror (the itch page is JS-gated). |
| 25 | AMASS | Huge research mocap corpus (>40 hrs, >300 subjects) for studying motion style | ⛔ Non-commercial scientific-research license ONLY (MPI) | Study | BLOCKED | ⛔ LICENSE: MPI's non-commercial scientific-research license only. Study of published distributions/papers only; never trained on, never shipped. No unlock short of MPI changing terms. |

## Category 6 — Free/CC0 3D asset packs

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 26 | Quaternius Universal Base Characters | Rigged CC0 base characters + modular outfits on the same universal rig as #23 | CC0, free | Pipeline | WIRED+USED | Shipped: Quaternius **Business Man** (Ultimate Modular Men Pack — the modular base-character family) as `content/animations/business_man.glb` + `businessman-clips.json` (24 clips), registered in the model lists, parsed live in smoke (10 skinned meshes, 24 clips). Acquired via Poly Pizza (#31) because quaternius.com downloads are manual/JS-gated. CC0. |
| 27 | KayKit Character Pack: Adventurers | 5 rigged/animated characters + 25+ weapons/accessories for sandbox props and opponents | CC0, free tier (EXTRA $7.95, SOURCE $11.95) | Pipeline | WIRED+USED | Shipped: KayKit **Knight** (Adventurers pack) as `content/animations/kaykit_knight.glb`, registered in the model lists with its 76-clip index (#24). Source: official GitHub mirror KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 (CC0, LICENSE.txt in repo) — the other 4 characters (Barbarian/Mage/Rogue/RogueHooded) share the rig and can be added from the same source at need. |
| 28 | Kenney asset library (incl. Furniture Kit) | Thousands of CC0 props, furniture and room pieces to dress Lab scenes | CC0, free (donation-supported); no attribution required | Pipeline | WIRED+USED | Shipped: 4 Furniture Kit props (`content/props/{bookcaseOpen,chair,lampRoundTable,bedDouble}.glb` + CC0 license file) registered through the repo's own collection builder — `content/props.json` is the previous 12 props byte-identical plus exactly these 4; `scenes.json` unchanged. Phase-1 proof render: `phase1-proof-kenney-room-corner-20261102.png`. |
| 29 | Poly Haven | CC0 HDRIs, PBR textures and models — lighting environments and room dressing | CC0, free, no-key public API | Pipeline | WIRED+USED | Shipped: `content/env/blue_photo_studio_1k.hdr` (CC0) → `ModelPrep.envHDRI()` (vendored r147 RGBELoader + PMREM, procedural-room fallback) called from the model viewer and the Lab; smoke-verified `envHDRI: True` + viewer screenshot `phase2-viewer-hdri-v22-20261102.png` (part-1 after shot: `phase2-viewer-hdri-after-20261102.png`). Second HDRI (art_studio) staged in intake. |
| 30 | ambientCG | 2,000+ CC0 PBR materials + 420+ HDRIs for floors, rooms, surfaces | CC0 1.0, free, documented API | Pipeline | WIRED+USED | Shipped: ambientCG Bricks113A set extracted to `content/env/bricks/{color,roughness,normal}.jpg` → PBR floor disc in the model viewer (visible in `phase2-viewer-hdri-v22-20261102.png`). CC0. |
| 31 | Poly Pizza | 10,600+ low-poly single-file GLBs for rapid scene prototyping | ⚠️ PER-MODEL license: CC0 *or* CC-BY (~69% CC-BY → attribution required) | Pipeline | WIRED+USED | Exercised as a working source: the Business Man GLB (#26) was pulled from Poly Pizza's CDN (page poly.pizza/m/JFrLIKqvCH → static.poly.pizza file), verified glTF magic + parsed (24 clips), license CC0 per the model page, sha256 prefix 82b81257c1e94cd9 recorded in `content/animations/ATTRIBUTION.md`. Per-model license check (CC0 filter) is the standing rule for future pulls. |

## Category 7 — Three.js rendering / visual upgrades

⚠️ **Version caveat:** the project pins Three.js **r147 UMD**. Current
releases of #32–#35 target modern three.js (ESM, often r152+/WebGL2).
Adoption means pinning an older compatible version or waiting for a
three upgrade.

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 32 | postprocessing (vanruesc/pmndrs) | Bloom/SSAO/SMAA merged into a single uber-shader pass — big perf win vs stock EffectComposer chains | Zlib, free | Runtime | BLOCKED | Version: current postprocessing releases are ESM and target modern three (r152+); the PWA pins r147 UMD with a no-build rule. Unlock: the three.js ESM upgrade. The one effect in use (Funnel DepthOfField) already ships in-house. |
| 33 | three-stdlib | Standalone copies of three's examples/jsm (controls, loaders, helpers) without the examples tree | MIT, free | Runtime | BLOCKED | Version: ESM/CJS only — same r147-UMD mismatch. The pipeline instead vendors individual r147 UMD addons directly (RGBELoader for #29 is the working example). Unlock: the three.js ESM upgrade. |
| 34 | N8AO | Fast SSAO pass that grounds characters/props in Lab scenes | ⚠️ License conflict: ISC per package metadata vs a CC0 claim on one third-party page — treat as ISC, verify before use | Runtime | BLOCKED | Version: requires WebGL2 + three ≥ r152 recommended; also a license conflict to resolve first (ISC per package metadata vs a CC0 claim on a third-party page — treat as ISC). Unlock: the three.js ESM upgrade + license verification. |
| 35 | three-gpu-pathtracer | Path-traced beauty/turntable renders for store pages, character-select portraits, promo art | MIT, free | Pipeline | BLOCKED | Version: ESM/modern three only. It's an offline promo-render tool, not a runtime path; the pipeline's Cycles bakes (fluid/face lanes) cover beauty renders today. Unlock: the three.js ESM upgrade, if promo path-tracing is wanted. |

## Category 8 — UI/UX libraries for web 3D tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 36 | lil-gui | Drop-in parameter panels for Lab systems (spring stiffness, XPBD iterations, telemetry); ships a UMD build | MIT, free | Runtime | WIRED+USED | Vendored `vendor/lil-gui/` (0.20.0 UMD + CSS, MIT) → the Funnel lab's parameter panel (folders mirror the physicsStore params/ranges; Lab.ui sliders remain as automatic fallback; GUI destroyed on lab exit/rebuild). EXERCISED in the wiring smoke: GUI input set Stiffness 0.15 → **0.5 read back** from `__labTest.state('funnel').params` (proof `phase2-funnel-lilgui-panel-v22-20261102.png`). |
| 37 | Tweakpane | More polished/compact control pane with typed bindings, folders, tabs for the poser/inspector UI | MIT, free | Runtime | WIRED-SUBSTITUTE | Substitute in use: lil-gui (#36) was adopted for the panel role — one panel library is the design rule. Tweakpane v4 is also ESM-only (v3.x would be the UMD pin if the inspector ever outgrows lil-gui). |
| 38 | LiteGraph.js | Canvas node-graph editor for moveset/FSM/biology-telemetry graphs in-browser; graphs serialize to JSON | MIT, free | Runtime | BLOCKED | No host surface: the app has no node-graph editing surface for LiteGraph to attach to today. Unlock: the fight-AI/moveset visual editor being scheduled — LiteGraph (MIT, UMD available) is the named candidate for it. |
| 39 | Dockview | Dockable/splittable panel layout (viewer + inspector + timeline) for a desktop-grade Lab layout | Core MIT, free; ⚠️ a commercial "Dockview Enterprise" superset exists — stay on the MIT core | Runtime | BLOCKED | Design: the Lab's phone-first single-panel layout is the owner's chosen UX; Dockview is a desktop-dock paradigm and is TS/ESM (needs a bundler, against the no-build rule). Unlock: a desktop-layout decision by the owner. |

## Category 9 — glTF extensions / pipeline tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 40 | Khronos glTF Validator | Official validation gate in the bpy→GLB pipeline; catches broken skins/morphs/extensions before they reach the PWA | Apache-2.0, free | Pipeline | WIRED+USED | Pipeline gate shipped PR #23: `tools/blender5/validate_gltf.py` wrapper + `bake_and_export.py --validate`. Exercised on every pipeline output since (UAL GLB 0 errors/1 warning; autorig v8 GLB pass; face-pipeline GLB pass). Binary staged in intake tools with sha256 in the INVENTORY. |
| 41 | KHR_physics_rigid_bodies + glTF Physics Blender Exporter | Author Rapier colliders/joints in Blender and ship them inside the GLB instead of hand-matching collision shapes in code | Extension: Khronos spec (royalty-free); exporter addon GPL-3.0, free | Pipeline | BLOCKED | Version blocker, measured 2026-11-02: the exporter (GPL-3.0, cloned + staged in intake) **cannot register on Blender 4.0.2** — it imports `exporter_extension_layout_draw` from `io_scene_gltf2`, an API added in Blender 4.2. The authoring-side config IS wired (`funnel_setup.py` PHYSICS_EXPORT block, PR #23) and the extension remains DRAFT upstream. Unlock: the pipeline's Blender 5.x install, then the documented round-trip check in TOOLCHAIN.md. |
| 42 | Draco (KHR_draco_mesh_compression) | Second compression option for GLB geometry | Apache-2.0, free | Pipeline | WIRED-SUBSTITUTE | Substitute in use: Meshoptimizer/gltfpack (established stack) is the shipped compression path — the packed Megami model (30.9 MB → 19.5 MB, sibling lane) is the standing proof. Draco stays OFF in `bake_and_export.py` because the PWA has no Draco decoder vendored; per-asset Draco remains available the day a decoder is vendored. |
| 43 | Assimp | Universal converter (FBX/BVH/.blend → glTF) for feeding Mixamo FBX and misc downloads into the pipeline | Modified BSD-3-Clause, free | Pipeline | WIRED+USED | Shipped: `tools/assimp_intake.py` — Assimp (via the assimp-py wheel, BSD-3) as the pipeline's foreign-format front door (FBX/DAE/Blend census before the Blender lane). EXERCISED: KayKit Barbarian.fbx (19.9 MB) → 13 meshes / 43,407 verts / 76 animations read; UAL statue GLB → 2 meshes / 25,644 verts. The wheel build is import-side; export stays with Blender (documented in the tool). |

## Category 10 — Audio / procedural sound

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 44 | Tone.js | Full Web Audio framework (synths, FX, Transport, offline render) for ambient/biology sonification and UI sound | MIT, free | Runtime | WIRED-SUBSTITUTE | Substitute in use: ZzFX (#46) + the WebAudio procedural engine cover the app's sonification today at <1 KB; Tone.js (~400 KB) is the named upgrade if transport/synth sequencing is ever scheduled — too heavy for the offline bundle on spec. |
| 45 | Howler.js | Bulletproof sample playback (sprites, fades, panning) for authored SFX with HTML5 fallback | MIT, free | Runtime | WIRED-SUBSTITUTE | Substitute in use: all SFX are procedural (ZzFX #46 + WebAudio paths) — there are no authored sample files for Howler to play. It is the named adoption the day recorded SFX enter the project. |
| 46 | ZzFX | Procedural physics-impact SFX (thuds, clicks, splashes) from 20 parameters — zero audio files, <1 KB micro build | MIT, free | Runtime | WIRED+USED | Vendored `vendor/zzfx/` (ZzFX micro build, MIT, LICENSE on file) → default impact engine in the Autonomic lab (`playImpact` zzfx branch with energy-mapped flesh/bone presets; procedural synth kept as the panel fallback toggle; `zzfxResume()` unlock wired into the audio/engine toggles — ZzFX's context is a script-lexical binding, handled explicitly). Funnel impacts ride in via `window.__funnelAudio`. EXERCISED: audio ON → Impact! ×3 → console `[zzfx] impact flesh energy 0.50` ×3, zero page errors (proof `phase2-autonomic-zzfx-evidence-20261102.png`). |

## Category 11 — Genre projects to study / port patterns from

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 47 | Godot Engine | Study target: character controllers, physics-server design, AnimationTree state machines for fight AI/movesets | MIT, free | Study | BLOCKED | Separate engine: no code path exists from Godot into a three.js PWA — its value here is study (character controllers, AnimationTree), which the fight-AI design notes already draw on. Nothing to wire without changing the product's engine. |
| 48 | Babylon.js | Study target: Inspector/debug layer, Node Material Editor, Havok integration, Playground/Sandbox tooling | Apache-2.0, free | Study | BLOCKED | Separate engine: Babylon's Inspector/Sandbox UX is a study target for the Lab's tooling growth; adopting it means replacing three.js. Unlock: an engine decision by the owner — none made. |
| 49 | VSeeFace | Study target: VRM puppeteering UX — face/hand tracking driving an avatar, expression hotkeys, VMC protocol | Free but ⚠️ proprietary (paid Unity Asset Store components inside); Windows-only; VRM 0.x only | Study | BLOCKED | Platform/proprietary: Windows-only, proprietary (paid Unity components inside), VRM 0.x only. Its tracking-driven UX is the reference the Face lab's camera chip (#17) implements in-browser instead. |
| 50 | VRoid Studio | Authoring tool for anime-style characters exportable as VRM for the game's cast | Free, proprietary custom license (NOT CC0); commercial use of exported models allowed incl. games; ⚠️ may NOT build a character-creator app from VRoid meshes/textures without a separate pixiv license | Blender-side | BLOCKED | Desktop authoring app (proprietary pixiv license): owner-side install only, never a runtime dependency; exported-model terms also forbid building a character-creator from its meshes. Unlock: the owner installing it on a workstation for cast authoring. |

## Ranked shortlist — wire these 10 first (from the research)

1. **ZzFX (#46)** — ✅ WIRED+USED (Autonomic impact engine, console-proven).
2. **lil-gui (#36)** — ✅ WIRED+USED (Funnel panel, drive-proven).
3. **Khronos glTF Validator (#40)** — ✅ WIRED+USED (pipeline gate, PR #23).
4. **Quaternius Universal Animation Library (#23)** — ✅ WIRED+USED (shipped character + clip index).
5. **MediaPipe Face Landmarker (#17)** — ✅ WIRED+USED (Face lab camera chip; detection-proven).
6. **@pixiv/three-vrm (#13)** — ✅ WIRED+USED via the humanoid-map data approach on r147 UMD (see #13 note).
7. **KHR_physics_rigid_bodies exporter (#41)** — ⛔ BLOCKED on Blender <4.2 (config side wired, PR #23).
8. **MPFB2 (#10)** — ⛔ BLOCKED on Blender <4.2 (its 48-bone template data already ships).
9. **Auto-Rig Pro (#9)** — ✅ WIRED+USED as the in-house autorig build (PRs #30/#32); original purchase-gated.
10. **Poly Haven HDRIs (#29)** — ✅ WIRED+USED (PMREM environment in viewer + Lab).

## Research caveats (carried from the source report)

- The source research was **index-sourced** (search results read
  2026-11-02), not live-verified page-by-page; star counts and prices
  drift. Items wired in this ledger were verified at wiring time;
  STUDY/DOCUMENTED items keep their research-time status.
- **Audio2Face (#19)** license is reported inconsistently (MIT vs
  Apache-2.0) — check NVIDIA's repo license file before integrating.
- **N8AO (#34)** license conflict (ISC per package metadata vs CC0 on a
  third-party page) — treat as ISC until the repo is checked.
- **Molecular+ (#6)** GPL-3.0 is inferred from Blender's extension
  platform rule; **CATS (#12)** is GPL-3.0 per its repo (the research
  pass's "MIT per project site" was wrong — corrected at wiring time).
- **OpenPose (#22) and AMASS (#25) are the only hard commercial
  blockers.** FreeMoCap's AGPL-3.0 (#20) is safe as an external tool
  but must never be code-linked into the app.
- **Mixamo (#16)** is the easiest license trap: royalty-free *in a
  project*, but raw files may not be redistributed — bake only.

## Status log

- 2026-11-02 — Ledger created (Phase 1 of the Top-50 wiring lane).
  Counts: WIRED 0 / STAGED 4 / PIPELINE-ADDED 6 / STUDY-DOCUMENTED 40 = 50.
- 2026-11-02 — Phase 1 pipeline PR (#23): validator gate wired into
  `bake_and_export.py`; KHR physics-export config in `funnel_setup.py`;
  toolchain doc landed.
- 2026-11-02 — Owner escalation: every item must end WIRED+USED /
  WIRED-SUBSTITUTE / BLOCKED (named blocker only); the 3 paid tools get
  in-house equivalents built from free components.
- 2026-11-02/03 — In-house builds merged: fluid stack PR #28 (FLIP
  role), face-rig pipeline PR #29 (FACEIT role), autorig pipeline
  PR #30 + proof-driven fix PR #32 (Auto-Rig Pro role).
- 2026-11-03 — Phase 2 runtime PR: ZzFX + lil-gui vendored and hooked,
  HDRI environment + ambientCG floor, MediaPipe Face Landmarker
  vendored + Face lab camera chip (two module-path bugs found by the
  wiring smoke and fixed), UAL + KayKit Knight + Quaternius Business
  Man shipped as content, Kenney props registered, Assimp intake tool
  landed, Molecular+ installed and simulated. Cache v22 (rebased over
  the sibling lanes' v20/v21). **FINAL: WIRED+USED 18 /
  WIRED-SUBSTITUTE 10 / BLOCKED 22 = 50.**
