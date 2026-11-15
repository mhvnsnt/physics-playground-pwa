import bpy
from mathutils import Vector
D="/home/hatch/workspace/all-models-fix/spooki"
bpy.ops.wm.open_mainfile(filepath=D+"/spooki_idle.blend")
w=bpy.data.worlds['World']; w.use_nodes=True
bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(0.62,0.62,0.65,1); bg.inputs[1].default_value=1.0
cam=bpy.data.objects.get("Camera")
cam.location=(36,-54,12)
cam.rotation_euler=(Vector((0,-2,6.5))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=720; sc.render.resolution_y=720; sc.frame_start=1; sc.frame_end=31
sc.render.filepath=D+"/idle_frames/f_"
import os; os.makedirs(D+"/idle_frames", exist_ok=True)
bpy.ops.render.render(animation=True); print("IDLE MOTION DONE")
