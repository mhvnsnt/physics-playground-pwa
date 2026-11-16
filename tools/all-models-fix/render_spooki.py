import bpy, math
D="/home/hatch/workspace/all-models-fix/spooki"
bpy.ops.wm.open_mainfile(filepath=D+"/spooki_work.blend")
# find body mesh bounds for framing
body=None
for o in bpy.data.objects:
    if o.type=='MESH' and o.name=='Spooki-Body': body=o
print("body", body, body.dimensions[:] if body else None, body.location[:] if body else None)
# world bright
w=bpy.data.worlds['World']; w.use_nodes=True
bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(0.92,0.92,0.92,1); bg.inputs[1].default_value=1.0
# lights
for name,typ,loc,energy in [("Key", 'SUN',(2, -3, 4), 3.0), ("Fill", 'AREA',( -3, -2, 2), 150.0), ("Rim", 'SUN',(-1, 3, 3), 2.0)]:
    bpy.ops.object.light_add(type=typ, location=loc)
    bpy.context.active_object.data.energy=energy
    if typ=='AREA': bpy.context.active_object.data.size=2.0
# camera front: assume character faces +Y? Try front from -Y? We'll place at (0,-2.5,1.2) looking at (0,0,1.0); if back view, report will note. Use track-to empty.
bpy.ops.object.empty_add(location=(0,0,1.0)); tgt=bpy.context.active_object; tgt.name="CamTarget"
bpy.ops.object.camera_add(location=(0,-2.8,1.3)); cam=bpy.context.active_object
con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=128; sc.cycles.use_denoising=True
sc.render.resolution_x=720; sc.render.resolution_y=720; sc.render.filepath=D+"/proof_front.png"
sc.frame_start=1; sc.frame_end=1
bpy.ops.render.render(write_still=True)
print("STILL DONE")
# motion: camera orbit 31 frames, 32 samples
sc.cycles.samples=32
import mathutils
for f in range(1,32):
    ang=math.radians((f-1)*12)
    cam.location=(2.8*math.sin(ang), -2.8*math.cos(ang), 1.3)
    cam.keyframe_insert(data_path="location", frame=f)
sc.frame_start=1; sc.frame_end=31; sc.render.filepath=D+"/frames/f_"
import os; os.makedirs(D+"/frames", exist_ok=True)
bpy.ops.render.render(animation=True)
print("MOTION DONE")
