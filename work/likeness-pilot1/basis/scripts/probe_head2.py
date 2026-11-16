"""Manual head extraction (fallback for Pond groups-cut and Megami GLB part).
blender -b --factory-startup -noaudio --python probe_head2.py -- <src> <model> <outdir> <mode> <meshname>
mode=groups: head = verts whose dominant vertex group matches head hints
mode=mesh:   head = whole mesh object <meshname> as-is
mode=box:    head = verts inside the world-space box given in env BOX
             (xmin,xmax,ymin,ymax,zmin,zmax, comma-separated)
"""
import sys, os, json
import bpy

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, MODEL, OUTDIR, MODE, MESHNAME = argv[0], argv[1], argv[2], argv[3], argv[4]
os.makedirs(OUTDIR, exist_ok=True)
if SRC.lower().endswith(".glb"):
    import subprocess
    bpy.ops.import_scene.gltf(filepath=SRC)
else:
    bpy.ops.wm.open_mainfile(filepath=SRC)

deps = bpy.context.evaluated_depsgraph_get()
ob = bpy.data.objects.get(MESHNAME)
assert ob is not None, "mesh %r not found" % MESHNAME
if os.environ.get("USE_ORIGINAL"):
    me = ob.data
    ev = None
else:
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
import numpy as np
vs = np.empty(len(me.vertices) * 3, dtype=np.float64)
me.vertices.foreach_get("co", vs)
vs = vs.reshape(-1, 3)
mw = np.array(ob.matrix_world, dtype=np.float64)
vw = vs @ mw[:3, :3].T + mw[:3, 3]

HEAD_HINTS = ("head", "face", "jaw", "chin", "nose", "eye", "brow",
              "cheek", "lip", "teeth")
# NOTE: deliberately no "ear" (substring-matches "forearm") and no "tongue"
# (tongue verts sit inside the mouth and would pollute the lip wrap).
info = {"model": MODEL, "source": SRC, "mesh": MESHNAME, "mode": MODE}
if MODE == "groups":
    groups = [g.name for g in ob.vertex_groups]
    info["vertex_groups"] = groups
    head_groups = [g for g in groups if any(h in g.lower() for h in HEAD_HINTS)]
    info["head_groups"] = head_groups
    # dominant group per vertex
    sel = np.zeros(len(vw), dtype=bool)
    for v in me.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            name = ob.vertex_groups[g.group].name
            if name in head_groups and g.weight > bw:
                best, bw = name, g.weight
        if best is not None:
            sel[v.index] = True
    info["group_cut_verts"] = int(sel.sum())
    idx = np.where(sel)[0]
elif MODE == "mesh":
    idx = np.arange(len(vw))
    info["whole_mesh_verts"] = int(len(idx))
elif MODE == "box":
    b = [float(x) for x in os.environ["BOX"].split(",")]
    sel = ((vw[:, 0] >= b[0]) & (vw[:, 0] <= b[1]) &
           (vw[:, 1] >= b[2]) & (vw[:, 1] <= b[3]) &
           (vw[:, 2] >= b[4]) & (vw[:, 2] <= b[5]))
    idx = np.where(sel)[0]
    info["box"] = b
    info["box_cut_verts"] = int(len(idx))
else:
    raise ValueError("unknown mode " + MODE)

remap = {int(old): i for i, old in enumerate(idx)}
faces = []
for p in me.polygons:
    vi = list(p.vertices)
    if all(v in remap for v in vi):
        faces.append([remap[v] for v in vi])
hv = vw[idx]
tris = []
for f in faces:
    for i in range(1, len(f) - 1):
        tris.append([f[0], f[i], f[i + 1]])
np.savez_compressed(os.path.join(OUTDIR, MODEL + "_head.npz"),
                    verts=hv.astype(np.float32),
                    faces=np.array(tris, dtype=np.int32))
info["head_verts"] = int(len(idx))
info["head_faces"] = len(faces)
info["head_tris"] = len(tris)
info["bbox_min"] = [round(float(v), 4) for v in hv.min(axis=0)]
info["bbox_max"] = [round(float(v), 4) for v in hv.max(axis=0)]
with open(os.path.join(OUTDIR, MODEL + "_probe2.json"), "w") as f:
    json.dump(info, f, indent=1)
if ev is not None:
    ev.to_mesh_clear()
print("PROBE2 DONE", MODEL, json.dumps(info))
