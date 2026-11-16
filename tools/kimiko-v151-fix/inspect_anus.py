"""Inspect v151-kiriko-v2jsc.blend for the anus rebuild.
Dumps: objects/meshes, shape keys + drivers, pelvis-region bones,
anus region geometry (hole or closed?), mesh scale, action fcurves.
Writes JSON to the same dir as this script (inspect_anus.json).
"""
import bpy, json, math, os
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inspect_anus.json")
rep = {"objects": [], "shape_keys": {}, "drivers": [], "bones_pelvis": [],
       "anus": {}, "scale": {}, "actions": {}, "materials": []}

# --- objects ---
for ob in bpy.data.objects:
    rep["objects"].append({"name": ob.name, "type": ob.type,
                           "parent": ob.parent.name if ob.parent else None})
    if ob.type == 'MESH':
        me = ob.data
        rep["materials"].append({"mesh": ob.name,
                                 "materials": [m.name if m else None for m in me.materials],
                                 "verts": len(me.vertices), "polys": len(me.polygons)})

# --- body mesh: find the mesh with the most verts (the body) ---
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
body = max(meshes, key=lambda o: len(o.data.vertices))
rep["body_mesh"] = body.name
me = body.data
# bounding box in world space
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
rep["scale"] = {"bbox_x": [min(xs), max(xs)], "bbox_y": [min(ys), max(ys)],
                "bbox_z": [min(zs), max(zs)],
                "height_m": max(zs) - min(zs),
                "width_m": max(xs) - min(xs), "depth_m": max(ys) - min(ys)}
# vertex groups
rep["vertex_groups"] = [vg.name for vg in body.vertex_groups]
# shape keys
if me.shape_keys:
    kb = me.shape_keys
    rep["shape_keys"]["mesh"] = body.name
    rep["shape_keys"]["keys"] = [{"name": k.name, "value": k.value,
                                  "has_driver": False} for k in kb.key_blocks]
    # drivers on shape keys
    if kb.animation_data:
        for fc in kb.animation_data.drivers:
            rep["drivers"].append({"data_path": fc.data_path,
                                   "expr": fc.driver.expression if fc.driver else None,
                                   "type": fc.driver.type if fc.driver else None})
    # mark which keys have drivers
    driven = set()
    for d in rep["drivers"]:
        # data_path like key_blocks["ButtSpread"].value
        if 'key_blocks["' in d["data_path"]:
            driven.add(d["data_path"].split('key_blocks["')[1].split('"]')[0])
    for k in rep["shape_keys"]["keys"]:
        k["has_driver"] = k["name"] in driven
rep["n_drivers_total"] = len(rep["drivers"])

# --- armatures / pelvis bones ---
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        arm = {"name": ob.name, "bones": []}
        for b in ob.data.bones:
            n = b.name.lower()
            if any(t in n for t in ("pelvis", "sacrum", "coccyx", "hip", "thigh",
                                    "spine", "butt", "anus", "perine", "ischi", "pubic")):
                arm["bones"].append({"name": b.name, "head_local": list(b.head_local),
                                     "tail_local": list(b.tail_local),
                                     "parent": b.parent.name if b.parent else None})
        rep["bones_pelvis"].append(arm)

# --- anus region: find verts near the anus landmark ---
# Previous agent measured anus landmark world y=+0.095 (rear=+Y in this bake).
# Search the body mesh for the lowest, most-rear verts in the cleft region:
# verts with |x| small, y near max (rear), z in the lower-torso band.
verts_world = []
for v in me.vertices:
    w = body.matrix_world @ v.co
    verts_world.append((w.x, w.y, w.z))
# cleft band: z between 0.75 and 1.05 m (hips), y > 0 (rear half)
cand = [(x, y, z) for (x, y, z) in verts_world if 0.70 < z < 1.10 and y > 0.0]
if cand:
    # the anus sits at the midline rear of the cleft: max y, |x| minimal
    cand.sort(key=lambda t: (-t[1], abs(t[0])))
    rep["anus"]["rear_most_cleft_verts"] = [{"x": round(x, 4), "y": round(y, 4),
                                             "z": round(z, 4)} for (x, y, z) in cand[:10]]
    # verts within 2 cm of the rearmost point: how many, and do they form a hole?
    rx, ry, rz = cand[0]
    near = [(x, y, z) for (x, y, z) in verts_world
            if abs(x - rx) < 0.02 and abs(y - ry) < 0.02 and abs(z - rz) < 0.02]
    rep["anus"]["landmark_guess"] = {"x": round(rx, 4), "y": round(ry, 4), "z": round(rz, 4)}
    rep["anus"]["verts_within_2cm"] = len(near)
    # hole check: edges among those verts — a real hole has boundary edges (1 poly)
    # count edges of the body mesh whose both verts are in the near set
    near_idx = set()
    for i, v in enumerate(me.vertices):
        w = body.matrix_world @ v.co
        if abs(w.x - rx) < 0.02 and abs(w.y - ry) < 0.02 and abs(w.z - rz) < 0.02:
            near_idx.add(i)
    bnd = 0
    from collections import Counter
    ec = Counter()
    for p in me.polygons:
        vs = list(p.vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ec[(min(a, b), max(a, b))] += 1
    for (a, b), c in ec.items():
        if c == 1 and a in near_idx and b in near_idx:
            bnd += 1
    rep["anus"]["boundary_edges_near_landmark"] = bnd
    rep["anus"]["hole_present"] = bnd > 0
    # aperture: with Anus Gape shape key at 1.0, how far do the cleft verts move?
    # (measured on the key's stored coordinates, not live evaluation)
    gape = None
    if me.shape_keys:
        for k in me.shape_keys.key_blocks:
            if k.name.lower().replace(" ", "") in ("anusgape", "anusspread", "anuswiden"):
                gape = k.name
                break
    rep["anus"]["gape_key_found"] = gape

# --- actions (Blender 5.x layered actions: layers -> strips -> channelbag) ---
def iter_fcurves(act):
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                cb = getattr(strip, "channelbag", None)
                if cb is None:
                    continue
                for f in cb.fcurves:
                    out.append(f.data_path)
    except Exception:
        pass
    return out

for act in bpy.data.actions:
    fc = iter_fcurves(act)
    try:
        fr = list(act.frame_range)
    except Exception:
        fr = None
    rep["actions"][act.name] = {"fcurves": len(fc),
                                "frame_range": fr,
                                "sample_paths": fc[:8]}
# active action on the rig
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE' and ob.animation_data and ob.animation_data.action:
        rep["active_action"] = {"armature": ob.name,
                                "action": ob.animation_data.action.name}

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("INSPECT DONE ->", OUT)
print("body:", rep["body_mesh"], "height_m:", round(rep["scale"]["height_m"], 3))
print("shape keys:", len(rep["shape_keys"].get("keys", [])),
      "drivers:", rep["n_drivers_total"])
print("anus landmark guess:", rep["anus"].get("landmark_guess"),
      "hole:", rep["anus"].get("hole_present"))
