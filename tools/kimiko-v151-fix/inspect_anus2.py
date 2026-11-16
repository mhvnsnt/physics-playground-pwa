"""Inspect pass 2 — target 'Kiriko Mesh' by name.
Dumps bbox/scale, full materials, shape keys + drivers, anus-region
hole check, vertex groups, action fcurves (channelbag(slot)), and the
hip/pelvis motion channel used as the relaxation driver.
Writes inspect_anus2.json next to this script.
"""
import bpy, json, os
from mathutils import Vector
from collections import Counter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inspect_anus2.json")
rep = {}

body = bpy.data.objects["Kiriko Mesh"]
me = body.data
bb = [body.matrix_world @ Vector(c) for c in body.bound_box]
xs = [v.x for v in bb]; ys = [v.y for v in bb]; zs = [v.z for v in bb]
rep["bbox"] = {"x": [round(min(xs), 4), round(max(xs), 4)],
               "y": [round(min(ys), max(ys))[0] if False else round(min(ys), 4), round(max(ys), 4)],
               "z": [round(min(zs), 4), round(max(zs), 4)],
               "height_m": round(max(zs) - min(zs), 4)}
rep["materials"] = [m.name if m else None for m in me.materials]
rep["n_verts"] = len(me.vertices)
rep["vertex_groups"] = sorted(vg.name for vg in body.vertex_groups)

# shape keys + drivers
sk = []
if me.shape_keys:
    kb = me.shape_keys
    driven = {}
    if kb.animation_data:
        for fc in kb.animation_data.drivers:
            driven[fc.data_path] = fc.driver.expression if fc.driver else ""
    for k in kb.key_blocks:
        dp = 'key_blocks["%s"].value' % k.name
        sk.append({"name": k.name, "value": round(k.value, 4),
                   "driver": driven.get(dp)})
    rep["shape_keys"] = sk
    rep["n_shape_keys"] = len(sk)
    rep["n_key_drivers"] = len(driven)
else:
    rep["shape_keys"] = []
    rep["n_shape_keys"] = 0

# anus region: verts near expected landmark (0, +0.09, ~1.0)
# find rearmost midline verts in the hip band z 0.90..1.08, |x|<0.06, y>0
world = [body.matrix_world @ v.co for v in me.vertices]
cand = [(i, w.x, w.y, w.z) for i, w in enumerate(world)
        if 0.90 < w.z < 1.08 and abs(w.x) < 0.06 and w.y > 0.0]
cand.sort(key=lambda t: (-t[2], abs(t[1])))
rep["anus_candidates"] = [{"i": i, "x": round(x, 4), "y": round(y, 4), "z": round(z, 4)}
                          for (i, x, y, z) in cand[:12]]
if cand:
    i0, rx, ry, rz = cand[0]
    rep["anus_landmark"] = {"i": i0, "x": round(rx, 4), "y": round(ry, 4), "z": round(rz, 4)}
    # verts within 1 cm and 2 cm
    for rad in (0.01, 0.02, 0.03):
        near = [i for i, w in enumerate(world)
                if abs(w.x - rx) < rad and abs(w.y - ry) < rad and abs(w.z - rz) < rad]
        rep["verts_within_%dmm" % int(rad * 1000)] = len(near)
    # boundary edges among verts within 2 cm
    near_idx = {i for i, w in enumerate(world)
                if abs(w.x - rx) < 0.02 and abs(w.y - ry) < 0.02 and abs(w.z - rz) < 0.02}
    ec = Counter()
    for p in me.polygons:
        vs = list(p.vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ec[(min(a, b), max(a, b))] += 1
    rep["boundary_edges_within_2cm"] = sum(
        1 for (a, b), c in ec.items() if c == 1 and a in near_idx and b in near_idx)
    rep["hole_present"] = rep["boundary_edges_within_2cm"] > 0
    # material of faces near the landmark
    mats = Counter()
    for p in me.polygons:
        vs = [me.vertices[i] for i in p.vertices]
        ws = [body.matrix_world @ v.co for v in vs]
        if any(abs(w.x - rx) < 0.02 and abs(w.y - ry) < 0.02 and abs(w.z - rz) < 0.02
               for w in ws):
            mats[me.materials[p.material_index].name if p.material_index < len(me.materials) else "?"] += 1
    rep["materials_near_anus"] = dict(mats)
    # which shape keys move the landmark verts the most?
    # (compare key coords vs basis for the near set)
    if me.shape_keys:
        basis = me.shape_keys.key_blocks[0]
        near_list = list(near_idx)
        moves = []
        for k in me.shape_keys.key_blocks[1:]:
            d = 0.0
            for i in near_list:
                d += (Vector(k.data[i].co) - Vector(basis.data[i].co)).length
            if d > 1e-6:
                moves.append({"key": k.name, "total_move_m": round(d, 5)})
        moves.sort(key=lambda m: -m["total_move_m"])
        rep["keys_moving_anus_region"] = moves[:12]

# actions via channelbag(slot)
def iter_fcurves(act):
    out = []
    try:
        slots = list(act.slots)
    except Exception:
        slots = [None]
    for layer in act.layers:
        for strip in layer.strips:
            cb = getattr(strip, "channelbag", None)
            if cb is None:
                continue
            for slot in slots:
                try:
                    bag = cb(slot) if slot is not None else cb()
                except Exception:
                    continue
                if bag is None:
                    continue
                for f in bag.fcurves:
                    out.append(f.data_path)
    return out

rep["actions"] = {}
for act in bpy.data.actions:
    fc = iter_fcurves(act)
    rep["actions"][act.name] = {"fcurves": len(fc),
                                "frame_range": [float(act.frame_range[0]),
                                                float(act.frame_range[1])],
                                "paths_sample": sorted(set(fc))[:10]}
    # hip/pelvis motion channel: pelvis location/rotation curves
    hip_paths = sorted(set(p for p in fc if "pelvis" in p.lower() or "hip" in p.lower()))
    rep["actions"][act.name]["hip_pelvis_paths"] = hip_paths[:20]

# sample the hip bone world Z over frames 1..160 from the v2 action
rig = bpy.data.objects["Kiriko"]
bpy.context.view_layer.objects.active = rig
act = bpy.data.actions.get("RETARGETED_TOP15_v151_kiriko_v2")
if act is not None:
    rig.animation_data.action = act
    scene = bpy.context.scene
    hip_samples = []
    for f in range(1, 161, 10):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pb = rig.pose.bones.get("pelvis")
        if pb is not None:
            w = rig.matrix_world @ pb.head
            hip_samples.append({"f": f, "pelvis_head_world": [round(v, 4) for v in w],
                                "pelvis_rot_euler": [round(v, 4) for v in pb.rotation_euler]})
    rep["pelvis_samples"] = hip_samples

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("INSPECT2 DONE ->", OUT)
print("bbox:", rep["bbox"])
print("materials:", rep["materials"])
print("n_shape_keys:", rep["n_shape_keys"], "n_key_drivers:", rep["n_key_drivers"])
print("anus landmark:", rep.get("anus_landmark"), "hole:", rep.get("hole_present"))
print("actions:", {k: v["fcurves"] for k, v in rep["actions"].items()})
