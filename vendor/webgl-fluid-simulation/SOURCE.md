# SOURCE — WebGL-Fluid-Simulation

- **Upstream:** https://github.com/PavelDoGreat/WebGL-Fluid-Simulation
- **Pinned commit:** `a2d292931f19d9b3b9f564e23e6c32729d2121c3` (master HEAD, verified 2026-11-22 via gh api)
- **Licence:** MIT (LICENSE file vendored in this directory)
- **Pulled:** 2026-11-22, Lane G (PULL-WORKING-COMPLETE), whole repo except
  `.DS_Store` (macOS metadata file, not project content — excluded and logged
  here).
- **Files (13):** `.github/FUNDING.yml`, `LDR_LLL1_0.png`, `LICENSE`,
  `README.md`, `app_badge.png`, `dat.gui.min.js`, `gp_badge.png`,
  `iconfont.ttf`, `index.html`, `logo.png`, `promo_back.png`,
  `screenshot.jpg`, `script.js` — byte-identical to upstream at the pinned
  commit (verified by sha256 readback from main after merge).
- **What it is:** GPU Navier-Stokes stable-fluids solver running LIVE in
  WebGL (mobile too). Single `index.html` + `script.js`. The only true
  real-time in-browser fluid in the realism stack (REALISM-STACK §3 #3).
- **Limit, stated honestly:** 2D screen-space dye/velocity field, not 3D
  fluid on a body mesh. It is the live layer; hero fluids stay offline
  bakes (SPlisHSPlasH / FLIP) shipped as data.
- **Wiring point:** none yet — the live fluid layer is wired by a follow-up
  lane into the PWA's biology/fluids display. This directory is the vendored
  source of record; do not hand-edit `script.js` — re-pull on update.
