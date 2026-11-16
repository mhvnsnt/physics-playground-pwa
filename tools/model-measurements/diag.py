import bpy, sys
argv=sys.argv[sys.argv.index("--")+1:]; src=argv[0]
if src.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=src)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
deps=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    ev=o.evaluated_get(deps)
    try: me=ev.to_mesh()
    except: continue
    xs=[]; ys=[]; zs=[]
    mw=ev.matrix_world
    for v in me.vertices:
        w=mw@v.co; xs.append(w.x); ys.append(w.y); zs.append(w.z)
    groups=[]
    try: groups=[g.name for g in o.vertex_groups][:40]
    except: pass
    print(f"OBJ {o.name!r} verts={len(me.vertices)} X[{min(xs):.2f},{max(xs):.2f}] Y[{min(ys):.2f},{max(ys):.2f}] Z[{min(zs):.2f},{max(zs):.2f}] mods={[m.type for m in o.modifiers]} groups={groups}")
    ev.to_mesh_clear()
