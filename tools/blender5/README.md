# tools/blender5 — Blender 5 side of the Funnel stack

See `docs/BLENDER5-STACK.md` for the full 10-piece map. This folder is
the authoring/bake half (pieces #1, #2, #7, #8); the browser half lives
in `lab/lab-funnel.js` + `lab/lab-autonomic.js`.

## 1. Pull Blender 5 back from the archive

`~/workspace/tools/` is archived (owner storing order, 2026-10-31).
Blender 5.2.3 lives in the GitHub release:

```bash
gh release download tools-archive-2026-10-31 --repo mhvnsnt/western-heart
# reassemble per the release's MANIFEST-tools.md:
#   .gz chunks:  gunzip | tar -x
#   .segNN files: cat in order, then extract
# Blender ends up at tools/blender/blender-5.2.3-linux-x64/blender
```

Headless runs on this VM need Xvfb + a clean PYTHONPATH:

```bash
xvfb-run -a env -u PYTHONPATH \
  ~/workspace/tools/blender/blender-5.2.3-linux-x64/blender -b \
  --python tools/blender5/funnel_setup.py -- --out funnel_rig.blend
xvfb-run -a env -u PYTHONPATH \
  ~/workspace/tools/blender/blender-5.2.3-linux-x64/blender -b funnel_rig.blend \
  --python tools/blender5/bake_and_export.py -- --out funnel_rig.glb
```

## 2. Optimize the GLB (piece #7 — Meshoptimizer / glTF-Transform)

```bash
# gltfpack (meshoptimizer) — quantization + Meshopt compression
gltfpack -i funnel_rig.glb -o funnel_rig.pack.glb
# or glTF-Transform:
#   npx @gltf-transform/cli optimize funnel_rig.glb funnel_rig.pack.glb
```

Keep the uncompressed original next to it; the PWA loads either, the
packed one is for release builds.

## 3. Textures → KTX2 (piece #8 — Basis Universal)

```bash
# any PNG/JPG textures baked out of Blender:
toktx --bcmp out.ktx2 texture.png        # BasisU ETC1S/UASTC -> KTX2
# or: kTX2 via glTF-Transform:  npx @gltf-transform/cli ktx2 in.glb out.glb
```

KTX2 textures ride the standard `KHR_texture_basisu` extension; the
PWA's GLTFLoader accepts them when a KTX2 loader is attached and falls
back to the embedded image otherwise.

## 4. Into the PWA

Import the GLB from the Lab tab (+ Import) or drop it under
`examples/` and register it like the existing examples. In the Funnel
Sandbox lab it can stand in as the collider source ("Model as funnel
collider"), and its `pwa_*` custom properties document the parameter
set it was authored with.
