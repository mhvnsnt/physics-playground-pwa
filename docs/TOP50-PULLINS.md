# Physique Lab — Top 50 Pull-Ins: wiring ledger

Researched 2026-11-02 (deep-research pass; per-item sources in the
research notes). Owner order: *wire it up 100%* — for this project that
means every one of the 50 ends in exactly one accounted state:

- **WIRED** — running in the repo (runtime or pipeline), verified.
- **STAGED** — downloaded/vendored with license on file, ready to wire.
- **PIPELINE-ADDED** — Blender-side tooling/docs/scripts updated to use it.
- **STUDY/DOCUMENTED** — evaluated; the one-line blocker or next step is
  recorded here. Nothing is silently dropped.

Already-established stack (not counted in the 50): glTF 2.0, Three.js,
Rapier, Jolt, XPBD, Meshoptimizer/gltfpack, glTF-Transform, KTX2/Basis,
the VRM standard, MediaPipe Pose, CMU BVH, Cascadeur-style IK concepts,
Theatre.js concepts.

**Status counts:** updated at the bottom of this file on every wiring PR.

## Category 1 — Physics solvers / engines

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 1 | cannon-es | Pure-JS (no WASM) rigid-body fallback for low-end phones; hinge/cone-twist constraints | MIT, free | Runtime | STUDY/DOCUMENTED | ⚠️ Latest release 0.20.0 is from 2022 — slow maintenance. Rapier already covers rigid bodies; adopt only if a no-WASM fallback becomes a real requirement. |
| 2 | Ammo.js (Bullet) | True soft bodies + cloth + vehicles — covers what Rapier/XPBD don't | zlib, free | Runtime | STUDY/DOCUMENTED | ~750 KB gzip, aging maintenance. Candidate if the Funnel/XPBD labs outgrow the in-house solver; no current gap it fills. |
| 3 | Planck (piqnt) | Box2D-faithful 2D solver as second opinion for the Matter.js toy layer | MIT, free | Runtime | STUDY/DOCUMENTED | ◐ Overlaps existing Matter.js 2D toys. Actively released; swap-in only if Matter.js limits bite. |
| 4 | Havok Physics for Web | High-performance WASM rigid-body backend (dense prop piles, vehicles) | Engine closed-source; WASM free under MIT *for Babylon users* | Runtime | STUDY/DOCUMENTED | License is tied to Babylon usage; Physique Lab is three.js. Study target only unless licensing changes. Needs WASM SIMD (iOS 16.4+). |
| 5 | PositionBasedDynamics (ICG) | Reference C++ FEM/strain/fluid constraint implementations to port into the in-house XPBD lab | MIT, free | Study | STUDY/DOCUMENTED | Reference codebase behind the PBD/XPBD literature — port patterns per-constraint as the XPBD lab grows; no runtime role (C++/native). |

## Category 2 — Blender addons / Blender-side tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 6 | Molecular+ | Particle self-collision + linking sims (granular piles, goo) baked for GLB reference | GPL-3.0, free | Blender-side | PIPELINE-ADDED | Acquisition + use documented in `tools/blender5/TOOLCHAIN.md`. Actively released (v1.21.9); Blender 4.2–5.1+. |
| 7 | FLIP Fluids | Production FLIP liquid sims for authoring/baking fluid reference | $79 individual; addon GPL, engine MIT, output owned by creator | Blender-side | STUDY/DOCUMENTED | ⛔ PURCHASE-GATED — owner purchase decision. Free demo exists. Blender 4.5–5.2. |
| 8 | Wiggle Bones 2 | Authored spring-bone jiggle with collision + wind in Blender, baked to keyframes | GPL-3.0, free | Blender-side | PIPELINE-ADDED | Acquisition in `tools/blender5/TOOLCHAIN.md`. ◐ Blender-side twin of the runtime jiggle lab — for baked/authored motion. A newer fork (blender-jiggle-physics) has tentative Blender 5.0 support. |
| 9 | Auto-Rig Pro | One-click humanoid rigging + Remap retargeting + game-engine export onto the template rig | GPL, $25 Lite / $50 Full | Blender-side | STUDY/DOCUMENTED | ⛔ PURCHASE-GATED — owner purchase decision (~68.7k sales, ≈5★). Everything free is wired around it (CATS/MPFB2/Rigify paths in TOOLCHAIN.md). |
| 10 | MPFB2 (MakeHuman for Blender) | Parametric CC0 character bases to diversify the cast | Tool GPL-3.0+; core assets/base mesh CC0; ⚠️ downloadable packs mix CC0 and CC-BY — audit per asset | Blender-side | PIPELINE-ADDED | Acquisition in `tools/blender5/TOOLCHAIN.md`. v2.0.17, Blender 4.2+. No facial rig shipped — pair with the face lab path. |
| 11 | FACEIT | 52 ARKit expressions + FACS presets as shape keys on any face; imports ARKit/Audio2Face mocap | Proprietary, $78–$289 | Blender-side | STUDY/DOCUMENTED | ⛔ PURCHASE-GATED — owner purchase decision. Free alternative path: FACEIT-style ARKit set can be hand-authored; see #17/#19. |
| 12 | CATS Blender Plugin | One-click import/fix/optimize for MMD/VRM/Mixamo/Rigify models — the intake valve for downloaded characters | Free (MIT per project site — verify on install) | Blender-side | PIPELINE-ADDED | Acquisition in `tools/blender5/TOOLCHAIN.md`. Active fork (teamneoneko) targets Blender 5.0+; project announced a move off GitHub — pin the fork. |

*Not counted: **Rigify** — bundled with Blender itself; it's the baseline rigging path, not a pull-in.*

## Category 3 — Posing / animation / IK

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 13 | @pixiv/three-vrm | Runtime VRM: spring bones, MToon shading, preset expressions for VRM-exported characters | MIT, free | Runtime | STUDY/DOCUMENTED | three-vrm is ESM-only; the PWA pins three r147 UMD. Runtime VRM support is delivered via the Studio lane's humanoid-map data approach instead (see Phase-2 note in the status log); revisit if three is upgraded to ESM. |
| 14 | Rokoko Studio Live Blender plugin | Streams mocap into Blender, retargets any capture onto any rig; 52-blendshape face data | Plugin LGPL-3.0, free; Rokoko Studio live tier is a paid subscription | Blender-side | STUDY/DOCUMENTED | Needs Rokoko hardware/subscription for live streaming; offline BVH/FBX retarget already covered by the pipeline. Revisit if the owner buys Rokoko gear. |
| 15 | THREE.IK | FABRIK IK chains with ball-joint limits for the poser's limb dragging | MIT, free | Runtime | STUDY/DOCUMENTED | ⚠️ STALE — inactive since 2020. The Rig lab already ships IK (Studio lane); THREE.IK stays a compact reference/port base if joint limits are needed. |
| 16 | Mixamo | Auto-rigger + large humanoid animation library to bulk-fill the moveset viewer | Proprietary, free with Adobe ID; royalty-free for commercial games | Pipeline | STUDY/DOCUMENTED | ⚠️ May NOT redistribute raw character/animation files — bake into project assets only, never ship a raw-clip library in the PWA. FBX-only output → route via Assimp (#43) + validator (#40). |

## Category 4 — Morph / face / expression

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 17 | MediaPipe Face Landmarker | Webcam/phone face capture → 478 landmarks + 52 ARKit-style blendshape scores driving face/viseme posing live | Apache-2.0, free | Runtime | STUDY/DOCUMENTED | Phase-2 evaluation: vendor web assets only if the wasm+model bundle is size-sane for the offline PWA (<15 MB); integration point is `lab/lab-face.js` (FaceCore morph target names already normalized in `lab/core/face.js`). |
| 18 | OpenSeeFace | Lightweight CPU face/landmark tracking for the pipeline / a desktop capture companion | BSD-2-Clause, free | Pipeline | STUDY/DOCUMENTED | The tracker inside VSeeFace/VTube Studio. Desktop-side option if in-browser Face Landmarker (#17) doesn't fit the offline bundle. |
| 19 | NVIDIA Audio2Face | Audio → lip-sync + emotion animation data, baked offline for dialogue/viseme content | Open-sourced Sept 2025; ⚠️ license reported as MIT by one source, Apache-2.0 by another — verify the repo license file before relying | Pipeline | STUDY/DOCUMENTED | Heavyweight offline tool (SDK + models). Defer until dialogue content exists; verify license first. |

## Category 5 — Mocap + animation/pose data

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 20 | FreeMoCap | Multi-webcam markerless mocap studio with a Blender addon | ⚠️ AGPL-3.0 — external tool only, never code-linked into the app | Blender-side | STUDY/DOCUMENTED | Safe as a standalone capture tool (its license doesn't reach exported BVH). Owner-camera decision; MediaPipe Pose already covers single-camera capture in-app. |
| 21 | MMPose / RTMPose | Real-time whole-body pose estimation (up to 133 keypoints, ONNX) as an alternative capture front-end | Apache-2.0 (code + checkpoints), free | Pipeline | STUDY/DOCUMENTED | Alternative to MediaPipe Pose for offline video processing (the mocap lane's territory); adopt if MediaPipe accuracy/limbs prove insufficient. |
| 22 | OpenPose | Historically important multi-person 2D/3D pose toolkit | ⛔ CMU license: NON-commercial only without a paid license | Study | STUDY/DOCUMENTED | ⛔ COMMERCIAL BLOCK — never integrate. Patterns/reference only; effectively unmaintained (last commit Aug 2024). Use MediaPipe/RTMPose instead. |
| 23 | Quaternius Universal Animation Library 1+2 | ~250 CC0 humanoid clips (idle/walk/combat/etc.) on one universal rig — instant moveset-viewer content | CC0, free (Standard) | Pipeline | STAGED | Standard zip downloaded (CC0, via OpenGameArt mirror) to the intake staging dir; license note on file. Phase 2 converts a working sample into `content/movesets/` format. |
| 24 | KayKit Character Animations | 161 CC0 humanoid animations (FBX/glTF) on documented rigs | CC0, free (.blend sources paid) | Pipeline | STUDY/DOCUMENTED | Second CC0 clip source after #23; pull when the moveset viewer needs a second rig family. itch.io download (JS-gated — needs a browser pass or mirror). |
| 25 | AMASS | Huge research mocap corpus (>40 hrs, >300 subjects) for studying motion style | ⛔ Non-commercial scientific-research license ONLY (MPI) | Study | STUDY/DOCUMENTED | ⛔ COMMERCIAL BLOCK — study distributions/ papers only; never train on it or ship its data. |

## Category 6 — Free/CC0 3D asset packs

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 26 | Quaternius Universal Base Characters | Rigged CC0 base characters + modular outfits on the same universal rig as #23 | CC0, free | Pipeline | STUDY/DOCUMENTED | Pairs with #23's rig. Pull with the next intake batch; itch.io JS-gated download. |
| 27 | KayKit Character Pack: Adventurers | 5 rigged/animated characters + 25+ weapons/accessories for sandbox props and opponents | CC0, free tier (EXTRA $7.95, SOURCE $11.95) | Pipeline | STUDY/DOCUMENTED | Pull with the next intake batch; itch.io JS-gated download. |
| 28 | Kenney asset library (incl. Furniture Kit) | Thousands of CC0 props, furniture and room pieces to dress Lab scenes | CC0, free (donation-supported); no attribution required | Pipeline | STAGED | Furniture Kit zip downloaded to the intake staging dir with license file. Phase 2+ wires individual props into Lab scenes as needed. |
| 29 | Poly Haven | CC0 HDRIs, PBR textures and models — lighting environments and room dressing | CC0, free, no-key public API | Pipeline | STAGED | Two 1K HDRIs downloaded (blue_photo_studio, art_studio) with license note. Phase 2 wires HDRI environment lighting (PMREM) into the model viewer + Lab. |
| 30 | ambientCG | 2,000+ CC0 PBR materials + 420+ HDRIs for floors, rooms, surfaces | CC0 1.0, free, documented API | Pipeline | STAGED | One 2K material set downloaded to the intake staging dir with license note. Wire per-scene as materials are needed. |
| 31 | Poly Pizza | 10,600+ low-poly single-file GLBs for rapid scene prototyping | ⚠️ PER-MODEL license: CC0 *or* CC-BY (~69% CC-BY → attribution required) | Pipeline | STUDY/DOCUMENTED | Use only with the `licence="CC0"` filter to stay clean; model scale varies arbitrarily — normalize in pipeline. Pull per-need, not in bulk. |

## Category 7 — Three.js rendering / visual upgrades

⚠️ **Version caveat:** the project pins Three.js **r147 UMD**. Current
releases of #32–#35 target modern three.js (ESM, often r152+/WebGL2).
Adoption means pinning an older compatible version or waiting for a
three upgrade.

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 32 | postprocessing (vanruesc/pmndrs) | Bloom/SSAO/SMAA merged into a single uber-shader pass — big perf win vs stock EffectComposer chains | Zlib, free | Runtime | STUDY/DOCUMENTED | Current versions need newer three (ESM). Defer to the three-upgrade decision; the Funnel lab's DepthOfField already covers the one effect in use. |
| 33 | three-stdlib | Standalone copies of three's examples/jsm (controls, loaders, helpers) without the examples tree | MIT, free | Runtime | STUDY/DOCUMENTED | ESM/CJS only — same r147-UMD mismatch as #32. Individual r147 UMD addons are vendored directly instead (e.g. RGBELoader for #29). |
| 34 | N8AO | Fast SSAO pass that grounds characters/props in Lab scenes | ⚠️ License conflict: ISC per package metadata vs a CC0 claim on one third-party page — treat as ISC, verify before use | Runtime | STUDY/DOCUMENTED | Requires WebGL2 + three ≥ r152 recommended. Deferred with #32. |
| 35 | three-gpu-pathtracer | Path-traced beauty/turntable renders for store pages, character-select portraits, promo art | MIT, free | Pipeline | STUDY/DOCUMENTED | Offline render tool (modern three, ESM). Nice-to-have for promo art; not on the runtime path. Revisit with the three upgrade. |

## Category 8 — UI/UX libraries for web 3D tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 36 | lil-gui | Drop-in parameter panels for Lab systems (spring stiffness, XPBD iterations, telemetry); ships a UMD build | MIT, free | Runtime | STUDY/DOCUMENTED | Phase 2: vendor UMD → adopt for the Funnel lab's parameter panel (other labs stay on Lab.ui). |
| 37 | Tweakpane | More polished/compact control pane with typed bindings, folders, tabs for the poser/inspector UI | MIT, free | Runtime | STUDY/DOCUMENTED | ⚠️ v4 is ESM-only — pin v3.x for UMD use. Alternative to #36; adopt only if lil-gui proves too plain for the inspector. |
| 38 | LiteGraph.js | Canvas node-graph editor for moveset/FSM/biology-telemetry graphs in-browser; graphs serialize to JSON | MIT, free | Runtime | STUDY/DOCUMENTED | No current graph-editing surface in the app; candidate when the fight-AI/moveset systems get a visual editor. UMD available via cdnjs. |
| 39 | Dockview | Dockable/splittable panel layout (viewer + inspector + timeline) for a desktop-grade Lab layout | Core MIT, free; ⚠️ a commercial "Dockview Enterprise" superset exists — stay on the MIT core | Runtime | STUDY/DOCUMENTED | The Lab's phone-first layout works; Dockview is the desktop-layout upgrade path. TS/ESM — needs bundling, conflicts with the no-build rule today. |

## Category 9 — glTF extensions / pipeline tools

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 40 | Khronos glTF Validator | Official validation gate in the bpy→GLB pipeline; catches broken skins/morphs/extensions before they reach the PWA | Apache-2.0, free | Pipeline | PIPELINE-ADDED | `tools/blender5/validate_gltf.py` wrapper; binary staged in the intake tools dir; `bake_and_export.py` flow calls it (see tools README). |
| 41 | KHR_physics_rigid_bodies + glTF Physics Blender Exporter | Author Rapier colliders/joints in Blender and ship them inside the GLB instead of hand-matching collision shapes in code | Extension: Khronos spec (royalty-free); exporter addon GPL-3.0, free | Pipeline | PIPELINE-ADDED | ⚠️ Extension still DRAFT (depends on KHR_implicit_shapes). Exporter staged + documented in TOOLCHAIN.md; `funnel_setup.py` carries the physics-export config block. Runtime consumption stays hand-matched until the spec settles. |
| 42 | Draco (KHR_draco_mesh_compression) | Second compression option for GLB geometry | Apache-2.0, free | Pipeline | STUDY/DOCUMENTED | ◐ Partial overlap with Meshoptimizer (already established). Use per-asset where Draco's ratio wins (static geometry); the PWA would need the Draco decoder vendored first — currently OFF in `bake_and_export.py` for exactly that reason. |
| 43 | Assimp | Universal converter (FBX/BVH/.blend → glTF) for feeding Mixamo FBX and misc downloads into the pipeline | Modified BSD-3-Clause, free | Pipeline | STUDY/DOCUMENTED | glTF export is partial — always validate output with #40. Install per-need (`assimp` CLI); no repo wiring until a conversion job needs it. |

## Category 10 — Audio / procedural sound

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 44 | Tone.js | Full Web Audio framework (synths, FX, Transport, offline render) for ambient/biology sonification and UI sound | MIT, free | Runtime | STUDY/DOCUMENTED | ⚠️ Large (~400 KB) for an offline PWA — lazy-load only if sonification grows past what ZzFX + the existing procedural audio cover. |
| 45 | Howler.js | Bulletproof sample playback (sprites, fades, panning) for authored SFX with HTML5 fallback | MIT, free | Runtime | STUDY/DOCUMENTED | Stable but last release Sept 2023. Adopt when authored (recorded) SFX enter the project; today all SFX are procedural (#46). |
| 46 | ZzFX | Procedural physics-impact SFX (thuds, clicks, splashes) from 20 parameters — zero audio files, <1 KB micro build | MIT, free | Runtime | STUDY/DOCUMENTED | Phase 2: vendor micro build → hook as the impact-sound engine in the Autonomic lab (existing procedural audio stays as fallback toggle). Ranked #1 in the research shortlist. |

## Category 11 — Genre projects to study / port patterns from

| # | Item | What it adds | License + cost | Wires in | Status | Notes / blocker |
|---|------|--------------|----------------|----------|--------|-----------------|
| 47 | Godot Engine | Study target: character controllers, physics-server design, AnimationTree state machines for fight AI/movesets | MIT, free | Study | STUDY/DOCUMENTED | Study patterns only — no code path into a three.js PWA. (Its default physics is Jolt, already established.) |
| 48 | Babylon.js | Study target: Inspector/debug layer, Node Material Editor, Havok integration, Playground/Sandbox tooling | Apache-2.0, free | Study | STUDY/DOCUMENTED | Closest feature-complete analogue of what Physique Lab's tooling could grow into; study the Inspector/Sandbox UX, don't adopt the engine. |
| 49 | VSeeFace | Study target: VRM puppeteering UX — face/hand tracking driving an avatar, expression hotkeys, VMC protocol | Free but ⚠️ proprietary (paid Unity Asset Store components inside); Windows-only; VRM 0.x only | Study | STUDY/DOCUMENTED | Reference UX for tracking-driven posing (built on OpenSeeFace #18). Nothing to vendor. |
| 50 | VRoid Studio | Authoring tool for anime-style characters exportable as VRM for the game's cast | Free, proprietary custom license (NOT CC0); commercial use of exported models allowed incl. games; ⚠️ may NOT build a character-creator app from VRoid meshes/textures without a separate pixiv license | Blender-side | STUDY/DOCUMENTED | Authoring-side only: fine for making the game's own characters, never a runtime dependency. Owner-side install (desktop app). |

## Ranked shortlist — wire these 10 first (from the research)

1. **ZzFX (#46)** — <1 KB MIT; every physics collision gets a voice, zero audio assets.
2. **lil-gui (#36)** — UMD drops into the no-build setup; replaces hand-rolled sliders per Lab.
3. **Khronos glTF Validator (#40)** — one pipeline gate prevents whole classes of runtime bugs. ✅ PIPELINE-ADDED
4. **Quaternius Universal Animation Library (#23)** — ~250 CC0 clips bulk-fill the moveset viewer. ✅ STAGED
5. **MediaPipe Face Landmarker (#17)** — Apache-2.0 capture emitting exactly the 52 blendshapes the face system wants.
6. **@pixiv/three-vrm (#13)** — MIT VRM runtime; delivered via the humanoid-map data approach on r147 UMD (see #13 note).
7. **KHR_physics_rigid_bodies exporter (#41)** — author Rapier colliders in Blender, kill hand-matching. ✅ PIPELINE-ADDED
8. **MPFB2 (#10)** — CC0 parametric bases multiply the roster. ✅ PIPELINE-ADDED (toolchain)
9. **Auto-Rig Pro (#9)** — ⛔ purchase-gated ($50); removes the slowest manual step per character.
10. **Poly Haven HDRIs (#29)** — CC0 image-based lighting via PMREM; biggest visual upgrade per hour, works with r147. ✅ STAGED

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
  platform rule; **CATS (#12)** "MIT" comes from the project's own site.
- **OpenPose (#22) and AMASS (#25) are the only hard commercial
  blockers.** FreeMoCap's AGPL-3.0 (#20) is safe as an external tool
  but must never be code-linked into the app.
- **Mixamo (#16)** is the easiest license trap: royalty-free *in a
  project*, but raw files may not be redistributed — bake only.

## Status log

- 2026-11-02 — Ledger created (Phase 1 of the Top-50 wiring lane).
  Counts: WIRED 0 / STAGED 4 / PIPELINE-ADDED 6 / STUDY-DOCUMENTED 40 = 50.
