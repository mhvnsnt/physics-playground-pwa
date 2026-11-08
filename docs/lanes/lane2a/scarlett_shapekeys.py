import bpy, json, sys, math
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/src/Scarlett.glb")
obj = None
for o in bpy.data.objects:
    if o.type=='MESH' and o.name.strip()=='Scarlett':
        obj=o; break
print("BODY", obj.name if obj else None)
m=obj.data
sk=m.shape_keys
basis=sk.key_blocks[0]
print("BASIS", basis.name)
out={}
for kb in sk.key_blocks:
    if kb.name=='Basis': continue
    deltas=[]
    for i,v in enumerate(m.vertices):
        b=basis.data[i].co; k=kb.data[i].co
        d=(k-b)
        mag=math.sqrt(d.x*d.x+d.y*d.y+d.z*d.z)
        if mag>0.001:
            deltas.append((mag, list(v.co), list(d)))
    deltas.sort(reverse=True)
    # region: mean Z of displaced verts (basis coords), mean X magnitude change
    zs=[d[1][2] for d in deltas] if deltas else [0]
    xs=[abs(d[1][0]) for d in deltas] if deltas else [0]
    # hip/thigh band: basis Z 0.55..1.05 (Blender Z-up after import)
    band=[d for d in deltas if 0.55 <= d[1][2] <= 1.10]
    out[kb.name]={"value_on_import": kb.value, "verts_displaced_gt1mm": len(deltas), "max_delta": deltas[0][0] if deltas else 0, "mean_z_displaced": sum(zs)/len(zs) if zs else 0, "band_0.55_1.10_verts": len(band), "band_max_delta": band[0][0] if band else 0, "top_delta_vert_basis": deltas[0][1] if deltas else None, "top_delta": deltas[0][2] if deltas else None}
    print(kb.name, "value", kb.value, "n>", len(deltas), "max", round(deltas[0][0],4) if deltas else 0, "band_n", len(band), "band_max", round(band[0][0],4) if band else 0)
# pose check: bones whose pose matrix differs from rest? print pose bones with rotation != identity-ish
arm=None
for o in bpy.data.objects:
    if o.type=='ARMATURE': arm=o
print("ARM", arm.name, "scale", list(arm.scale))
nonrest=[]
for pb in arm.pose.bones:
    q=pb.rotation_quaternion
    if abs(q.w-1)>0.001 or abs(q.x)>0.001 or abs(q.y)>0.001 or abs(q.z)>0.001 or pb.location.length>0.001 or any(abs(s-1)>0.001 for s in pb.scale):
        nonrest.append((pb.name, list(pb.location), [q.w,q.x,q.y,q.z], list(pb.scale)))
print("POSE_NONREST_COUNT", len(nonrest))
for r in nonrest[:40]: print(" NONREST", r)
with open("/home/hatch/workspace/lane2a-work/scarlett_shapekeys.json","w") as f:
    json.dump({"shapekeys": out, "pose_nonrest_count": len(nonrest), "pose_nonrest_sample": nonrest[:40]}, f, indent=1)
