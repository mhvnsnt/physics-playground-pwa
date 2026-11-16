import bpy, os, math
D = "/home/hatch/workspace/pond-boots-work"
SRC = D + "/pond_boots_work.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
log = open(D + "/build.log", "w")
def L(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n"); log.flush()
# --- Render visibility: character set only; helpers + hidden anatomy stay out ---
CHAR = {"Body_belt.dmx","Body_google.dmx","Body_mask.dmx","boots","gloves","Hair","suit","tsuyu"}
for o in bpy.data.objects:
    if o.type in ('MESH','CAMERA','LIGHT'):
        o.hide_render = (o.name not in CHAR)
    if o.type == 'ARMATURE':
        o.hide_render = True
L("character meshes visible:", sorted(CHAR))
L("Penis hide_render:", bpy.data.objects['Penis'].hide_render, "Bulge hide_render:", bpy.data.objects['Bulge'].hide_render)
# --- Bright world + lights (proof floor: Cycles, denoise, bright) ---
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
world = bpy.data.worlds.new("BrightWorld") if not bpy.data.worlds else bpy.data.worlds[0]
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.92, 0.92, 0.92, 1.0)
bg.inputs[1].default_value = 1.0
scene.world = world
def area(name, loc, energy, size=3.0):
    bpy.ops.object.light_add(type='AREA', location=loc)
    l = bpy.context.active_object; l.name = name; l.data.energy = energy; l.data.size = size
    return l
def look_at(cam, target):
    import mathutils
    d = mathutils.Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
area("Key", (4, -5, 7), 300)
area("Fill", (-5, -4, 4), 150)
area("Rim", (0, 6, 6), 100)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
bpy.context.active_object.data.energy = 2.0
# --- Cameras: figure Z 0..4.13, centre (0,0,2.05); front is -Y ---
def make_cam(name, loc):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object; cam.name = name; cam.data.lens = 50
    look_at(cam, (0, 0, 2.05))
    return cam
cam_front = make_cam("Cam_Front", (0, -8.5, 2.3))
cam_q34 = make_cam("Cam_Q34", (5.0, -6.5, 2.8))
scene.camera = cam_front
scene.render.resolution_x = 720; scene.render.resolution_y = 720
scene.render.image_settings.file_format = 'PNG'
# --- Author a step-in-place action on the ORIGINAL rig (proof, not a finished walk) ---
arm = bpy.data.objects['tsuyu rig']
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE')
for bn in ['thigh.L','thigh.R','shin.L','shin.R','foot.L','foot.R','upper_arm.L','upper_arm.R','forearm.L','forearm.R']:
    pb = arm.pose.bones.get(bn)
    if pb: pb.rotation_mode = 'XYZ'
def key(bn, frame, rot):
    pb = arm.pose.bones[bn]
    pb.rotation_euler = rot
    pb.keyframe_insert(data_path="rotation_euler", frame=frame)
# frame: 1 rest, 8 L fwd/R back, 16 rest, 24 R fwd/L back, 31 rest (loop closes)
Z = (0,0,0)
key('thigh.L', 1, Z); key('thigh.R', 1, Z); key('shin.L', 1, Z); key('shin.R', 1, Z)
key('foot.L', 1, Z); key('foot.R', 1, Z); key('upper_arm.L', 1, Z); key('upper_arm.R', 1, Z)
key('thigh.L', 8, (-0.35,0,0)); key('shin.L', 8, (0.20,0,0)); key('foot.L', 8, (0.15,0,0))
key('thigh.R', 8, (0.25,0,0));  key('shin.R', 8, (0.55,0,0)); key('foot.R', 8, (-0.30,0,0))
key('upper_arm.L', 8, (0,0,0.25)); key('upper_arm.R', 8, (0,0,-0.25))
key('thigh.L', 16, Z); key('thigh.R', 16, Z); key('shin.L', 16, Z); key('shin.R', 16, Z)
key('foot.L', 16, Z); key('foot.R', 16, Z); key('upper_arm.L', 16, Z); key('upper_arm.R', 16, Z)
key('thigh.R', 24, (-0.35,0,0)); key('shin.R', 24, (0.20,0,0)); key('foot.R', 24, (0.15,0,0))
key('thigh.L', 24, (0.25,0,0));  key('shin.L', 24, (0.55,0,0)); key('foot.L', 24, (-0.30,0,0))
key('upper_arm.R', 24, (0,0,0.25)); key('upper_arm.L', 24, (0,0,-0.25))
key('thigh.L', 31, Z); key('thigh.R', 31, Z); key('shin.L', 31, Z); key('shin.R', 31, Z)
key('foot.L', 31, Z); key('foot.R', 31, Z); key('upper_arm.L', 31, Z); key('upper_arm.R', 31, Z)
act = arm.animation_data.action
act.name = "PondStep"
L("action:", act.name, "frames:", act.frame_range[0], act.frame_range[1])
bpy.ops.object.mode_set(mode='OBJECT')
# --- Stills at rest pose (frame 1) ---
scene.frame_set(1)
scene.camera = cam_front
scene.render.filepath = D + "/renders/pond_boots_front.png"
bpy.ops.render.render(write_still=True)
L("rendered front still")
scene.camera = cam_q34
scene.render.filepath = D + "/renders/pond_boots_q34.png"
bpy.ops.render.render(write_still=True)
L("rendered q34 still")
# --- GLB export: character meshes + armature only ---
bpy.ops.object.select_all(action='DESELECT')
for name in CHAR:
    bpy.data.objects[name].select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
scene.frame_set(1)
bpy.ops.export_scene.gltf(
    filepath=D + "/pond_boots.glb", export_format='GLB',
    export_materials='EXPORT', export_image_format='AUTO',
    export_texcoords=True, export_normals=True, export_tangents=False,
    export_animations=True, export_frame_range=True, export_force_sampling=True,
    export_skins=True, use_selection=True, export_yup=True)
L("exported GLB")
bpy.ops.wm.save_mainfile(filepath=SRC)
L("saved work blend")
