import bpy, json, os
from mathutils import Vector
p=os.path.expanduser("~/workspace/browser_downloads/sess-1062573267/browser-download-20261103T175113.252892865Z-0-AnalHook_V1.0.0.blend")
bpy.ops.wm.open_mainfile(filepath=p)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bpy.context.view_layer.objects.active=arm
bpy.ops.object.mode_set(mode='POSE')
out={}
for pb in arm.pose.bones:
    out[pb.name]={"head_world":[round(x,5) for x in (arm.matrix_world @ pb.head)],"tail_world":[round(x,5) for x in (arm.matrix_world @ pb.tail)],"head_local":[round(x,5) for x in pb.head],"tail_local":[round(x,5) for x in pb.tail],"constraints":[(c.type,c.name) for c in pb.constraints],"loc":[round(x,5) for x in pb.location],"scale":[round(x,5) for x in pb.scale]}
    print(pb.name, out[pb.name], flush=True)
hook=bpy.data.objects['Hook']
print("HOOK world bbox:", [[round(x,5) for x in c] for c in hook.bound_box], flush=True)
# vertex group assignment counts
for g in hook.vertex_groups:
    n=sum(1 for v in hook.data.vertices if any(gr.group==g.index and gr.weight>0 for gr in v.groups))
    print("VG",g.name,n, flush=True)
# shape key values + drivers
sk=hook.data.shape_keys
print("SK driver?", sk.animation_data.drivers if sk and sk.animation_data else None, flush=True)
if sk:
    for k in sk.key_blocks: print("SK",k.name,k.value,k.slider_min,k.slider_max, flush=True)
print("OBJ drivers:", [(d.data_path, d.driver.type if d.driver else None) for d in hook.animation_data.drivers] if hook.animation_data else [], flush=True)
act=bpy.data.actions.get('ArmatureAction')
if act: print("ACTION frames:", act.frame_range, "channels:", len(act.layers[0].strips[0].channelbag.fcurves) if act.layers else 0, flush=True)
# subsurf levels
for md in hook.modifiers: print("MOD",md.type,md.name, getattr(md,'levels',None), getattr(md,'render_levels',None), flush=True)
open(os.path.expanduser("~/workspace/lane12-physics-rugged-test/work/hook_bones.json"),"w").write(json.dumps(out,indent=1))
print("DONE", flush=True)
