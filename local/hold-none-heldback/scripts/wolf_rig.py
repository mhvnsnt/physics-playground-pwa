import bpy, json, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="rigify")
GLB="/home/hatch/workspace/browser_downloads/sess-1454347494/browser-download-20261103T015729.167123732Z-20-the_wolf__rig_blender_werewolf_version.glb"
OUT_BLEND="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend"
bpy.ops.import_scene.gltf(filepath=GLB)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
print("IMPORTED_MESHES", len(meshes), flush=True)
# keep world transforms, then join
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
for o in meshes:
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.object.join()
wolf=bpy.context.active_object
wolf.name="WolfWerewolf"
print("JOINED", wolf.name, "verts", len(wolf.data.vertices), "tris", len(wolf.data.polygons), flush=True)
# decimate (single simplifier) to phone range
m=wolf.modifiers.new(name="PHONE_DECIMATE", type='DECIMATE'); m.ratio=0.047; m.decimate_type='COLLAPSE'
bpy.context.view_layer.objects.active=wolf
bpy.ops.object.modifier_apply(modifier="PHONE_DECIMATE")
print("DECIMATED tris", len(wolf.data.polygons), flush=True)
# bounds + torso centroid from world verts
vs=[v.co for v in wolf.data.vertices]
xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
xmin,xmax,ymin,ymax,zmin,zmax=min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
torso=[v for v in vs if 1.0 < v.z < 1.45]
x_mid=sum(v.x for v in torso)/len(torso); y_mid=sum(v.y for v in torso)/len(torso)
print(json.dumps({"bounds":{"x":[xmin,xmax],"y":[ymin,ymax],"z":[zmin,zmax]},"torso_center":[round(x_mid,3),round(y_mid,3)]}), flush=True)
# fitted metarig: human, joints moved to measured proportions (NOT scale-only)
bpy.ops.object.armature_human_metarig_add()
meta=bpy.context.active_object
meta.location=(x_mid, y_mid, 0.0)  # move whole metarig to the measured torso centre first
print("METARIG_BONES", sorted([b.name for b in meta.data.bones]), flush=True)
bpy.context.view_layer.objects.active=meta
bpy.ops.object.mode_set(mode='EDIT')
eb=meta.data.edit_bones
def setb(name, head, tail):
    if name in eb:
        eb[name].head=Vector(head); eb[name].tail=Vector(tail)
    else:
        print("NO_BONE", name, flush=True)
X=x_mid; Y=y_mid
# heights from measured figure: feet z~0, head top ~1.85 (hair to 1.98)
# NOTE: bone coords below are armature-LOCAL; object location already carries (x_mid, y_mid),
# so local X/Y are offsets from torso centre. Spine chain must stay continuous or Rigify refuses.
setb('spine',(0,0,0.96),(0,0,1.10))
setb('spine.001',(0,0,1.10),(0,0,1.24))
setb('spine.002',(0,0,1.24),(0,0,1.38))
setb('spine.003',(0,0,1.38),(0,0,1.50))
setb('spine.004',(0,0,1.50),(0,0,1.60))
setb('spine.005',(0,0,1.60),(0,0,1.70))
setb('spine.006',(0,0,1.70),(0,0,1.88))
for s,sgn in [('L',-1),('R',1)]:
    # T-pose arms extend along X; span ends match bounds (-0.96 / +0.67 around centre)
    setb(f'shoulder.{s}',(sgn*0.05,0,1.50),(sgn*0.20,0,1.50))
    setb(f'upper_arm.{s}',(sgn*0.20,0,1.50),(sgn*0.50,0,1.48))
    setb(f'forearm.{s}',(sgn*0.50,0,1.48),(sgn*0.78,0,1.46))
    setb(f'hand.{s}',(sgn*0.78,0,1.46),(sgn*0.90,0,1.46))
    setb(f'thigh.{s}',(sgn*0.11,0,0.94),(sgn*0.13,0,0.50))
    setb(f'shin.{s}',(sgn*0.13,0,0.50),(sgn*0.13,0,0.10))
    setb(f'foot.{s}',(sgn*0.13,0,0.10),(sgn*0.13,0.16,0.06))
    setb(f'toe.{s}',(sgn*0.13,0.16,0.06),(sgn*0.13,0.24,0.06))
bpy.ops.object.mode_set(mode='OBJECT')
try:
    bpy.ops.pose.rigify_generate()
    rig=bpy.context.active_object
    print("RIG_GENERATED", rig.name if rig else None, len(rig.data.bones) if rig and rig.data else 0, flush=True)
    # Rigify generate drops the metarig's object location (rig spawns at origin) --
    # without this, every bone sits ~0.68 behind the mesh and heat weighting finds nothing.
    rig.location = meta.location
    print("RIG_MOVED_TO", tuple(round(v,3) for v in rig.location), flush=True)
except Exception as e:
    print("RIGIFY_FAIL", type(e).__name__, e, flush=True); rig=None
if rig:
    bpy.ops.object.select_all(action='DESELECT')
    wolf.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active=rig
    # Heat (ARMATURE_AUTO) fails on this decimated multi-island Sketchfab mesh
    # ("Bone Heat Weighting: failed to find solution for one or more bones", 0 weights
    # even with bones inside the mesh), so envelope weights are used instead and measured.
    # A weight-paint refinement pass is still owed before bone-pose animation is final.
    bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')
    total=len(wolf.data.vertices); nonempty=0; weighted=0
    for vg in wolf.vertex_groups:
        idx=vg.index; has=False
        for v in wolf.data.vertices:
            for g in v.groups:
                if g.group==idx and g.weight>0: has=True; break
            if has: break
        if has: nonempty+=1
    for v in wolf.data.vertices:
        if any(g.weight>0 for g in v.groups): weighted+=1
    print(json.dumps({"weights":{"groups_total":len(wolf.vertex_groups),"groups_nonempty":nonempty,
      "verts_total":total,"verts_weighted":weighted,"verts_unweighted":total-weighted}}), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SAVED", OUT_BLEND, flush=True)
