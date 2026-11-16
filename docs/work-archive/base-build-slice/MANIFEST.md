# Base build slice — manifest (staged only, nothing pushed, no cache bump)

## Files
- [BASE-STUDY.md](sandbox://workspace/base-build-slice/BASE-STUDY.md) — deep study per base
  game (Honey Select 2, Koikatsu Party, VR Kanojo, VR Paradise, Lyra) with the
  Physique Lab equivalent for each system, plus the on-top catalog summary.
- [index.html](sandbox://workspace/base-build-slice/index.html) — the playable slice:
  boot → world-first main menu → character pick → live world, Studio-lite
  (camera/light presets, scene save/load), tap poke with reaction, drag orbit,
  pinch zoom, double-tap frame, arrow-key / on-screen movement, pause,
  settings with real controls. Fight appears only as a secondary activity.
- [qhala.glb](sandbox://workspace/base-build-slice/qhala.glb) — Qhala complete phone
  GLB (30,880,812 bytes, the landed v54 file), with her AUTHORED_LIFE clip.
  Copied, not moved; the original in ~/workspace/qhala-complete-100/ is untouched.
- vendor/three/ — Three.js 0.160.0 vendored locally (MIT) because the VM's
  browser cannot reach the CDN (verified: fetch fails in-browser while curl
  from the VM succeeds). Files: three.module.js, addons/controls/
  OrbitControls.js, addons/loaders/GLTFLoader.js, addons/utils/
  BufferGeometryUtils.js.
- proof/ — captures (see below) plus diag pages used to find the two
  environment blockers (CDN unreachable in-browser; WebGL unavailable until
  SwiftShader flags are used).

## How to run it (local only)
1. Serve this folder: `python3 -m http.server 8931` from inside it.
2. Open http://localhost:8931/index.html in a browser with WebGL.
   Headed Chromium on this VM needs: `--use-angle=swiftshader
   --enable-unsafe-swiftshader` (without those, WebGL reports NONE and the
   model can never appear). The live phone is the real target; this VM's
   browser is only a proof harness.

## What is playable in the slice vs staged
- Playable in code (needs a WebGL-capable browser to see): Lyra flow,
  Qhala idling on her own clip, poke reaction, orbit/zoom/frame, Studio-lite
  presets + save/load, one-window rule, pause, movement, settings.
- Staged, not in this slice: maker sliders wired to morphs, multi-character
  Studio scenes and timelines, prop parenting, gaze pass, full relationship
  ladder UI, building push-out and neighbour switch bound into the slice UI,
  real-phone load check.

## Known environment limits (measured, not guessed)
- The VM browser cannot fetch the CDN, so Three.js is vendored here.
- WebGL needs SwiftShader flags on this VM; without them the canvas is dead.
- Qhala complete GLB parse in this VM browser is slow (1463-joint skins,
  4396-channel clip); see the proof section of the parent report for the
  measured load result in this run. If the model does not appear in this
  VM browser, that is a VM-browser limit to report, not a reason to swap
  in a silhouette — the slice never substitutes a fake figure.
