import bpy, os
head_me=bpy.data.meshes['cobra_girl_head_MESH']
print("phone v2m: head validate", head_me.validate(verbose=True), "polys", len(head_me.polygons))
head=bpy.data.objects['qhala_head']
for mod in list(head.modifiers):
    if mod.type in ('SUBSURF','SHRINKWRAP','CORRECTIVE_SMOOTH'):
        head.modifiers.remove(mod)
for o in list(bpy.data.objects):
    if o.name.startswith('WGT'):
        bpy.data.objects.remove(o, do_unlink=True)
for oname in ['qhala_body','qhala_head']:
    o=bpy.data.objects[oname]; removed=[]
    while True:
        target=None
        for g in o.vertex_groups:
            has=any(gr.group==g.index and gr.weight>0 for v in o.data.vertices for gr in v.groups)
            if not has: target=g.name; break
        if target is None: break
        o.vertex_groups.remove(o.vertex_groups[target]); removed.append(target)
    print(f"phone v2m: {oname} empty groups removed {len(removed)}")
for im in bpy.data.images:
    if im.size[0]>2048 or im.size[1]>2048:
        im.scale(2048,2048)
FLAT={'Tiny Iris 1.3 (Cat Default Constrict)':((0.65,0.85,0.15,1.0),0.3),'Tiny Sclera 1.3 (Cat Default Constrict)':((0.95,0.95,0.95,1.0),0.4)}
for mname,(col,rough) in FLAT.items():
    m=bpy.data.materials.get(mname)
    if not m: continue
    nt=m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    p=nt.nodes.new('ShaderNodeBsdfPrincipled'); out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(p.outputs['BSDF'], out.inputs['Surface'])
    p.inputs['Base Color'].default_value=col; p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=0.0
print("phone v2m: phone steps done")
exec(open('/home/hatch/workspace/qhala-complete-100/keyframes_only.py').read())
print("phone v2m: keyframes done")
bpy.ops.wm.save_mainfile()
out="/home/hatch/workspace/qhala-complete-100/qhala_phone_complete.glb"
print("phone v2m: exporting with animation", out)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_yup=True, export_apply=True, export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='AUTO', export_cameras=False, export_lights=False, export_animations=True, export_morph=True, export_skins=True, export_frame_range=True)
print("phone v2m: export done size", os.path.getsize(out))
