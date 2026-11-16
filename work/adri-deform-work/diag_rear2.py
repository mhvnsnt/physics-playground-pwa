"""Rear diagnosis follow-up (Worker A2b): prop animation structure + orientation
ground truth + displacement VECTORS. Writes diag_rear2.txt. Saves NOTHING.
Usage: blender -b -t 1 -noaudio --python diag_rear2.py (quiet window only)."""
import bpy, json, os, math
from mathutils import Vector

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "diag_rear2.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

def mem(tag):
    try:
        for line in open("/proc/self/status"):
            if line.startswith("VmRSS:"):
                log("MEM", tag, line.split()[1], "kB"); return
    except Exception:
        pass

log("START diag_rear2 (work4)")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work4.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
scene = bpy.context.scene
prop = bpy.data.objects["Prop_DoubleEnder"]

# --- 1. action structure: layers / strips / slots / fcurves ---
log("== ACTION STRUCTURE ==")
ad = prop.animation_data
log("anim_data action", ad.action.name if ad and ad.action else None,
    "slot", ad.action_slot.handle if ad and ad.action_slot else None,
    "drivers", len(ad.drivers) if ad else 0)
if ad:
    for d in ad.drivers:
        log("DRIVER", d.data_path, d.array_index, d.driver.type if d.driver else None)
act = ad.action if ad else None
if act is not None:
    log("ACTION", act.name, "is_legacy?", getattr(act, "is_legacy", "n/a"),
        "layers", len(getattr(act, "layers", [])),
        "slots", len(getattr(act, "slots", [])))
    for sl in getattr(act, "slots", []):
        log(" SLOT", "handle", sl.handle)
    for li, layer in enumerate(getattr(act, "layers", [])):
        log(" LAYER", li, layer.name, "strips", len(layer.strips))
        for si, strip in enumerate(layer.strips):
            log("  STRIP", si, strip.type)
            if strip.type == "KEYFRAME":
                for slot in getattr(act, "slots", []):
                    try:
                        cb = strip.channelbag(slot)
                        fcs = list(cb.fcurves)
                    except Exception as e:
                        log("   channelbag(slot) FAIL", slot.handle, repr(e)[:100])
                        continue
                    log("   channelbag slot", slot.handle, "n_fcurves", len(fcs))
                    for fc in fcs:
                        keys = [(round(k.co.x), round(k.co.y, 3)) for k in fc.keyframe_points]
                        log("   FCURVE", fc.data_path, fc.array_index, keys)
                # also try no-arg channelbag
                try:
                    cb = strip.channelbag()
                    log("   channelbag() no-arg n_fcurves", len(list(cb.fcurves)))
                except Exception as e:
                    log("   channelbag() no-arg FAIL", repr(e)[:100])
log("PROP rotation_mode", prop.rotation_mode,
    "rot_euler_deg", [round(math.degrees(v), 1) for v in prop.rotation_euler],
    "scale", [round(v, 3) for v in prop.scale])

# --- 2. evaluated orientation + location per frame (ground truth) ---
log("== PROP EVAL ORIENTATION ==")
for fr in (1, 48, 84, 120, 121, 140, 168, 186, 204, 220, 240):
    scene.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    eo = dg.objects.get(prop.name)
    mw = eo.matrix_world
    # local X axis in world = first column of rotation part; local -X tip world pos
    xax = Vector((mw[0][0], mw[1][0], mw[2][0]))
    yax = Vector((mw[0][1], mw[1][1], mw[2][1]))
    tip_minus_x = mw.translation + xax * (-0.1565)
    tip_plus_x = mw.translation + xax * (0.1874)
    log("PROP_ORIENT fr", fr, "loc", [round(v, 3) for v in mw.translation],
        "localX->world", [round(v, 2) for v in xax],
        "localY->world", [round(v, 2) for v in yax],
        "tip-X", [round(v, 3) for v in tip_minus_x],
        "tip+X", [round(v, 3) for v in tip_plus_x])

# --- 3. bake + displacement VECTORS ---
log("REBAKING cloth 1-240 ...")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            _m.point_cache.frame_start = 1
            _m.point_cache.frame_end = 240
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)
mem("after_bake")
log("BAKE_DONE")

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

for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    rest_w = [sim.matrix_world @ Vector(v.co) for v in sim.data.vertices]
    fr = 84 if a["name"] == "throat" else 204
    cur = eval_mesh_world(sim, fr)
    vecs = [cur[i] - rest_w[i] for i in range(len(rest_w))]
    mags = [v.length for v in vecs]
    mi = max(range(len(mags)), key=lambda i: mags[i])
    mean_v = sum(vecs, Vector((0, 0, 0))) / len(vecs)
    log("DISP_VEC", a["name"], "fr", fr,
        "max_mag", round(mags[mi], 4),
        "max_vec", [round(v, 4) for v in vecs[mi]],
        "mean_vec", [round(v, 4) for v in mean_v],
        "mean_mag", round(sum(mags) / len(mags), 4))
    # top 5 movers with vectors
    order = sorted(range(len(mags)), key=lambda i: -mags[i])[:5]
    vg = sim.vertex_groups.get("pin")
    c = Vector(a["centre"])
    for i in order:
        log("  TOP", a["name"], "idx", i, "mag", round(mags[i], 4),
            "vec", [round(v, 4) for v in vecs[i]],
            "pin_w", round(vg.weight(i), 3),
            "rest", [round(v, 3) for v in rest_w[i]])

log("DIAG_REAR2_DONE")
PROG.close()
