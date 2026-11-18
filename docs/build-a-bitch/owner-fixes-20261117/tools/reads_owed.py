"""Stream A step 14 — owed Blender reads, one process, one quiet window.
1. Mae: import MaeOkyra.glb, print COLOR_0 mean per hair mesh (mat
   MaeOkyraHair) — the JSON-unreadable colour (meshopt BIN, no min/max).
2. Scarlett / Vielra / Megami-bangs: head renders from BOTH +Y and -Y
   (facing unknown per GLB; one side shows the face).
Workbench TEXTURE, studio light, grey world, 640x480.
Saves /tmp/streama-step14/head-<model>-plus.png / -minus.png.
Run under Xvfb :98 + DISPLAY=:98. ONLY when blender=0 (gate).
"""
import bpy, json
from mathutils import Vector

OUT = '/tmp/streama-step14'
REPO = '/home/hatch/workspace/physics-playground-pwa/examples'
JOBS = [
    ("mae", '/tmp/streama-step14/MaeOkyra.glb', 'MaeOkyraHair'),
    ("scarlett", REPO + '/scarlett/Scarlett.glb', None),
    ("vielra", REPO + '/vielra/Vielra.glb', None),
    ("megami-bangs", '/home/hatch/workspace/_owner-fixes-20261117/stream-a/fixed/Megami.bangs-v1.glb', None),
]


def setup_world():
    s = bpy.context.scene
    s.render.resolution_x = 640
    s.render.resolution_y = 480
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.engine = "BLENDER_WORKBENCH"
    s.display.shading.light = 'STUDIO'
    s.display.shading.color_type = 'TEXTURE'
    w = bpy.data.worlds.new("ProofGrey")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.45, 0.48, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    s.world = w


def head_target():
    arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if arm is None:
        return Vector((0, 0, 1.42))
    if "head" in arm.pose.bones:
        h = arm.matrix_world @ arm.pose.bones["head"].head
    else:
        h = Vector((0, 0, 1.42))
    return Vector((h.x, h.y, h.z + 0.09))


def render_side(tag, side):
    s = bpy.context.scene
    target = head_target()
    cam_loc = target + Vector((0.15, side * 0.85, 0.08))
    bpy.ops.object.camera_add(location=cam_loc)
    cam = bpy.context.active_object
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    s.camera = cam
    path = '%s/head-%s-%s.png' % (OUT, tag, 'plus' if side > 0 else 'minus')
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    print("HEAD-RENDER", tag, 'plus' if side > 0 else 'minus', path, flush=True)


def mae_color0():
    res = {}
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        mats = [m.name if m else None for m in o.data.materials]
        if 'MaeOkyraHair' not in mats:
            continue
        me = o.data
        entry = {"verts": len(me.vertices), "mats": mats, "attrs": []}
        for attr in me.color_attributes:
            n = len(attr.data)
            sr = sg = sb = sa = 0.0
            for d in attr.data:
                c = d.color
                sr += c[0]; sg += c[1]; sb += c[2]; sa += c[3]
            entry["attrs"].append({
                "name": attr.name, "domain": attr.domain, "n": n,
                "mean_rgba": [round(sr / n, 4), round(sg / n, 4),
                              round(sb / n, 4), round(sa / n, 4)]})
        res[o.name] = entry
    print("MAE-COLOR0 " + json.dumps(res), flush=True)


for tag, path, hair_mat in JOBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    print("IMPORTED", tag, path, flush=True)
    setup_world()
    if hair_mat:
        mae_color0()
    render_side(tag, +1)
    render_side(tag, -1)

print("READS-DONE", flush=True)
