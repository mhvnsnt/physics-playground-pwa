import bpy, sys, json, os
path = sys.argv[sys.argv.index("--")+1]
bpy.ops.wm.open_mainfile(filepath=path)
arms=[(a.name,len(a.bones)) for a in bpy.data.armatures]
acts=[]
for act in bpy.data.actions:
    try: fr=act.frame_range
    except Exception: fr=[0,0]
    acts.append((act.name,float(fr[0]),float(fr[1])))
real=[a for a in acts if a[2]-a[1]>=2]
meshes=[m for m in bpy.data.meshes if len(m.polygons)>100]
tot_v=sum(len(m.vertices) for m in meshes); tot_p=sum(len(m.polygons) for m in meshes)
missing=[i.name for i in bpy.data.images if i.source=='FILE' and i.filepath and not os.path.exists(bpy.path.abspath(i.filepath))]
print("SUMMARY|"+path+"|arms="+json.dumps(arms)+"|actions_total="+str(len(acts))+"|real_actions="+json.dumps(real)+"|body_meshes="+str(len(meshes))+"|verts="+str(tot_v)+"|polys="+str(tot_p)+"|images="+str(len(bpy.data.images))+"|missing_images="+str(len(missing)))
