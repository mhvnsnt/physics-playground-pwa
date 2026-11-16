import bpy, json

def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions,
                 bpy.data.images, bpy.data.materials):
        for x in list(coll):
            try:
                coll.remove(x)
            except Exception:
                pass

for label, path, mesh_names in (
        ("scarlett", "/home/hatch/workspace/hold-none-work/src/Scarlett.glb", ["Scarlett"]),
        ("madelyn", "/home/hatch/workspace/hold-none-work/src/Madelyn.glb", ["Body", "Head"])):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.strip() in mesh_names:
            me = o.data
            totals = {}
            for v in me.vertices:
                for g in v.groups:
                    totals[o.vertex_groups[g.group].name] = totals.get(o.vertex_groups[g.group].name, 0.0) + g.weight
            nz = sorted(((k, round(v, 1)) for k, v in totals.items() if v > 0.01),
                        key=lambda kv: -kv[1])
            print(f"=== {label} mesh {o.name}: weighted groups {len(nz)} ===")
            print(json.dumps(nz[:70]))
    # Tobi hips height for scale reference (only once, via scarlett pass? no - separate below)
print("WEIGHTS_DONE")
