# Adri v2 full render: append FEMININE_WALK_CMU137_38 from rig-only blend into full work blend,
# hide obstructive clothing only, add camera+bright lights if the file has none, render every 2nd frame.
# Run ONLY in a quiet window (full Adri blend OOM-killed exit 137 with siblings running).
import bpy, os, mathutils
OUT="/home/hatch/workspace/walk-v2-2026-11-03/adri_frames"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/walk-fix-2026-11-03/adri/adri_work.blend")
# append action from rig-only file
with bpy.data.libraries.load("/home/hatch/workspace/walk-v2-2026-11-03/adri_walk_v2_rigonly.blend", link=False) as (src, dst):
    dst.actions = [a for a in src.actions if a.name=="FEMININE_WALK_CMU137_38"]
act = dst.actions[0] if dst.actions else None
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
print("CLOTHES_HIDDEN", sorted(CLOTHES))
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
    print("CAMERA_ADDED", cam.name)
else:
    print("CAMERA", sc.camera.name)
print("LIGHTS", [o.name for o in bpy.data.objects if o.type=='LIGHT'])
sc.render.engine='CYCLES'; sc.render.resolution_x=480; sc.render.resolution_y=640
sc.cycles.samples=8; sc.cycles.use_denoising=True
sc.render.image_settings.file_format='PNG'
for f in range(1,52,2):
    p=os.path.join(OUT,f"f{f:03d}.png")
    if os.path.exists(p): print("SKIP", f); continue
    sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
    print("RENDERED", f, flush=True)
print("ADRI_FULL_DONE")
