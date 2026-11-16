import bpy, json, os, math
from collections import Counter
out = {}
out['blender_version'] = bpy.app.version_string
out['scene'] = {}
sc = bpy.context.scene
out['scene']['render_engine'] = sc.render.engine
out['scene']['cycles_samples'] = getattr(sc.cycles, 'samples', None)
out['scene']['world'] = sc.world.name if sc.world else None
if sc.world and sc.world.use_nodes:
    out['scene']['world_nodes'] = [(n.type, n.name, getattr(n, 'image', None).name if getattr(n, 'image', None) else None) for n in sc.world.node_tree.nodes]
out['scene']['lights'] = [(o.name, o.data.type if o.type=='LIGHT' else None, list(o.location), getattr(o.data, 'energy', None)) for o in bpy.data.objects if o.type=='LIGHT']
out['scene']['cameras'] = [(o.name, list(o.location)) for o in bpy.data.objects if o.type=='CAMERA']
# objects
objs=[]
for o in bpy.data.objects:
    d={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'hide_render':o.hide_render,'hide_viewport':o.hide_viewport,
       'scale':list(o.scale),'dims':list(o.dimensions) if hasattr(o,'dimensions') else None,
       'materials':[m.name if m else None for m in getattr(o.data,'materials',[])] if hasattr(o.data,'materials') else []}
    if o.type=='MESH':
        me=o.data
        d['mesh_name']=me.name
        d['uv_layers']=[u.name for u in me.uv_layers]
        d['uv_active']=me.uv_layers.active.name if me.uv_layers.active else None
        d['polygons']=len(me.polygons)
        d['verts']=len(me.vertices)
        d['vertex_groups']=[g.name for g in o.vertex_groups][:20]
        d['vg_count']=len(o.vertex_groups)
        d['modifiers']=[(m.type,m.name) for m in o.modifiers]
        d['shapekeys']=[k.name for k in me.shape_keys.key_blocks] if me.shape_keys else []
        d['shapekey_values']={k.name:round(k.value,3) for k in me.shape_keys.key_blocks} if me.shape_keys else {}
        # UV bounds + normals sample
        if me.uv_layers.active:
            uv=me.uv_layers.active.data
            xs=[d.uv[0] for d in uv]; ys=[d.uv[1] for d in uv]
            d['uv_range']=[min(xs),max(xs),min(ys),max(ys)]
            d['uv_outside_01'] = sum(1 for x in xs if x<0 or x>1)+sum(1 for y in ys if y<0 or y>1)
            d['uv_loops']=len(uv)
        # material slot faces
        d['poly_material_counts']=dict(Counter(p.material_index for p in me.polygons))
        # smooth?
        d['smooth_polys']=sum(1 for p in me.polygons if p.use_smooth)
    if o.type=='ARMATURE':
        d['bones']=len(o.data.bones)
        d['pose_bones']=len(o.pose.bones) if o.pose else 0
    objs.append(d)
out['objects']=objs
# materials deep
mats=[]
for m in bpy.data.materials:
    md={'name':m.name,'use_nodes':m.use_nodes,'blend_method':m.blend_method}
    if m.use_nodes and m.node_tree:
        nodes=[]
        for n in m.node_tree.nodes:
            nd={'type':n.type,'name':n.name}
            if n.type=='TEX_IMAGE':
                im=n.image
                nd['image']=im.name if im else None
                nd['colorspace']=im.colorspace_settings.name if im else None
                nd['packed']=bool(im.packed_file) if im else False
                nd['filepath']=im.filepath if im else None
                nd['size']=list(im.size) if im else None
                nd['alpha_mode']=im.alpha_mode if im else None
            if n.type=='BSDF_PRINCIPLED':
                for inp in ['Base Color','Metallic','Roughness','Alpha','Normal','Emission Color','Emission Strength']:
                    if inp in n.inputs:
                        iv=n.inputs[inp]
                        nd[inp]=list(iv.default_value) if hasattr(iv.default_value,'__len__') else iv.default_value
            if n.type=='MIX_SHADER' or n.type=='MIX':
                for inp in n.inputs:
                    try: nd[inp.name]=list(inp.default_value) if hasattr(inp.default_value,'__len__') else inp.default_value
                    except: pass
            if n.type in ('NORMAL_MAP','BUMP'):
                nd['space']=getattr(n,'space',None); nd['strength']=getattr(n.inputs.get('Strength'),'default_value',None) if 'Strength' in n.inputs else None
            if n.type=='TEX_COORD':
                pass
            nodes.append(nd)
        md['nodes']=nodes
        links=[]
        for l in m.node_tree.links:
            links.append(f"{l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}")
        md['links']=links
    mats.append(md)
out['materials']=mats
# images
out['images']=[{'name':im.name,'size':list(im.size),'packed':bool(im.packed_file),'filepath':im.filepath,'colorspace':im.colorspace_settings.name,'alpha_mode':im.alpha_mode,'source':im.source} for im in bpy.data.images]
# drivers invalid
drivers=[]
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.drivers:
        for f in o.animation_data.drivers:
            drivers.append({'obj':o.name,'path':f.data_path,'valid':f.is_valid})
out['drivers']=drivers
# actions
out['actions']=[a.name for a in bpy.data.actions]
# collections visibility
out['collections']=[{'name':c.name,'hide_render':c.hide_render,'hide_viewport':c.hide_viewport,'objects':[o.name for o in c.objects]} for c in bpy.data.collections]
# armature constraints sample
cons=[]
for o in bpy.data.objects:
    if o.type=='ARMATURE' and o.pose:
        for pb in o.pose.bones:
            for c in pb.constraints:
                if c.type in ('SPLINE_IK','IK','COPY_ROTATION'):
                    cons.append({'arm':o.name,'bone':pb.name,'type':c.type})
out['sample_constraints_count']=len(cons)
out['sample_constraints']=cons[:30]
# vertex group coverage for main meshes
vgcov={}
for name in ['qhala_body','qhala_head','cobra_girl_body_MESH','cobra_girl_head_MESH']:
    o=bpy.data.objects.get(name)
    if o and o.type=='MESH':
        me=o.data
        covered=0; total=len(me.vertices); empty_groups=[]
        for g in o.vertex_groups:
            cnt=sum(1 for v in me.vertices if any(gr.group==g.index and gr.weight>0 for gr in v.groups))
            if cnt==0: empty_groups.append(g.name)
        # verts with any weight
        covered=sum(1 for v in me.vertices if v.groups)
        vgcov[name]={'verts':total,'verts_with_any_weight':covered,'empty_groups_count':len(empty_groups),'empty_groups_sample':empty_groups[:20]}
out['vertex_group_coverage']=vgcov
# save + extract textures at 1024 preview
os.makedirs('/home/hatch/workspace/missing-favorites-work/qhala/audit_out', exist_ok=True)
for im in bpy.data.images:
    if im.packed_file or im.filepath:
        try:
            p=f"/home/hatch/workspace/missing-favorites-work/qhala/audit_out/{im.name.replace('/','_')}.png"
            # save copy via image save? use filepath handling: duplicate?
            im.save_render(p)
            out.setdefault('extracted',[]).append(p)
        except Exception as e:
            out.setdefault('extract_errors',[]).append(f"{im.name}: {e}")
with open('/home/hatch/workspace/missing-favorites-work/qhala/audit.json','w') as f:
    json.dump(out,f,indent=1,default=str)
print('AUDIT_DONE', len(objs), len(mats), len(out['images']))
