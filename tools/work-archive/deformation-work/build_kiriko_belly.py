import bpy, json, math, os
from mathutils import Vector
SRC="/home/hatch/workspace/bare-base-work/kiriko/kiriko_bare.blend"
OUT="/home/hatch/workspace/deformation-work/kiriko/kiriko_deform.blend"
FRAMES="/home/hatch/workspace/deformation-work/kiriko/frames_belly"
os.makedirs(FRAMES, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
body=bpy.data.objects.get("Kiriko Mesh")
arm=bpy.data.objects.get("Kiriko")
assert body and arm, (body, arm)
# rest bone heads (armature local = world here, both at origin)
bones={}
for b in arm.data.bones:
    bones[b.name]=(Vector(b.head_local), Vector(b.tail_local))
def bone_head(name):
    return bones[name][0]
# landmark table
landmarks={
 "belly": ("abdomenLower", 0.30),
 "breast_L": ("lBreast", 0.20),
 "breast_R": ("rBreast", 0.20),
 "pelvis_rear": ("pelvis", 0.32),
 "thigh_L": ("lThighBend", 0.22),
 "thigh_R": ("rThighBend", 0.22),
}
# body world verts
mw=body.matrix_world
verts=[mw @ v.co for v in body.data.vertices]
report={"body":body.name,"verts":len(verts),"landmarks":{},"areas":{}}
for name,(bn,rad) in landmarks.items():
    c=bone_head(bn)
    report["landmarks"][name]={"bone":bn,"head":[round(x,4) for x in c],"radius":rad}
    # area verts: within radius of bone head, with side filter for front/rear areas
    sel=[]
    for i,co in enumerate(verts):
        d=(co-c).length
        if d>rad: continue
        if name=="belly" and co.y<0.02: continue
        if name.startswith("breast") and co.y<0.02: continue
        if name=="pelvis_rear" and co.y>-0.02: continue
        sel.append((i,d))
    if sel:
        cen=sum((verts[i] for i,_ in sel), Vector())/len(sel)
    else:
        cen=c
    report["areas"][name]={"verts":len(sel),"centroid":[round(x,4) for x in cen],"bone_head":[round(x,4) for x in c]}
    print(name, "verts", len(sel), "centroid", cen, "bone", c)
with open("/home/hatch/workspace/deformation-work/kiriko/landmarks.json","w") as f: json.dump(report,f,indent=1)
# ---- Build belly area only in this run ----
AREA="belly"; BN,RAD=landmarks[AREA]; C=bone_head(BN)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=body; body.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
# select verts by distance in edit mode via bmesh
import bmesh
bm=bmesh.from_edit_mesh(body.data)
bm.verts.ensure_lookup_table()
sel_idx=[]
for v in bm.verts:
    co=mw @ v.co
    d=(co-C).length
    if d<=RAD and co.y>=0.02:
        v.select=True; sel_idx.append(v.index)
    else:
        v.select=False
# also select every face fully inside the area, so the duplicate keeps faces (cloth + surface deform need faces, not verts alone)
for f in bm.faces:
    f.select = all(v.select for v in f.verts)
bmesh.update_edit_mesh(body.data)
print("BELLY selected", len(sel_idx), "faces", sum(1 for f in bm.faces if f.select))
# duplicate + separate -> sim mesh (this is the screenshot step)
bpy.ops.mesh.duplicate_move()
bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')
# vertex group on original, smooth falloff weights (object mode only)
vg=body.vertex_groups.new(name=AREA)
for i in sel_idx:
    co=verts[i]; d=(co-C).length
    w=max(0.0, 1.0-(d/RAD)**2)
    vg.add([i], w, 'REPLACE')
sim=None
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.startswith("Kiriko Mesh.") and o is not body:
        sim=o
assert sim, "sim mesh not created"
sim.name="Kiriko Mesh.belly_sim"
print("SIM", sim.name, len(sim.data.vertices))
# pin group on sim: boundary verts weight 1, centre 0
# sim verts are in same world coords (object at same location)
pin=sim.vertex_groups.new(name="pin")
for v in sim.data.vertices:
    co=mw @ v.co; d=(co-C).length
    # pin near edge: d > 0.8*RAD -> 1, else smooth down
    w=0.0 if d<0.6*RAD else min(1.0,(d-0.6*RAD)/(0.4*RAD))
    pin.add([v.index], w, 'REPLACE')
# Original body: Surface Deform, target sim, falloff 4, strength 1, group belly, then Bind
bpy.context.view_layer.objects.active=body
sd=body.modifiers.new("SurfaceDeform","SURFACE_DEFORM")
sd.target=sim; sd.vertex_group=AREA; sd.falloff=4.0; sd.strength=1.0
# move Surface Deform after Armature if present
# Blender modifier move: use bpy.ops.object.modifier_move_to_index? try
try:
    bpy.ops.object.modifier_move_to_index(modifier=sd.name, index=0)
except Exception as e:
    print("modifier move note", e)
print("modifiers on body:", [(m.type, m.name) for m in body.modifiers])
# Bind (must be in object mode, active = body)
bpy.ops.object.surfacedeform_bind(modifier=sd.name)
print("SurfaceDeform bind done, is_bound:", sd.is_bound)
# Cloth on sim mesh
bpy.context.view_layer.objects.active=sim; sim.select_set(True)
mod=sim.modifiers.new("Cloth","CLOTH")
s=mod.settings
s.quality=5; s.mass=0.30; s.tension_stiffness=15.0; s.compression_stiffness=15.0; s.shear_stiffness=5.0; s.bending_stiffness=0.5
s.tension_damping=5.0; s.compression_damping=5.0; s.shear_damping=5.0; s.bending_damping=0.5
s.air_damping=1.0
s.vertex_group_mass="pin"
# collision settings for cloth self? keep defaults
# Scene: bright, plain, camera on belly
scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=60; scene.render.fps=24
scene.render.resolution_x=480; scene.render.resolution_y=480; scene.render.resolution_percentage=100
scene.render.engine='BLENDER_WORKBENCH'; scene.display.shading.type='SOLID'
# world bright
w=scene.world
if not w: w=bpy.data.worlds.new("World"); scene.world=w
w.use_nodes=True
bg=w.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.95,0.95,0.95,1); bg.inputs[1].default_value=1.0
# light
if "Sun" not in bpy.data.objects:
    bpy.ops.object.light_add(type='SUN', location=(2, -2, 4))
# camera
bpy.ops.object.camera_add(location=(0, -1.1, 1.30), rotation=(math.radians(90), 0, 0))
cam=bpy.context.active_object; cam.name="Cam_Belly"; scene.camera=cam
# hide sim mesh and poker? No: poker visible, sim mesh hidden in render (it drives original) but visible? Hide sim from render, keep viewport
sim.hide_render=True
# Bake cloth cache
scene.frame_set(1)
# ptcache bake for sim cloth
try:
    bpy.context.view_layer.objects.active=sim
    bpy.ops.ptcache.bake_all(bake=True)
    print("cloth bake ok")
except Exception as e:
    print("cloth bake FAILED", repr(e))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
# render frames (Workbench, honest label)
scene.render.filepath=FRAMES+"/frame_"
scene.render.image_settings.file_format='PNG'
for f in range(1,61):
    scene.frame_set(f)
    scene.render.filepath=f"{FRAMES}/frame_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("RENDERED 60 frames")
