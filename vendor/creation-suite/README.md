# creation-suite (vendored)
Source: `mhvnsnt/western-heart` → `packages/creation-suite/src` (owner's original code, private/UNLICENSED, same owner).
Copied on 2026-10-14. Changes: imports point to `../three-esm-shim.mjs` (an ESM facade over the vendored three r147), and two marked "sandbox patch" lines in body.js:
- a canonical bone alias map, so Rigify, Auto-Rig Pro and Mixamo rigs map onto Hips, Spine, etc.
- zero morph normals for the procedural targets.
Nothing teardown-derived is included.
