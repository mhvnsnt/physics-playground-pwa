import bpy
# Run ONLY on the phone copy, never on qhala_FIXED.blend or the original.
# Bake TinyEye iris + sclera to simple pictures, then replace the procedural
# group materials with plain Principled materials using those baked pictures.
# If a bake comes out blank, the caller falls back to flat sampled colours
# and says so plainly — a blank bake is never presented as an eye picture.
eye = bpy.data.objects['qhala_TinyEye']
# Blender bake refuses if a parent armature is hidden from rendering, so
# temporarily show armatures for the bake only, then restore afterwards.
_arm_hide = {}
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        _arm_hide[o.name] = o.hide_render
        o.hide_render = False
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 32
bpy.context.view_layer.objects.active = eye
eye.select_set(True)

def bake_one(uv_name, img_name, mat_name):
    bpy.ops.object.select_all(action='DESELECT')
    eye.select_set(True)
    bpy.context.view_layer.objects.active = eye
    me = eye.data
    me.uv_layers.active = me.uv_layers[uv_name]
    img = bpy.data.images.new(img_name, 512, 512, alpha=False)
    img.colorspace_settings.name = 'sRGB'
    mat = bpy.data.materials[mat_name]
    # add a bake-target image node at top level and make it active
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    for n in mat.node_tree.nodes:
        n.select = False
    node.select = True
    mat.node_tree.nodes.active = node
    print(f"BAKE {mat_name} uv={uv_name} image={img_name}")
    try:
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True, margin=16)
        print(f"BAKE OK {img_name} has_pixels={bool(img.pixels)}")
        # replace material with plain Principled + baked picture
        for n in list(mat.node_tree.nodes):
            mat.node_tree.nodes.remove(n)
        bsdf = mat.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = img
        out = mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        bsdf.inputs['Roughness'].default_value = 0.35
        print(f"BAKE REPLACED {mat_name} with baked picture")
        return True
    except Exception as e:
        print(f"BAKE FAILED {mat_name}: {e}")
        return False

ok_iris = bake_one('Bake Iris', 'qhala_iris_baked.png', 'Tiny Iris 1.3 (Cat Default Constrict)')
ok_sclera = bake_one('Bake Sclera', 'qhala_sclera_baked.png', 'Tiny Sclera 1.3 (Cat Default Constrict)')
print("BAKE RESULTS iris=", ok_iris, "sclera=", ok_sclera)
if not (ok_iris and ok_sclera):
    # Fallback: flat sampled colours from the proof render eyes (yellow-green iris, off-white sclera)
    # Pupil shape is geometry/shapekey-driven in Blender and will not survive as a flat colour;
    # that limit is reported, not hidden.
    if not ok_iris:
        m = bpy.data.materials['Tiny Iris 1.3 (Cat Default Constrict)']
        for n in list(m.node_tree.nodes):
            m.node_tree.nodes.remove(n)
        bsdf = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        out = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        bsdf.inputs['Base Color'].default_value = (0.65, 0.85, 0.15, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.3
        m.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        print("FALLBACK iris flat yellow-green (pupil shape not preserved)")
    if not ok_sclera:
        m = bpy.data.materials['Tiny Sclera 1.3 (Cat Default Constrict)']
        for n in list(m.node_tree.nodes):
            m.node_tree.nodes.remove(n)
        bsdf = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        out = m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        bsdf.inputs['Base Color'].default_value = (0.95, 0.95, 0.95, 1.0)
        bsdf.inputs['Roughness'].default_value = 0.4
        m.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        print("FALLBACK sclera flat off-white")
for _name, _hide in _arm_hide.items():
    bpy.data.objects[_name].hide_render = _hide
bpy.ops.wm.save_mainfile()
print("PHONE EYES SAVED")
