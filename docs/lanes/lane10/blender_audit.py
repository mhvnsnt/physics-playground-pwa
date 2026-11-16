import bpy, sys, json, os, math
inp=sys.argv[sys.argv.index('--')+1]; outp=sys.argv[sys.argv.index('--')+2]
# clean scene
bpy.ops.wm.read_factory_settings(use_empty=True)
err=None
try:
    if inp.lower().endswith('.glb') or inp.lower().endswith('.gltf'):
        bpy.ops.import_scene.gltf(filepath=inp)
    elif inp.lower().endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=inp)
    else:
        raise ValueError('unknown ext')
except Exception as e:
    err=f"{type(e).__name__}: {e}"
def fcurves_of(act):
    fcs=[]
    try:
        for layer in getattr(act,'layers',[]):
            for strip in layer.strips:
                for slot in getattr(act,'slots',[]):
                    try:
                        cb=strip.channelbag(slot)
                    except Exception:
                        continue
                    if cb: fcs.extend(list(cb.fcurves))
    except Exception:
        pass
    return fcs
res={'input':inp,'bytes':os.path.getsize(inp),'import_error':err,'objects':[],'armatures':[],'meshes':[],'actions':[],'images':[],'materials':[]}
for ob in bpy.data.objects:
    res['objects'].append({'name':ob.name,'type':ob.type,'parent':ob.parent.name if ob.parent else None})
    if ob.type=='ARMATURE':
        res['armatures'].append({'name':ob.name,'bones':len(ob.data.bones),'bone_sample':[b.name for b in ob.data.bones][:20]})
    if ob.type=='MESH':
        me=ob.data
        vg={g.name:0 for g in me.vertices} if False else None
        # count verts with weights: sample
        weighted=0; totalw=0
        for v in me.vertices:
            if v.groups: weighted+=1; totalw+=len(v.groups)
        res['meshes'].append({'name':ob.name,'verts':len(me.vertices),'polys':len(me.polygons),
            'materials':[m.name if m else None for m in me.materials],
            'shape_keys':[k.name for k in me.shape_keys.key_blocks] if me.shape_keys else [],
            'vertex_groups':len(ob.vertex_groups),'verts_with_weights':weighted,
            'modifiers':[{'type':m.type,'object':m.object.name if getattr(m,'object',None) else None} for m in ob.modifiers]})
for act in bpy.data.actions:
    fcs=fcurves_of(act)
    curves=[]
    allframes=[]
    for fc in fcs:
        kps=fc.keyframe_points
        vals=[kp.co[1] for kp in kps]; fr=[kp.co[0] for kp in kps]
        allframes.extend(fr)
        curves.append({'path':fc.data_path,'index':fc.array_index,'keys':len(kps),
            'frame_min':min(fr) if fr else None,'frame_max':max(fr) if fr else None,
            'val_min':min(vals) if vals else None,'val_max':max(vals) if vals else None,
            'val_range':(max(vals)-min(vals)) if vals else None,'distinct':len(set(round(v,6) for v in vals))})
    moving=[c for c in curves if c['val_range'] and c['val_range']>1e-6]
    res['actions'].append({'name':act.name,'fcurves':len(curves),'moving_fcurves':len(moving),
        'frame_min':min(allframes) if allframes else None,'frame_max':max(allframes) if allframes else None,
        'curves':curves})
for im in bpy.data.images:
    res['images'].append({'name':im.name,'size':list(im.size),'packed':bool(im.packed_file),'filepath':im.filepath,'has_data':bool(im.has_data)})
for m in bpy.data.materials:
    res['materials'].append({'name':m.name,'use_nodes':m.use_nodes})
json.dump(res,open(outp,'w'),indent=1,default=str)
print('WROTE',outp,'err',err,'actions',[(a['name'],a['fcurves'],a['moving_fcurves']) for a in res['actions']])
