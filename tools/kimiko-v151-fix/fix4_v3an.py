"""Fix pass 4 for v151-kiriko-v3an.blend.

Two defects found by fix-3 verification:
1. The tube/rings are rigid to the pelvis bone but the SKIN sags ~30 mm
   in Z at peak sway (cloth) — the tube sat 30 mm above the skin's anus
   at f63/f160. Fix: Surface Deform on the tube + both rings, target
   pelvis_rear sim, with a vertex group fading with depth (rim follows
   the skin, ampulla stays rigid to the bone). Same proven pipeline.
2. The skin opening NARROWED at peak (2.4 mm) after the re-bake — the
   EAS ring's collision did not push the cloth. Likely cause: the loft
   builds faces pointing INWARD (for the canal view), so the collision
   surface is inside-out. Fix: flip the RINGS' faces outward (the tube
   keeps inward normals for the interior view; its Collision modifier is
   removed — the rings are the pushers, not the tube).

Then re-bake (bake_all) and verify: rim-to-anus, rim diameters, skin
opening, bone offsets, driver eval. Writes fix4_v3an.json. Saves.
"""
import bpy, json, os
from collections import Counter
from mathutils import Vector

SRC = "/home/hatch/workspace/models-do-top15/out/v151-kiriko-v3an.blend"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix4_v3an.json")
rep = {"source": SRC}
scene = bpy.context.scene
rig = bpy.data.objects["Kiriko"]
body = bpy.data.objects["Kiriko Mesh"]
PELVIS_SIM = "Kiriko Mesh.pelvis_rear_sim"

# --- 1. flip the rings' faces outward; drop the tube's collision ------
for name in ("ANUS_IAS_Ring", "ANUS_EAS_Ring"):
    ob = bpy.data.objects[name]
    me = ob.data
    for p in me.polygons:
        p.flip()
    me.update()
    rep["flipped_outward"] = rep.get("flipped_outward", []) + [name]
tube = bpy.data.objects["ANUS_CanalTube"]
for m in list(tube.modifiers):
    if m.type == 'COLLISION':
        tube.modifiers.remove(m)
        rep["tube_collision_removed"] = True

# --- 2. Surface Deform on tube + rings, depth-faded vertex group ------
# stations per object (s in m along the canal axis), in mesh order:
# tube: 9 stations x16 verts, then the top cap fan (17 verts)
# ias:  4 stations x16, then top cap ring (16) + bottom cap ring (16)
# eas:  4 stations x16, then top cap ring (16) + bottom cap ring (16)
STATIONS = {
    "ANUS_CanalTube": ([-0.002, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07],
                       0.01, 0.04),
    "ANUS_IAS_Ring": ([0.012, 0.02, 0.03, 0.037], 0.012, 0.037),
    "ANUS_EAS_Ring": ([0.002, 0.01, 0.016, 0.022], 0.002, 0.022),
}
sim = bpy.data.objects[PELVIS_SIM]
scene.frame_set(1)
bpy.context.view_layer.update()
sd_results = {}
for name, (stations, s_full, s_zero) in STATIONS.items():
    ob = bpy.data.objects[name]
    me = ob.data
    vg = ob.vertex_groups.get("follow_skin") or ob.vertex_groups.new(name="follow_skin")
    radial = 16
    for i, s in enumerate(stations):
        w = 1.0 if s <= s_full else (0.0 if s >= s_zero
                                     else 1.0 - (s - s_full) / (s_zero - s_full))
        for j in range(radial):
            vg.add([i * radial + j], w, "REPLACE")
    # cap verts: the verts after the station grid get the end station's weight
    n_grid = len(stations) * radial
    end_w = 1.0 if stations[-1] <= s_full else 0.0
    start_w = 1.0 if stations[0] <= s_full else 0.0
    # cap order in the loft: top cap first (end station), then bottom cap
    cap_counts = {"ANUS_CanalTube": [(17, end_w)],
                  "ANUS_IAS_Ring": [(16, end_w), (16, start_w)],
                  "ANUS_EAS_Ring": [(16, end_w), (16, start_w)]}[name]
    vi = n_grid
    for count, w in cap_counts:
        for k in range(count):
            vg.add([vi + k], w, "REPLACE")
        vi += count
    sd = ob.modifiers.new("SurfaceDeform_pelvis_rear", 'SURFACE_DEFORM')
    sd.target = sim
    sd.vertex_group = "follow_skin"
    sd.falloff = 4.0
    sd.strength = 1.0
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    sd_results[name] = bool(sd.is_bound)
    ob.select_set(False)
rep["surface_deform_on_anatomy"] = sd_results

# --- 3. re-bake (bake_all, proven call) -------------------------------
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
drv = {}
for f in (1, 63, 160):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    drv[str(f)] = {
        "anus_relax": round(rig["anus_relax"], 4),
        "tube_open": round(bpy.data.objects["ANUS_CanalTube"].data.shape_keys.key_blocks["ANUS_OPEN"].value, 4)}
ver["driver_eval"] = drv
rep["verify"] = ver

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=SRC)
with open(OUT, "w") as f:
    json.dump(rep, f, indent=1)
print("FIX4 DONE ->", SRC)
print("sd binds:", sd_results)
print("verify:", json.dumps(ver, indent=1)[:1800])
