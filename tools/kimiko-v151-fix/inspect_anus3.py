"""Inspect pass 3 — the REAL anus (AP_Anus-1 faces), perineum, hip
oscillation signal, cloth binding state. Writes inspect_anus3.json.
"""
import bpy, json, os
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inspect_anus3.json")
rep = {}
body = bpy.data.objects["Kiriko Mesh"]
me = body.data
mw = body.matrix_world

def faces_of_material(matname):
    idx = me.materials.find(matname)
    if idx < 0:
        return []
    return [p for p in me.polygons if p.material_index == idx]

for mat in ("AP_Anus-1", "Gen-1", "Torso-6", "Torso-6_WET"):
    fs = faces_of_material(mat)
    if not fs:
        rep[mat] = {"faces": 0}
        continue
    pts = []
    for p in fs:
        pts.append(mw @ p.center)
    cx = sum(v.x for v in pts) / len(pts)
    cy = sum(v.y for v in pts) / len(pts)
    cz = sum(v.z for v in pts) / len(pts)
    xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
    rep[mat] = {"faces": len(fs),
                "centroid": [round(cx, 4), round(cy, 4), round(cz, 4)],
                "extent": {"x": [round(min(xs), 4), round(max(xs), 4)],
                           "y": [round(min(ys), 4), round(max(ys), 4)],
                           "z": [round(min(zs), 4), round(max(zs), 4)]}}

# hip location Y curve from the v2 action (all frames) — relaxation driver
rig = bpy.data.objects["Kiriko"]
act = bpy.data.actions.get("RETARGETED_TOP15_v151_kiriko_v2")
rep["hip_curve"] = {}
if act is not None:
    rig.animation_data.action = act
    scene = bpy.context.scene
    ys, xs, zs = [], [], []
    for f in range(1, 161):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pb = rig.pose.bones.get("hip")
        w = rig.matrix_world @ pb.head
        xs.append(round(w.x, 4)); ys.append(round(w.y, 4)); zs.append(round(w.z, 4))
    rep["hip_curve"] = {"x": xs, "y": ys, "z": zs,
                        "y_min": min(ys), "y_max": max(ys),
                        "x_min": min(xs), "x_max": max(xs)}
    # pelvis bone world head at f1/f80/f160 for the frame check
    rep["pelvis_head"] = {}
    for f in (1, 80, 160):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        pb = rig.pose.bones.get("pelvis")
        w = rig.matrix_world @ pb.head
        rep["pelvis_head"][str(f)] = [round(v, 4) for v in w]

# cloth / surface deform state on the body mesh
rep["modifiers"] = []
for m in body.modifiers:
    d = {"name": m.name, "type": m.type}
    if m.type == 'SURFACE_DEFORM':
        d["target"] = m.target.name if m.target else None
        try:
            d["is_bound"] = m.is_bound
        except Exception:
            d["is_bound"] = None
        d["falloff"] = getattr(m, "falloff", None)
        d["strength"] = getattr(m, "strength", None)
    if m.type == 'CLOTH':
        d["has_cloth"] = True
    rep["modifiers"].append(d)
# sim meshes: collision?
for name in ("Kiriko Mesh.pelvis_rear_sim", "Kiriko Mesh.belly_sim",
             "Kiriko Mesh.breast_L_sim", "Kiriko Mesh.breast_R_sim",
             "Kiriko Mesh.thigh_L_sim", "Kiriko Mesh.thigh_R_sim"):
    ob = bpy.data.objects.get(name)
    if ob is None:
        rep[name] = None
        continue
    mods = [{"name": m.name, "type": m.type} for m in ob.modifiers]
    rep[name] = {"mods": mods, "verts": len(ob.data.vertices)}

# spread action fcurves (what keys it animates)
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

for aname in ("RETARGETED_TOP15_v151_kiriko_v2_SPREAD", "Torso-6_WETAction"):
    a = bpy.data.actions.get(aname)
    if a is not None:
        rep[aname] = sorted(set(iter_fcurves(a)))

with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("INSPECT3 DONE ->", OUT)
for mat in ("AP_Anus-1", "Gen-1", "Torso-6"):
    print(mat, rep.get(mat))
print("hip Y range:", rep["hip_curve"].get("y_min"), "..", rep["hip_curve"].get("y_max"))
print("modifiers:", rep["modifiers"])
