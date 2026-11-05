"""Import a GLB in Blender 5.2, play its first action, render frames to PNG (Workbench) as visual proof.
blender -b --factory-startup --python tools/blender5/render_clip_proof.py -- <in.glb> <out_prefix> [frames...]"""
import bpy, sys, mathutils
a=sys.argv[sys.argv.index('--')+1:]; src,out=a[0],a[1]; frames=[int(x) for x in a[2:]] or [1,30]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.render.resolution_x=480; sc.render.resolution_y=640
sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
arm=[o for o in bpy.data.objects if o.type=='ARMATURE']
print('ACTIONS',[x.name for x in bpy.data.actions])
meshes=[o for o in bpy.data.objects if o.type=='MESH']
mn=mathutils.Vector((1e9,)*3); mx=-mn
dg=bpy.context.evaluated_depsgraph_get()
for o in meshes:
    for c in o.bound_box:
        w=o.matrix_world@mathutils.Vector(c); mn=mathutils.Vector(map(min,mn,w)); mx=mathutils.Vector(map(max,mx,w))
ctr=(mn+mx)/2; h=(mx-mn).z
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.location=ctr+mathutils.Vector((0,-h*2.2,h*0.1)); cam.rotation_euler=(1.5708,0,0)
for f in frames:
    sc.frame_set(f); sc.render.filepath=f'{out}_f{f:03d}.png'; bpy.ops.render.render(write_still=True)
print('RENDERED',out)
