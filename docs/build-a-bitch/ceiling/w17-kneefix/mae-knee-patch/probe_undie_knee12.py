"""Mae knee black-patch probe 12: deformed base positions at 120deg.

Dumps the EVALUATED (deformed) positions of every BaseModel vert within
0.35 m of the knee pivot, at rest and at 120deg, so two runs (patched
blend vs fresh GLB) can be compared vert-by-vert by index.

Usage: blender -b --factory-startup -noaudio --python probe_undie_knee12.py -- <BLEND_OR_GLB> <TOOLS_JSON> <OUT_JSON>
"""
import bpy, json, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, TOOLS_JSON, OUT = argv
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_ceiling-100-20261116/build/w17-knee-fix/tools/reference/docs/build-a-bitch/ceiling/w18/tools")
from corrective_toolkit import corrective_keys as ck

if SRC.lower().endswith(".glb"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
else:
    bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "mae-okyra-fans.json")))
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fans.get("armature", "")), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
base = bpy.data.objects["MaeOkyra_BaseModel"]
j = tools["joints"]["knee"]
child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
follower = j.get("follower")
bones = [child] + ([follower] if follower else [])
pivot_w = arm.matrix_world @ arm.pose.bones[child].head

def deformed_positions():
    deps = bpy.context.evaluated_depsgraph_get()
    ev = base.evaluated_get(deps)
    me = ev.to_mesh()
    return [tuple(round(c, 5) for c in v.co) for v in me.vertices], len(me.vertices)

# rest
bpy.context.view_layer.update()
rest, n = deformed_positions()
print("PROBE12 n base verts:", n, "pivot:", tuple(round(v, 3) for v in pivot_w))
# pose 120deg
saved = ck._snapshot_pose(arm, bones)
for b in bones:
    pb = arm.pose.bones[b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * 120)
    pb.rotation_euler = tuple(rot)
ck._update()
bpy.context.view_layer.update()
bent, _ = deformed_positions()
# knee-region verts (rest position within 0.35 m of pivot, world frame)
# rest positions here are OBJECT-space (mesh coords); pivot is world.
# Convert: base world matrix
mw = base.matrix_world
out = []
for i, (r, bpos) in enumerate(zip(rest, bent)):
    rw = mw @ Vector(r)
    if (rw - pivot_w).length <= 0.35:
        out.append({"idx": i,
                    "rest_world": [round(c, 5) for c in rw],
                    "bent_world": [round(c, 5) for c in (mw @ Vector(bpos))]})
print("PROBE12 knee-region verts (0.35 m):", len(out))
json.dump({"source": SRC, "pivot": [round(c, 5) for c in pivot_w],
           "n": len(out), "verts": out}, open(OUT, "w"))
ck._restore_pose(arm, saved)
print("PROBE12-DONE", OUT)
