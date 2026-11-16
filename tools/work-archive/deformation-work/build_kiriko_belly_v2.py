import bpy, json, math, os, sys
from mathutils import Vector
LOG=open("/home/hatch/workspace/deformation-work/kiriko/v2.log","w")
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.write(s+"\n"); LOG.flush()
SRC="/home/hatch/workspace/bare-base-work/kiriko/kiriko_bare.blend"
OUT="/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v2.blend"
FRAMES="/home/hatch/workspace/deformation-work/kiriko/frames_belly_v2"
os.makedirs(FRAMES, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
body=bpy.data.objects["Kiriko Mesh"]; arm=bpy.data.objects["Kiriko"]
C=Vector(arm.data.bones["abdomenLower"].head_local); RAD=0.30
mw=body.matrix_world
# local verts, world coords for selection
local=[v.co.copy() for v in body.data.vertices]
world=[mw @ v.co for v in body.data.vertices]
sel=set(i for i,co in enumerate(world) if (co-C).length<=RAD and co.y>=0.02)
faces=[]
for p in body.data.polygons:
    idx=list(p.vertices)
    if all(i in sel for i in idx):
        faces.append(idx)
log("belly verts", len(sel), "faces", len(faces), "bone", C)
# clean sim mesh, no shapekeys
remap={old:new for new,old in enumerate(sorted(sel))}
verts=[local[old] for old in sorted(sel)]
mesh=bpy.data.meshes.new("Kiriko Mesh.belly_sim_mesh")
mesh.from_pydata(verts, [], [[remap[i] for i in f] for f in faces])
mesh.update()
sim=bpy.data.objects.new("Kiriko Mesh.belly_sim", mesh)
sim.matrix_world=mw
bpy.context.collection.objects.link(sim)
log("sim verts", len(mesh.vertices), "polys", len(mesh.polygons))
# pin group on sim
pin=sim.vertex_groups.new(name="pin")
for new,old in enumerate(sorted(sel)):
    d=(world[old]-C).length
    w=0.0 if d<0.6*RAD else min(1.0,(d-0.6*RAD)/(0.4*RAD))
    pin.add([new], w, 'REPLACE')
# body vertex group belly
vg=body.vertex_groups.new(name="belly")
for i in sel:
    d=(world[i]-C).length; vg.add([i], max(0.0,1.0-(d/RAD)**2), 'REPLACE')
# Surface Deform first in stack, then bind (before cloth exists)
bpy.context.view_layer.objects.active=body
sd=body.modifiers.new("SurfaceDeform","SURFACE_DEFORM")
sd.target=sim; sd.vertex_group="belly"; sd.falloff=4.0; sd.strength=1.0
bpy.ops.object.modifier_move_to_index(modifier=sd.name, index=0)
log("bind op:", bpy.ops.object.surfacedeform_bind(modifier=sd.name), "is_bound:", sd.is_bound)
# Cloth on sim, after bind
bpy.context.view_layer.objects.active=sim
mod=sim.modifiers.new("Cloth","CLOTH"); s=mod.settings
s.quality=5; s.mass=0.30; s.tension_stiffness=15.0; s.compression_stiffness=15.0; s.shear_stiffness=5.0; s.bending_stiffness=0.5
s.tension_damping=5.0; s.compression_damping=5.0; s.shear_damping=5.0; s.bending_damping=0.5; s.air_damping=1.0
s.vertex_group_mass="pin"
# Poker sphere + Collision
front_y=max(world[i].y for i in sel)
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0, front_y+0.30, 1.28))
poker=bpy.context.active_object; poker.name="Poker_Belly"
poker.modifiers.new("Collision","COLLISION"); poker.modifiers["Collision"].settings.thickness_outer=0.02
def key_y(frame, y):
    poker.location=(0, y, 1.28); poker.keyframe_insert(data_path="location", frame=frame)
key_y(1, front_y+0.30); key_y(20, front_y-0.06); key_y(35, front_y-0.06); key_y(50, front_y+0.30); key_y(60, front_y+0.30)
log("front_y", front_y, "poke_y", front_y-0.06)
# Scene bright, camera tracked to belly centre
scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=60; scene.render.fps=24
scene.render.resolution_x=480; scene.render.resolution_y=480
centre=Vector((0, front_y, 1.15))
bpy.ops.object.camera_add(location=(0, -1.1, 1.30))
cam=bpy.context.active_object; cam.name="Cam_Belly"
d=centre-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); scene.camera=cam
w=scene.world
if not w: w=bpy.data.worlds.new("World"); scene.world=w
w.use_nodes=True; bg=w.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.95,0.95,0.95,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN', location=(2,-2,4))
sim.hide_render=True
# hide other big meshes in render (hair etc) to keep test fast and belly clear
for o in bpy.data.objects:
    if o.type=='MESH' and o not in (body, sim, poker):
        o.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log("SAVED", OUT, "bound:", sd.is_bound)
# measure displacement: evaluate at frame 1 and 20
def eval_belly_verts(frame):
    scene.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    ev=body.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]
v1=eval_belly_verts(1); v20=eval_belly_verts(20)
disp=[(v20[i]-v1[i]).length for i in sel]
log("displacement frame20 vs frame1: max", round(max(disp),4), "mean", round(sum(disp)/len(disp),4), "n", len(disp))
# render: try Workbench animation, fall back note if no frames
scene.render.engine='BLENDER_WORKBENCH'
scene.render.filepath=FRAMES+"/frame_"
scene.render.image_settings.file_format='PNG'
try:
    bpy.ops.render.render(animation=True)
    log("workbench animation render attempted")
except Exception as e:
    log("workbench render FAILED", repr(e))
import glob
log("frames rendered:", len(glob.glob(FRAMES+"/*.png")))
LOG.close()
