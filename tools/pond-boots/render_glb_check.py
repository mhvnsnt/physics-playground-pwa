import bpy, mathutils
D = "/home/hatch/workspace/pond-boots-work"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=D + "/pond_boots.glb")
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
world = bpy.data.worlds.new("BrightWorld"); world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.92,0.92,0.92,1.0); bg.inputs[1].default_value = 1.0
scene.world = world
def area(loc, energy):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l=bpy.context.active_object; l.data.energy=energy; l.data.size=3.0
area((4,-5,7),300); area((-5,-4,4),150); area((0,6,6),100)
bpy.ops.object.light_add(type='SUN', location=(0,0,10)); bpy.context.active_object.data.energy=2.0
bpy.ops.object.camera_add(location=(0,-8.5,2.3))
cam=bpy.context.active_object; cam.data.lens=50
d=mathutils.Vector((0,0,2.05))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
scene.camera=cam
scene.render.resolution_x=720; scene.render.resolution_y=720
scene.render.image_settings.file_format='PNG'
scene.render.filepath=D+"/renders/pond_boots_glb_front.png"
bpy.ops.render.render(write_still=True)
meshes=[o.name for o in bpy.data.objects if o.type=='MESH']
print("GLB CHECK meshes:", meshes, flush=True)
