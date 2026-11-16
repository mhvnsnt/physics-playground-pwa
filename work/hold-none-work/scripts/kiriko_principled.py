import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
mesh=bpy.data.objects.get("Kiriko Mesh")
def find_diffuse(m):
    top=[]
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image: top.append(n.image)
    for im in top:
        if im.name.endswith("_D"): return im, "top-level _D"
    for n in m.node_tree.nodes:
        if n.type=='GROUP' and n.node_tree:
            for nn in n.node_tree.nodes:
                if nn.type=='TEX_IMAGE' and nn.image and nn.image.name.endswith("_D"):
                    return nn.image, "inside LIE group"
    if top: return top[0], "fallback first image (no _D found)"
    return None, "none"
newmats={}
for m in list(mesh.data.materials):
    if not m or not m.use_nodes: continue
    diff, how = find_diffuse(m)
    if diff is None: print("NO_DIFFUSE", m.name, flush=True); continue
    pm=bpy.data.materials.new(m.name+"_phone")
    pm.use_nodes=True
    bsdf=pm.node_tree.nodes.get("Principled BSDF")
    tex=pm.node_tree.nodes.new("ShaderNodeTexImage"); tex.image=diff
    pm.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    newmats[m.name]=pm
    print("PHONE_MAT", m.name, "->", diff.name, "via", how, flush=True)
for i, m in enumerate(list(mesh.data.materials)):
    if m.name in newmats: mesh.data.materials[i]=newmats[m.name]
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name!="Kiriko Mesh":
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.type=='ARMATURE' and o.name!="Kiriko_RIGIFY":
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type=='MESH':
        for mod in list(o.modifiers):
            if mod.type!='ARMATURE': o.modifiers.remove(mod)
rig=bpy.data.objects.get("Kiriko_RIGIFY")
act=bpy.data.actions.new(name="AUTHORED_idle_60")
if not rig.animation_data: rig.animation_data_create()
for tr in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(tr)
rig.animation_data.action=act
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=60
for fr, dz, rz in [(1,0.0,0.0),(15,0.03,0.02),(30,0.0,-0.02),(45,-0.03,0.02),(60,0.0,0.0)]:
    sc.frame_set(fr); rig.location.z=dz; rig.rotation_euler.z=rz
    rig.keyframe_insert(data_path="location", index=2); rig.keyframe_insert(data_path="rotation_euler", index=2)
for o in bpy.data.objects:
    try: o.select_set(True)
    except Exception: pass
bpy.context.view_layer.objects.active=mesh
for _a in list(bpy.data.actions):
    if _a.name!="AUTHORED_idle_60":
        try: bpy.data.actions.remove(_a)
        except Exception: pass
out="/home/hatch/workspace/hold-none-work/phone-glbs/kiriko_phone.glb"
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_apply=True,
    export_morph=False, export_morph_normal=False, export_morph_tangent=False,
    export_skins=True, export_animations=True, export_frame_range=True)
print("EXPORT_OK", out, os.path.getsize(out), flush=True)
