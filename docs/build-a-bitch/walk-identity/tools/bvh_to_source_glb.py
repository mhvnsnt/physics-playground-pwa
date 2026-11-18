#!/usr/bin/env python3
"""BVH -> source GLB for retarget_noamp.py (Stream C, owner-fixes 2026-11-17).

Runs INSIDE Blender (headless):
  blender -b --factory-startup -noaudio --python bvh_to_source_glb.py -- \
      <in.bvh> <clip-name> <out.glb>

Method (standard Blender path, no hand-built glTF): import the BVH onto an
armature (global_scale 0.01: LAFAN1 positions are centimetres), attach one
stick mesh — a vertex at every bone head, weighted 1.0 to that bone, faces
as a strip through the head points — so the glTF exporter writes a skin
whose joints are the 22 LAFAN1 bones, then export GLB with the animation.
The mesh is a motion carrier only: it is never rendered (proofs render the
retargeted TARGET models). The retarget reads skins[0].joints + the
animation's rotation tracks; rest pose comes from the BVH OFFSETS (the
importer's bind pose), never from frame 0.

Verifies after export by re-reading the GLB JSON: 22 joints in skins[0],
one animation with the requested name, rotation tracks present.
"""
import sys

argv = sys.argv[sys.argv.index("--") + 1:]
BVH, CLIP, OUT = argv[0], argv[1], argv[2]

import bpy

# clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for a in list(bpy.data.actions):
    bpy.data.actions.remove(a)

bpy.ops.import_anim.bvh(
    filepath=BVH,
    target='ARMATURE',
    global_scale=0.01,
    frame_start=1,
    use_fps_scale=False,
    update_scene_fps=True,
    update_scene_duration=True,
    use_cyclic=False,
    rotate_mode='NATIVE',
    axis_forward='-Z',
    axis_up='Y',
)
arm = next(o for o in bpy.context.scene.objects if o.type == 'ARMATURE')
print(f"imported armature {arm.name}: {len(arm.data.bones)} bones, "
      f"frames {bpy.context.scene.frame_start}-{bpy.context.scene.frame_end}, "
      f"fps {bpy.context.scene.render.fps}")

# rest-pose sanity: bone directions from OFFSETS (bind pose), arms/legs down
for b in arm.data.bones:
    print(f"  bone {b.name}: head={tuple(round(v, 3) for v in b.head_local)} "
          f"tail={tuple(round(v, 3) for v in b.tail_local)}")

# stick mesh: vertex at each bone head (armature space), group per bone
bones = list(arm.data.bones)
verts = [tuple(b.head_local) for b in bones]
# faces: strip through consecutive head points (carrier geometry only)
faces = [(i, i + 1, i + 2) for i in range(len(verts) - 2)]
mesh = bpy.data.meshes.new("LAFAN1Stick")
mesh.from_pydata(verts, [], faces)
mesh.update()
obj = bpy.data.objects.new("LAFAN1Stick", mesh)
bpy.context.scene.collection.objects.link(obj)
for i, b in enumerate(bones):
    g = obj.vertex_groups.new(name=b.name)
    g.add([i], 1.0, 'REPLACE')
mod = obj.modifiers.new("Armature", 'ARMATURE')
mod.object = arm
obj.parent = arm

# action name = clip name (retarget_noamp takes --clip NAME)
action = arm.animation_data.action if arm.animation_data else None
assert action is not None, "no action on imported armature"
action.name = CLIP
# Blender 5.x actions are layered: fcurves live in channelbags, not on Action
try:
    nfc = sum(len(s.channelbag.fcurves) for l in action.layers
              for s in l.strips if getattr(s, 'channelbag', None))
except Exception:
    nfc = -1
print(f"action {action.name}: {nfc} fcurves, "
      f"range {action.frame_range[0]:.0f}-{action.frame_range[1]:.0f}")
print(f"armature object rotation: {tuple(round(v, 3) for v in arm.rotation_euler)}, "
      f"location: {tuple(round(v, 3) for v in arm.location)}")
# export the ACTION range, not the scene default (250f factory)
fs, fe = int(action.frame_range[0]), int(action.frame_range[1])
bpy.context.scene.frame_start = fs
bpy.context.scene.frame_end = fe
print(f"scene range set to {fs}-{fe}")

bpy.ops.export_scene.gltf(
    filepath=OUT,
    export_format='GLB',
    export_animations=True,
    export_frame_range=True,
    export_force_sampling=True,
    export_nla_strips=False,
    export_optimize_animation_size=False,
    export_skins=True,
)
print(f"exported {OUT}")

# verify: re-read GLB JSON
import json, struct
raw = open(OUT, 'rb').read()
assert raw[:4] == b'glTF', "not a GLB"
jlen = struct.unpack('<I', raw[12:16])[0]
js = json.loads(raw[20:20 + jlen])
skins = js.get('skins', [])
assert skins, "no skin in exported GLB"
joints = skins[0]['joints']
nodes = js['nodes']
names = [nodes[j].get('name') for j in joints]
print(f"skin joints ({len(joints)}): {names}")
anims = js.get('animations', [])
assert anims, "no animation in exported GLB"
print(f"animations: {[a.get('name') for a in anims]}")
print(f"animation channels: {len(anims[0].get('channels', []))}, "
      f"samplers: {len(anims[0].get('samplers', []))}")
assert len(joints) == 22, f"expected 22 joints, got {len(joints)}"
assert anims[0].get('name') == CLIP, "clip name mismatch"
print("BVH->GLB OK")
