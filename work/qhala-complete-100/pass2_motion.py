import bpy, os, math
src="/home/hatch/workspace/qhala-complete-100/qhala_COMPLETE.blend"
work="/home/hatch/workspace/qhala-complete-100/qhala_pass2_work.blend"
frames_dir="/home/hatch/workspace/qhala-complete-100/qhala_pass2_frames"
os.makedirs(frames_dir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
rig=bpy.data.objects['qhala_rig']
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=144; scene.render.fps=24
# Bright, plain background per Jay's 2026-11-03 dark-lighting rule: no dark/moody lighting
world=scene.world
if world and world.use_nodes:
    bg=world.node_tree.nodes.get('Background')
    if bg:
        bg.inputs['Color'].default_value=(0.85,0.85,0.88,1.0)
        bg.inputs['Strength'].default_value=1.0
scene.render.film_transparent=False
# Capture base pose
def base(bname):
    pb=rig.pose.bones[bname]
    return (tuple(pb.location), tuple(pb.rotation_euler))
KF=[1,37,73,109,145]
def set_keys(bname, loc_off, rot_off):
    pb=rig.pose.bones[bname]
    bl,br=base(bname)
    for i,fr in enumerate(KF):
        scene.frame_set(fr)
        pb.location=(bl[0]+loc_off[i][0], bl[1]+loc_off[i][1], bl[2]+loc_off[i][2])
        pb.rotation_euler=(br[0]+rot_off[i][0], br[1]+rot_off[i][1], br[2]+rot_off[i][2])
        pb.keyframe_insert(data_path="location", frame=fr)
        pb.keyframe_insert(data_path="rotation_euler", frame=fr)
    print("keyed",bname)
Z=(0,0,0)
set_keys('hips', [(0,0,0),(0.09,0,0.04),(0,0,0.06),(-0.09,0,0.04),(0,0,0)], [(0,0,0),(-0.04,0,0.12),(0,0,0),(-0.04,0,-0.12),(0,0,0)])
set_keys('bip_spine_1_fk', [Z]*5, [(0,0,0),(0.05,0,0.10),(0.08,0,0),(0.05,0,-0.10),(0,0,0)])
set_keys('bip_spine_2_fk', [Z]*5, [(0,0,0),(0,0,0.12),(0,0,0),(0,0,-0.12),(0,0,0)])
set_keys('head', [Z]*5, [(0,0,0),(0.12,0.06,0.28),(0,0,0),(0.16,-0.06,-0.28),(0,0,0)])
set_keys('bip_UpperArm_ik_target_l', [(0,0,0),(0,0.25,-0.18),(0,0,-0.05),(0,-0.25,-0.18),(0,0,0)], [Z]*5)
set_keys('bip_UpperArm_ik_target_r', [(0,0,0),(0,-0.25,-0.18),(0,0,-0.05),(0,0.25,-0.18),(0,0,0)], [Z]*5)
set_keys('bip_hip_ik_target_l', [(0,0,0),(0.03,0,0.12),(0,0,0),(0,0,0),(0,0,0)], [Z]*5)
set_keys('bip_hip_ik_target_r', [(0,0,0),(0,0,0), (0,0,0),(-0.03,0,0.12),(0,0,0)], [Z]*5)
set_keys('bip_tail01-master', [Z]*5, [(0,0,0),(0.20,0,0.40),(0,0,0),(-0.20,0,-0.40),(0,0,0)])
set_keys('eyetarget', [(0,0,0),(0.10,0,0.04),(0,0,0),(-0.10,0,-0.04),(0,0,0)], [Z]*5)
set_keys('tongue00-master', [Z]*5, [(0,0,0),(0,0,0),(0.12,0,0),(0,0,0),(0,0,0)])
# Shapekeys
def sk_keys(objname, kbname, values):
    o=bpy.data.objects[objname]
    kb=o.data.shape_keys.key_blocks[kbname]
    for fr,val in values:
        scene.frame_set(fr)
        kb.value=val
        kb.keyframe_insert(data_path="value", frame=fr)
    print("sk",objname,kbname,values)
sk_keys('qhala_head','blink',[(1,0),(36,0),(37,1),(38,0),(108,0),(109,1),(110,0),(145,0)])
sk_keys('qhala_eyelashes','blink',[(1,0),(36,0),(37,1),(38,0),(108,0),(109,1),(110,0),(145,0)])
sk_keys('qhala_head','smile',[(1,0),(73,0.35),(145,0)])
sk_keys('qhala_head','lips part',[(1,0.05),(73,0.18),(145,0.05)])
sk_keys('qhala_head','eyebrow up',[(1,0),(73,0.15),(145,0)])
# Rename actions plainly
for act in list(bpy.data.actions):
    print("action",act.name)
    if act.name=='qhala_rigAction': act.name='QHala_AUTHORED_LIFE_v01'
    elif 'cobra_girl_head' in act.name: act.name='QHala_AUTHORED_LIFE_head_shapekeys'
    elif 'Cube.002' in act.name: act.name='QHala_AUTHORED_LIFE_lash_shapekeys'
# Eevee render sequence, bright
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=8
scene.render.resolution_x=540; scene.render.resolution_y=720
scene.render.filepath=os.path.join(frames_dir,"frame_")
scene.render.image_settings.file_format='PNG'
scene.frame_start=1; scene.frame_end=144
bpy.ops.render.render(animation=True)
print("EEVEE DONE", len(os.listdir(frames_dir)))
# Cycles still, frame 73, bright
scene.render.engine='CYCLES'
scene.cycles.samples=128
scene.cycles.use_denoising=True
scene.frame_set(73)
scene.render.filepath="/home/hatch/workspace/qhala-complete-100/qhala_complete_pass1.png"
bpy.ops.render.render(write_still=True)
print("CYCLES STILL DONE")
bpy.ops.wm.save_mainfile(filepath=work)
print("SAVED WORK",work)
