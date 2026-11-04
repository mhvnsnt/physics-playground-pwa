# First REAL model demo — Astra

## What this is (plain language)
A real downloaded character, Astra, rigged and moving — not the canvas stand-in,
not the rubber-ball video, not a text chart.

## Real model
- Astra (Valorant), creator foxxo7D, via SmutBase
- Local source: `foxxo7d_astra_gndIjvl.blend`, 14 MB, Blender 3.2 rig
- Rigify armature `Armature_Astra`, 1,099 bones; 22 exported meshes; 43,474 polygons
- Body mesh alone: 16,188 verts / 16,334 polys, 242 shape keys
- Converted with Blender 5.2.0 LTS (official Linux tarball, verified `blender --version`)
  to `astra.glb` (26.9 MB, static) and `astra_animated.glb` (29.6 MB, with animation)

## Real animation
- Western Heart move: TOBI u+1,2 (T3 hwoarang r46), from
  `content/movesets/tobi.json` in mhvnsnt/physics-playground-pwa
  — damage 11, startup 0.183 s, active 0.05 s, recovery 0.667 s
- Blender action: `TOBI_u_1_2_WHtimed`, 60 fps, frames 1-60
  (windup 1-11, strike 12-14, recovery 15-54, loop at 60)
- HONEST LIMIT: the skeletal keyframes were authored in Blender and timed to the
  real Western Heart frame data. They are NOT the original Western Heart motbin
  skeletal data — that bank is not in the PWA repo. The Tobi/Ryusan GLB embedded
  clip `CMU135_04_boxing` is the next swap-in, once a real GLB download is possible
  (Tobi.glb 4,119,856 bytes, Ryusan.glb 2,121,260 bytes, Scarlett.glb 20,732,212 bytes,
  Madelyn.glb 6,826,020 bytes, Pond.glb 7,053,488 bytes — all confirmed present in
  examples/ in the repo; the MCP text tool only returns a tokenised raw URL, which
  this agent could not use, so no WH GLB was downloaded here).

## Jiggle
- Physique Lab chains: breast, butt, thigh, belly, hair, tail, skirt
- Demo page (`index.html`) drives breast.L/R and Butt.L/R bones with a Verlet spring
  using the lab defaults: stiffness 60, damping 1.4
- Blender video uses lagged secondary-motion keyframes on breast/butt bones
  (frames 30 and 45, opposite phase, decaying) — labelled in the video note below

## Video
- `astra-demo.mp4`: Blender Cycles CPU render, clay override material, dark background
- CLAY, NOT TEXTURED: all 40 Astra texture image files are missing from the local
  download (paths point to a `textures/` folder that was never downloaded; the
  163.85 MB SmutBase texture pack was not in the local file). The original materials
  render black/transparent without them, so the video uses one flat clay material.
  This is a motion proof, not a texture proof.
- Blender headless rendering on this VM: Eevee/Workbench fail (EGL, no GPU), and
  the .blend's compositing was enabled with no output node, which produced black
  frames until compositing was disabled. That diagnosis is recorded here so the
  next render does not repeat it.

## Files to land in mhvnsnt/physics-playground-pwa (DO NOT push from this task)
- `real-model-demo/index.html` -> `lab/real-model-demo.html` (needs astra_animated.glb beside it)
- `real-model-demo/astra_animated.glb` -> `lab/real-model-demo-astra.glb` (29.6 MB — over the
  16 MiB snapshot-push limit, so it needs Git LFS, a release asset, or a direct upload,
  not the snapshot push tool)
- `real-model-demo/astra-demo.mp4` -> `docs/real-model-demo-astra.mp4` (or a release asset if too large)
- `real-model-demo/README.md` -> `docs/real-model-demo.md`
- Do NOT land: the 367 MB Blender tarball, the original .blend downloads in browser_downloads/,
  any model files from other downloads, cookies, or keys.

## Still NOT done
- Phone-size version (decimation / LODs) — 43,474 polys, 29.6 MB GLB is too heavy for phone as-is
- Texture pack (163.85 MB Astra textures) — not downloaded, not verified
- Swap in the real Tobi/Ryusan embedded clip CMU135_04_boxing
- Phone touch test of the demo page, Unreal import test, user preview confirmation
- Profile: no measured Physique Lab profile for Astra yet (defaults only, unmeasured)
