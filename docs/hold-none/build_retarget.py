import bpy, sys, json, os, subprocess

SRC_DIR = "/home/hatch/workspace/hold-none-work/src"
RAW_DIR = "/home/hatch/workspace/hold-none-work/phone-glbs-raw"
PHONE_DIR = "/home/hatch/workspace/hold-none-work/phone-glbs"
GLTFPACK = "/home/hatch/workspace/hold-none-work/tools/gltfpack"
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PHONE_DIR, exist_ok=True)

SCARLETT_MAP = {
    "Hips": ["hips"], "Spine": ["DEF-spine"], "Spine1": ["DEF-spine.003"],
    "Spine2": ["DEF-spine.006"], "Neck": ["neck"], "Head": ["head"],
    "LeftShoulder": ["DEF-shoulder.L"], "LeftArm": ["DEF-upper_arm.L"],
    "LeftForeArm": ["DEF-forearm.L"], "LeftHand": ["DEF-hand.L"],
    "RightShoulder": ["DEF-shoulder.R"], "RightArm": ["DEF-upper_arm.R"],
    "RightForeArm": ["DEF-forearm.R"], "RightHand": ["DEF-hand.R"],
    "LeftUpLeg": ["DEF-thigh.L"], "LeftLeg": ["DEF-shin.L"],
    "LeftFoot": ["DEF-foot.L"], "LeftToeBase": ["DEF-toe.L"],
    "RightUpLeg": ["DEF-thigh.R"], "RightLeg": ["DEF-shin.R"],
    "RightFoot": ["DEF-foot.R"], "RightToeBase": ["DEF-toe.R"],
    "LeftBreast": ["DEF-breast.L"], "RightBreast": ["DEF-breast.R"],
}
MADELYN_MAP = {
    "Hips": ["root.x"], "Spine": ["spine_01.x"], "Spine1": ["spine_03.x"],
    "Spine2": ["spine_05.x"], "Neck": ["neck.x"], "Head": ["J_Bip_C_Head"],
    "LeftShoulder": ["shoulder.l"], "LeftArm": ["arm.l", "arm_stretch.l"],
    "LeftForeArm": ["forearm.l", "forearm_stretch.l"], "LeftHand": ["hand.l"],
    "RightShoulder": ["shoulder.r"], "RightArm": ["arm.r", "arm_stretch.r"],
    "RightForeArm": ["forearm.r", "forearm_stretch.r"], "RightHand": ["hand.r"],
    "LeftUpLeg": ["thigh.l", "thigh_stretch.l"], "LeftLeg": ["leg.l", "leg_stretch.l"],
    "LeftFoot": ["foot.l"], "LeftToeBase": ["toes_01.l"],
    "RightUpLeg": ["thigh.r", "thigh_stretch.r"], "RightLeg": ["leg.r", "leg_stretch.r"],
    "RightFoot": ["foot.r"], "RightToeBase": ["toes_01.r"],
    "LeftBreast": ["LeftBreast1"], "RightBreast": ["RightBreast1"],
}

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

def clay_materials(mat_names):
    for name in mat_names:
        mat = bpy.data.materials.get(name)
        if not mat or not mat.node_tree:
            print("CLAY_MISS", name)
            continue
        bsdf = None
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                bsdf = n
                break
        if bsdf is None:
            print("CLAY_NO_BSDF", name)
            continue
        for link in list(mat.node_tree.links):
            if link.to_node == bsdf:
                mat.node_tree.links.remove(link)
        try:
            bsdf.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1.0)
        except Exception as e:
            print("CLAY_COLOR_ERR", name, e)
        print("CLAY_OK", name)

def build(label, src, keep_meshes, arm_name, bone_map, clay_mats, decimate_ratio, raw_name):
    clear()
    bpy.ops.import_scene.gltf(filepath=src)
    target = bpy.data.objects.get(arm_name)
    assert target is not None, f"armature {arm_name} not found"
    # delete the 0-frame action if present, and all non-kept objects
    for a in list(bpy.data.actions):
        fr = a.frame_range
        if fr[1] - fr[0] <= 0:
            print("DROP_ZERO_ACTION", a.name)
            bpy.data.actions.remove(a)
    keep_stripped = {k.strip() for k in keep_meshes}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.strip() not in keep_stripped:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type != 'MESH' and o.name != arm_name:
            bpy.data.objects.remove(o, do_unlink=True)
    # clay fallback on skin materials (true skin diffuse missing from source files)
    clay_materials(clay_mats)
    # decimate (ONE simplifier only) if requested
    if decimate_ratio is not None:
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and o.name.strip() in keep_stripped and len(o.data.polygons) > 0:
                mod = o.modifiers.new(name="PhoneDecimate", type='DECIMATE')
                mod.ratio = decimate_ratio
    # import retarget source (own repo: Tobi CMU135_04_boxing, real mocap)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC_DIR, "Tobi_plain.glb"))
    src_arm = bpy.data.objects.get("rig")
    assert src_arm is not None, "tobi rig not found"
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.strip() not in keep_stripped:
            bpy.data.objects.remove(o, do_unlink=True)
    # constraints: rotation-only copy, core bones
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.mode_set(mode='POSE')
    mapped = {}
    for src_bone, tgt_bones in bone_map.items():
        if src_bone not in src_arm.pose.bones:
            print("SRC_BONE_MISS", src_bone)
            continue
        for tb in tgt_bones:
            pb = target.pose.bones.get(tb)
            if pb is None:
                print("TGT_BONE_MISS", tb)
                continue
            con = pb.constraints.new('COPY_ROTATION')
            con.target = src_arm
            con.subtarget = src_bone
            con.target_space = 'LOCAL'
            con.owner_space = 'LOCAL'
            mapped.setdefault(src_bone, []).append(tb)
    print("MAPPED", label, json.dumps(mapped))
    # bake 1..72 (Tobi NLA strip 1..72.2)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 72
    bpy.ops.nla.bake(frame_start=1, frame_end=72, step=1, only_selected=False,
                     visual_keying=True, clear_constraints=True,
                     clear_parents=False, use_current_action=False,
                     bake_types={'POSE'})
    bpy.ops.object.mode_set(mode='OBJECT')
    ad = target.animation_data
    baked_name = ad.action.name if ad and ad.action else None
    print("BAKED_ACTION", label, baked_name,
          "range", ad.action.frame_range[:] if ad and ad.action else None)
    # remove NLA tracks on target so the baked action is the exported action
    if ad:
        for t in list(ad.nla_tracks):
            ad.nla_tracks.remove(t)
    # delete source armature (its action must not export)
    bpy.data.objects.remove(src_arm, do_unlink=True)
    # keep ONLY the baked action; drop the stray duplicate and the source clip
    baked = ad.action if ad else None
    for a in list(bpy.data.actions):
        if baked is None or a.name != baked.name:
            bpy.data.actions.remove(a)
    # export selected target only
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE'):
            o.select_set(True)
    raw = os.path.join(RAW_DIR, raw_name)
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB',
                              export_apply=True, use_selection=True,
                              export_draco_mesh_compression_enable=False)
    raw_bytes = os.path.getsize(raw) if os.path.exists(raw) else 0
    final = os.path.join(PHONE_DIR, label + "_phone.glb")
    r = subprocess.run([GLTFPACK, "-cc", "-i", raw, "-o", final],
                       capture_output=True, text=True)
    print("GLTFPACK", label, "rc", r.returncode, (r.stdout + r.stderr)[-300:])
    final_bytes = os.path.getsize(final) if os.path.exists(final) else 0
    print("BUILT", label, "raw", raw_bytes, "phone", final_bytes, "baked", baked_name)
    return {"label": label, "mapped": mapped, "baked_action": baked_name,
            "raw_bytes": raw_bytes, "phone_bytes": final_bytes,
            "decimate_ratio": decimate_ratio, "keep_meshes": keep_meshes,
            "clay_materials": clay_mats}

results = {}
results["scarlett"] = build(
    "scarlett", os.path.join(SRC_DIR, "Scarlett.glb"),
    ["Scarlett"], "RIG-SCARLETT", SCARLETT_MAP,
    ["Torso", "Face", "Legs", "Arms", "Neck"], None, "scarlett_raw.glb")
results["madelyn"] = build(
    "madelyn", os.path.join(SRC_DIR, "Madelyn.glb"),
    ["Body", "Head"], "Control Rig", MADELYN_MAP,
    ["body_anthro.001"], 0.80, "madelyn_raw.glb")
with open(os.path.join(PHONE_DIR, "build2.json"), "w") as f:
    json.dump(results, f, indent=2)
print("BUILD2_DONE")
