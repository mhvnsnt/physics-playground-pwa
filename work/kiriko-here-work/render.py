import bpy, os, math
from mathutils import Vector
OUT=os.path.expanduser("~/workspace/kiriko-here-work")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/workspace/hold-none-work/phone-glbs/kiriko_phone.glb"))
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=64
scene.render.resolution_x=1080
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
world=bpy.data.worlds.new('World')
scene.world=world
world.use_nodes=True
bg=world.node_tree.nodes['Background']
bg.inputs[0].default_value=(0.88,0.88,0.90,1.0)
bg.inputs[1].default_value=1.0
# lights
bpy.ops.object.light_add(type='SUN', location=(5, -5, 8))
sun=bpy.context.active_object; sun.data.energy=3.0
bpy.ops.object.light_add(type='AREA', location=(-5, -4, 4))
a=bpy.context.active_object; a.data.energy=800; a.data.size=5
bpy.ops.object.light_add(type='AREA', location=(0, 5, 3))
a2=bpy.context.active_object; a2.data.energy=400; a2.data.size=5
# frame 30 pose for bbox
scene.frame_set(30)
bpy.context.view_layer.update()
mesh=[o for o in bpy.data.objects if o.type=='MESH' and 'Kiriko' in o.name][0]
mw=mesh.matrix_world
pts=[mw @ Vector(c) for c in mesh.bound_box]
mn=Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx=Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
center=(mn+mx)/2; size=max(mx-mn)
print("BBOX center", tuple(center), "size", size, "mn", tuple(mn), "mx", tuple(mx))
# camera: front is -Y in glTF/Blender convention; try -Y, fall back check later
dist=size*1.9
bpy.ops.object.camera_add(location=(center.x, center.y-dist, center.z+size*0.25))
cam=bpy.context.active_object
cam.data.lens=50
# track to center
bpy.ops.object.empty_add(location=tuple(center))
tgt=bpy.context.active_object
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
scene.camera=cam
bpy.context.view_layer.update()
scene.frame_start=1; scene.frame_end=60; scene.render.fps=30
scene.render.filepath=os.path.join(OUT,"kiriko_frame_")
# render still at frame 30 first via single render
scene.frame_set(30)
scene.render.filepath=os.path.join(OUT,"kiriko-here.png")
bpy.ops.render.render(write_still=True)
print("STILL DONE", scene.render.filepath)
