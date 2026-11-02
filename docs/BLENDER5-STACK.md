# Blender 5 Full Stack — 10 Industry-Standard Pieces, Wired Into This PWA

The funnel/soft-body workflow end to end: author and bake in Blender 5,
ship as GLB, simulate live in the browser. Each piece: what it is,
license, and **where it is wired in this repo**.

| # | Piece | License | Wired where |
|---|---|---|---|
| 1 | **Blender 5 — Geometry Nodes + Simulation Nodes** (OpenVDB volumes, ACES color management) | GPL-3.0 (Blender); OpenVDB MPL-2.0 | `tools/blender5/funnel_setup.py` builds the funnel+rod rig with a Simulation Nodes zone + cloth/soft-body settings mirroring the PWA funnel parameters; `tools/blender5/bake_and_export.py` bakes and exports. Pull-back per `tools/blender5/README.md` (tools-archive-2026-10-31, mhvnsnt/western-heart) |
| 2 | **glTF 2.0 / GLB** (Khronos interchange format) | Format spec: Khronos, royalty-free | The PWA's only model format: GLTFLoader in `model-viewer.js` + `lab/lab.js`; `bake_and_export.py` exports GLB with the settings the loaders expect (Y-up, +Z forward, applied modifiers, morphs kept for face labs) |
| 3 | **Three.js WebGPU renderer** (WebGL2 fallback) | MIT | Upgrade path documented here; the PWA still runs its vendored three r147 UMD (`vendor/three/`) by design — do not swap in this lane. When the vendored build is next lifted, `WebGPURenderer` + `WebGLRenderer` fallback is the target, and labs only touch `ctx.THREE`, so the swap is contained to `lab/lab.js` + `model-viewer.js` setup |
| 4 | **Rapier WASM** (rigid bodies) | Apache-2.0 | **Already vendored + wired**: `vendor/rapier/rapier.mjs`, loaded by `lab/core/rapier-loader.js`, used by the ragdoll/fight labs. The Funnel lab's spawned balls are integrated in-lab instead — Rapier worlds are owned per-lab-lifecycle and the loader is a shared singleton; forcing the funnel balls through it would couple two labs' world teardown. Revisit if a shared Rapier world is ever introduced |
| 5 | **Jolt WASM** (second physics backend) | MIT | Documented swap-in backend following the pattern proven in `Physics-sandbox-playground-` (Rapier/Jolt backend switch). Not vendored here — the PWA's rigid-body needs are met by Rapier (#4) + Matter (2D demos); Jolt is the named replacement if Rapier's character controller ever limits the fight lab |
| 6 | **XPBD soft-body** (Extended Position Based Dynamics, Müller et al.) | Algorithm: published paper; implementation ours | `lab/core/xpbd.js` — drives the Soft Body lab solver switch, and the soft-body model the Funnel lab's mass-spring port follows |
| 7 | **Meshoptimizer / gltfpack + glTF-Transform** (mesh optimization) | MIT | Post-export step in `tools/blender5/README.md`: `gltfpack` (or glTF-Transform `optimize`) on every baked GLB before it enters `examples/` — the PWA's GLB size discipline (single-file pushes, phone decode) depends on it |
| 8 | **KTX2 / Basis Universal** (`KHR_texture_basisu` GPU textures) | Apache-2.0 (Basis), Khronos extension | Documented texture step in `tools/blender5/README.md`: textures baked in Blender are transcoded to KTX2 so phone GPUs sample them natively; loaders already accept the extension when present, uncompressed PNG/JPG remains the fallback |
| 9 | **Web Workers + WASM** (physics off the main thread) | Platform standard (WHATWG) | Pattern from Funnel's `workers/physics.worker.ts` + `hiveMind.worker.ts`: documented here as the offload path; the PWA currently integrates labs on the main thread at 60 Hz substeps (see FUNNEL-PORT-MAP #33/#34 for why), with Rapier (#4) as the WASM half of this piece already live |
| 10 | **WebGPU compute — WGSL spatial hash** | Platform standard (W3C) | Funnel's `src/shaders/spatialHash.wgsl` is the reference implementation for GPU particle/fluid collision, slated for the #3 renderer upgrade; until then the Fluid lab and the Funnel lab's fluid matrix run the CPU fallback (direct loops) — same parameters, documented in FUNNEL-PORT-MAP #18 |

## The loop, wired

1. Author in Blender 5 (`tools/blender5/funnel_setup.py`) — parameters
   match `lab/lab-funnel.js` (`P`) one-for-one by name.
2. Bake + export GLB (`tools/blender5/bake_and_export.py`).
3. Optimize: gltfpack + KTX2 (`tools/blender5/README.md`).
4. Drop the GLB into the PWA (Models import / `examples/`), where the
   Lab's XPBD (#6), Rapier (#4) and the ported Funnel sim take over —
   with the fixed free viewport the owner ordered.
