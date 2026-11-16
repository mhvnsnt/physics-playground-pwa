import bpy, sys, os, json, math
# args after --
argv = sys.argv[sys.argv.index("--")+1:]
blend, outdir = argv[0], argv[1]
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
stats={"blend":blend}
objs=[]
for o in bpy.data.objects:
    d={"name":o.name,"type":o.type}
    if o.type=='MESH':
        try: d["verts"]=len(o.data.vertices); d["polys"]=len(o.data.polygons)
        except: pass
    if o.type=='ARMATURE':
        d["bones"]=len(o.data.bones)
    objs.append(d)
stats["objects"]=objs
stats["armatures"]=[{"name":a.name,"bones":len(a.bones)} for a in bpy.data.armatures]
stats["meshes"]=[{"name":m.name,"verts":len(m.vertices),"polys":len(m.polygons)} for m in bpy.data.meshes]
stats["materials"]=[m.name for m in bpy.data.materials]
imgs=[]
for im in bpy.data.images:
    imgs.append({"name":im.name,"size":list(im.size),"packed":bool(im.packed_file),"filepath":im.filepath})
stats["images"]=imgs
stats["actions"]=[{"name":a.name,"frame_range":list(a.frame_range)} for a in bpy.data.actions]
stats["shape_keys"]=[]
for m in bpy.data.meshes:
    if m.shape_keys: stats["shape_keys"].append({"mesh":m.name,"keys":[k.name for k in m.shape_keys.key_blocks]})
stats["cameras"]=[o.name for o in bpy.data.objects if o.type=='CAMERA']
stats["lights"]=[o.name for o in bpy.data.objects if o.type=='LIGHT']
# texture cap + subsurf cap on working copy (in-memory only, original file untouched unless we save work copy later)
for im in bpy.data.images:
    try:
        if max(im.size)>1024:
            im.scale(min(im.size[0],1024), min(im.size[1],1024)) if False else None
    except Exception as e: pass
for o in bpy.data.objects:
    for mod in getattr(o,"modifiers",[]):
        if mod.type=='SUBSURF':
            try:
                if mod.render_levels>1: mod.render_levels=1
                if mod.levels>1: mod.levels=1
            except: pass
# frame camera
meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
if meshes:
    import mathutils
    mn=mathutils.Vector((1e9,)*3); mx=mathutils.Vector((-1e9,)*3)
    for o in meshes:
        try:
            for c in o.bound_box:
                w=o.matrix_world @ mathutils.Vector(c)
                mn.x=min(mn.x,w.x); mn.y=min(mn.y,w.y); mn.z=min(mn.z,w.z)
                mx.x=max(mx.x,w.x); mx.y=max(mx.y,w.y); mx.z=max(mx.z,w.z)
        except: pass
    center=(mn+mx)/2; size=(mx-mn); maxdim=max(size.x,size.y,size.z)
    stats["bbox"]={"min":list(mn),"max":list(mx),"center":list(center),"maxdim":maxdim}
    cam=None
    if bpy.data.objects.get("Camera"): cam=bpy.data.objects["Camera"]
    else:
        bpy.ops.object.camera_add(); cam=bpy.context.active_object; cam.name="Lane1_Camera"
    # place front: +Y looking at center, slightly above
    cam.location=center+mathutils.Vector((0,-maxdim*1.6, maxdim*0.35))
    # track to center
    try:
        bpy.ops.object.select_all(action='DESELECT'); cam.select_set(True); bpy.context.view_layer.objects.active=cam
        con=cam.constraints.new('TRACK_TO'); con.target=bpy.data.objects[meshes[0].name] if False else None
    except: pass
    # simpler: rotation to look at center
    import mathutils as mu
    direction=center-cam.location
    rot=direction.to_track_quat('-Z','Y')
    cam.rotation_euler=rot.to_euler()
    bpy.context.scene.camera=cam
    stats["camera_loc"]=list(cam.location)
# lights if none
if not stats["lights"]:
    bpy.ops.object.light_add(type='SUN', location=(5,-5,10)); bpy.context.active_object.data.energy=3
    bpy.ops.object.light_add(type='AREA', location=(0,-4,3)); bpy.context.active_object.data.energy=300
# render settings Cycles low
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True
try: sc.cycles.threads=2
except: pass
sc.render.resolution_x=480; sc.render.resolution_y=640; sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.filepath=os.path.join(outdir,"pass1_cycles.png")
try:
    bpy.ops.render.render(write_still=True)
    stats["render"]="pass1_cycles.png"
except Exception as e:
    stats["render_error"]=str(e)
# save working copy
workblend=os.path.join(outdir,"work.blend")
try:
    bpy.ops.wm.save_as_mainfile(filepath=workblend, copy=True)
    stats["work_blend"]=workblend
except Exception as e: stats["work_blend_error"]=str(e)
with open(os.path.join(outdir,"inspect.json"),"w") as f: json.dump(stats,f,indent=2)
print("LANE1_DONE", json.dumps({"meshes":len(stats["meshes"]),"armatures":stats["armatures"],"images":len(imgs),"actions":stats["actions"],"render":stats.get("render"),"render_error":stats.get("render_error")}))
