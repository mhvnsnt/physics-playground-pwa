import bpy, json
from mathutils import Vector
out={}
# object transforms + bounds (evaluated via depsgraph)
deps=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type in ('MESH','ARMATURE') and not o.name.startswith('WGT'):
        eo=o.evaluated_get(deps)
        try:
            bw=[list(eo.matrix_world @ Vector(c)) for c in eo.bound_box]
            xs=[c[0] for c in bw]; ys=[c[1] for c in bw]; zs=[c[2] for c in bw]
            bb={'min':[min(xs),min(ys),min(zs)],'max':[max(xs),max(ys),max(zs)],'center':[(min(xs)+max(xs))/2,(min(ys)+max(ys))/2,(min(zs)+max(zs))/2]}
        except Exception as e:
            bb={'err':str(e)}
        out[o.name]={'type':o.type,'loc':list(o.location),'rot':list(o.rotation_euler),'scale':list(o.scale),'parent':o.parent.name if o.parent else None,'hide_render':o.hide_render,'bounds':bb,'materials':[m.name if m else None for m in getattr(o.data,'materials',[]) ] if hasattr(o.data,'materials') else []}
print("BOUNDS", json.dumps(out,indent=1,default=str))
# materials detailed
for mname in ['qhala_body_B_tenth','qhala_head_B_tenth','qhala_mouth_B_tenth','qhala_nails','Material','socket_inner']:
    m=bpy.data.materials.get(mname)
    print("\nMAT",mname,"blend",m.blend_method)
    for n in m.node_tree.nodes:
        ins=[]
        for s in n.inputs:
            v=None
            try:
                v=list(s.default_value) if hasattr(s.default_value,'__len__') else s.default_value
            except: pass
            ins.append((s.name, v, s.is_linked))
        print(" NODE",n.type,n.name,"op=",getattr(n,'operation',None),"inputs=",ins)
    print(" LINKS",[f"{l.from_node.name}.{l.from_socket.name}->{l.to_node.name}.{l.to_socket.name}" for l in m.node_tree.links])
# eye groups
for mname in ['Tiny Iris 1.3 (Cat Default Constrict)','Tiny Sclera 1.3 (Cat Default Constrict)']:
    m=bpy.data.materials.get(mname)
    print("\nEYE MAT",mname)
    for n in m.node_tree.nodes:
        print(" NODE",n.type,n.name, getattr(n,'node_tree',None).name if getattr(n,'node_tree',None) else '')
        if getattr(n,'node_tree',None):
            for nn in n.node_tree.nodes:
                ins=[]
                for s in nn.inputs:
                    try: ins.append((s.name, list(s.default_value) if hasattr(s.default_value,'__len__') else s.default_value, s.is_linked))
                    except: pass
                print("   inner",nn.type,nn.name, getattr(nn,'image',None).name if getattr(nn,'image',None) else '', ins)
            print("   inner links",[f"{l.from_node.name}.{l.from_socket.name}->{l.to_node.name}.{l.to_socket.name}" for l in n.node_tree.links])
# tongue driver
rig=bpy.data.objects.get('qhala_rig')
print("\nDRIVERS rig")
if rig.animation_data:
    for f in rig.animation_data.drivers:
        print(f.data_path, "valid",f.is_valid, "expr",f.driver.expression if f.driver else None)
        if f.driver:
            for v in f.driver.variables:
                print("  var",v.name,v.type, [(t.id.name if t.id else None, t.data_path) for t in v.targets])
# head socket faces
head=bpy.data.objects.get('qhala_head')
me=head.data
print("\nHEAD mats",[m.name if m else None for m in me.materials])
for idx,mat in enumerate(me.materials):
    polys=[p for p in me.polygons if p.material_index==idx]
    if polys:
        cents=[sum((me.vertices[v].co for v in p.vertices),Vector())/len(p.vertices) for p in polys]
        xs=[c.x for c in cents]; ys=[c.y for c in cents]; zs=[c.z for c in cents]
        print(f" slot {idx} {mat.name if mat else None} polys={len(polys)} center_range x[{min(xs):.3f},{max(xs):.3f}] y[{min(ys):.3f},{max(ys):.3f}] z[{min(zs):.3f},{max(zs):.3f}]")
# eye object centre
eye=bpy.data.objects.get('qhala_TinyEye')
print("TinyEye loc",list(eye.location),"bounds",out.get('qhala_TinyEye',{}).get('bounds'))
print("Head loc",list(head.location))
# shapekey drivers body/head
for oname in ['qhala_body','qhala_head']:
    o=bpy.data.objects.get(oname)
    sk=o.data.shape_keys
    print(oname,"shapekey drivers", [(f.data_path,f.is_valid) for f in sk.animation_data.drivers] if sk and sk.animation_data else [])
