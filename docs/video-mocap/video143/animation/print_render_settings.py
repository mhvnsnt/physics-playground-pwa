#!/usr/bin/env python3
"""No-render diagnostic: print the scene settings that could trigger
a GPU/EGL init at render time. No save, no render."""
import bpy
sc = bpy.context.scene
print("ENGINE", sc.render.engine, flush=True)
try:
    print("CYCLES_DEVICE", sc.cycles.device, flush=True)
except Exception as e:
    print("CYCLES_DEVICE_ERR", e, flush=True)
print("DENOISE", sc.cycles.use_denoising, flush=True)
print("USE_COMPOSITING", sc.render.use_compositing, flush=True)
print("USE_SEQUENCER", sc.render.use_sequencer, flush=True)
print("USE_PERSISTENT", sc.render.use_persistent_data, flush=True)
print("RES", sc.render.resolution_x, sc.render.resolution_y,
      sc.render.resolution_percentage, flush=True)
print("CAMERA", sc.camera.name if sc.camera else None, flush=True)
print("WORLD", sc.world.name if sc.world else None,
      "USE_NODES", (sc.world.use_nodes if sc.world else None), flush=True)
if sc.world and sc.world.use_nodes:
    print("WORLD_NODES", [n.type for n in sc.world.node_tree.nodes], flush=True)
if sc.node_tree:
    print("COMP_NODES", [(n.type, n.name) for n in sc.node_tree.nodes], flush=True)
else:
    print("COMP_NODES none", flush=True)
print("VIEW_TRANSFORM", sc.view_settings.view_transform,
      "LOOK", sc.view_settings.look, flush=True)
print("GPENCIL_OBJS", [o.name for o in bpy.data.objects if o.type == 'GPENCIL'], flush=True)
print("LIGHTS", [(o.name, o.data.type) for o in bpy.data.objects if o.type == 'LIGHT'], flush=True)
print("DONE_SETTINGS", flush=True)
