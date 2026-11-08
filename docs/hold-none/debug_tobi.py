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

# 1) Tobi action storage debug
clear()
bpy.ops.import_scene.gltf(filepath="/home/hatch/workspace/hold-none-work/src/Tobi_plain.glb")
print("=== TOBI ACTIONS ===")
for a in bpy.data.actions:
    print("action", a.name, "layers", len(a.layers) if hasattr(a, 'layers') else '?')
    try:
        for layer in a.layers:
            for strip in layer.strips:
                print("  strip type", strip.type, "action?", getattr(strip, 'action', None),
                      "channelbag", getattr(strip, 'channelbag', None) is not None)
                cb = getattr(strip, 'channelbag', None)
                if cb is not None:
                    print("    fcurves", len(cb.fcurves))
                    dps = sorted({fc.data_path for fc in cb.fcurves})
                    print("    sample paths", dps[:8])
    except Exception as e:
        print("  ERR", e)
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        ad = o.animation_data
        print("arm", o.name, "action", ad.action.name if ad and ad.action else None,
              "nla_tracks", [(t.name, len(t.strips)) for t in ad.nla_tracks] if ad else None)
        if ad:
            for t in ad.nla_tracks:
                for s in t.strips:
                    print("  nla strip", s.name, s.type, "action", s.action.name if getattr(s, 'action', None) else None,
                          "frame_start", s.frame_start, "frame_end", s.frame_end)

# 2) Madelyn + Scarlett bone lists
for label, path, armname in (("madelyn", "/home/hatch/workspace/hold-none-work/src/Madelyn.glb", "Control Rig"),
                             ("scarlett", "/home/hatch/workspace/hold-none-work/src/Scarlett.glb", "RIG-SCARLETT")):
    clear()
    bpy.ops.import_scene.gltf(filepath=path)
    arm = bpy.data.objects.get(armname)
    names = [b.name for b in arm.data.bones]
    print(f"=== {label} bones ({len(names)}) ===")
    print(json.dumps(names))
    # rest pose: hips world Z (height) and a few bone head positions
    bpy.context.view_layer.objects.active = arm
    import mathutils
    for bname in names[:0]:
        pass
    # print parent of key candidates
    for cand in ("c_root_master.x", "hips", "pelvis", "c_spine_01.x", "DEF-spine", "chest",
                 "c_neck.x", "neck", "J_Bip_C_Head", "head", "thigh.l", "ORG-thigh.L",
                 "shin.l", "calf.l", "foot.l", "ORG-foot.L"):
        b = arm.data.bones.get(cand)
        if b:
            print(f"  {label} bone {cand}: parent={b.parent.name if b.parent else None} head={tuple(round(v,3) for v in b.head_local)}")
print("DEBUG_DONE")
