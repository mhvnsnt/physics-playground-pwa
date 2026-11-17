"""Mae knee patch verify: gaps + displacement + renders on the PATCHED blend.

Loads mae-okyra-tools-patch.blend. For angles 0/60/90/120 (leg_stretch.l
+ follower c_leg_fk.l, knee-fix pose), measures tight->base and base->tight
gaps (fold zone, nearest vert) + base fold displacement, and renders a
1280x720 Workbench TEXTURE still from the probe-4 side camera.
Success: gap at 120deg <= ~0.002 m (was 0.0256 m unpatched), base fold
displacement ~0.062 m (was 0.0128 m unpatched), no black patch on any frame.
Usage: blender -b --factory-startup -noaudio --python verify_patch.py -- <PATCH_BLEND> <TOOLS_JSON> <OUT_DIR>
"""
import bpy, json, sys, os, math
from mathutils import Vector, kdtree, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
PATCH_BLEND, TOOLS_JSON, OUT_DIR = argv
os.makedirs(OUT_DIR, exist_ok=True)
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_owner-fixes-20261117/stream-b")  # v2: current v1.3.4 toolkit, not the stale v1.1.0 reference copy
from corrective_toolkit import corrective_keys as ck

bpy.ops.wm.open_mainfile(filepath=PATCH_BLEND)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'TEXTURE'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and len(ob.data.vertices) > 100000:
        bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
bpy.context.active_object.data.energy = 3.0

_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "mae-okyra-fans.json")))
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fans.get("armature", "")), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
base = bpy.data.objects["MaeOkyra_BaseModel"]
tight = bpy.data.objects["MaeOkyra_TightUndie"]

j = tools["joints"]["knee"]
child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
follower = j.get("follower")
bones = [child] + ([follower] if follower else [])
pivot_w = arm.matrix_world @ arm.pose.bones[child].head
loc = (pivot_w.x + (1.0 if pivot_w.x >= 0 else -1.0) * 1.3 * 0.95,
       pivot_w.y + 1.3 * 0.1, pivot_w.z + 1.3 * 0.25)
bpy.ops.object.camera_add(location=loc)
cam = bpy.context.active_object
d = pivot_w - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

def world_verts(mesh):
    mw = mesh.matrix_world
    return [mw @ v.co for v in mesh.data.vertices]

def eval_world_verts(mesh):
    deps = bpy.context.evaluated_depsgraph_get()
    eo = mesh.evaluated_get(deps)
    mw = eo.matrix_world
    return [mw @ v.co for v in eo.data.vertices]

def fold_idxs(mesh, wverts):
    return [i for i, w in enumerate(wverts)
            if (w - pivot_w).length <= 0.12 and w.y <= pivot_w.y - 0.02]

def gap_stats(src_w, src_i, dst_w):
    kd = kdtree.KDTree(len(dst_w))
    for i, w in enumerate(dst_w):
        kd.insert(w, i)
    kd.balance()
    ds = []
    for i in src_i:
        _, _, dd = kd.find(src_w[i])
        ds.append(dd)
    ds.sort()
    return (round(sum(ds)/len(ds), 4), round(ds[-1], 4)) if ds else (None, None)

bw0 = world_verts(base)
tw0 = world_verts(tight)
bf = fold_idxs(base, bw0)
tf = fold_idxs(tight, tw0)
print("VERIFY rest: base fold=%d tight fold=%d" % (len(bf), len(tf)))
print("VERIFY rest gap tight->base %s base->tight %s" % (
    gap_stats(tw0, tf, bw0), gap_stats(bw0, bf, tw0)))

results = {}
for angle in (0, 60, 90, 120):
    saved = ck._snapshot_pose(arm, bones)
    for b in bones:
        pb = arm.pose.bones[b]
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(sign * angle)
        pb.rotation_euler = tuple(rot)
    ck._update()
    ebw = eval_world_verts(base)
    etw = eval_world_verts(tight)
    g_tb = gap_stats(etw, tf, ebw)
    g_bt = gap_stats(ebw, bf, etw)
    dm = sorted((ebw[i] - bw0[i]).length for i in bf)
    tm = sorted((etw[i] - tw0[i]).length for i in tf)
    print("VERIFY %3ddeg gap tight->base mean=%.4f max=%.4f | base->tight mean=%.4f max=%.4f | base disp mean=%.4f | tight disp mean=%.4f" % (
        angle, g_tb[0], g_tb[1], g_bt[0], g_bt[1], sum(dm)/len(dm), sum(tm)/len(tm)))
    results[angle] = {"gap_tight_base": g_tb, "gap_base_tight": g_bt,
                      "base_disp_mean": round(sum(dm)/len(dm), 4),
                      "tight_disp_mean": round(sum(tm)/len(tm), 4)}
    scene.render.filepath = os.path.join(OUT_DIR, "verify-%03d.png" % angle)
    bpy.ops.render.render(write_still=True)
    print("VERIFY rendered", angle)
    ck._restore_pose(arm, saved)

with open(os.path.join(OUT_DIR, "verify.json"), "w") as f:
    json.dump(results, f, indent=1)
print("VERIFY-DONE")
