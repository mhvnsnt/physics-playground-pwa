import bpy, json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="rigify")
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend")
bpy.context.view_layer.update()
mesh=[o for o in bpy.data.objects if o.type=='MESH' and o.name=="Character"][0]
# evaluated world verts (object may carry scale)
dg=bpy.context.evaluated_depsgraph_get()
ev=mesh.evaluated_get(dg)
vs=[ev.matrix_world @ v.co for v in ev.data.vertices]
xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
xmin,xmax,ymin,ymax,zmin,zmax=min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)
torso=[v for v in vs if zmin+0.55*(zmax-zmin) < v.z < zmin+0.80*(zmax-zmin)]
x_mid=sum(v.x for v in torso)/len(torso); y_mid=sum(v.y for v in torso)/len(torso)
H=zmax-zmin
print(json.dumps({"bounds":{"x":[round(xmin,3),round(xmax,3)],"y":[round(ymin,3),round(ymax,3)],"z":[round(zmin,3),round(zmax,3)]},
  "centre":[round(x_mid,3),round(y_mid,3)],"H":round(H,3),"verts":len(vs)}), flush=True)
bpy.ops.object.armature_human_metarig_add()
meta=bpy.context.active_object
meta.location=(x_mid, y_mid, zmin)
bpy.context.view_layer.objects.active=meta
bpy.ops.object.mode_set(mode='EDIT')
eb=meta.data.edit_bones
def setb(name, head, tail):
    if name in eb: eb[name].head=Vector(head); eb[name].tail=Vector(tail)
    else: print("NO_BONE", name, flush=True)
# proportions scaled from the figure's own height (NOT a blind scale of the whole metarig)
f=lambda z: round(zmin + z*H/1.92, 3)
setb('spine',(0,0,f(0.96)),(0,0,f(1.10)))
setb('spine.001',(0,0,f(1.10)),(0,0,f(1.24)))
setb('spine.002',(0,0,f(1.24)),(0,0,f(1.38)))
setb('spine.003',(0,0,f(1.38)),(0,0,f(1.50)))
setb('spine.004',(0,0,f(1.50)),(0,0,f(1.60)))
setb('spine.005',(0,0,f(1.60)),(0,0,f(1.70)))
setb('spine.006',(0,0,f(1.70)),(0,0,f(1.88)))
span=(xmax-xmin)/1.66
for s,sgn in [('L',-1),('R',1)]:
    setb(f'shoulder.{s}',(sgn*0.05*span,0,f(1.50)),(sgn*0.20*span,0,f(1.50)))
    setb(f'upper_arm.{s}',(sgn*0.20*span,0,f(1.50)),(sgn*0.50*span,0,f(1.48)))
    setb(f'forearm.{s}',(sgn*0.50*span,0,f(1.48)),(sgn*0.78*span,0,f(1.46)))
    setb(f'hand.{s}',(sgn*0.78*span,0,f(1.46)),(sgn*0.90*span,0,f(1.46)))
    setb(f'thigh.{s}',(sgn*0.11*span,0,f(0.94)),(sgn*0.13*span,0,f(0.50)))
    setb(f'shin.{s}',(sgn*0.13*span,0,f(0.50)),(sgn*0.13*span,0,f(0.10)))
    setb(f'foot.{s}',(sgn*0.13*span,0,f(0.10)),(sgn*0.13*span,0.16*span,f(0.06)))
    setb(f'toe.{s}',(sgn*0.13*span,0.16*span,f(0.06)),(sgn*0.13*span,0.24*span,f(0.06)))
bpy.ops.object.mode_set(mode='OBJECT')
try:
    bpy.ops.pose.rigify_generate(); rig=bpy.context.active_object
    print("RIG_GENERATED", rig.name, len(rig.data.bones), flush=True)
    rig.location=meta.location
except Exception as e:
    print("RIGIFY_FAIL", e, flush=True); rig=None
if rig:
    def measure(method):
        for vg in list(mesh.vertex_groups): mesh.vertex_groups.remove(vg)
        for m in list(mesh.modifiers):
            if m.type=='ARMATURE': mesh.modifiers.remove(m)
        bpy.ops.object.select_all(action='DESELECT')
        mesh.select_set(True); rig.select_set(True)
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.parent_set(type=method)
        nonempty=0; weighted=0
        for vg in mesh.vertex_groups:
            idx=vg.index
            for v in mesh.data.vertices:
                for g in v.groups:
                    if g.group==idx and g.weight>0: nonempty+=1; break
                else: continue
                break
        for v in mesh.data.vertices:
            if any(g.weight>0 for g in v.groups): weighted+=1
        return {"method":method,"groups":len(mesh.vertex_groups),"nonempty":nonempty,"weighted":weighted,"total":len(mesh.data.vertices)}
    w=measure('ARMATURE_AUTO')
    print("WEIGHTS_AUTO", json.dumps(w), flush=True)
    if w["weighted"] < 0.9*w["total"]:
        w=measure('ARMATURE_ENVELOPE')
        print("WEIGHTS_ENVELOPE", json.dumps(w), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/hold-none-work/held-back/goldenthumbs_rigged.blend")
    print("SAVED", flush=True)
