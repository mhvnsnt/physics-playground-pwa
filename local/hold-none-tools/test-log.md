# Test log — tools / prototypes / communities job, 2026-11-02

Plain record of what was actually run, on this VM, in this job.
Nothing here was pushed to GitHub. The parent pushes.

## Environment (checked 2026-11-02)

- Node v24.22.1, Python 3.12.3, ffmpeg 8.1.2, 4 CPUs, 7.7 GB RAM, no GPU.
- `blender`: command not found. Unreal Editor: not present.
- gltfpack 1.3 binary already in this folder; gltfpack-ubuntu.zip also present.
- npm installs for testing went to /tmp/pl-tools-test (NOT into this folder,
  so no node_modules is shipped with this job).

## Commands + real output

### 1. Node tests in this folder — 12 pass, 0 fail, 1 skipped

```
node --test prototypes.test.js yarn-smart-mediapipe.test.js rapier-drop.test.js
  PROTOTYPE spring: a poke settles back to rest, stays finite — PASS
  PROTOTYPE touch: nearest target inside 42px wins, outside goes to camera — PASS
  PROTOTYPE touch: tap / hold / drag / in-between press — PASS
  PROTOTYPE mocap: good clip passes, NaN / wrong joints / bad fps fail — PASS
  PROTOTYPE pipeline: steps run in TRIPPEDD order, failure names its step — PASS
  rapier (node:test version) — SKIPPED: package not installed on NODE_PATH
    (ESM import does not use NODE_PATH; the standalone script below is the real Rapier run)
  yarn-pattern: line, choice, set, jump all work; variable is remembered — PASS
  smart-objects: nearest free slot wins, claimed slot hidden, release frees it — PASS
  mediapipe map: 33 landmarks map to bones, low-visibility drops out, wrong count throws — PASS
  retarget maps: Mixamo and Manny cover the same 21 core bones; extra chains are jiggle-only — PASS
  glb inspect: real phone GLB parses, header size matches file size — PASS
  hs2 build-on: HS2 mod manager + plugin loader accept a Physique Lab physics pack — PASS
  tests 13, pass 12, fail 0, skipped 1
```

### 2. Rapier standalone (the real Rapier run) — PASS

```
cd /tmp/pl-tools-test && npm install @dimforge/rapier3d-compat   # version 0.21.0
cp <tools>/rapier-drop-standalone.mjs . && node rapier-drop-standalone.mjs
  drop y0= 5 y60= 0.44190317392349243 fell= true
  rest y= 0.49993014335632324 near 0.5? true finite= true
  RAPIER DROP TEST PASS
```
The workspace copy of this script is identical to the file that passed;
run it in a folder where the package is installed (see its header).

### 3. Existing HS2 tests — still pass (11/11)

```
node --test ../hs2-modding/test/*.test.js
  tests 11, pass 11, fail 0
```

### 4. glTF-Transform 4.5.1 + Khronos validator library 2.0.0-dev.3.10

```
npm install @gltf-transform/cli gltf-validator   # in /tmp/pl-tools-test
gltf-transform inspect ../phone-glbs/goldenthumbs_phone.glb
  generator: Khronos glTF Blender I/O v5.2.39; 1 scene; 1 mesh (CharacterMesh);
  1,306 vertices; 2,436 triangles; 1 skin; 0 materials; 0 textures
gltf-transform validate ../phone-glbs/goldenthumbs_phone.glb
  No errors found; 1 warning NODE_SKINNED_MESH_NON_ROOT (/nodes/706);
  1 info UNUSED_OBJECT (TEXCOORD_0)
validateBytes() via gltf-validator library on the same file
  issues numErrors 0, numWarnings 1, numInfos 1 (same warning + info)
gltf-transform validate <goldenthumbs shrunk with gltfpack -cc>
  No errors found; warnings: NODE_SKINNED_MESH_NON_ROOT + LOCAL_TRANSFORMS;
  info: EXT_meshopt_compression cannot be validated (expected, not a failure)
```

### 5. gltfpack 1.3 shrink (via shrink-glbs.js) — real numbers

```
goldenthumbs_phone.glb: 711,760 -> 171,920 bytes (-cc -kn), 75.8% smaller
scarlett_phone.glb:     739,108 -> 737,892 bytes (-cc -kn), 0.2% smaller
  (scarlett was already gltfpack-compressed: generator string "gltfpack 1.3")
```

### 6. GLB inspect (glb-inspect.js) — real numbers

```
goldenthumbs_phone.glb: glTF 2.0, header length == file size, 708 nodes,
  1 mesh, 1 skin, 1 animation, 0 materials, 0 textures, ~2,436 triangles
scarlett_phone.glb: glTF 2.0, header length == file size, 1,114 nodes,
  1 mesh, 1 skin, 1 animation, 3 materials, 2 textures, ~37,906 triangles,
  extensionsRequired: KHR_mesh_quantization, EXT_meshopt_compression
  (phone loader MUST set MeshoptDecoder for this file)
```

### 7. Blender scripts — syntax + selftest only (NOT Blender-run)

```
python3 blender/rigify-jiggle-setup.py --selftest
  PASS: present [breast_L, breast_R, belly], missing [butt_L, butt_R, hair, tail]
python3 blender/mhx-rig-check.py --selftest
  PASS: 100.0% coverage on a full MHX list, missing []
python3 -m py_compile blender/*.py   # OK
node --check *.js                    # OK for all 12 .js files in this folder
```

### 8. MediaPipe tasks-vision 1.2.0 — import only

```
npm install @mediapipe/tasks-vision   # in /tmp/pl-tools-test, version 1.2.0
import('@mediapipe/tasks-vision') -> exports include:
  FaceLandmarker, FilesetResolver, HandLandmarker, HolisticLandmarker, PoseLandmarker
NOT tested: model download, WASM load, webcam/phone camera, VIDEO-mode loop.
```

### 9. ffmpeg 8.1.2 — smoke test only

```
ffmpeg -f lavfi -i testsrc=duration=1:size=128x128:rate=30 smoke.mp4
  output 5.2 KB, H.264. No real user video processed in this job.
```

### 10. Unreal skeleton JSON — parses

```
python3 -m json.tool ../lyra/unreal-skeleton/PhysiqueLab.uproject  # OK
EngineAssociation 5.8; SmartObjects, GameplayStateTree, GameplayBehaviors
listed as enabled plugins (checklist only, not a built project).
```

### 11. Retarget maps — generated from Physique Lab's own skeleton file

```
python3: physique-lab-universal-skeleton.json -> retarget-maps.json
  Mixamo 21 bones, Manny 21 bones, identical core-bone keys: True
  unreal/ik-retarget-map.json chains built from the Manny names in that file.
```

## Explicitly NOT run (do not claim otherwise)

- Blender 5.2 (not installed): no Rigify generate, no Wiggle 2 run, no
  Diffeomorphic import, no DAZ import, no Blender export, no Blender render.
- Unreal Editor 5.8 (not present): no project open, no IK Rig/Retargeter
  asset, no Smart Object/StateTree build, no packaging.
- No phone test, no camera test, no Mixamo sign-in or download, no
  SmutBase/SFMLab/Open3DLab download, no Aura AI session, no live browser
  visit, no purchase, no GitHub push.
