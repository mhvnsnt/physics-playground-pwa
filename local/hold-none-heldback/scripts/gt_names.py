import bpy, json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/goldenthumbs_rigged.blend")
mesh=[o for o in bpy.data.objects if o.type=='MESH' and o.name=="Character"][0]
print("MODS", [(m.type, m.name) for m in mesh.modifiers], flush=True)
print("DATA_VERTS", len(mesh.data.vertices), flush=True)
names=[]
for vg in mesh.vertex_groups:
    idx=vg.index
    for v in mesh.data.vertices:
        for g in v.groups:
            if g.group==idx and g.weight>0: names.append(vg.name); break
        else: continue
        break
print("NONEMPTY", names, flush=True)
