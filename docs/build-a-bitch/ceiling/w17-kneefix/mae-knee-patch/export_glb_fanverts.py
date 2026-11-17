"""Export GLB leg-bone weights for the 192 remaining knee-fan verts (probe 11).

Usage: blender -b --factory-startup -noaudio --python export_glb_fanverts.py -- <GLB> <FAN_JSON> <OUT_JSON>
Dumps, per index: rest position + all non-fan vertex-group weights.
"""
import bpy, json, sys

argv = sys.argv[sys.argv.index("--") + 1:]
GLB, FAN_JSON, OUT = argv
want = {v["idx"] for v in json.load(open(FAN_JSON))["verts"]}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
base = bpy.data.objects["MaeOkyra_BaseModel"]
mesh = base.data
print("EXPORT base verts:", len(mesh.vertices), "want:", len(want))
verts = []
missing = []
for idx in sorted(want):
    if idx >= len(mesh.vertices):
        missing.append(idx)
        continue
    v = mesh.vertices[idx]
    w = {}
    for g in base.vertex_groups:
        if "fan" in g.name:
            continue
        try:
            val = g.weight(idx)
        except RuntimeError:
            val = 0.0
        if val > 0.0005:
            w[g.name] = round(val, 4)
    verts.append({"idx": idx, "pos": [round(c, 5) for c in v.co], "weights": w})
print("EXPORT exported:", len(verts), "missing:", missing)
print("EXPORT sample:", verts[0] if verts else None)
json.dump({"source_glb": GLB, "n": len(verts), "verts": verts}, open(OUT, "w"), indent=1)
print("EXPORT-DONE", OUT)
