"""ORIGINAL-02 build via MPFB2 (MakeHuman for Blender) — real human base mesh.

NOT a skin-modifier figure. Uses MPFB2's CC0 base mesh + CC0 system assets
(skin, eyes, teeth) and MPFB2's own rig. No collected model's mesh, texture,
or rig is used. Adult female only. No child-named target files are loaded
anywhere in this script — body shape comes from adult macro values plus
age-neutral generic targets only.

Run headless AFTER installing MPFB2 as a Blender extension:
  blender -b --python build_original_02.py
Writes original_02.blend + build_report.json next to this script.
"""
import importlib, sys, os, json

def dynamic_import(absolute_package_str, key):
    for amod in sys.modules:
        if amod.endswith(absolute_package_str):
            mpfb_mod = importlib.import_module(amod)
            if not hasattr(mpfb_mod, key):
                raise AttributeError(f"Module {amod} does not have attribute {key}")
            return getattr(mpfb_mod, key)
    raise ValueError(f"No module found with name ending in {absolute_package_str}")

import bpy

try:
    HumanService = dynamic_import("mpfb.services.humanservice", "HumanService")
except ValueError:
    # Fallback: load MPFB straight from the cloned source tree (no extension
    # install needed) — src/ on sys.path makes "mpfb.services.*" importable.
    sys.path.insert(0, os.path.join(HERE, "tools-src", "src"))
    import mpfb  # noqa: F401  (registers the package so dynamic_import finds it)
    HumanService = dynamic_import("mpfb.services.humanservice", "HumanService")
TargetService = dynamic_import("mpfb.services.targetservice", "TargetService")
HumanObjectProperties = dynamic_import("mpfb.entities.objectproperties", "HumanObjectProperties")
LocationService = dynamic_import("mpfb.services.locationservice", "LocationService")

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BLEND = os.path.join(HERE, "original_02.blend")
REPORT = os.path.join(HERE, "build_report.json")
SKIN = os.path.join(HERE, "system_assets", "skins", "young_caucasian_female",
                     "young_caucasian_female.mhmat")

# --- clean scene -----------------------------------------------------------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()

# --- base human ------------------------------------------------------------
human = HumanService.create_human()
human.name = "ORIGINAL-02"

# Adult female macros (MakeHuman macro scale: gender 1.0 = fully female,
# age ~0.6 = young adult, weight 0.65 = curvy, muscle 0.45 = soft/average).
HumanObjectProperties.set_value("gender", 1.0, entity_reference=human)
HumanObjectProperties.set_value("age", 0.6, entity_reference=human)
HumanObjectProperties.set_value("muscle", 0.45, entity_reference=human)
HumanObjectProperties.set_value("weight", 0.65, entity_reference=human)
HumanObjectProperties.set_value("caucasian", 1.0, entity_reference=human)
HumanObjectProperties.set_value("african", 0.0, entity_reference=human)
HumanObjectProperties.set_value("asian", 0.0, entity_reference=human)
TargetService.reapply_macro_details(human)

# --- body + face morphs (generic age-neutral targets only) ------------------
targets_root = LocationService.get_mpfb_data("targets")
BODY_TARGETS = [
    ("torso", "measure-bust-circ-incr.target.gz", 0.6),
    ("breast", "breast-volume-vert-up.target.gz", 0.4),
    ("breast", "breast-dist-incr.target.gz", 0.3),
    ("buttocks", "buttocks-volume-incr.target.gz", 0.6),
    ("hip", "hip-scale-horiz-incr.target.gz", 0.4),
    ("stomach", "stomach-tone-incr.target.gz", 0.3),
    ("nose", "nose-volume-incr.target.gz", 0.3),
    ("mouth", "mouth-lowerlip-volume-incr.target.gz", 0.3),
    ("mouth", "mouth-angles-up.target.gz", 0.0),   # smile key, animated later
]
loaded = []
for sub, fname, weight in BODY_TARGETS:
    path = os.path.join(targets_root, sub, fname)
    if os.path.exists(path):
        TargetService.load_target(human, path, weight=weight)
        loaded.append(f"{sub}/{fname}@{weight}")
    else:
        print(f"MISSING TARGET (skipped, not faked): {path}")

# --- skin (real CC0 skin texture) ------------------------------------------
skin_ok = False
if os.path.exists(SKIN):
    try:
        HumanService.set_character_skin(SKIN, human, skin_type="MAKESKIN")
        skin_ok = True
    except Exception as e:  # noqa: BLE001 - report, fall back to plain material
        print(f"SKIN FAILED, falling back: {e}")
if not skin_ok:
    mat = bpy.data.materials.new("ORIGINAL02_Skin_Fallback")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.85, 0.65, 0.55, 1.0)
    human.data.materials.append(mat)

# --- rig (MPFB game-engine rig with breast bones, own rig, relaxed later) ---
rig = HumanService.add_builtin_rig(human, "game_engine_with_breast")
print(f"RIG: {rig.name if rig else None}")

# --- idle action: relaxed arms + breathing + head turn + smile -------------
arm = None
for obj in bpy.data.objects:
    if obj.type == "ARMATURE":
        arm = obj
        break
report = {"objects": [], "bones": [], "shape_keys": [], "targets_loaded": loaded,
          "skin_ok": skin_ok, "rig": rig.name if rig else None}
if arm is not None:
    report["bones"] = [b.name for b in arm.data.bones]
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="POSE")
    pbones = arm.pose.bones

    def find(*needles):
        for b in pbones:
            low = b.name.lower()
            if all(n in low for n in needles):
                return b
        return None

    # Relaxed arms: shoulder slightly out/down, elbow slightly bent, wrist neutral.
    # Applied as the rest pose of the idle action (frame 1 = relaxed, not T-pose).
    arm_bones = {}
    for side in ("l", "r"):
        for part, needles in (("shoulder", ("clavicle",)), ("upperarm", ("upperarm",)),
                              ("forearm", ("lowerarm",)), ("hand", ("hand",))):
            b = None
            for cand in pbones:
                low = cand.name.lower()
                if all(n in low for n in needles) and low.endswith("_" + side):
                    b = cand; break
            arm_bones[f"{part}.{side}"] = b.name if b else None
    report["arm_bones_matched"] = arm_bones

    import math
    action = bpy.data.actions.new("ORIGINAL02_idle_48")
    arm.animation_data_create()
    arm.animation_data.action = action
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_start, scene.frame_end = 1, 48

    def key_bone(bone_name, frame, rot):
        if bone_name is None:
            return
        pb = pbones.get(bone_name)
        if pb is None:
            return
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = rot
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)

    chest = find("chest") or find("spine")
    head = find("head")
    neck = find("neck")
    for f in (1, 13, 25, 37, 48):
        sway = 0.06 if f in (13, 37) else 0.0
        # breathing: chest rises/falls slightly; head turns; arms sway opposite
        if chest:
            key_bone(chest.name, f, (0.02 if f in (13, 37) else 0.0, 0.0, 0.0))
        if head:
            key_bone(head.name, f, (0.0, 0.12 if f == 25 else (-0.12 if f == 37 else 0.0), 0.0))
        for side, sgn in (("l", 1), ("r", -1)):
            key_bone(arm_bones.get(f"shoulder.{side}"), f, (0.0, sgn * 0.25, sgn * 0.10 + sway))
            key_bone(arm_bones.get(f"upperarm.{side}"), f, (0.15 + sway * 0.5, sgn * 0.10, 0.0))
            key_bone(arm_bones.get(f"forearm.{side}"), f, (0.35, 0.0, 0.0))
    # smile sweep on the mouth-angles-up shape key, frames 25-48
    if human.data.shape_keys:
        for kb in human.data.shape_keys.key_blocks:
            if "mouth-angles-up" in kb.name or "mouth_angles_up" in kb.name:
                kb.value = 0.0
                kb.keyframe_insert(data_path="value", frame=1)
                kb.value = 0.0
                kb.keyframe_insert(data_path="value", frame=24)
                kb.value = 0.8
                kb.keyframe_insert(data_path="value", frame=40)
                kb.value = 0.8
                kb.keyframe_insert(data_path="value", frame=48)
                report["smile_key"] = kb.name
    bpy.ops.object.mode_set(mode="OBJECT")

# --- measure + save ----------------------------------------------------------
for obj in bpy.data.objects:
    if obj.type == "MESH":
        dims = [round(d, 3) for d in obj.dimensions]
        report["objects"].append({"name": obj.name, "verts": len(obj.data.vertices),
                                   "dims_m": dims})
    if obj.data and getattr(obj.data, "shape_keys", None):
        report["shape_keys"] = [kb.name for kb in obj.data.shape_keys.key_blocks]
human_dims = [round(d, 3) for d in human.dimensions]
report["human_height_m"] = human_dims[2]
report["human_dims_m"] = human_dims
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
with open(REPORT, "w") as f:
    json.dump(report, f, indent=2)
print(f"SAVED {OUT_BLEND} height={human_dims[2]}m")
print(json.dumps(report, indent=2)[:3000])
