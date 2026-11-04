# glTF ecosystem — v2 log (2026-11-02, this job)
## Rendered PWA load test — DONE, in a real browser (headless, SwiftShader)
- Test page: five-other-v2/gltf/meshopt-load-test.html (Three.js 0.160, GLTFLoader + MeshoptDecoder, vendored locally in vendor/three/ — CDN was blocked inside the test Chrome with ERR_TUNNEL_CONNECTION_FAILED, so local vendoring was required; the page does NOT depend on a CDN anymore).
- Browser: Chrome for Testing 141.0.7390.122, downloaded this job into five-other-v2/chrome-test/ (NOT a repo landing), driven by puppeteer-core with ANGLE SwiftShader flags (--use-angle=swiftshader, --enable-unsafe-swiftshader, --ignore-gpu-blocklist). Without those flags WebGL context creation failed in this VM (no GPU); with them it works.
- Result (meshopt-load-out.json): LOADED and rendered 2 frames.
  - Rendered: meshes 29, tris 76,005, verts 45,000, skins 29, animations 0, textures 0, drawCalls 31, renderedFrames 2, error null.
  - File validator (gltf-validator 2.0.0-dev.3.10, re-checked v1 report): 0 errors, 0 warnings, 5 infos; totalTriangleCount 75,785, totalVertexCount 44,832, drawCallCount 28, hasTextures false, animationCount 0. Small rendered-vs-validator differences (76,005 vs 75,785 tris) are counting/triangulation differences, not a load failure.
  - Screenshot: five-other-v2/gltf/meshopt-load.png — the figure renders, clay (no textures), small in frame (camera at z=5, figure ~1.6 m tall in the page's scale). Framing is not ideal, but load + render are proven, not assumed.
- Original astra.glb validator (for comparison): 78,667 tris, 46,376 verts. Meshopt therefore simplified ~3.4% of tris, and shrank the file 26.91 MB -> 5.09 MB (v1 measurement; file on disk now 4.9 MB).
- Draco: still NOT the route. Blender 5.2 Draco failed in v1 (libdraco.so.9 missing) and was not retried — Meshopt is the working route, and now it is render-proven.

## Phone-size assessment — FAILS the hero limit, so decision is clear
- Hero phone target (project rule): <=50,000 tris, 1K textures.
- Meshopt Astra: 75,785–76,005 tris = ~52% OVER the 50k limit. File size 4.9 MB is fine. Textures 0 (no texture pack, so it renders clay — same limit as the v1 demo).
- DECISION: phone candidate ONLY, NOT a replacement for the original. Do NOT land it as the shipped model, and do NOT land it at all until licence review is done (Astra is a SmutBase creator file, foxxo7D; its page licence was not re-checked in this job). The honest phone path for Astra remains body-mesh-only (32,314 tris, v1 measurement), which still needs its own render test.

## Licence review — NOT done
- Not re-checked here. Before any landing: re-read the SmutBase Astra page licence, confirm private-use scope, and confirm the Meshopt derivative (a compressed, slightly simplified copy) is within that scope for private use only. Until then the Meshopt file stays workspace-only.
