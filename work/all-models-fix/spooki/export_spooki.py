import bpy, json, os
D="/home/hatch/workspace/all-models-fix/spooki"
src=D+"/Spooki - Public Release/Spooki.blend"
bpy.ops.wm.open_mainfile(filepath=src)
log=open(D+"/export.log","w")
def L(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
for o in bpy.data.objects:
    L("OBJ", o.type, o.name, "hide_render=", o.hide_render)
for m in bpy.data.materials:
    imgs=[]
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image: imgs.append(n.image.name)
    L("MAT", m.name, imgs)
for img in bpy.data.images:
    L("IMG", img.name, img.size[:], img.filepath)
for a in bpy.data.actions:
    L("ACTION", a.name, a.frame_range[:])
# unhide all mesh/armature for export
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE'): o.hide_render=False
bpy.ops.wm.save_as_mainfile(filepath=D+"/spooki_work.blend")
out=D+"/spooki_fixed.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_materials='EXPORT',
    export_image_format='AUTO', export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_skins=True, export_apply=True)
L("EXPORTED", out, os.path.getsize(out))
