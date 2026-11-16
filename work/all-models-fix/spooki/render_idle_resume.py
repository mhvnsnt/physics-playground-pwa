import bpy
from mathutils import Vector
D="/home/hatch/workspace/all-models-fix/spooki"
bpy.ops.wm.open_mainfile(filepath=D+"/spooki_idle.blend")
# Empty grease-pencil annotation (Retopo_Mesh.005_SurfaceDrawing: 1 layer, 0 frames,
# 0 strokes) forces a GPU/EGL context at Cycles render start and aborts this VM
# (no system libEGL). Hiding it in-memory only is visually identical; the .blend
# on disk is NOT saved. Do not remove this without restoring libEGL first.
for _o in bpy.data.objects:
    if _o.type == 'GREASEPENCIL':
        _o.hide_render = True
        print("GP HIDDEN", _o.name, flush=True)
w=bpy.data.worlds['World']; w.use_nodes=True
bg=w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(0.62,0.62,0.65,1); bg.inputs[1].default_value=1.0
cam=bpy.data.objects.get("Camera")
cam.location=(36,-54,12)
cam.rotation_euler=(Vector((0,-2,6.5))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x=720; sc.render.resolution_y=720; sc.frame_start=10; sc.frame_end=31
sc.render.filepath=D+"/idle_frames/f_"
import os; os.makedirs(D+"/idle_frames", exist_ok=True)
bpy.ops.render.render(animation=True); print("IDLE MOTION DONE")
