import bpy, json, os
p=os.path.expanduser("~/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
bpy.ops.wm.open_mainfile(filepath=p)
for armname in ('Kiriko','Kiriko_RIGIFY'):
    arm=bpy.data.objects[armname]
    print("ARM",armname, flush=True)
    for b in arm.data.bones:
        n=b.name.lower()
        if any(k in n for k in ('pelvis','hip','abdomen','spine.001','spine.002','thigh')):
            print(" ",b.name,[round(x,5) for x in b.head_local],[round(x,5) for x in b.tail_local], flush=True)
# body mesh drivers?
bm=bpy.data.objects['Kiriko Mesh']
print("BODY drivers:", len(bm.data.shape_keys.animation_data.drivers) if bm.data.shape_keys and bm.data.shape_keys.animation_data else 0, flush=True)
print("BODY shapekey count:", len(bm.data.shape_keys.key_blocks) if bm.data.shape_keys else 0, flush=True)
print("BODY subsurf:", [(md.name,md.levels,md.render_levels) for md in bm.modifiers if md.type=='SUBSURF'], flush=True)
print("BODY armature mod:", [(md.name,md.object.name if md.object else None) for md in bm.modifiers if md.type=='ARMATURE'], flush=True)
print("DONE", flush=True)
