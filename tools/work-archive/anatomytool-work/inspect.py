import bpy, json, math
from collections import Counter
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/anatomytool-work/Z-Anatomy.blend")
meshes=[o for o in bpy.data.objects if o.type=='MESH']
colls=Counter()
for o in meshes:
    for c in o.users_collection:
        colls[c.name]+=1
total_verts=sum(len(o.data.vertices) for o in meshes)
total_polys=sum(len(o.data.polygons) for o in meshes)
# overall bbox
import mathutils
mins=[1e9]*3; maxs=[-1e9]*3
for o in meshes:
    try:
        for v in o.bound_box:
            w=o.matrix_world @ mathutils.Vector(v)
            for i in range(3):
                mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
    except Exception:
        pass
keys=['heart','lung','liver','stomach','intestine','colon','bladder','kidney','spleen','pancreas','diaphragm','pelvic','gluteus','pectoralis','biceps','triceps','quadriceps','femur','humerus','pelvis','sacrum','vertebra','skull','rib','uterus','ovary','prostate','aorta','trachea']
found={}
for k in keys:
    ms=[o.name for o in meshes if k in o.name.lower()]
    found[k]={'count':len(ms),'examples':ms[:8]}
# organ centres: pick first match per organ, world bbox centre
organs=['Heart','Lung','Liver','Stomach','Bladder','Kidney','Diaphragm','Pelvis']
centres={}
for name in organs:
    cand=[o for o in meshes if name.lower() in o.name.lower()]
    if cand:
        o=cand[0]
        # use bound box centre in world
        import mathutils
        pts=[o.matrix_world @ mathutils.Vector(v) for v in o.bound_box]
        c=[sum(p[i] for p in pts)/len(pts) for i in range(3)]
        centres[name]={'object':o.name,'centre_xyz':[round(x,3) for x in c],'verts':len(o.data.vertices),'polys':len(o.data.polygons)}
out={'objects_mesh':len(meshes),'objects_all':len(bpy.data.objects),'collections':dict(colls),'total_verts':total_verts,'total_polys':total_polys,'bbox_min':[round(x,3) for x in mins],'bbox_max':[round(x,3) for x in maxs],'height_m':round(maxs[2]-mins[2],3),'width_m':round(maxs[0]-mins[0],3),'depth_m':round(maxs[1]-mins[1],3),'key_counts':found,'organ_centres':centres}
print(json.dumps(out,indent=2))
open('/home/hatch/workspace/anatomytool-work/inspect.json','w').write(json.dumps(out,indent=2))
