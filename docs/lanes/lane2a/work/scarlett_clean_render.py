import bpy, os, math
OUT = "/home/hatch/workspace/lane2a-work/work"
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, "scarlett_fixed.blend"))
body = None
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.strip() == 'Scarlett':
        body = o
sk = body.data.shape_keys
print("SK_CLEAN", [(kb.name, round(kb.value, 3)) for kb in sk.key_blocks])
# bright lighting, plain light background (Jay 2026-11-03 ~12:02: no dark lighting)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.render.resolution_x = 480
scene.render.resolution_y = 640
scene.render.film_transparent = False
world = bpy.data.worlds.new("WorldBright")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.96, 0.96, 0.97, 1)
bg.inputs[1].default_value = 1.0
sun = bpy.data.lights.new("SunBright", "SUN"); sun.energy = 4.0
so = bpy.data.objects.new("SunBright", sun); bpy.context.collection.objects.link(so)
so.rotation_euler = (0.6, 0.1, 0.3)
area = bpy.data.lights.new("FillBright", "AREA"); area.energy = 1200; area.size = 3.0
ao = bpy.data.objects.new("FillBright", area); bpy.context.collection.objects.link(ao)
ao.location = (-2.0, -3.0, 1.5); ao.rotation_euler = (math.radians(90), 0, math.radians(-35))
area2 = bpy.data.lights.new("Fill2Bright", "AREA"); area2.energy = 800; area2.size = 3.0
ao2 = bpy.data.objects.new("Fill2Bright", area2); bpy.context.collection.objects.link(ao2)
ao2.location = (2.0, -3.0, 1.5); ao2.rotation_euler = (math.radians(90), 0, math.radians(35))
camdata = bpy.data.cameras.new("CamClean"); camdata.lens = 50
cam = bpy.data.objects.new("CamClean", camdata); bpy.context.collection.objects.link(cam)
cam.location = (0.0, -3.6, 0.92); cam.rotation_euler = (math.pi / 2, 0, 0)
scene.camera = cam
scene.render.filepath = os.path.join(OUT, "scarlett_clean_bright.png")
bpy.ops.render.render(write_still=True)
print("RENDERED scarlett_clean_bright.png", os.path.getsize(os.path.join(OUT, "scarlett_clean_bright.png")))
# phone copy: body mesh only (same scope as the prior phone pipeline), fixed shape keys, from this fixed blend
bpy.ops.object.select_all(action='DESELECT')
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.strip() != 'Scarlett':
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type in ('MESH', 'ARMATURE'):
        o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "scarlett_fixed_phone_raw.glb"),
                          export_format='GLB', use_selection=True)
print("EXPORTED scarlett_fixed_phone_raw.glb", os.path.getsize(os.path.join(OUT, "scarlett_fixed_phone_raw.glb")))
