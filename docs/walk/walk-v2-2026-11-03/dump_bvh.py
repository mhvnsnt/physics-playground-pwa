import bpy, json, sys
BVH=sys.argv[sys.argv.index('--')+1]; OUT=sys.argv[sys.argv.index('--')+2]
bpy.ops.import_anim.bvh(filepath=BVH)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
sc=bpy.context.scene
act=arm.animation_data.action
fr0,fr1=int(act.frame_range[0]), int(act.frame_range[1])
rows=[]
for f in range(fr0, fr1+1):
    sc.frame_set(f); bpy.context.view_layer.update()
    def hw(n):
        pb=arm.pose.bones[n]; return tuple(arm.matrix_world @ pb.head)
    def rot(n):
        return tuple(arm.pose.bones[n].rotation_euler)
    rows.append({'f':f,'lf':hw('LeftFoot'),'rf':hw('RightFoot'),'hip':hw('Hips'),'lul':rot('LeftUpLeg'),'rul':rot('RightUpLeg'),'lleg':rot('LeftLeg'),'rleg':rot('RightLeg')})
with open(OUT,'w') as fh: json.dump(rows,fh)
print('DUMPED', len(rows), fr0, fr1)
