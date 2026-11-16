# Third-party code and assets

Everything bundled is open source / properly licensed. No ripped, leaked, or teardown content.

| Component | Version | License | Where | Use |
|---|---|---|---|---|
| three.js | r147 | MIT | `vendor/three/` | Rendering, GLTF/FBX loaders, OrbitControls |
| fflate | — | MIT | `vendor/three/fflate.min.js` | FBX decompression |
| Rapier 3D (`@dimforge/rapier3d-compat`) | 0.21.0 | Apache-2.0 | `vendor/rapier/` (lazy-loaded) | Rigid-body ragdoll + fight physics |
| Matter.js | — | MIT | `vendor/matter-js/` | 2D demos |
| Hammer.js | — | MIT | `vendor/hammerjs/` | Gestures |
| marked | — | MIT | `vendor/marked/` | Drill markdown |
| Playwright (CI only, not shipped) | 1.57 | Apache-2.0 | GitHub Actions | Headless e2e tests |
| Quaternius character pack | — | CC0 | `examples/quaternius/` | Test models |

Scarlett and Madelyn: the user owns the rights to use them as test models (the license label in `content/models.json` is left as-is pending the owner's update).

In-house modules (`lab/core/*.js`, `lab/lab-*.js`) are original code ported from the owner's own repos
(Physics-sandbox-playground, Funnel-and-rod: only general physics; no sexual/physiology subsystems).
