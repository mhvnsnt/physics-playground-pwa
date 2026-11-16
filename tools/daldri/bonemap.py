import bpy, json
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/daldri-work/daldri_work.blend")
rig=bpy.data.objects['Daldri Rig']
def bone_info(b):
    return {"name": b.name, "parent": b.parent.name if b.parent else None, "children": [c.name for c in b.children]}
out={"rig":"Daldri Rig","bone_count":len(rig.data.bones),"pose_bones":len(rig.pose.bones),
 "bones":[bone_info(b) for b in rig.data.bones],
 "chains":{"breast.L":["breast.L","breastMid.L","breastAreola.L","breastNip.L"],"breast.R":["breast.R","breastMid.R","breastAreola.R","breastNip.R"],"cheek.L":["cheek.B.L.001","cheek.T.L.001"],"cheek.R":["cheek.B.R.001","cheek.T.R.001"],"thigh.L":["thigh_tweak.L"],"thigh.R":["thigh_tweak.R"],"belly":["tweak_spine"]},
 "motion_bones":["hips","torso","chest","spine_fk","thigh_fk.L","shin_fk.L","foot_fk.L","thigh_fk.R","shin_fk.R","foot_fk.R","upper_arm_fk.L","forearm_fk.L","upper_arm_fk.R","forearm_fk.R","head","neck"]}
# body mesh summary
body=bpy.data.objects['Daldri Body']
out["body"]={"verts":len(body.data.vertices),"polys":len(body.data.polygons),"shapekeys":[k.name for k in body.data.shape_keys.key_blocks] if body.data.shape_keys else [],"materials":[m.name if m else None for m in body.data.materials],"vertex_group_count":len(body.vertex_groups)}
out["images"]=[{"name":im.name,"size":list(im.size),"packed":bool(im.packed_file),"has_data":im.has_data} for im in bpy.data.images]
out["actions"]=[{"name":a.name,"frame_range":list(a.frame_range)} for a in bpy.data.actions]
with open("/home/hatch/workspace/daldri-work/daldri_bones.json","w") as f: json.dump(out,f,indent=2)
print("BONEMAP bones", out["bone_count"], "actions", out["actions"])
