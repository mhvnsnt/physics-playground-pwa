"""Mae knee black-patch patch3: clamp the knee JCM keys' sculpt so the base
stays >=1 mm inside the boot at every angle.

For each knee key (30/60/90/120): pose to that angle with the key live,
measure the signed base->boot distance (BVH, boot outward normal) for
every vert the key moves; re-measure with the key muted+zeroed. Where the
live base is outside the boot or within 1 mm of it, scale that vert's key
offset by s = (zeroed_clearance - 0.001) / push (clamped [0,1]).
The deformation is linear in the rest position, so scaling the rest-space
offset scales the deformed push by exactly s.
Saves a NEW blend (patch3) + a clamp report JSON. Never touches the
PR #223 blend or patch1/patch2.
Usage: blender -b --factory-startup -noaudio --python apply_key_clamp.py -- <PATCH2_BLEND> <TOOLS_JSON> <OUT_BLEND> <OUT_REPORT>
"""
import bpy, json, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, TOOLS_JSON, OUT_BLEND, OUT_REPORT = argv
tools = json.load(open(TOOLS_JSON))
sys.path.insert(0, "/home/hatch/workspace/_ceiling-100-20261116/build/w17-knee-fix/tools/reference/docs/build-a-bitch/ceiling/w18/tools")
from corrective_toolkit import corrective_keys as ck

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
_fans = json.load(open(os.path.join(os.path.dirname(TOOLS_JSON), "mae-okyra-fans.json")))
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name == _fans.get("armature", "")), None)
if arm is None:
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
base = bpy.data.objects["MaeOkyra_BaseModel"]
boot = bpy.data.objects["MaeOkyra_LobgBoot"]
j = tools["joints"]["knee"]
child, axis, sign = j["child"], j.get("bend_axis", "X"), j["bend_sign"]
follower = j.get("follower")
bones = [child] + ([follower] if follower else [])
sk = base.data.shape_keys
basis = sk.key_blocks["Basis"]

def set_key_mute(name, mute):
    """Mute/unmute the driver of one shape key (reversible)."""
    if sk.animation_data and sk.animation_data.drivers:
        for fc in sk.animation_data.drivers:
            if fc.data_path == 'key_blocks["%s"].value' % name:
                fc.mute = mute
                return True
    return False

def key_value(name):
    return sk.key_blocks[name].value

def measure_signed(idxs):
    """Signed base->boot distance for the given base vert indices (deformed)."""
    ck._update()
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev_base = base.evaluated_get(deps)
    me_base = ev_base.to_mesh()
    mw = base.matrix_world
    ev_boot = boot.evaluated_get(deps)
    me_boot = ev_boot.to_mesh()
    bvh = BVHTree.FromPolygons(
        [boot.matrix_world @ v.co for v in me_boot.vertices],
        [tuple(p.vertices) for p in me_boot.polygons])
    out = {}
    for i in idxs:
        bp = mw @ me_base.vertices[i].co
        loc, nrm, poly_i, dist = bvh.find_nearest(bp)
        out[i] = (bp - Vector(loc)).dot(Vector(nrm))
    ev_base.to_mesh_clear()
    ev_boot.to_mesh_clear()
    return out

report = {"source_blend": BLEND, "margin_m": 0.001, "keys": {}}
saved = ck._snapshot_pose(arm, bones)
for angle in (30, 60, 90, 120):
    kname = "mae-okyra_leg_stretch.l_knee_%d" % angle
    kb = sk.key_blocks[kname]
    # verts this key moves (>0.1 mm offset)
    idxs = [v.index for v in base.data.vertices
            if (Vector(kb.data[v.index].co) - Vector(basis.data[v.index].co)).length > 0.0001]
    print("CLAMP %s: key moves %d verts" % (kname, len(idxs)))
    # pose to the angle (drivers set the key value)
    for b in bones:
        pb = arm.pose.bones[b]
        pb.rotation_mode = "XYZ"
        rot = [0.0, 0.0, 0.0]
        rot["XYZ".index(axis)] = math.radians(sign * angle)
        pb.rotation_euler = tuple(rot)
    ck._update()
    print("CLAMP %s: live key value %.2f" % (kname, key_value(kname)))
    live = measure_signed(idxs)
    # mute the key driver + zero the value, re-measure
    set_key_mute(kname, True)
    kb.value = 0.0
    zeroed = measure_signed(idxs)
    # restore the key
    set_key_mute(kname, False)
    ck._update()
    # compute per-vert scales
    scales = {}
    n_out = 0
    for i in idxs:
        lv, zv = live[i], zeroed[i]
        if lv > -0.001:  # outside, or within the 1 mm margin
            n_out += 1
            push = lv - zv  # outward movement due to the key
            clearance = -zv  # inside depth with the key off
            if push > 1e-6:
                s = (clearance - 0.001) / push
            else:
                s = 0.0
            scales[i] = max(0.0, min(1.0, s))
    print("CLAMP %s: %d verts outside/within 1mm of boot; %d need scaling" % (
        kname, n_out, len(scales)))
    if scales:
        worst = sorted(scales.items(), key=lambda kv: kv[1])[:5]
        print("CLAMP %s: smallest scales: %s" % (kname, [(i, round(s, 3)) for i, s in worst]))
    # apply the scales to the key's sculpt (rest space)
    for i, s in scales.items():
        if s < 1.0:
            off = Vector(kb.data[i].co) - Vector(basis.data[i].co)
            kb.data[i].co = Vector(basis.data[i].co) + off * s
    report["keys"][kname] = {
        "moved_verts": len(idxs),
        "at_risk_verts": n_out,
        "clamped_verts": len(scales),
        "min_scale": round(min(scales.values()), 3) if scales else 1.0,
        "scales": {str(i): round(s, 3) for i, s in scales.items() if s < 0.999},
    }
ck._restore_pose(arm, saved)
os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print("CLAMP saved", OUT_BLEND)
json.dump(report, open(OUT_REPORT, "w"), indent=1)
print("CLAMP-DONE", OUT_REPORT)
