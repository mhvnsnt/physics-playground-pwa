"""Mae knee black-patch probe 9: raycast from the probe-4 camera at 120deg.

Loads the patched blend, poses 120deg, builds the probe-4 side camera, and
casts rays through a coarse pixel grid (every 16th pixel). Two passes:
  pass 1 — all meshes: first-hit mesh per ray.
  pass 2 — BaseModel hidden: first-hit mesh per ray (what sits behind the base).
For rays where pass 1 hits the base, the depth gap to pass 2's hit tells
whether the base is barely in front of the covering layer (surface
interleaving, ~mm) or in front of a genuine hole (cm).
Also reports the 3D bbox of the base-first rays (where the patch actually is).
Usage: blender -b --factory-startup -noaudio --python probe_undie_knee9.py -- <BLEND> <TOOLS_JSON> <OUT_JSON>
"""
import bpy, json, sys, os, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:]
BLEND, TOOLS_JSON, OUT_JSON = argv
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
for b in bones:
    pb = arm.pose.bones[b]
    pb.rotation_mode = "XYZ"
    rot = [0.0, 0.0, 0.0]
    rot["XYZ".index(axis)] = math.radians(sign * 120)
    pb.rotation_euler = tuple(rot)
ck._update()
bpy.context.view_layer.update()
print("PROBE9 posed 120deg, camera at", tuple(round(v, 3) for v in loc),
      "angle=%.3f rad" % cam.data.angle)
print("PROBE9 camera rotation_euler:", tuple(round(v, 3) for v in cam.rotation_euler))

# pixel grid: every 16th pixel of 1280x720
import bpy_extras
deps = bpy.context.evaluated_depsgraph_get()
W, H = 1280, 720
rays = []
for py in range(0, H, 16):
    for px in range(0, W, 16):
        ndc = ((px + 0.5) / W * 2 - 1, 1 - (py + 0.5) / H * 2)
        # camera-space direction for an NDC point. cam.data.angle is the
        # HORIZONTAL fov here (1280x720, sensor fit AUTO): tan(angle/2) is
        # the horizontal half-tangent; vertical is tan/aspect.
        f = 1.0 / math.tan(cam.data.angle / 2.0)  # angle is ALREADY radians
        aspect = W / H
        d_cam = Vector((ndc[0] / f, ndc[1] / (f * aspect), -1.0)).normalized()
        cam_mat = cam.matrix_world
        d_world = (cam_mat.to_3x3() @ d_cam).normalized()
        o_world = cam_mat.translation
        rays.append((px, py, o_world, d_world))

def scan(tag):
    deps2 = bpy.context.evaluated_depsgraph_get()
    out = {}
    for px, py, o, d in rays:
        hit, loc_h, nrm, idx, obj, mat = scene.ray_cast(deps2, o, d)
        if not hit:
            continue
        out[(px, py)] = (obj.name, (loc_h - o).length, tuple(round(v, 3) for v in loc_h))
    return out

p1 = scan("pass1")
import collections
c1 = collections.Counter(v[0] for v in p1.values())
print("PROBE9 pass1 first-hit counts:", dict(c1))
base_rays = {k: v for k, v in p1.items() if v[0] == "MaeOkyra_BaseModel"}
print("PROBE9 pass1 base-first rays: %d" % len(base_rays))
if base_rays:
    xs = [v[2][0] for v in base_rays.values()]
    ys = [v[2][1] for v in base_rays.values()]
    zs = [v[2][2] for v in base_rays.values()]
    print("PROBE9 base-first hit bbox x[%.3f, %.3f] y[%.3f, %.3f] z[%.3f, %.3f] (pivot %s)" % (
        min(xs), max(xs), min(ys), max(ys), min(zs), max(zs),
        tuple(round(v, 3) for v in pivot_w)))

base.hide_render = True
p2 = scan("pass2")
base.hide_render = False
c2 = collections.Counter(v[0] for v in p2.values())
print("PROBE9 pass2 (base hidden) first-hit counts:", dict(c2))
gaps = []
for k, v in base_rays.items():
    if k in p2:
        gaps.append(p2[k][1] - v[1])
gaps.sort()
if gaps:
    print("PROBE9 depth gap base -> next layer behind: n=%d mean=%.4f m max=%.4f m median=%.4f m" % (
        len(gaps), sum(gaps)/len(gaps), gaps[-1], gaps[len(gaps)//2]))
    print("PROBE9 behind-base mesh on those rays:", dict(collections.Counter(p2[k][0] for k in base_rays if k in p2)))
with open(OUT_JSON, "w") as f:
    json.dump({"pass1_counts": dict(c1), "pass2_counts": dict(c2),
               "base_rays": len(base_rays),
               "gap_mean": round(sum(gaps)/len(gaps), 4) if gaps else None,
               "gap_max": round(gaps[-1], 4) if gaps else None,
               "gap_median": round(gaps[len(gaps)//2], 4) if gaps else None,
               "base_bbox": [round(min([v[2][0] for v in base_rays.values()]), 3),
                             round(max([v[2][0] for v in base_rays.values()]), 3),
                             round(min([v[2][1] for v in base_rays.values()]), 3),
                             round(max([v[2][1] for v in base_rays.values()]), 3),
                             round(min([v[2][2] for v in base_rays.values()]), 3),
                             round(max([v[2][2] for v in base_rays.values()]), 3)] if base_rays else None}, f, indent=1)
print("PROBE9-DONE", OUT_JSON)
