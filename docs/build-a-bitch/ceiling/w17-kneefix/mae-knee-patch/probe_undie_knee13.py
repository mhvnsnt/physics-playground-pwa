"""Mae knee black-patch probe 13: measure the knee_120 key's push at the
sliver verts + the base-to-boot clearance there, keys live vs keys zeroed.

Usage: blender -b --factory-startup -noaudio --python probe_undie_knee13.py -- <PATCH2_BLEND> <TOOLS_JSON> <SLIVER_IDX_JSON> <OUT_JSON>
"""
import bpy, json, sys, os, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, TOOLS_JSON, IDX_JSON, OUT = argv
tools = json.load(open(TOOLS_JSON))
idxs = json.load(open(IDX_JSON))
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

# key offsets (rest space) for the sliver verts
sk = base.data.shape_keys
basis = sk.key_blocks["Basis"]
k120 = sk.key_blocks["mae-okyra_leg_stretch.l_knee_120"]
key_off = {}
for i in idxs:
    off = Vector(k120.data[i].co) - Vector(basis.data[i].co)
    key_off[i] = {"vec": [round(c, 5) for c in off], "mag": round(off.length, 5)}
    print("PROBE13 key120 offset idx %d: %s mag %.5f m" % (i, key_off[i]["vec"], key_off[i]["mag"]))

# pose 120deg
saved = ck._snapshot_pose(arm, bones)
for b in bones:
    pb = arm.pose.bones[b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * 120)
    pb.rotation_euler = tuple(rot)

def measure(tag):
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
        # signed: (base - boot surface) . boot outward normal
        signed = (bp - Vector(loc)).dot(Vector(nrm))
        out[i] = {"base_world": [round(c, 5) for c in bp],
                  "boot_nearest_dist": round(dist, 5),
                  "signed_out": round(signed, 5)}
        print("PROBE13 %s idx %d: base->boot dist %.5f signed_out %+.5f (%s)" % (
            tag, i, dist, signed, "OUTSIDE boot" if signed > 0 else "inside"))
    ev_base.to_mesh_clear()
    ev_boot.to_mesh_clear()
    return out

live = measure("keys-live")
# zero the knee keys (drivers removed + values 0)
for kb in sk.key_blocks:
    if "knee" in kb.name and "leg_stretch" in kb.name:
        try:
            sk.driver_remove('key_blocks["%s"].value' % kb.name)
        except (RuntimeError, TypeError):
            pass
        kb.value = 0.0
zeroed = measure("keys-zeroed")
print("PROBE13 key values after zero:", {kb.name: round(kb.value, 2) for kb in sk.key_blocks if "knee" in kb.name})
ck._restore_pose(arm, saved)
json.dump({"key_offsets": key_off, "keys_live": live, "keys_zeroed": zeroed},
          open(OUT, "w"), indent=1)
print("PROBE13-DONE", OUT)
