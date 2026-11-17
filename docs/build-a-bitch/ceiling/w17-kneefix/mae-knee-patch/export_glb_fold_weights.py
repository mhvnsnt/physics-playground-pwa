"""Mae knee patch, step 1: export the served GLB's base-mesh fold weights.

Fresh GLB import. Exports, for every MaeOkyra_BaseModel vert in the knee
fold zone (within 0.20 m of the leg_stretch.l pivot, back/-Y side): its
vertex index, rest position, and vertex-group weights. These are the
known-clean leg-bone weights (probe 2: thigh_stretch 0.437 / leg_stretch
0.406 / twists) that the fan build replaced with fan-bone weight in the
tools blend. Step 2 applies this table to the tools blend by rest-position
matching (immune to any vertex-index shift).
Usage: blender -b --factory-startup -noaudio --python export_glb_fold_weights.py -- <GLB> <OUT_JSON>
"""
import bpy, sys, json, math
from mathutils import Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT_JSON = argv[0], argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

arm = next(o for o in bpy.data.objects
           if o.type == 'ARMATURE' and "leg_stretch.l" in o.data.bones)
for pb in arm.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.update()

base = bpy.data.objects["MaeOkyra_BaseModel"]
pivot_w = arm.matrix_world @ arm.pose.bones["leg_stretch.l"].head
print("EXPORT pivot:", tuple(round(v, 4) for v in pivot_w))
print("EXPORT base verts:", len(base.data.vertices))

mw = base.matrix_world
verts = []
for i, v in enumerate(base.data.vertices):
    w = mw @ v.co
    if (w - pivot_w).length > 0.20:
        continue
    if w.y > pivot_w.y:
        continue  # back side only (the fold)
    groups = {base.vertex_groups[g.group].name: round(g.weight, 4)
              for g in v.groups if g.weight > 0.0}
    verts.append({"idx": i, "pos": [round(c, 5) for c in w],
                  "groups": groups})
print("EXPORT fold-zone base verts (0.20m, back): %d" % len(verts))
# sanity: mean leg-bone weights over the set
import collections
sums = collections.defaultdict(float)
for e in verts:
    for k, w in e["groups"].items():
        sums[k] += w
n = max(1, len(verts))
print("EXPORT mean weights:", {k: round(v / n, 3) for k, v in sorted(sums.items(), key=lambda kv: -kv[1])[:6]})

out = {"source_glb": GLB,
       "pivot": [round(c, 4) for c in pivot_w],
       "base_verts": len(base.data.vertices),
       "radius_m": 0.20,
       "verts": verts}
with open(OUT_JSON, "w") as f:
    json.dump(out, f, indent=1)
print("EXPORT-DONE", OUT_JSON)
