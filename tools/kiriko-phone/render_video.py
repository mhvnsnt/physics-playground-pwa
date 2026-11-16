import bpy, os
from mathutils import Vector
OUT=os.path.expanduser("~/workspace/kiriko-here-work/frames480")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/workspace/hold-none-work/phone-glbs/kiriko_phone.glb"))
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=8
scene.render.resolution_x=480
scene.render.resolution_y=480
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
world=bpy.data.worlds.new('World'); scene.world=world; world.use_nodes=True
bg=world.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.88,0.88,0.90,1.0); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN', location=(5,-5,8)); bpy.context.active_object.data.energy=3.0
bpy.ops.object.light_add(type='AREA', location=(-5,-4,4)); a=bpy.context.active_object; a.data.energy=800; a.data.size=5
bpy.ops.object.light_add(type='AREA', location=(0,5,3)); a=bpy.context.active_object; a.data.energy=400; a.data.size=5
scene.frame_set(30); bpy.context.view_layer.update()
mesh=[o for o in bpy.data.objects if o.type=='MESH' and 'Kiriko' in o.name][0]
mw=mesh.matrix_world; pts=[mw @ Vector(c) for c in mesh.bound_box]
mn=Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx=Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center=(mn+mx)/2; size=max(mx-mn); dist=size*1.9
bpy.ops.object.camera_add(location=(center.x, center.y-dist, center.z+size*0.25)); cam=bpy.context.active_object; cam.data.lens=50
bpy.ops.object.empty_add(location=tuple(center)); tgt=bpy.context.active_object
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
scene.camera=cam; bpy.context.view_layer.update()
scene.frame_start=44; scene.frame_end=60; scene.render.fps=30
scene.render.filepath=os.path.join(OUT,"f_")
bpy.ops.render.render(animation=True)
print("VIDEO FRAMES DONE")
