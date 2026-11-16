import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend")
wolf=bpy.data.objects.get("WolfWerewolf"); rig=bpy.data.objects.get("rig")
print("WOLF loc", tuple(wolf.location), "parent", wolf.parent.name if wolf.parent else None, flush=True)
print("RIG loc", tuple(rig.location), flush=True)
for b in ["DEF-spine","DEF-thigh.L","DEF-upper_arm.L","DEF-head"]:
    if b in rig.data.bones:
        bb=rig.data.bones[b]
        print("BONE", b, "world_head", tuple(round(v,3) for v in (rig.matrix_world @ bb.head_local)), flush=True)
vs=[v.co for v in wolf.data.vertices]
print("MESH bounds x", round(min(v.x for v in vs),3), round(max(v.x for v in vs),3),
      "y", round(min(v.y for v in vs),3), round(max(v.y for v in vs),3),
      "z", round(min(v.z for v in vs),3), round(max(v.z for v in vs),3), flush=True)
print("GROUPS", len(wolf.vertex_groups), flush=True)
# retry automatic weights on a COPY path: remove existing groups, re-parent
for vg in list(wolf.vertex_groups): wolf.vertex_groups.remove(vg)
bpy.ops.object.select_all(action='DESELECT')
wolf.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active=rig
res=bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("PARENT_SET_RESULT", res, flush=True)
nonempty=0; weighted=0
for vg in wolf.vertex_groups:
    idx=vg.index
    for v in wolf.data.vertices:
        for g in v.groups:
            if g.group==idx and g.weight>0: nonempty+=1; break
        else: continue
        break
for v in wolf.data.vertices:
    if any(g.weight>0 for g in v.groups): weighted+=1
print(json.dumps({"groups":len(wolf.vertex_groups),"nonempty":nonempty,"weighted":weighted,"total":len(wolf.data.vertices)}), flush=True)
