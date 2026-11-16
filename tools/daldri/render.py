import bpy, sys, os
argv=sys.argv[sys.argv.index("--")+1:]
mode=argv[0] if argv else "pass1"
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/daldri-work/daldri_work.blend")
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=int(argv[2]) if len(argv)>2 else 64
scene.cycles.device='CPU'
scene.render.resolution_x=480; scene.render.resolution_y=640
scene.render.use_simplify=True; scene.render.simplify_subdivision_render=0; scene.render.simplify_subdivision=0
scene.render.use_persistent_data=False
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
# Bright, well-lit, plain background by default (dark-lighting rule 2026-11-03): replace HDR world with plain light grey
world = bpy.data.worlds.new("DaldriPlain")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.85, 0.85, 0.87, 1.0)
    bg.inputs[1].default_value = 1.0
scene.world = world
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        try: o.data.energy = max(o.data.energy, 800.0)
        except Exception: pass
# camera framing: keep file camera, but fit body bbox by moving camera back if needed
cam=scene.camera
print("CAMERA before", tuple(cam.location), tuple(cam.rotation_euler))
# Full-body front framing: camera back at y=-6.5, centre height 1.7, looking +Y
cam.location=(0.0,-6.5,1.7)
cam.rotation_euler=(1.5707963,0.0,0.0)
cam.data.lens=50.0
print("CAMERA framed", tuple(cam.location), tuple(cam.rotation_euler))
# Body bbox in world at frame 1
scene.frame_set(1)
body=bpy.data.objects['Daldri Body']
mw=body.matrix_world
pts=[mw @ v.co for v in body.data.vertices]
mn=[min(p[i] for p in pts) for i in range(3)]; mx=[max(p[i] for p in pts) for i in range(3)]
print("BODY BBOX", mn, mx, "height", mx[2]-mn[2])
if mode=="pass1":
    scene.frame_set(1)
    scene.render.filepath="/home/hatch/workspace/daldri-work/daldri_pass1.png"
    bpy.ops.render.render(write_still=True)
    print("PASS1 done")
elif mode=="motion":
    outdir="/home/hatch/workspace/daldri-work/motion_frames"
    os.makedirs(outdir, exist_ok=True)
    frames=[int(x) for x in argv[1].split(",")] if len(argv)>1 and argv[1] else [1,6,11,16,21,26,31]
    for f in frames:
        scene.frame_set(f)
        scene.render.filepath=f"{outdir}/frame_{f:02d}.png"
        bpy.ops.render.render(write_still=True)
        print("FRAME done", f)
