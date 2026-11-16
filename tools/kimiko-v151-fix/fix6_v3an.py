"""Fix pass 6 for v151-kiriko-v3an.blend.

Fix-5 defects:
1. SAG OFFSET APPLIED WITH THE WRONG ROTATION. The bone parent_inverse
   cancels the pelvis bone's rotation (the child local space maps to
   world by pure translation), so the local offset must be the sag
   vector DIRECTLY, not Rinv @ sag. Fix-5 moved the tube UP 41 mm
   instead of DOWN 33 mm. Re-key the sag as a direct vector.
2. PROXY DRIVER STUCK AT 1.0 (evaluated value constant). Diagnose the
   driver, re-add it cleanly, verify via the evaluated proxy rim
   diameter (f1 ~8 mm, f63 ~25 mm).
3. COLLISION NEVER ENGAGED (skin opening still 2.4 mm at peak even
   with the proxy stuck fully open). Probe the cloth's collision
   settings, unhide the proxy (hidden objects may be skipped by the
   solver), raise its thickness_outer to 5 mm, re-bake, and measure
   whether the sim's anus-region verts actually move.

Writes fix6_v3an.json. Saves.
"""
import bpy, json, math, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix6_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"

# --- 0. probe the cloth collision settings ---------------------------
sim = bpy.data.objects[PELVIS_SIM]
cmod = next(m for m in sim.modifiers if m.type == 'CLOTH')
s = cmod.settings
coll_attrs = {}
for a in dir(s):
    if 'collis' in a.lower() or 'friction' in a.lower():
        try:
            coll_attrs[a] = getattr(s, a)
        except Exception:
            pass
rep["cloth_collision_settings"] = {k: (round(v, 4) if isinstance(v, float) else v)
                                   for k, v in coll_attrs.items()}
proxy = bpy.data.objects.get("ANUS_CollisionProxy")
if proxy is not None:
    pmod = next((m for m in proxy.modifiers if m.type == 'COLLISION'), None)
    rep["proxy_collision"] = {"thickness_outer": pmod.settings.thickness_outer,
                              "thickness_inner": pmod.settings.thickness_inner,
                              "hide_viewport": proxy.hide_viewport,
                              "hide_render": proxy.hide_render}
    # unhide in the viewport (the solver may skip hidden objects) and
    # thicken the collision shell so it reaches the skin
    proxy.hide_viewport = False
    pmod.settings.thickness_outer = 0.005
    rep["proxy_collision_fixed"] = {"thickness_outer": 0.005, "hide_viewport": False}

# --- 1. proxy driver: diagnose + re-add if broken --------------------
def proxy_rim_diameter(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = proxy.evaluated_get(dg)
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    xs = [v.x for v in vs]
    return round(max(xs) - min(xs), 4)


drv_info = {}
if proxy is not None:
    kb = proxy.data.shape_keys.key_blocks["ANUS_OPEN"]
    ad = proxy.data.shape_keys.animation_data
    if ad:
        for fc in ad.drivers:
            drv_info[fc.data_path] = {
                "expression": fc.driver.expression if fc.driver else None,
                "variables": [(v.name, v.type,
                               v.targets[0].id.name if v.targets and v.targets[0].id else None,
                               v.targets[0].data_path if v.targets else None)
                              for v in fc.driver.variables] if fc.driver else []}
    rep["proxy_driver_before"] = drv_info
    rep["proxy_rim_before"] = {"f1": proxy_rim_diameter(1),
                               "f63": proxy_rim_diameter(63)}
    # re-add the driver cleanly
    if ad:
        for fc in list(ad.drivers):
            if fc.data_path == 'key_blocks["ANUS_OPEN"].value':
                ad.drivers.remove(fc)
    drv = kb.driver_add("value").driver
    drv.type = 'SCRIPTED'
    var = drv.variables.new()
    var.name = "var"
    var.type = 'SINGLE_PROP'
    var.targets[0].id = rig
    var.targets[0].data_path = '["anus_relax"]'
    drv.expression = "var"
    rep["proxy_rim_after_redriver"] = {"f1": proxy_rim_diameter(1),
                                       "f63": proxy_rim_diameter(63),
                                       "f160": proxy_rim_diameter(160)}

# --- 2. sag re-key WITHOUT the rotation (direct world vector) ---------
def anus_centroid_eval(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    idx = eo.data.materials.find("AP_Anus-1")
    pts = [eo.matrix_world @ p.center for p in eo.data.polygons
           if p.material_index == idx]
    if not pts:
        return None
    return Vector((sum(v.x for v in pts) / len(pts),
                   sum(v.y for v in pts) / len(pts),
                   sum(v.z for v in pts) / len(pts)))


rest_anus = Vector((0.0, 0.0327, 0.9410))
rest_pelvis_head = Vector((0.0001, -0.0055, 1.1158))
sag = {}
for f in range(1, 161):
    ac = anus_centroid_eval(f)
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    sag[f] = ac - (rest_anus + (ph - rest_pelvis_head))
rep["sag_mm"] = {"f1": [round(v * 1000, 1) for v in sag[1]],
                 "f63": [round(v * 1000, 1) for v in sag[63]],
                 "f160": [round(v * 1000, 1) for v in sag[160]]}
key_frames = sorted(set(list(range(1, 161, 5)) + [63, 160]))
targets = [bpy.data.objects[n] for n in
           ("ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring", "ANUS_CollisionProxy")]
for ob in targets:
    base_loc = ob.location.copy()
    if ob.animation_data and ob.animation_data.action:
        act = ob.animation_data.action
        ob.animation_data.action = None
        bpy.data.actions.remove(act)
    for f in key_frames:
        # DIRECT vector: the bone parent_inverse cancels the bone rotation,
        # so the child's local space maps to world by pure translation.
        ob.location = base_loc + sag[f]
        ob.keyframe_insert(data_path="location", frame=f)
    ob.location = base_loc
rep["sag_keyframes_per_object"] = len(key_frames)

# --- 3. re-bake --------------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True

# --- 4. verify ---------------------------------------------------------
def rim_centre(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = bpy.data.objects["ANUS_CanalTube"].evaluated_get(dg)
    vs = [eo.matrix_world @ v.co for v in eo.data.vertices[:16]]
    c = Vector((sum(v.x for v in vs) / len(vs),
                sum(v.y for v in vs) / len(vs),
                sum(v.z for v in vs) / len(vs)))
    xs = [v.x for v in vs]
    return c, round(max(xs) - min(xs), 4)


def skin_opening(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    ac = anus_centroid_eval(frame)
    if ac is None:
        return None
    ec = Counter()
    for p in eo.data.polygons:
        vs = list(p.vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ec[(min(a, b), max(a, b))] += 1
    edge_verts = set()
    for (a, b), c in ec.items():
        if c == 1:
            edge_verts.add(a)
            edge_verts.add(b)
    near = [eo.matrix_world @ eo.data.vertices[i].co for i in edge_verts
            if (eo.matrix_world @ eo.data.vertices[i].co - ac).length < 0.03]
    if not near:
        return None
    xs = [v.x for v in near]
    ys = [v.y for v in near]
    return {"x_extent_m": round(max(xs) - min(xs), 4),
            "y_extent_m": round(max(ys) - min(ys), 4),
            "boundary_verts": len(near)}


ver = {}
for f in (1, 63, 160):
    rc, rd = rim_centre(f)
    ac = anus_centroid_eval(f)
    ver["frame_%d" % f] = {
        "tube_rim_centre": [round(v, 4) for v in rc],
        "tube_rim_diameter_m": rd,
        "anus_centroid_eval": [round(v, 4) for v in ac] if ac else None,
        "rim_to_anus_mm": round((rc - ac).length * 1000, 2) if ac else None,
        "skin_opening": skin_opening(f),
        "proxy_rim_m": proxy_rim_diameter(f)}
drv2 = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv2[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(bpy.data.objects["ANUS_CanalTube"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4),
        "proxy_open": round(proxy.data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
ver["driver_eval"] = drv2
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX6 DONE ->", SRC)
print("cloth collision settings:", rep["cloth_collision_settings"])
print("proxy rim after redriver:", rep.get("proxy_rim_after_redriver"))
print("verify:", json.dumps(ver, indent=1)[:1800])
