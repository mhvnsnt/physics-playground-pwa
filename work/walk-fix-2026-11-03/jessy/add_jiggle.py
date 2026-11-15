import bpy, json, os
OUT="/home/hatch/workspace/walk-fix-2026-11-03/jessy"
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT,"jessy_walk.blend"))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE' and 'BloodySussy' in o.name and 'Base' not in o.name][0]
sc=bpy.context.scene
bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='POSE')
pb=arm.pose.bones
data=json.load(open(os.path.join(OUT,"cmu07_cycle.json")))
ref_hip=data['ref_hip_loc']
# hip bob series (same as walk keys, scaled)
bob=[]
for fr in data['frames']:
    bob.append((fr['hip_loc'][1]-ref_hip[1])*0.02)
# lagged jiggle: angle at frame k = -bob[k-2] * 3.0, clamped, plus settle
jiggle_bones=['breast.L','breast.R','breast.L.001','breast.R.001','Butt.L.000','Butt.R.000']
act=arm.animation_data.action
print("ACTION", act.name, "FRAMES", sc.frame_start, sc.frame_end)
for k in range(len(data['frames'])):
    out=k+1
    lag=bob[max(0,k-2)]
    ang=max(-0.12, min(0.12, -lag*3.0))
    for bn in jiggle_bones:
        if bn in pb:
            b=pb[bn]; b.rotation_mode='XYZ'; b.rotation_euler=(ang,0,0); b.keyframe_insert(data_path="rotation_euler", frame=out)
print("JIGGLE_KEYS", len(jiggle_bones), "max_ang", max(abs(-b*3.0) for b in bob))
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"jessy_walk.blend"))
print("JIGGLE_SAVED")
