import bpy, sys, os, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
blend, out = argv[0], argv[1]
bpy.ops.wm.open_mainfile(filepath=blend)
# Hide rig widgets / controls from render; keep qhala_* character meshes
kept=[]
for o in bpy.data.objects:
    if o.type=='MESH':
        if o.name.startswith('WGT-') or o.name.startswith('WGT_'):
            o.hide_render=True
        else:
            kept.append(o.name)
print("KEPT_MESHES", kept[:20], "total", len(kept))
meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('qhala')]
print("QHala meshes:", [(o.name, len(o.data.vertices)) for o in meshes])
sc=bpy.context.scene
print("EXISTING_CAMERA", sc.camera.name if sc.camera else None, "lights", [o.name for o in bpy.data.objects if o.type=='LIGHT'])
if sc.camera is None:
    mins=[1e9]*3; maxs=[-1e9]*3
    for o in meshes:
        for c in o.bound_box:
            w=o.matrix_world@mathutils.Vector(c)
            for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
    cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
    bpy.ops.object.camera_add(location=(cx, cy-size*1.7, cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
    d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.camera=cam
    print("NEW_CAMERA", cx,cy,cz,size)
if sc.world is None:
    sc.world=bpy.data.worlds.new("W"); sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes["Background"]; bg.inputs[0].default_value=(0.85,0.85,0.86,1); bg.inputs[1].default_value=1.0
if not any(o.type=='LIGHT' for o in bpy.data.objects):
    bpy.ops.object.light_add(type='SUN',location=(2,-2,5)); bpy.context.active_object.data.energy=3
sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'; sc.render.resolution_x=480; sc.render.resolution_y=480
sc.render.image_settings.file_format='PNG'
sc.render.filepath=out
bpy.ops.render.render(write_still=True)
print("QHALA_RENDER_DONE", out)
