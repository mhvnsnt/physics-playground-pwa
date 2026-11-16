"""Contact verification (Worker A2b): on the BAKED work5, measure displacement
vs frame WITHOUT re-baking (uses the embedded cache saved by fix_v2b5).
Proves the displacement FOLLOWS the prop: ~baseline when withdrawn,
high at contact, falling on withdraw. Also logs the mean displacement
VECTOR direction at both contact frames (rear push must be -y, throat +y).
Writes verify_contact.txt. Saves NOTHING.
Usage: blender -b -t 1 -noaudio --python verify_contact.py (quiet window)."""
import bpy, json, os
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "verify_contact.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START verify_contact (work5, embedded cache)")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work5.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
scene = bpy.context.scene
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            log("CACHE", _o.name, "is_baked", _m.point_cache.is_baked,
                "frames", _m.point_cache.frame_start, _m.point_cache.frame_end,
                "disk", _m.point_cache.use_disk_cache)
baked = all(_m.point_cache.is_baked for _o in bpy.data.objects
            for _m in _o.modifiers if _m.type == "CLOTH")
if not baked:
    log("CACHE NOT BAKED on open — re-baking in memory")
    for _o in bpy.data.objects:
        for _m in _o.modifiers:
            if _m.type == "CLOTH":
                _m.point_cache.frame_start = 1
                _m.point_cache.frame_end = 240
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)
    log("REBAKE_DONE")

def eval_mesh_world(obj, frame):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    eo = dg.objects.get(obj.name)
    m = eo.to_mesh() if eo else obj.data
    mw = eo.matrix_world if eo else obj.matrix_world
    pos = [mw @ v.co for v in m.vertices]
    if eo:
        eo.to_mesh_clear()
    return pos

FRAMES = (1, 48, 84, 120, 121, 140, 168, 186, 204, 220, 240)
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    rest_w = [sim.matrix_world @ Vector(v.co) for v in sim.data.vertices]
    for fr in FRAMES:
        cur = eval_mesh_world(sim, fr)
        ds = [(cur[i] - rest_w[i]).length for i in range(len(rest_w))]
        log("DISP_TIME", a["name"], "fr", fr, "max", round(max(ds), 4),
            "mean", round(sum(ds) / len(ds), 4))
    fr = 84 if a["name"] == "throat" else 204
    cur = eval_mesh_world(sim, fr)
    vecs = [cur[i] - rest_w[i] for i in range(len(rest_w))]
    mean_v = sum(vecs, Vector((0, 0, 0))) / len(vecs)
    mags = [v.length for v in vecs]
    mi = max(range(len(mags)), key=lambda i: mags[i])
    log("DISP_VEC", a["name"], "fr", fr, "max_mag", round(mags[mi], 4),
        "max_vec", [round(v, 4) for v in vecs[mi]],
        "mean_vec", [round(v, 4) for v in mean_v])

log("VERIFY_CONTACT_DONE")
PROG.close()
