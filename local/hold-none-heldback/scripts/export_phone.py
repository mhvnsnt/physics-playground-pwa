import bpy, sys, json, os
argv = sys.argv[sys.argv.index("--")+1:]
src, out, keep_m, keep_a = argv[0], argv[1], argv[2], argv[3]
ratio = float(argv[4]) if len(argv)>4 else 0.0
use_morph = (argv[5]=="1") if len(argv)>5 else False
rm_sk = (argv[6]=="1") if len(argv)>6 else False
authored = (argv[7]=="1") if len(argv)>7 else False
keep_mod_types = set(argv[8].split(",")) if len(argv)>8 and argv[8] else set()
bpy.ops.wm.read_factory_settings(use_empty=True)
if src.lower().endswith(".glb"):
    bpy.ops.import_scene.gltf(filepath=src)
else:
    try: bpy.ops.wm.open_mainfile(filepath=src)
    except Exception as e: print("OPEN_RAISED_CONTINUING", e, flush=True)
keep_m_set = set(x for x in keep_m.split(",") if x) if keep_m!="ALL" else None
keep_a_set = set(x for x in keep_a.split(",") if x) if keep_a!="ALL" else None
for o in list(bpy.data.objects):
    if o.type=='MESH' and keep_m_set is not None and o.name not in keep_m_set:
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.type=='ARMATURE' and keep_a_set is not None and o.name not in keep_a_set:
        bpy.data.objects.remove(o, do_unlink=True)
    elif o.name.startswith("WGT-") or o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o, do_unlink=True)
# curves (milking hoses) must become meshes BEFORE decimate, or decimate silently skips them
for o in list(bpy.data.objects):
    if o.type=='CURVE':
        try:
            bpy.context.view_layer.objects.active=o; o.select_set(True)
            bpy.ops.object.convert(target='MESH'); o.select_set(False)
            print("CURVE_CONVERTED", o.name, flush=True)
        except Exception as e: print("CURVE_FAIL", o.name, e, flush=True)
for o in bpy.data.objects:
    if o.type=='MESH':
        for m in list(o.modifiers):
            if m.type!='ARMATURE' and m.type not in keep_mod_types: o.modifiers.remove(m)
        if rm_sk and o.data.shape_keys:
            try:
                for _ in range(len(o.data.shape_keys.key_blocks)):
                    o.shape_key_remove(o.data.shape_keys.key_blocks[0])
            except Exception as e: print("RM_SK_FAIL", o.name, e, flush=True)
        if ratio>0:
            m=o.modifiers.new(name="PHONE_DECIMATE", type='DECIMATE')
            m.ratio=ratio; m.decimate_type='COLLAPSE'
if authored:
    # AUTHORED idle, 60 frames, clearly not a real clip. A FRESH action is created and assigned,
    # so pre-existing poses (e.g. Ann's single-frame pose action) are NOT exported as motion.
    bpy.ops.object.select_all(action='DESELECT')
    arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
    if arms: targets=arms
    else:
        # Prefer a parentless EMPTY (GLB scene roots) so the whole model moves; a camera
        # must never be the target (Studio bundle has a parentless camera — animating it
        # exports nothing). Fall back to the first kept mesh for unrigged bases.
        tops=[o for o in bpy.data.objects if o.parent is None and o.type=='EMPTY']
        targets=tops if tops else [o for o in bpy.data.objects if o.type=='MESH'][:1]
    for o in targets:
        o.select_set(True); bpy.context.view_layer.objects.active=o
        act=bpy.data.actions.new(name="AUTHORED_idle_60")
        if not o.animation_data: o.animation_data_create()
        for _tr in list(o.animation_data.nla_tracks): o.animation_data.nla_tracks.remove(_tr)
        o.animation_data.action=act
        for _keep in (argv[9].split(",") if len(argv)>9 and argv[9] else []):
            _ka=bpy.data.actions.get(_keep)
            if _ka:
                _track=o.animation_data.nla_tracks.new(); _track.name="KEPT_"+_keep
                _strip=_track.strips.new(_keep, 1, _ka)
                print("KEPT_NLA", _keep, flush=True)
        sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=60
        for fr, dz, rz in [(1,0.0,0.0),(15,0.03,0.02),(30,0.0,-0.02),(45,-0.03,0.02),(60,0.0,0.0)]:
            sc.frame_set(fr); o.location.z=dz; o.rotation_euler.z=rz
            o.keyframe_insert(data_path="location", index=2); o.keyframe_insert(data_path="rotation_euler", index=2)
        o.select_set(False)
    _keep_names=set(["AUTHORED_idle_60"] + (argv[9].split(",") if len(argv)>9 and argv[9] else []))
    for _a in list(bpy.data.actions):
        if not any(_a.name==_k or _a.name.startswith(_k+".") or _a.name.startswith("AUTHORED_idle_60") for _k in _keep_names):
            try: bpy.data.actions.remove(_a)
            except Exception: pass
    print("AUTHORED_IDLE_ADDED", flush=True)
for _o in bpy.data.objects:
    try: _o.select_set(True)
    except Exception: pass
_meshes=[_o for _o in bpy.data.objects if _o.type=='MESH']
if _meshes: bpy.context.view_layer.objects.active=_meshes[0]
os.makedirs(os.path.dirname(out), exist_ok=True)
_imgfmt = argv[10] if len(argv)>10 and argv[10] else 'AUTO'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True,
    export_apply=True, export_morph=use_morph, export_morph_normal=False, export_morph_tangent=False,
    export_skins=True, export_animations=authored, export_frame_range=True, export_image_format=_imgfmt)
print("EXPORT_OK", out, os.path.getsize(out), flush=True)
