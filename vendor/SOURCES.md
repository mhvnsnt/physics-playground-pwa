# Vendored libraries

All libraries below are open-source, MIT-licensed. Dist files only (no build
tooling vendored). License files verified in each upstream repo at pull time
(2026-10-14).

## matter-js — 2D physics engine
- Source: https://github.com/liabru/matter-js
- License: MIT (c) Liam Brummitt and contributors — see `matter-js/LICENSE`
- File: `matter-js/matter.min.js` (official built dist, 0.20.x line)
- Used for: all DEMOS tab physics scenes (ragdoll, jiggle tower, zero-g orbit)

## hammer.js — touch gesture recognition
- Source: https://github.com/hammerjs/hammer.js
- License: MIT (c) 2011-2017 Jorik Tangelder (Eight Media) — see `hammerjs/LICENSE`
  (LICENSE.md verified in the upstream repo)
- File: `hammerjs/hammer.min.js` — the official **2.0.8 release build**
  (banner reads v2.0.7, the release's known quirk).
- IMPORTANT: do NOT rebuild from the repo's master branch — its ES6-class
  rewrite has an input-init regression (the `Input` constructor calls
  `init()` before subclasses set `evEl`/`evWin`, so no input listeners are
  ever attached and no gesture ever fires; verified empirically). The 2.0.8
  release build works correctly.
- Used for: tap / press / pan / pinch / swipe gesture system. Double-tap is
  disambiguated manually in app.js (320ms window), not via Hammer's
  multi-tap recognizer.

## marked — markdown parser
- Source: https://github.com/markedjs/marked (v18.1.1)
- License: MIT — see `marked/LICENSE`
- File: `marked/marked.min.js` — UMD/IIFE build bundled locally from the
  verified v18.1.1 source with esbuild (`src/marked.ts --format=iife
  --global-name=marked --minify`), because upstream v18 ships ESM-only.
  Verified: `marked.parse("# hi")` → `<h1>hi</h1>`.
- Used for: rendering the DRILLS tab markdown

## three.js r147 (MIT)
- Source: https://github.com/mrdoob/three.js (release r147)
- Files: vendor/three/three.min.js (UMD build), examples/js UMD loaders FBXLoader.js + GLTFLoader.js, examples/js/controls/OrbitControls.js, LICENSE (MIT).
- Why r147: last era shipping global-THREE UMD scripts (no ES-module build step, works from file:// and plain static hosting). FBXLoader needs the fflate global.
- Note: fflate@0.8.2 UMD (vendor/three/fflate.min.js, MIT, https://github.com/101arrowz/fflate) — required by FBXLoader for compressed binary FBX.

## meshoptimizer — MeshoptDecoder (EXT_meshopt_compression)
- Source: https://github.com/zeux/meshoptimizer (npm package meshoptimizer v1.3.0)
- License: MIT — see upstream LICENSE.md
- File: `three/meshopt_decoder.mjs` — ES-module decoder (Wasm embedded as base64).
  A module script in index.html assigns it to `window.MeshoptDecoder`;
  lab/lab.js and model-viewer.js pass it to `GLTFLoader.setMeshoptDecoder`.
- Used for: decoding meshopt-compressed character GLBs (Pond; Megami packed
  with gltfpack). Without it those files fail with "setMeshoptDecoder must be
  called before loading compressed files".
- RGBELoader.js: examples/js UMD loader from the same r147 release — Radiance .hdr (HDRI) loading for the Props & Scenes lab scenes.
## WebGL-Fluid-Simulation — live in-browser fluid (MIT)
- Source: https://github.com/PavelDoGreat/WebGL-Fluid-Simulation @ a2d292931f19d9b3b9f564e23e6c32729d2121c3
- License: MIT — see `webgl-fluid-simulation/LICENSE`
- Files: `webgl-fluid-simulation/index.html` + `script.js` (vendored whole 2026-11-22, Lane G, PULL-100%)
- Used for: live 2D fluid layer (biology/fluids display); full source log in `webgl-fluid-simulation/SOURCE.md`

## Motion-Matching — orangeduck (MIT)
- Source: https://github.com/orangeduck/Motion-Matching @ 57b7250e0d34a4e456a34d47e24c2f05fdcc711e
- License: MIT — see `tools/motion-matching/LICENSE`
- Files: `tools/motion-matching/` (code + resources whole except four prebuilt data .bins: database.bin 64MB, features.bin 5.7MB, latent.bin 6.8MB, projector.bin 3.3MB — regenerable via train scripts; blob POST resets above ~1.3MB through this egress)
- Used for: motion-matching query port into the PWA animation layer; full source log in `tools/motion-matching/SOURCE.md`