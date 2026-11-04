# Face-rig pipeline — in-house ARKit shape generation (Top-50 #8)

**Status: WIRED+USED (in-house build).** The paid original (FACEIT,
$78–289) stays purchase-gated for the owner; this pipeline delivers its
core capability from free components and is what production uses.

## Behavior spec (studied from public material)

From the add-on's public docs/tutorials — the workflow, not the code:

1. Point the tool at a character head (landmark/template guided).
2. It generates the full **52 ARKit shape keys** with correct names.
3. Test expressions from preset sliders; adjust strength per shape.
4. Export (FBX/GLB) with the morphs; engines drive the names directly.

## Our implementation (free components combined)

| Piece | Component | License |
|---|---|---|
| Shape generation | `arkit_shapes.py` (this folder): head frame measured off the mesh (nose-tip facing detection, proportion anchors), one displacement field per ARKit action, smooth falloffs | repo |
| Naming contract | ARKit 52 canonical names = MediaPipe Face Landmarker's blendshape output names; `lab/core/face.js` normalizes incoming variants to these | Apache-2.0 (MediaPipe) |
| Expression presets | FACS-flavoured presets in the script (joy / surprise / blink / talk), mirroring the preset data shipped in `lab/core/humanoid.js` (v17) | repo |
| Runtime driving | Face lab + Morph Studio drive the exported morphs by name | repo (already shipped) |

## Run it

```bash
xvfb-run -a env -u PYTHONPATH $BLENDER -b \
  --python tools/blender5/face/arkit_shapes.py -- \
  --input scarlett.glb --out scarlett_arkit52.glb
# -> scarlett_arkit52.glb + scarlett_arkit52.arkit.json (registration sidecar)
```

Then validate the export with the pipeline gate
(`tools/blender5/validate_gltf.py`) and proof it: load the GLB, dial the
four presets, screenshot the face close-ups (see the Top-50 proofs dir).

## Honest limits

- The displacement fields are **proportion-template** based: every shape
  exists, is named correctly, and moves the right region the right way,
  but this is a production *first pass* — the same starting point the
  paid tool gives before its users sculpt-polish. Generated keys are
  flagged (`arkit_generated` custom property) for the polish pass.
- Meshes with separate eyeball/teeth objects: blink/squint move the head
  mesh's lid region; eyeball look shapes move the lid/eye-socket region
  only (eyeball rotation is a bone/UV concern handled by the Face lab's
  gaze controls, not morphs).
- L/R comes from auto-detected facing (nose tip). The sidecar JSON
  records the detection so a mirrored result is a one-flag re-run, not a
  silent error.
- Tongue shapes need a tongue mesh to matter; on heads without one the
  key exists and moves the mouth-floor region (harmless, standard).
