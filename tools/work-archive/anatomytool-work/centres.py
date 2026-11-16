import bpy, json, mathutils
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/anatomytool-work/Z-Anatomy.blend")
targets=["Urinary bladder","Spleen","Pancreas","Gluteus maximus muscle","Pectoralis major muscle","Femur","Sacrum","Sternum","Diaphragm","Heart","Trachea","Levator ani","Rectus abdominis muscle","External anal sphincter"]
out={}
for name in targets:
    cand=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(name)]
    if cand:
        o=cand[0]
        pts=[o.matrix_world @ mathutils.Vector(v) for v in o.bound_box]
        c=[round(sum(p[i] for p in pts)/len(pts),3) for i in range(3)]
        out[name]={'object':o.name,'centre':c,'verts':len(o.data.vertices)}
print(json.dumps(out,indent=2))
open('/home/hatch/workspace/anatomytool-work/centres.json','w').write(json.dumps(out,indent=2))
# render a simple front view? Use Workbench, hide reference planes collections
for coll in bpy.data.collections:
    if 'Reference' in coll.name or 'plane' in coll.name.lower() or 'Sagittal' in coll.name or 'Transverse' in coll.name:
        coll.hide_render=True
        coll.hide_viewport=True
