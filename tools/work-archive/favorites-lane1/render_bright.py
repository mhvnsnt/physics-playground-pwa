import bpy, sys, os, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
blend, outdir, bodyname = argv[0], argv[1], argv[2]
bpy.ops.wm.open_mainfile(filepath=blend)
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
main=max(arms, key=lambda o: len(o.data.bones)) if arms else None
# keep skinned meshes + objects referenced by their modifiers + main armature
keep=set()
if main: keep.add(main.name)
for o in list(bpy.data.objects):
    if o.type=='MESH' and any(m.type=='ARMATURE' for m in o.modifiers):
        keep.add(o.name)
        for m in o.modifiers:
            if getattr(m,'object',None): keep.add(m.object.name)
for o in list(bpy.data.objects):
    if o.name not in keep:
        try: bpy.data.objects.remove(o, do_unlink=True)
        except: pass
print("KEPT", sorted(keep), flush=True)
body=bpy.data.objects[bodyname]
mn=mathutils.Vector((1e9,)*3); mx=mathutils.Vector((-1e9,)*3)
for c in body.bound_box:
    w=body.matrix_world @ mathutils.Vector(c)
    mn.x=min(mn.x,w.x); mn.y=min(mn.y,w.y); mn.z=min(mn.z,w.z)
    mx.x=max(mx.x,w.x); mx.y=max(mx.y,w.y); mx.z=max(mx.z,w.z)
center=(mn+mx)/2; maxdim=max((mx-mn).x,(mx-mn).y,(mx-mn).z)
print("BODY_BBOX", list(center), maxdim, flush=True)
bpy.ops.object.camera_add(location=center+mathutils.Vector((0,-maxdim*1.7, maxdim*0.25)))
cam=bpy.context.active_object; cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
sc=bpy.context.scene; sc.camera=cam
# bright plain background, no dark source lighting
world=bpy.data.worlds.new("BrightPlain") if not bpy.data.worlds else bpy.data.worlds[0]
world.use_nodes=True
bg=world.node_tree.nodes.get("Background")
if bg: bg.inputs[0].default_value=(0.92,0.92,0.94,1); bg.inputs[1].default_value=1.0
sc.world=world; sc.render.film_transparent=False
bpy.ops.object.light_add(type='SUN', location=(5,-5,10)); bpy.context.active_object.data.energy=4
bpy.ops.object.light_add(type='AREA', location=(0,-4,3)); bpy.context.active_object.data.energy=1000; bpy.context.active_object.data.size=5
bpy.ops.object.light_add(type='AREA', location=(4,2,3)); bpy.context.active_object.data.energy=500; bpy.context.active_object.data.size=5
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=16; sc.cycles.use_denoising=True
sc.render.resolution_x=480; sc.render.resolution_y=640; sc.render.image_settings.file_format='PNG'; sc.render.filepath=os.path.join(outdir,"pass1_cycles_bright.png")
bpy.ops.render.render(write_still=True)
print("BRIGHT_RENDER_DONE", os.path.getsize(sc.render.filepath), flush=True)
