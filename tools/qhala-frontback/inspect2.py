import bpy, re
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/qhala-complete-100/qhala_pass2_v03.blend")
rig = bpy.data.objects['qhala_rig']
names = [b.name for b in rig.pose.bones]
def show(pat):
    ms = [n for n in names if re.search(pat, n, re.I)]
    print(pat, len(ms), ms[:60])
show(r'^bip_(UpperArm|ForeArm|Hand|Shoulder|Elbow|Wrist)')
show(r'finger|thumb|pinky|index|middle|ring')
show(r'^tongue')
show(r'^jaw|chin')
show(r'brow|eyelid|eye_')
print("CAMERAS:", [(o.name, tuple(round(v,3) for v in o.location), tuple(round(v,3) for v in o.rotation_euler)) for o in bpy.data.objects if o.type=='CAMERA'])
print("ACTIVE_CAM:", bpy.context.scene.camera.name if bpy.context.scene.camera else None)
print("ACTIONS:", [(a.name, len(a.fcurves)) for a in bpy.data.actions])
sc = bpy.context.scene
print("FRAMES:", sc.frame_start, sc.frame_end, sc.render.fps, "ENGINE:", sc.render.engine, "RES:", sc.render.resolution_x, sc.render.resolution_y)
print("WORLD_STRENGTH:", sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value if sc.world and sc.world.use_nodes else None)
# which bones have keyframes in existing actions?
keyed = set()
for a in bpy.data.actions:
    for fc in a.fcurves:
        keyed.add(fc.data_path.split('"')[1] if '"' in fc.data_path else fc.data_path)
print("KEYED_BONES:", sorted(keyed)[:80])
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.shape_keys:
        print("SK_OBJ", o.name, [k.name for k in o.data.shape_keys.key_blocks])
# rig world position / character height: bounding box of body mesh
for o in bpy.data.objects:
    if o.type=='MESH' and 'qhala' in o.name.lower():
        print("MESH", o.name, "dims", tuple(round(v,3) for v in o.dimensions), "loc", tuple(round(v,3) for v in o.location))
