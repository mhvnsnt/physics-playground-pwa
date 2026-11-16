import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend")
out={}
for name in ["Kiriko Mesh","Kiriko"]:
    o=bpy.data.objects.get(name)
    if o:
        out[name]={"dims":[round(x,4) for x in o.dimensions],"loc":[round(x,4) for x in o.location],"world_min":[round(x,4) for x in o.bound_box[0]]}
arm=bpy.data.objects["Kiriko"]
for b in ["hip","pelvis","spine","lThighBend","rThighBend"]:
    if b in arm.data.bones:
        bb=arm.data.bones[b]
        out["bone_"+b]={"head":[round(x,4) for x in bb.head_local],"tail":[round(x,4) for x in bb.tail_local]}
# body mesh vertex y range at pelvis height approx: find verts near pelvis z
mesh=bpy.data.objects["Kiriko Mesh"]
import math
verts=[v.co for v in mesh.data.vertices]
out["body_vert_count"]=len(verts)
out["body_z_range"]=[round(min(v.z for v in verts),4), round(max(v.z for v in verts),4)]
out["body_y_range"]=[round(min(v.y for v in verts),4), round(max(v.y for v in verts),4)]
out["body_x_range"]=[round(min(v.x for v in verts),4), round(max(v.x for v in verts),4)]
json.dump(out, open("/home/hatch/workspace/physics-rugged-work/kiriko_measure.json","w"), indent=2)
print(json.dumps(out, indent=2))
