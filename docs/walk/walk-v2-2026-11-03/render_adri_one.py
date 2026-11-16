import bpy, sys, os, mathutils
argv=sys.argv[sys.argv.index("--")+1:]
FRAME=int(argv[0]); OUTPATH=argv[1]
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-fix-2026-11-03/adri/adri_work.blend")
with bpy.data.libraries.load("/home/hatch/workspace/walk-v2-2026-11-03/adri_walk_v2_rigonly.blend", link=False) as (src, dst):
    dst.actions = [a for a in src.actions if a=="FEMININE_WALK_CMU137_38"]
act = bpy.data.actions.get("FEMININE_WALK_CMU137_38")
print("APPENDED_ACTION", act.name if act else None)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and o.name=='Adri Rig'][0]
if not arm.animation_data: arm.animation_data_create()
arm.animation_data.action=act
sc=bpy.context.scene; sc.render.fps=30
for img in bpy.data.images:
    try:
        if img.size[0]>1024 or img.size[1]>1024: img.scale(1024,1024)
    except Exception: pass
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in o.modifiers:
            if m.type=='SUBSURF' and m.levels>1: m.levels=1
    if o.name.startswith('WGT'):
        try: o.hide_render=True
        except Exception: pass
CLOTHES={'Bottom','Bottom.001','Bra','Dress','Top','Pantie','Pastie'}
for o in bpy.data.objects:
    if o.name in CLOTHES: o.hide_render=True
print("MESHES_VISIBLE", [o.name for o in bpy.data.objects if o.type=='MESH' and not o.hide_render][:30])
if not sc.camera:
    meshes=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render]
    mins=[1e9]*3; maxs=[-1e9]*3
    for o in meshes:
        for c in o.bound_box:
            w=o.matrix_world @ mathutils.Vector(c)
            for i in range(3): mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
    cx,cy,cz=[(a+b)/2 for a,b in zip(mins,maxs)]; size=max(maxs[i]-mins[i] for i in range(3))
    bpy.ops.object.camera_add(location=(cx, cy-size*1.7, cz+size*0.25)); cam=bpy.context.active_object; cam.data.lens=40
    d=mathutils.Vector((cx,cy,cz))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.camera=cam
    bpy.ops.object.light_add(type='SUN', location=(2,-2,5)); bpy.context.active_object.data.energy=3
    bpy.ops.object.light_add(type='AREA', location=(-3,-3,3)); bpy.context.active_object.data.energy=400
    print("CAMERA_ADDED")
else:
    print("CAMERA", sc.camera.name)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type=='LIGHT'])

# BRIGHT background: world Background Color is LINKED from an HDRI (RGB Curves) - a linked
# input ignores default_value, which is why the first run stayed dark. Clear that link,
# set the bright colour, force Mix Shader to Background only, hide the dark floor Plane.
if sc.world is None: sc.world = bpy.data.worlds.new("BrightWorld")
wt = sc.world.node_tree
for n in wt.nodes:
    if n.type == 'BACKGROUND':
        for link in list(n.inputs['Color'].links):
            wt.links.remove(link)
        n.inputs['Color'].default_value = (0.88, 0.88, 0.90, 1.0)
        n.inputs['Strength'].default_value = 1.0
    if n.type == 'MIX_SHADER':
        try: n.inputs['Fac'].default_value = 0.0
        except Exception: pass
for o in bpy.data.objects:
    if o.name == 'Plane':
        try: o.hide_render = True
        except Exception: pass
sc.render.engine='CYCLES'; sc.render.resolution_x=360; sc.render.resolution_y=480
sc.cycles.samples=6; sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
sc.frame_set(FRAME); sc.render.filepath=OUTPATH; bpy.ops.render.render(write_still=True)
print("ONE_DONE", FRAME)
