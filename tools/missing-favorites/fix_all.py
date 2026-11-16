import bpy, os
FIXDIR = "/home/hatch/workspace/missing-favorites-work/qhala"

def find_node(mat, typ, name_sub=None):
    for n in mat.node_tree.nodes:
        if n.type == typ and (name_sub is None or name_sub in n.name):
            return n
    return None

def principled(mat):
    # body uses 'Principled BSDF', head uses 'Principled BSDF.001'
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            # head: the one linked to Material Output Surface
            for l in mat.node_tree.links:
                if l.from_node == n and l.to_node.type == 'OUTPUT_MATERIAL' and l.to_socket.name == 'Surface':
                    return n
    return None

# ---------- Materials ----------
for mname, trim_png in [('qhala_body_B_tenth', 'body_glow_trim_only.png'),
                        ('qhala_head_B_tenth', 'head_glow_trim_only.png')]:
    m = bpy.data.materials[mname]
    m.blend_method = 'OPAQUE'
    p = principled(m)
    print(mname, "principled:", p.name if p else None)
    # 1) Emission colour -> trim-only image (new, packed)
    img_path = os.path.join(FIXDIR, trim_png)
    img = bpy.data.images.load(img_path, check_existing=False)
    img.name = trim_png
    img.pack()
    # find the image node currently feeding Emission Colour
    emis_node = None
    for l in list(m.node_tree.links):
        if l.to_node == p and l.to_socket.name == 'Emission Color':
            emis_node = l.from_node
            print(" ", mname, "emission was fed by", emis_node.name, getattr(emis_node, 'image', None).name if hasattr(emis_node, 'image') else '')
            break
    if emis_node and emis_node.type == 'TEX_IMAGE':
        emis_node.image = img
        emis_node.image.colorspace_settings.name = 'sRGB'
    # 2) Emission strength -> constant 1.0 (trim-only image already masks it)
    for l in list(m.node_tree.links):
        if l.to_node == p and l.to_socket.name == 'Emission Strength':
            m.node_tree.links.remove(l)
    p.inputs['Emission Strength'].default_value = 1.0
    # 3) Head roughness: disconnect eyemask Mix, set even 0.4 (skin-like, not mirror-glossy 0.2)
    #    Body roughness also 0.4: the proof render at 0.2 looked plastic/vinyl under studio lights.
    if mname == 'qhala_head_B_tenth':
        for l in list(m.node_tree.links):
            if l.to_node == p and l.to_socket.name == 'Roughness':
                src = l.from_node.name
                m.node_tree.links.remove(l)
                print("  head roughness link removed, was from", src)
        p.inputs['Roughness'].default_value = 0.4
    else:
        p.inputs['Roughness'].default_value = 0.4
    print(" ", mname, "blend", m.blend_method, "emis_strength", p.inputs['Emission Strength'].default_value,
          "rough", p.inputs['Roughness'].default_value)

# Mouth normal 5.0 -> 1.0
mm = bpy.data.materials['qhala_mouth_B_tenth']
mm.blend_method = 'OPAQUE'
for n in mm.node_tree.nodes:
    if n.type == 'NORMAL_MAP':
        print("mouth normal strength", n.inputs['Strength'].default_value, "-> 1.0")
        n.inputs['Strength'].default_value = 1.0
bpy.data.materials['qhala_nails'].blend_method = 'OPAQUE'
bpy.data.materials['socket_inner'].blend_method = 'OPAQUE'
# Brows/lashes shared 'Material': pure black -> very dark purple-grey, so brows read instead of vanishing
mat = bpy.data.materials['Material']
mat.blend_method = 'OPAQUE'
for n in mat.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Base Color'].default_value = (0.08, 0.05, 0.10, 1.0)
        n.inputs['Roughness'].default_value = 0.6
        print("Material (brows/lashes) base -> dark purple-grey, roughness 0.6")

# Eyelashes: drop dead material slots 1-3 (no faces use them)
el = bpy.data.objects['qhala_eyelashes']
print("eyelashes mats before", [m.name if m else None for m in el.data.materials])
first = el.data.materials[0]
el.data.materials.clear()
el.data.materials.append(first)
print("eyelashes mats after", [m.name if m else None for m in el.data.materials])

# ---------- Rig ----------
for oname in ['qhala_body', 'qhala_head']:
    o = bpy.data.objects[oname]
    mods = [(mod.name, mod.type) for mod in o.modifiers]
    print(oname, "modifiers before", mods)
    for mod in list(o.modifiers):
        if mod.type == 'ARMATURE' and mod.name == 'Armature.001':
            mname = mod.name
            o.modifiers.remove(mod)
            print("  removed duplicate", mname)
    print(oname, "modifiers after", [(mod.name, mod.type) for mod in o.modifiers])

# Tongue orphan driver: tongue14 has NO constraints, driver targets a Spline IK that does not exist there
rig = bpy.data.objects['qhala_rig']
removed = 0
if rig.animation_data:
    for f in list(rig.animation_data.drivers):
        if f.data_path == 'pose.bones["tongue14"].constraints["Spline IK"].influence':
            rig.animation_data.drivers.remove(f)
            removed += 1
            print("removed orphan tongue14 driver")
print("orphan drivers removed:", removed)
print("tongue14 constraints now:", [(c.type, c.name) for c in rig.pose.bones['tongue14'].constraints])
print("MCH-tongue14.ik spline IK kept:", [(c.type, c.name) for c in rig.pose.bones['MCH-tongue14.ik'].constraints])
print("metarig hide_render:", bpy.data.objects['cobra_girl_metarig'].hide_render)

# Pose test (numeric, then restore to rest): rotate arm, leg, head, tongue-master a little, check verts move, then reset
from mathutils import Vector
deps = bpy.context.evaluated_depsgraph_get()
def mesh_centre(name):
    o = bpy.data.objects[name]
    eo = o.evaluated_get(deps)
    me = eo.data
    c = Vector((0,0,0)); n = 0
    for v in me.vertices:
        c += eo.matrix_world @ v.co; n += 1
    return c / n
rest = {n: mesh_centre(n) for n in ['qhala_body','qhala_head','qhala_tongue']}
print("rest centres", {k: list(v) for k,v in rest.items()})
# find plausible bones
for cand in ['bip_UpperArm_l','UpperArm_l','DEF-UpperArm_l','bip_spine_3','DEF-bip_head','tongue00-master','bip_thigh_l']:
    if cand in rig.pose.bones:
        print("bone found for pose test:", cand)
# Use bones that exist: try a small set, rotate 0.15 rad on X, check movement, then reset all pose bones
tested = []
for bname, axis, ang in [('tongue00-master','X',0.3)]:
    if bname in rig.pose.bones:
        rig.pose.bones[bname].rotation_mode = 'XYZ'
        rig.pose.bones[bname].rotation_euler.x += ang
        tested.append(bname)
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
moved = {n: mesh_centre(n) for n in ['qhala_body','qhala_head','qhala_tongue']}
print("after tongue-master rotate, centres", {k: list(v) for k,v in moved.items()},
      "tongue moved by", (moved['qhala_tongue']-rest['qhala_tongue']).length)
# reset every pose bone to rest
for pb in rig.pose.bones:
    pb.location = (0,0,0)
    pb.rotation_euler = (0,0,0)
    pb.rotation_quaternion = (1,0,0,0)
    pb.scale = (1,1,1)
bpy.context.view_layer.update()
print("pose reset to rest")

bpy.ops.wm.save_mainfile()
print("FIXED FILE SAVED")
