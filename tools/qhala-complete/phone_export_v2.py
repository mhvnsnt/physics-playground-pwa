# Phone export v2: from qhala_COMPLETE.blend copy. Differences vs old phone_export.py:
# - NO shapekey clearing, NO manual Mirror/Subsurf apply (that doubled brows/lashes/eyes and lost morph targets)
# - Head mesh validated first (2 duplicate faces already removed in complete master; validate again as a check)
# - Head Subsurf/Shrinkwrap/CorrectiveSmooth removed for export only, WGT deleted, images downscaled to 2048, flat eyes
import bpy, os
head_me=bpy.data.meshes['cobra_girl_head_MESH']
print("phone v2: head validate", head_me.validate(verbose=True), "polys", len(head_me.polygons))
head=bpy.data.objects['qhala_head']
for mod in list(head.modifiers):
    if mod.type in ('SUBSURF','SHRINKWRAP','CORRECTIVE_SMOOTH'):
        print("phone v2: removing head modifier", mod.type); head.modifiers.remove(mod)
for o in list(bpy.data.objects):
    if o.name.startswith('WGT'):
        bpy.data.objects.remove(o, do_unlink=True)
for oname in ['qhala_body','qhala_head']:
    o=bpy.data.objects[oname]; removed=[]
    for g in list(o.vertex_groups):
        has=any(gr.group==g.index and gr.weight>0 for v in o.data.vertices for gr in v.groups)
        if not has: o.vertex_groups.remove(g); removed.append(g.name)
    print(f"phone v2: {oname} empty groups removed {len(removed)}")
for im in bpy.data.images:
    if im.size[0]>2048 or im.size[1]>2048:
        im.scale(2048,2048); print("phone v2: downscaled", im.name)
# flat eyes (same sampled colours as fixed phone file)
FLAT={'Tiny Iris 1.3 (Cat Default Constrict)':((0.65,0.85,0.15,1.0),0.3),'Tiny Sclera 1.3 (Cat Default Constrict)':((0.95,0.95,0.95,1.0),0.4)}
for mname,(col,rough) in FLAT.items():
    m=bpy.data.materials.get(mname)
    if not m: continue
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    p=nt.nodes.new('ShaderNodeBsdfPrincipled'); out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    p.inputs['Base Color'].default_value=col; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=0.0
    print("phone v2: flat eyes", mname)
bpy.ops.wm.save_mainfile()
out="/home/hatch/workspace/qhala-complete-100/qhala_phone_complete.glb"
print("phone v2: exporting", out)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='AUTO', export_cameras=False, export_lights=False, export_animations=False, export_morph=True, export_skins=True)
print("phone v2: export done size", os.path.getsize(out))
