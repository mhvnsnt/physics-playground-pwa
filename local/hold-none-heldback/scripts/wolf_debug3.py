import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/wolf_werewolf_rigged.blend")
wolf=bpy.data.objects.get("WolfWerewolf"); rig=bpy.data.objects.get("rig")
print("WOLF scale", tuple(wolf.scale), "RIG scale", tuple(rig.scale), flush=True)
print("WOLF mods", [(m.type, m.name) for m in wolf.modifiers], flush=True)
for vg in list(wolf.vertex_groups): wolf.vertex_groups.remove(vg)
for m in list(wolf.modifiers):
    if m.type=='ARMATURE': wolf.modifiers.remove(m)
bpy.ops.object.select_all(action='DESELECT')
wolf.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active=rig
res=bpy.ops.object.parent_set(type='ARMATURE_ENVELOPE')
print("ENVELOPE_RESULT", res, flush=True)
nonempty=0; weighted=0
for vg in wolf.vertex_groups:
    idx=vg.index; found=False
    for v in wolf.data.vertices:
        for g in v.groups:
            if g.group==idx and g.weight>0: found=True; break
        if found: break
    if found: nonempty+=1
for v in wolf.data.vertices:
    if any(g.weight>0 for g in v.groups): weighted+=1
print(json.dumps({"groups":len(wolf.vertex_groups),"nonempty":nonempty,"weighted":weighted,"total":len(wolf.data.vertices)}), flush=True)
# sample: which bones got weights
names=[]
for vg in wolf.vertex_groups:
    idx=vg.index
    for v in wolf.data.vertices:
        for g in v.groups:
            if g.group==idx and g.weight>0: names.append(vg.name); break
        else: continue
        break
print("NONEMPTY_NAMES", names[:40], flush=True)
