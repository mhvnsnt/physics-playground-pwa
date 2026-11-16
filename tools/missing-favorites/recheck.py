import bpy, json
out = {}
out['images'] = [{'name': im.name, 'size': list(im.size), 'packed': bool(im.packed_file)} for im in bpy.data.images]
out['materials'] = {}
for mname in ['qhala_body_B_tenth', 'qhala_head_B_tenth', 'qhala_mouth_B_tenth', 'qhala_nails', 'Material', 'socket_inner']:
    m = bpy.data.materials.get(mname)
    if not m:
        out['materials'][mname] = None; continue
    d = {'surface_render_method': m.surface_render_method, 'blend_method': m.blend_method}
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            # only the one feeding Surface
            for l in m.node_tree.links:
                if l.from_node == n and l.to_node.type == 'OUTPUT_MATERIAL' and l.to_socket.name == 'Surface':
                    d['roughness'] = n.inputs['Roughness'].default_value
                    d['roughness_linked'] = n.inputs['Roughness'].is_linked
                    d['emission_strength'] = n.inputs['Emission Strength'].default_value
                    d['emission_linked'] = n.inputs['Emission Strength'].is_linked
                    d['alpha'] = n.inputs['Alpha'].default_value
                    d['alpha_linked'] = n.inputs['Alpha'].is_linked
        if n.type == 'NORMAL_MAP':
            d['normal_strength'] = n.inputs['Strength'].default_value
        if n.type == 'TEX_IMAGE' and n.image:
            d.setdefault('images_used', []).append(n.image.name)
    out['materials'][mname] = d
out['modifiers'] = {}
for oname in ['qhala_body', 'qhala_head', 'qhala_TinyEye', 'qhala_eyelashes']:
    o = bpy.data.objects.get(oname)
    out['modifiers'][oname] = [(mod.type, mod.name) for mod in o.modifiers] if o else None
out['uv'] = {}
for oname in ['qhala_body', 'qhala_head']:
    o = bpy.data.objects[oname]; me = o.data
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    xs = [d.uv[0] for d in uv]; ys = [d.uv[1] for d in uv]
    out['uv'][oname] = {'range': [min(xs), max(xs), min(ys), max(ys)], 'outside': sum(1 for x in xs if x < 0 or x > 1) + sum(1 for y in ys if y < 0 or y > 1),
                        'smooth': sum(1 for p in me.polygons if p.use_smooth), 'polys': len(me.polygons),
                        'verts_with_weight': sum(1 for v in me.vertices if v.groups),
                        'verts': len(me.vertices)}
out['empty_groups'] = {}
for oname in ['qhala_body', 'qhala_head']:
    o = bpy.data.objects[oname]; me = o.data
    empty = []
    for g in o.vertex_groups:
        if not any(gr.group == g.index and gr.weight > 0 for v in me.vertices for gr in v.groups):
            empty.append(g.name)
    out['empty_groups'][oname] = len(empty)
out['drivers_tongue14_orphan'] = []
rig = bpy.data.objects['qhala_rig']
if rig.animation_data:
    for f in rig.animation_data.drivers:
        if 'tongue14' in f.data_path and 'Spline IK' in f.data_path:
            out['drivers_tongue14_orphan'].append(f.data_path)
out['metarig_hide_render'] = bpy.data.objects['cobra_girl_metarig'].hide_render
out['actions'] = [a.name for a in bpy.data.actions]
out['lights_cameras'] = ([o.name for o in bpy.data.objects if o.type == 'LIGHT'],
                         [o.name for o in bpy.data.objects if o.type == 'CAMERA'])
print("RECHECK", json.dumps(out, indent=1, default=str))
with open('/home/hatch/workspace/missing-favorites-work/qhala/recheck.json', 'w') as fh:
    json.dump(out, fh, indent=1, default=str)
