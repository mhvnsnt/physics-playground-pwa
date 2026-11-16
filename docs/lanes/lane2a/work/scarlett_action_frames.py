import bpy, os, math
OUT = "/home/hatch/workspace/lane2a-work/work"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/phone-glbs-raw/scarlett_phone_decoded.glb")
arm = None; body = None
for o in bpy.data.objects:
    if o.type == 'ARMATURE': arm = o
    if o.type == 'MESH': body = o
print("ARM", arm.name if arm else None, "BODY", body.name if body else None)
print("ACTIONS", [a.name for a in bpy.data.actions])
act = None
if arm and arm.animation_data and arm.animation_data.action:
    act = arm.animation_data.action
    print("ARM_ACTION", act.name, "range", act.frame_range[:])
elif bpy.data.actions:
    act = bpy.data.actions[0]
    print("FIRST_ACTION", act.name, "range", act.frame_range[:])
# bbox for framing
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
eo = body.evaluated_get(dg)
xs = [v.co.x for v in eo.data.vertices]; ys = [v.co.y for v in eo.data.vertices]; zs = [v.co.z for v in eo.data.vertices]
print("BBOX x", min(xs), max(xs), "y", min(ys), max(ys), "z", min(zs), max(zs))
cz = (min(zs) + max(zs)) / 2.0; h = max(zs) - min(zs)
dist = max(2.0, h * 2.1)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.render.resolution_x = 480; scene.render.resolution_y = 640
scene.render.film_transparent = False
world = bpy.data.worlds.new("WorldBright"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.96, 0.96, 0.97, 1); bg.inputs[1].default_value = 1.0
sun = bpy.data.lights.new("SunB", "SUN"); sun.energy = 4.0
so = bpy.data.objects.new("SunB", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (0.6, 0.1, 0.3)
area = bpy.data.lights.new("FillB", "AREA"); area.energy = 1200; area.size = 3.0
ao = bpy.data.objects.new("FillB", area); bpy.context.collection.objects.link(ao); ao.location = (-2.0, -3.0, cz + 0.6); ao.rotation_euler = (math.radians(90), 0, math.radians(-35))
area2 = bpy.data.lights.new("Fill2B", "AREA"); area2.energy = 800; area2.size = 3.0
ao2 = bpy.data.objects.new("Fill2B", area2); bpy.context.collection.objects.link(ao2); ao2.location = (2.0, -3.0, cz + 0.6); ao2.rotation_euler = (math.radians(90), 0, math.radians(35))
camdata = bpy.data.cameras.new("CamA"); camdata.lens = 50
cam = bpy.data.objects.new("CamA", camdata); bpy.context.collection.objects.link(cam)
cam.location = (0.0, -dist, cz); cam.rotation_euler = (math.pi / 2, 0, 0)
scene.camera = cam
if act:
    f0, f1 = act.frame_range
    frames = [int(round(f0)), int(round(f0 + (f1 - f0) / 3)), int(round(f0 + 2 * (f1 - f0) / 3)), int(round(f1))]
    print("RENDER_FRAMES", frames)
    for fr in frames:
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(OUT, "scarlett_action001_f%d.png" % fr)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath, os.path.getsize(scene.render.filepath))
else:
    print("NO_ACTION_FOUND")
