import bpy, sys, json, os, subprocess

BLENDER_OUT = "/home/hatch/workspace/hold-none-work/phone-glbs-raw"
PHONE_DIR = "/home/hatch/workspace/hold-none-work/phone-glbs"
GLTFPACK = "/home/hatch/workspace/hold-none-work/tools/gltfpack"
os.makedirs(BLENDER_OUT, exist_ok=True)
os.makedirs(PHONE_DIR, exist_ok=True)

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

def core_bones(arm):
    names = [b.name for b in arm.data.bones]
    low = {b.name.lower(): b.name for b in arm.data.bones}
    def find(*cands):
        for c in cands:
            if c.lower() in low:
                return low[c.lower()]
        for c in cands:
            for k, v in low.items():
                if c.lower() in k:
                    return v
        return None
    jobs = {
        "hips": ("hips", "pelvis", "root"),
        "spine": ("spine",),
        "chest": ("chest", "spine.002", "spine2"),
        "neck": ("neck",),
        "head": ("head",),
        "shoulder_L": ("shoulder.l", "shoulder_l", "clavicle.l"),
        "upperArm_L": ("upper_arm.l", "upperarm.l", "arm.l"),
        "lowerArm_L": ("forearm.l", "lowerarm.l"),
        "hand_L": ("hand.l",),
        "shoulder_R": ("shoulder.r", "shoulder_r", "clavicle.r"),
        "upperArm_R": ("upper_arm.r", "upperarm.r", "arm.r"),
        "lowerArm_R": ("forearm.r", "lowerarm.r"),
        "hand_R": ("hand.r",),
        "upperLeg_L": ("thigh.l", "thigh_l", "upper_leg.l"),
        "lowerLeg_L": ("shin.l", "calf.l", "lower_leg.l"),
        "foot_L": ("foot.l",),
        "toes_L": ("toe.l", "toes.l"),
        "upperLeg_R": ("thigh.r", "thigh_r", "upper_leg.r"),
        "lowerLeg_R": ("shin.r", "calf.r", "lower_leg.r"),
        "foot_R": ("foot.r",),
        "toes_R": ("toe.r", "toes.r"),
    }
    return {job: find(*c) for job, c in jobs.items()}

def build(label, src, keep_meshes, arm_name, decimate_ratio, raw_name):
    clear()
    bpy.ops.import_scene.gltf(filepath=src)
    arm = bpy.data.objects.get(arm_name)
    bone_map = core_bones(arm) if arm else {}
    # delete everything not kept (match on stripped names: GLB names may carry trailing spaces)
    keep_stripped = {k.strip() for k in keep_meshes}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name.strip() not in keep_stripped:
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type != 'MESH' and o.name != arm_name:
            bpy.data.objects.remove(o, do_unlink=True)
    # decimate (ONE simplifier only) if requested
    if decimate_ratio is not None:
        for o in list(bpy.data.objects):
            if o.type == 'MESH' and o.name.strip() in keep_stripped and len(o.data.polygons) > 0:
                mod = o.modifiers.new(name="PhoneDecimate", type='DECIMATE')
                mod.ratio = decimate_ratio
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE'):
            o.select_set(True)
    raw = os.path.join(BLENDER_OUT, raw_name)
    bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB',
                              export_apply=True, use_selection=True,
                              export_draco_mesh_compression_enable=False)
    raw_bytes = os.path.getsize(raw) if os.path.exists(raw) else 0
    final = os.path.join(PHONE_DIR, label + "_phone.glb")
    # Meshopt ONLY via gltfpack -cc (never Draco, never a second simplifier)
    r = subprocess.run([GLTFPACK, "-cc", "-i", raw, "-o", final],
                       capture_output=True, text=True)
    print("GLTFPACK", label, "rc", r.returncode, (r.stdout + r.stderr)[-500:])
    final_bytes = os.path.getsize(final) if os.path.exists(final) else 0
    print("BUILT", label, "raw_bytes", raw_bytes, "phone_bytes", final_bytes)
    return {"label": label, "bone_map_guess": bone_map,
            "raw_bytes": raw_bytes, "phone_bytes": final_bytes,
            "decimate_ratio": decimate_ratio, "keep_meshes": keep_meshes}

results = {}
results["scarlett"] = build(
    "scarlett", "/home/hatch/workspace/hold-none-work/src/Scarlett.glb",
    ["Scarlett"], "RIG-SCARLETT", None, "scarlett_raw.glb")
results["madelyn"] = build(
    "madelyn", "/home/hatch/workspace/hold-none-work/src/Madelyn.glb",
    ["Body", "Head"], "Control Rig", 0.80, "madelyn_raw.glb")
with open("/home/hatch/workspace/hold-none-work/phone-glbs/build.json", "w") as f:
    json.dump(results, f, indent=2)
print("BUILD_DONE")
