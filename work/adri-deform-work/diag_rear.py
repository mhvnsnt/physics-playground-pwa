"""Rear diagnosis (Worker A2): open work4, inventory objects/modifiers,
measure the prop's REAL evaluated tip vs the rear surface, pin-weight
distribution vs distance from the rear centre, cloth collision settings
for BOTH sims, then bake 1-240 IN MEMORY (no save) and measure per-frame
displacement + prop-to-rear distance via KDTree. Writes diag_rear.txt
with explicit flush after every line. Throat is the control throughout.
Usage: blender -b -t 1 -noaudio --python diag_rear.py (quiet window only).
Saves NOTHING — work4 untouched."""
import bpy, json, os
from mathutils import Vector
from mathutils.kdtree import KDTree

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "diag_rear.txt"), "w")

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
    log("MEM", tag, "unknown")

def dump_attrs(tag, obj):
    for name in sorted(dir(obj)):
        if name.startswith("_"):
            continue
        try:
            v = getattr(obj, name)
        except Exception:
            continue
        if isinstance(v, (int, float, str, bool)):
            log("  ", tag, name, "=", v)
        elif v is None:
            log("  ", tag, name, "= None")

log("START diag_rear (work4)")
mem("startup")
bpy.context.preferences.edit.use_global_undo = False
bpy.context.preferences.edit.undo_steps = 0
SRC = os.path.join(W, "adri_deform_work4.blend")
lm = json.load(open(os.path.join(W, "landmarks.json")))
log("OPEN", SRC)
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
mem("after_open")
log("OPENED")
scene = bpy.context.scene
log("SCENE gravity", [round(v, 2) for v in scene.gravity],
    "use_gravity", scene.use_gravity,
    "frame", scene.frame_start, scene.frame_end, "fps", scene.render.fps)

# --- 1. object inventory ---
log("== OBJECTS ==")
for o in bpy.data.objects:
    mods = []
    for m in o.modifiers:
        extra = ""
        if m.type == "SURFACE_DEFORM":
            extra = f" bound={m.is_bound} vg={m.vertex_group} target={m.target.name if m.target else None}"
        mods.append(f"{m.type}:{m.name}[vp={m.show_viewport},r={m.show_render}]{extra}")
    log("OBJ", repr(o.name), o.type,
        "hide_vp", o.hide_viewport, "hide_r", o.hide_render,
        "parent", o.parent.name if o.parent else None,
        "mods", mods)

# --- 2. prop: collision settings, mesh stats, action keyframes ---
prop = bpy.data.objects.get("Prop_DoubleEnder")
log("== PROP ==")
for m in prop.modifiers:
    log("PROP_MOD", m.type, m.name, "vp", m.show_viewport, "r", m.show_render)
    if m.type == "COLLISION":
        dump_attrs("COLL", m.settings)
log("PROP mesh verts", len(prop.data.vertices), "polys", len(prop.data.polygons))
import bmesh
bm = bmesh.new(); bm.from_mesh(prop.data)
nonman = sum(1 for e in bm.edges if not e.is_manifold)
log("PROP non-manifold edges", nonman, "of", len(bm.edges))
# mesh quality per end: verts with local x < -0.1 (body-side end, local -X)
xs = [v.co.x for v in prop.data.vertices]
log("PROP local x range", round(min(xs), 4), round(max(xs), 4),
    "median x", round(sorted(xs)[len(xs)//2], 4))
bm.free()
if prop.animation_data and prop.animation_data.action:
    act = prop.animation_data.action
    log("PROP action", act.name)
    # Blender 5.2: Action.fcurves was removed with the layered action API;
    # fcurves live in each keyframe strip's channelbag. Fall back gracefully.
    fcurves = []
    try:
        fcurves = list(act.fcurves)
    except Exception:
        fcurves = []
    if not fcurves:
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                if strip.type == "KEYFRAME":
                    try:
                        cb = strip.channelbag()
                    except Exception:
                        continue
                    fcurves.extend(cb.fcurves)
    for fc in fcurves:
        keys = [(round(k.co.x), [round(k.co.y, 3)]) for k in fc.keyframe_points]
        log("PROP_FCURVE", fc.data_path, fc.array_index, keys)
else:
    log("PROP action NONE animation_data", prop.animation_data)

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

# prop evaluated bbox + tip per frame (world)
log("== PROP EVAL BBOX (world, min/max) ==")
for fr in (1, 48, 84, 120, 121, 140, 168, 186, 204, 220, 240):
    pos = eval_mesh_world(prop, fr)
    xs = [p.x for p in pos]; ys = [p.y for p in pos]; zs = [p.z for p in pos]
    log("PROP_BBOX fr", fr, "x", round(min(xs), 3), round(max(xs), 3),
        "y", round(min(ys), 3), round(max(ys), 3),
        "z", round(min(zs), 3), round(max(zs), 3),
        "loc", [round(v, 3) for v in prop.location])

# --- 3. sims: cloth + collision settings, point cache, pin histogram ---
log("== SIMS ==")
for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    c = Vector(a["centre"]); rad = a["radius"]
    log("SIM", sim.name, "verts", len(sim.data.vertices),
        "hide_vp", sim.hide_viewport, "hide_r", sim.hide_render)
    for m in sim.modifiers:
        log(" SIM_MOD", m.type, m.name, "vp", m.show_viewport, "r", m.show_render)
        if m.type == "CLOTH":
            log("  CLOTH settings:")
            dump_attrs("S", m.settings)
            log("  CLOTH collision_settings:")
            dump_attrs("C", m.collision_settings)
            pc = m.point_cache
            log("  POINT_CACHE frame", pc.frame_start, pc.frame_end,
                "is_baked", pc.is_baked, "is_baking", pc.is_baking,
                "use_disk_cache", pc.use_disk_cache,
                "filepath", repr(pc.filepath),
                "use_library_path", pc.use_library_path)
    vg = sim.vertex_groups.get("pin")
    mw = bpy.data.objects["Adri Mesh"].matrix_world
    world = [mw @ v.co for v in sim.data.vertices]
    hist = {"w0": 0, "w0_05": 0, "w05_099": 0, "w099": 0}
    free_near = 0  # w==0 and d < 0.5r (fully free core)
    free_list = []
    for i, co in enumerate(world):
        try:
            w = vg.weight(i)
        except Exception:
            w = 0.0
        d = (co - c).length
        if w == 0.0:
            hist["w0"] += 1
        elif w < 0.5:
            hist["w0_05"] += 1
        elif w < 0.99:
            hist["w05_099"] += 1
        else:
            hist["w099"] += 1
        if w == 0.0 and d < 0.5 * rad:
            free_near += 1
            free_list.append((i, round(d, 3), [round(v, 3) for v in co]))
    log("PIN_HIST", a["name"], hist, "fully-free-core(d<0.5r,w=0)", free_near)
    # distance of the closest free verts to the centre
    ds = sorted((( (co - c).length, i) for i, co in enumerate(world)))[:5]
    log("CLOSEST_VERTS", a["name"],
        [(i, round(d, 4), round(vg.weight(i), 2)) for d, i in ds])
    # centre vert: nearest vert to the landmark centre + its weight
    ci, cd = min(((i, (co - c).length) for i, co in enumerate(world)),
                 key=lambda t: t[1])
    log("CENTRE_VERT", a["name"], "idx", ci, "dist", round(cd, 4),
        "weight", round(vg.weight(ci), 3),
        "world", [round(v, 3) for v in world[ci]])

# --- 4. prop-to-rear distance BEFORE baking (rest geometry, f168/f204) ---
rear = bpy.data.objects.get("Adri Mesh.rear_sim")
throat = bpy.data.objects.get("Adri Mesh.throat_sim")
body = bpy.data.objects["Adri Mesh"]
rear_rest_w = [rear.matrix_world @ v.co for v in rear.data.vertices]
throat_rest_w = [throat.matrix_world @ v.co for v in throat.data.vertices]

def min_dist_to_prop(pts_world, frame):
    ppos = eval_mesh_world(prop, frame)
    kd = KDTree(len(ppos))
    for i, p in enumerate(ppos):
        kd.insert(p, i)
    kd.balance()
    out = []
    for p in pts_world:
        _, _, d = kd.find(p)
        out.append(d)
    return out

for fr in (168, 204):
    ds = min_dist_to_prop(rear_rest_w, fr)
    near = sum(1 for d in ds if d < 0.05)
    inside = sum(1 for d in ds if d < 0.028)  # within prop radius+margin
    log("PROP_DIST rear rest->prop fr", fr, "min", round(min(ds), 4),
        "verts<0.05m", near, "verts<0.028m", inside)
for fr in (48, 84):
    ds = min_dist_to_prop(throat_rest_w, fr)
    near = sum(1 for d in ds if d < 0.05)
    log("PROP_DIST throat rest->prop fr", fr, "min", round(min(ds), 4),
        "verts<0.05m", near)

# --- 5. bake 1-240 in memory, measure per-frame displacement ---
log("REBAKING cloth 1-240 (diag, no save) ...")
for _o in bpy.data.objects:
    for _m in _o.modifiers:
        if _m.type == "CLOTH":
            _m.point_cache.frame_start = 1
            _m.point_cache.frame_end = 240
bpy.ops.ptcache.free_bake_all()
bpy.ops.ptcache.bake_all(bake=True)
mem("after_bake")
log("BAKE_DONE")

def disp_at(sim, frame):
    rest = [Vector(v.co) for v in sim.data.vertices]
    cur = eval_mesh_world(sim, frame)
    # eval_mesh_world returns world coords; rest is local -> convert rest
    mw2 = sim.matrix_world
    rest_w = [mw2 @ v for v in rest]
    ds = [(cur[i] - rest_w[i]).length for i in range(min(len(rest), len(cur)))]
    return round(max(ds), 4), round(sum(ds) / len(ds), 4)

for a in lm["areas"]:
    sim = bpy.data.objects.get(f"Adri Mesh.{a['name']}_sim")
    for fr in (1, 10, 20, 40, 60, 84, 120, 121, 140, 168, 186, 204, 220, 240):
        mx, mn = disp_at(sim, fr)
        log("DISP_TIME", a["name"], "fr", fr, "max", mx, "mean", mn)

# per-vert rear displacement at f204: top movers + their pin weight/dist
sim = rear
rest = [Vector(v.co) for v in sim.data.vertices]
cur = eval_mesh_world(sim, 204)
mw2 = sim.matrix_world
rest_w = [mw2 @ v for v in rest]
rc = Vector(lm["areas"][1]["centre"])
vg = sim.vertex_groups.get("pin")
per = []
for i in range(len(rest)):
    d = (cur[i] - rest_w[i]).length
    per.append((d, i))
per.sort(reverse=True)
log("REAR_TOP_MOVERS f204 (disp, idx, pin_w, dist_from_centre):")
for d, i in per[:10]:
    log("  ", round(d, 4), i, round(vg.weight(i), 3),
        round((rest_w[i] - rc).length, 3))
# prop distance at f204 AFTER bake (baked rear vs prop)
ds = min_dist_to_prop(cur, 204)
log("PROP_DIST rear BAKED->prop fr204 min", round(min(ds), 4),
    "verts<0.05m", sum(1 for d in ds if d < 0.05))
ds = min_dist_to_prop([mw2 @ v for v in [Vector(v.co) for v in throat.data.vertices]], 84)
log("PROP_DIST throat rest->prop fr84 min", round(min(ds), 4))

log("DIAG_REAR_DONE")
PROG.close()
