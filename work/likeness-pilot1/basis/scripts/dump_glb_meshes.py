"""Dump every mesh of a GLB as an NPZ (world-space verts + tris) for identification.
blender -b --factory-startup -noaudio --python dump_glb_meshes.py -- <glb> <outdir>
"""
import sys, os, json
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, OUTDIR = argv[0], argv[1]
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.import_scene.gltf(filepath=SRC)
deps = bpy.context.evaluated_depsgraph_get()
import numpy as np
summary = []
for ob in bpy.data.objects:
    if ob.type != 'MESH':
        continue
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    vs = np.empty(len(me.vertices) * 3, dtype=np.float64)
    me.vertices.foreach_get("co", vs)
    vs = vs.reshape(-1, 3)
    mw = np.array(ob.matrix_world, dtype=np.float64)
    vw = vs @ mw[:3, :3].T + mw[:3, 3]
    tris = []
    for p in me.polygons:
        vi = list(p.vertices)
        for i in range(1, len(vi) - 1):
            tris.append([vi[0], vi[i], vi[i + 1]])
    name = ob.name
    np.savez_compressed(os.path.join(OUTDIR, name + ".npz"),
                        verts=vw.astype(np.float32),
                        faces=np.array(tris, dtype=np.int32))
    summary.append({"name": name, "verts": int(len(vw)),
                    "bbox_min": [round(float(v), 3) for v in vw.min(axis=0)],
                    "bbox_max": [round(float(v), 3) for v in vw.max(axis=0)]})
    ev.to_mesh_clear()
with open(os.path.join(OUTDIR, "_summary.json"), "w") as f:
    json.dump(summary, f, indent=1)
print("DUMPED", len(summary), "meshes")
