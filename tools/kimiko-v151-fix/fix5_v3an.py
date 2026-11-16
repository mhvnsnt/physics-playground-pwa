"""Fix pass 5 for v151-kiriko-v3an.blend.

Fix-4's Surface Deform on the tube/rings was geometrically wrong (an
interior organ bound to a surface patch — the rim was dragged 225 mm
away and collapsed to 3.9 mm). Revert it. Replace it with two honest
mechanisms:
1. SAG OFFSET (measured, not guessed): the cloth sags the skin's anus
   ~30 mm in Z at peak sway while the bone stays put. Sample the
   evaluated anus centroid over all 160 frames, subtract the bone-driven
   position, and keyframe that sag vector onto the tube/rings (in the
   pelvis bone's local space) so the anatomy rides the skin.
2. COLLISION PROXY: the EAS ring's inside-out faces never pushed the
   cloth (skin opening stayed 2.4 mm at peak). Build a separate hidden
   proxy tube — radius = lumen + 1 mm, outward normals, driven by the
   same anus_relax — as the solid tissue obstacle the cloth feels.
   The rings' own Collision modifiers are removed.

Then re-bake (bake_all) and verify: rim-to-anus, rim diameters, skin
opening, driver eval. Writes fix5_v3an.json. Saves.
"""
import bpy, json, math, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix5_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"

# --- 1. remove the bad Surface Deforms + ring collisions --------------
for name in ("ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring"):
    ob = bpy.data.objects[name]
    for m in list(ob.modifiers):
        if m.type in ('SURFACE_DEFORM', 'COLLISION'):
            ob.modifiers.remove(m)
rep["removed_sd_and_collision"] = ["ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring"]

# --- 2. collision proxy (outward normals, hidden, lumen + 1 mm) -------
# canal axis, from the build (verge -> pelvis head, 12.3 deg forward)
C = Vector((0.0, 0.0327, 0.9410))
axis = Vector((-0.0001, -0.2138, 0.9769)).normalized()
X = Vector((1, 0, 0))
P = axis.cross(X).normalized()


def loft_out(name, stations, radial=16):
    """Outward-facing loft with Basis (rest) + ANUS_OPEN shape keys."""
    mesh = bpy.data.meshes.new(name)
    vr, vo, faces = [], [], []
    n = len(stations)
    for st in stations:
        ctr = C + axis * st["s"] + Vector((0, st.get("y_shift", 0.0), 0))
        for j in range(radial):
            th = 2 * math.pi * j / radial
            co, si = math.cos(th), math.sin(th)
            vr.append(ctr + X * (st["rx_rest"] * co) + P * (st["ry_rest"] * si))
            vo.append(ctr + X * (st["rx_open"] * co) + P * (st["ry_open"] * si))
    for i in range(n - 1):
        for j in range(radial):
            j2 = (j + 1) % radial
            a, b = i * radial + j, i * radial + j2
            c, d = (i + 1) * radial + j2, (i + 1) * radial + j
            faces.append((a, b, c, d))  # normal winding -> normals outward
    mesh.from_pydata(vr, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.shape_key_add(name="Basis", from_mix=False)
    sk = obj.shape_key_add(name="ANUS_OPEN", from_mix=False)
    for vi, v in enumerate(vo):
        sk.data[vi].co = v
    return obj


# proxy stations: tube's lower stations, radius = lumen + 1 mm
proxy_stations = []
for s, rx_r, ry_r, rx_o, ry_o in [
        (-0.002, 0.0030, 0.0012, 0.0115, 0.0115),
        (0.0, 0.0030, 0.0012, 0.0115, 0.0115),
        (0.01, 0.0032, 0.0015, 0.0110, 0.0110),
        (0.02, 0.0035, 0.0020, 0.0105, 0.0105),
        (0.03, 0.0040, 0.0025, 0.0100, 0.0100)]:
    proxy_stations.append({"s": s, "rx_rest": rx_r + 0.001, "ry_rest": ry_r + 0.001,
                           "rx_open": rx_o + 0.001, "ry_open": ry_o + 0.001})
proxy = loft_out("ANUS_CollisionProxy", proxy_stations)
proxy.hide_render = True
proxy.hide_viewport = True
mod = proxy.modifiers.new("ANUS_Collision", 'COLLISION')
mod.settings.thickness_outer = 0.002
mod.settings.thickness_inner = 0.001
# driver: ANUS_OPEN <- rig["anus_relax"]
sk = proxy.data.shape_keys.key_blocks["ANUS_OPEN"]
drv = sk.driver_add("value").driver
drv.type = 'SCRIPTED'
var = drv.variables.new()
var.name = "var"
var.type = 'SINGLE_PROP'
var.targets[0].id = rig
var.targets[0].data_path = '["anus_relax"]'
drv.expression = "var"
rep["proxy"] = {"stations": len(proxy_stations), "radius": "lumen + 1 mm",
                "hidden": True, "collision_thickness_m": 0.002}
# bone-parent the proxy at the REST pose
saved_action = rig.animation_data.action if rig.animation_data else None
rig.data.pose_position = 'REST'
scene.frame_set(1)
bpy.context.view_layer.update()
rest_pelvis_head = rig.matrix_world @ rig.pose.bones["pelvis"].head
bpy.ops.object.select_all(action='DESELECT')
proxy.select_set(True)
bpy.context.view_layer.objects.active = proxy
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
rig.data.bones.active = rig.data.bones["pelvis"]
bpy.ops.object.parent_set(type='BONE')
bpy.context.view_layer.update()
rep["proxy_parented_at_rest"] = proxy.parent_bone
rig.data.pose_position = 'POSE'
rig.animation_data.action = saved_action

# --- 3. measure the sag curve + keyframe it onto tube/rings/proxy ----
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
sag = {}
for f in range(1, 161):
    ac = anus_centroid_eval(f)
    scene.frame_set(f)
    bpy.context.view_layer.update()
    ph = rig.matrix_world @ rig.pose.bones["pelvis"].head
    bone_anus = rest_anus + (ph - rest_pelvis_head)
    sag[f] = ac - bone_anus
rep["sag_mm"] = {"f1": [round(v * 1000, 1) for v in sag[1]],
                 "f63": [round(v * 1000, 1) for v in sag[63]],
                 "f160": [round(v * 1000, 1) for v in sag[160]],
                 "max_abs_mm": round(max(v.length for v in sag.values()) * 1000, 1)}
# local-space direction: bone rotation is constant (-90 deg X), so the
# world->local rotation is constant; compute it once at rest
rig.data.pose_position = 'REST'
scene.frame_set(1)
bpy.context.view_layer.update()
pb_mat = rig.matrix_world @ rig.pose.bones["pelvis"].matrix
Rinv = pb_mat.inverted().to_3x3()
rig.data.pose_position = 'POSE'
# keyframe the sag onto tube/rings/proxy (every 5th frame + peak 63)
key_frames = sorted(set(list(range(1, 161, 5)) + [63, 160]))
targets = [bpy.data.objects[n] for n in
           ("ANUS_CanalTube", "ANUS_IAS_Ring", "ANUS_EAS_Ring", "ANUS_CollisionProxy")]
for ob in targets:
    base_loc = ob.location.copy()
    # clear any old location animation on these objects first
    if ob.animation_data and ob.animation_data.action:
        act = ob.animation_data.action
        ob.animation_data.action = None
        bpy.data.actions.remove(act)
    for f in key_frames:
        ob.location = base_loc + Rinv @ sag[f]
        ob.keyframe_insert(data_path="location", frame=f)
    ob.location = base_loc
rep["sag_keyframes_per_object"] = len(key_frames)

# --- 4. re-bake --------------------------------------------------------
scene.frame_start = 1
scene.frame_end = 160
scene.frame_set(1)
bpy.context.view_layer.update()
bpy.ops.ptcache.bake_all(bake=True)
print("CLOTH_BAKE_ALL_DONE")
rep["bake_done"] = True

# --- 5. verify ---------------------------------------------------------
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
        "skin_opening": skin_opening(f)}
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
print("FIX5 DONE ->", SRC)
print("sag mm:", rep["sag_mm"])
print("verify:", json.dumps(ver, indent=1)[:1800])
