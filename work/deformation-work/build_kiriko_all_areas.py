import bpy, json, math, os
from mathutils import Vector
import bmesh
LOG=open("/home/hatch/workspace/deformation-work/kiriko/v3.log","w")
def log(*a):
    s=" ".join(str(x) for x in a); print(s); LOG.write(s+"\n"); LOG.flush()
SRC="/home/hatch/workspace/bare-base-work/kiriko/kiriko_bare.blend"
OUT="/home/hatch/workspace/deformation-work/kiriko/kiriko_deform_v3.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
body=bpy.data.objects["Kiriko Mesh"]; arm=bpy.data.objects["Kiriko"]
mw=body.matrix_world
local=[v.co.copy() for v in body.data.vertices]
world=[mw @ v.co for v in body.data.vertices]
# Area definitions: bone, radius, side filter, centre offset (for breast, bone head is central, offset outward/front)
AREAS={
 "belly":       ("abdomenLower", 0.30, "front", (0,0,0)),
 "breast_L":    ("lBreast", 0.22, "front", (0.10,0.18,0.02)),
 "breast_R":    ("rBreast", 0.22, "front", (-0.10,0.18,0.02)),
 "pelvis_rear": ("pelvis", 0.32, "rear", (0,-0.05,0)),
 "thigh_L":     ("lThighBend", 0.22, "any", (0,0,0)),
 "thigh_R":     ("rThighBend", 0.22, "any", (0,0,0)),
}
report={"body":body.name,"areas":{},"binds":{}}
for name,(bn,rad,side,off) in AREAS.items():
    bh=Vector(arm.data.bones[bn].head_local); C=bh+Vector(off)
    sel=set(i for i,co in enumerate(world) if (co-C).length<=rad and (side=="any" or (side=="front" and co.y>=0.02) or (side=="rear" and co.y<=-0.02)))
    faces=[list(p.vertices) for p in body.data.polygons if all(i in sel for i in p.vertices)]
    # clean sim mesh, triangulated (bind fails on concave quads in Blender 5.2)
    remap={old:new for new,old in enumerate(sorted(sel))}
    mesh=bpy.data.meshes.new(f"Kiriko Mesh.{name}_sim_mesh")
    mesh.from_pydata([local[old] for old in sorted(sel)], [], [[remap[i] for i in f] for f in faces]); mesh.update()
    # triangulate via bmesh
    bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(mesh); bm.free()
    sim=bpy.data.objects.new(f"Kiriko Mesh.{name}_sim", mesh); sim.matrix_world=mw; bpy.context.collection.objects.link(sim)
    pin=sim.vertex_groups.new(name="pin")
    for new,old in enumerate(sorted(sel)):
        d=(world[old]-C).length; w=0.0 if d<0.6*rad else min(1.0,(d-0.6*rad)/(0.4*rad)); pin.add([new], w, 'REPLACE')
    vg=body.vertex_groups.new(name=name)
    for i in sel:
        d=(world[i]-C).length; vg.add([i], max(0.0,1.0-(d/rad)**2), 'REPLACE')
    bpy.context.view_layer.objects.active=body
    sd=body.modifiers.new(f"SurfaceDeform_{name}","SURFACE_DEFORM"); sd.target=sim; sd.vertex_group=name; sd.falloff=4.0; sd.strength=1.0
    r=bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    log(name, "bone", bn, "centre", [round(x,3) for x in C], "verts", len(sel), "faces", len(faces), "sim_tris", len(mesh.polygons), "bind", r, sd.is_bound)
    report["areas"][name]={"bone":bn,"bone_head":[round(x,4) for x in bh],"centre":[round(x,4) for x in C],"radius":rad,"side":side,"verts":len(sel),"faces":len(faces),"sim_tris":len(mesh.polygons)}
    report["binds"][name]=bool(sd.is_bound)
    # cloth after bind
    bpy.context.view_layer.objects.active=sim
    mod=sim.modifiers.new("Cloth","CLOTH"); s=mod.settings
    s.quality=5; s.mass=0.30; s.tension_stiffness=15.0; s.compression_stiffness=15.0; s.shear_stiffness=5.0; s.bending_stiffness=0.5
    s.tension_damping=5.0; s.compression_damping=5.0; s.shear_damping=5.0; s.bending_damping=0.5; s.air_damping=1.0; s.vertex_group_mass="pin"
    sim.hide_render=True
with open("/home/hatch/workspace/deformation-work/kiriko/areas.json","w") as f: json.dump(report,f,indent=1)
# Hook placement (measured, from physics-rugged report): pelvis rear
hook={"bone":"pelvis","bone_head":[0.0001,-0.0055,1.1158],"hip_head":[0.0,-0.0043,1.0984],"pelvis_rear_centroid":[round(x,4) for x in report["areas"]["pelvis_rear"]["centre"]],"prop_root":[0,-0.30,1.02],"prop_scale_effective":0.0084,"prop_length_m":0.20,"note":"prop root is outside the rear surface, tip toward measured rear-pelvis surface; contact is a proxy sphere/capsule stopped at the surface, never passed through the mesh"}
with open("/home/hatch/workspace/deformation-work/kiriko/hook_placement.json","w") as f: json.dump(hook,f,indent=1)
log("hook placement:", hook)
# Pokers: belly (front) and pelvis_rear (rear) only for the first test videos; other areas have cloth+bind ready, poker can be added by the same function
def make_poker(name, centre, direction, front_dist=0.30, poke_in=0.06):
    # direction: unit vector pointing from body outward; poker starts centre+dir*front_dist, pokes to centre+dir*(-poke_in) approx via surface: use centre as surface point
    start=centre+direction*front_dist; poke=centre-direction*poke_in
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=start)
    pk=bpy.context.active_object; pk.name=name
    pk.modifiers.new("Collision","COLLISION"); pk.modifiers["Collision"].settings.thickness_outer=0.02
    # keyframe location along direction: store start/poke, animate componentwise via location keyframes (sphere moves in straight line)
    for fr,loc in [(1,start),(20,poke),(35,poke),(50,start),(60,start)]:
        pk.location=loc; pk.keyframe_insert(data_path="location", frame=fr)
    log("poker", name, "start", [round(x,3) for x in start], "poke", [round(x,3) for x in poke])
    return pk
belly_c=Vector(report["areas"]["belly"]["centre"]); belly_front_y=max(world[i].y for i in range(len(world)) if i in set()) if False else None
# belly surface point: use max y among belly verts
# recompute belly sel quickly from report? use area centre + front direction: surface approx centre + (0,0.18,0) - use stored front_y from v2 (0.2876 at z~1.28) - instead compute from body verts near centre z
belly_verts=[world[i] for i,v in enumerate(world) if (v-Vector(report["areas"]["belly"]["centre"])).length<=0.30 and v.y>=0.02]
belly_surface=Vector((0, max(v.y for v in belly_verts), 1.28))
make_poker("Poker_Belly", belly_surface, Vector((0,1,0)))
pelvis_verts=[world[i] for i,v in enumerate(world) if (v-Vector(report["areas"]["pelvis_rear"]["centre"])).length<=0.32 and v.y<=-0.02]
pelvis_surface=Vector((0, min(v.y for v in pelvis_verts), 1.10))
make_poker("Poker_PelvisRear", pelvis_surface, Vector((0,-1,0)))
# Scene bright, camera belly
scene=bpy.context.scene; scene.frame_start=1; scene.frame_end=60; scene.render.fps=24; scene.render.resolution_x=480; scene.render.resolution_y=480
bpy.ops.object.camera_add(location=(0, -1.1, 1.30)); cam=bpy.context.active_object; cam.name="Cam_Belly"
d=belly_surface-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); scene.camera=cam
w=scene.world
if not w: w=bpy.data.worlds.new("World"); scene.world=w
w.use_nodes=True; bg=w.node_tree.nodes.get("Background"); bg.inputs[0].default_value=(0.95,0.95,0.95,1); bg.inputs[1].default_value=1.0
bpy.ops.object.light_add(type='SUN', location=(2,-2,4))
for o in bpy.data.objects:
    if o.type=='MESH' and o is not body and not o.name.endswith("_sim") and not o.name.startswith("Poker"):
        o.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log("SAVED", OUT)
# displacement measurement belly + pelvis at frame 20 vs 1
def eval_verts(frame):
    scene.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); return [ev.matrix_world @ v.co for v in ev.data.vertices]
for area, selset in [("belly", None), ("pelvis_rear", None)]:
    pass
# recompute sels for measurement
for name,(bn,rad,side,off) in AREAS.items():
    if name not in ("belly","pelvis_rear"): continue
    bh=Vector(arm.data.bones[bn].head_local); C=bh+Vector(off)
    sel=[i for i,co in enumerate(world) if (co-C).length<=rad and (side=="any" or (side=="front" and co.y>=0.02) or (side=="rear" and co.y<=-0.02))]
    v1=eval_verts(1); v20=eval_verts(20)
    disp=[(v20[i]-v1[i]).length for i in sel]
    log("displacement", name, "max", round(max(disp),4), "mean", round(sum(disp)/len(disp),4))
LOG.close()
