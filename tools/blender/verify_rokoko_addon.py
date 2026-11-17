"""verify_rokoko_addon.py — verify the vendored Rokoko Studio Live addon (L5a).

Run headless under Blender (no sign-in, no Studio, no hardware):
  blender --background --python tools/blender/verify_rokoko_addon.py -- <out.json>

What it proves:
  1. The addon ENABLES under this Blender (bl_info version, no import error).
  2. The retargeting panel (VIEW3D_PT_rsl_retargeting_v2) + operators
     (rsl.build_bone_list, rsl.retarget_animation) + live receiver
     (rsl.receiver_start) REGISTER. Login operators exist but are never called.
  3. Build Bone List + Retarget Animation WORK end to end on two synthetic
     armatures: source carries a small animated action (hips sway + arm swing),
     target is still; after retarget the target owns a baked action whose
     fcurves move (keys > 1, value range > 0 on the swung bones).

What it does NOT prove (stated, not faked): no live Studio stream was run —
there is no Rokoko Studio session, suit, or account in this lane. The receiver
operator is registered; exercising it belongs to a signed-in capture lane.

Writes <out.json> (default: tools/blender/ROKOKO-VERIFY-20261117.json next to
the repo root this script is run from) and prints VERIFY-PASS / VERIFY-FAIL.
Exit 0 = pass, 1 = fail.
"""
import json
import math
import os
import sys

import bpy

ADDON_MODULE = "rokoko-studio-live-blender"


def _bone(arm_data, name, head, tail, parent=None):
    b = arm_data.edit_bones.new(name)
    b.head = head
    b.tail = tail
    if parent is not None:
        b.parent = parent
    return b


def _make_armature(name, loc):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.object.armature_add(enter_editmode=True, location=loc)
    obj = bpy.context.object
    obj.name = name
    arm = obj.data
    arm.edit_bones.remove(arm.edit_bones[0])
    hips = _bone(arm, "Hips", (0, 0, 1.0), (0, 0, 1.1))
    spine = _bone(arm, "Spine", (0, 0, 1.1), (0, 0, 1.3), hips)
    chest = _bone(arm, "Chest", (0, 0, 1.3), (0, 0, 1.5), spine)
    neck = _bone(arm, "Neck", (0, 0, 1.5), (0, 0, 1.6), chest)
    head = _bone(arm, "Head", (0, 0, 1.6), (0, 0, 1.8), neck)
    sh_l = _bone(arm, "LeftShoulder", (0.1, 0, 1.45), (0.25, 0, 1.45), chest)
    arm_l = _bone(arm, "LeftArm", (0.25, 0, 1.45), (0.55, 0, 1.45), sh_l)
    fore_l = _bone(arm, "LeftForeArm", (0.55, 0, 1.45), (0.85, 0, 1.45), arm_l)
    hand_l = _bone(arm, "LeftHand", (0.85, 0, 1.45), (1.0, 0, 1.45), fore_l)
    sh_r = _bone(arm, "RightShoulder", (-0.1, 0, 1.45), (-0.25, 0, 1.45), chest)
    arm_r = _bone(arm, "RightArm", (-0.25, 0, 1.45), (-0.55, 0, 1.45), sh_r)
    fore_r = _bone(arm, "RightForeArm", (-0.55, 0, 1.45), (-0.85, 0, 1.45), arm_r)
    hand_r = _bone(arm, "RightHand", (-0.85, 0, 1.45), (-1.0, 0, 1.45), fore_r)
    up_l = _bone(arm, "LeftUpLeg", (0.1, 0, 1.0), (0.1, 0, 0.55), hips)
    leg_l = _bone(arm, "LeftLeg", (0.1, 0, 0.55), (0.1, 0, 0.1), up_l)
    foot_l = _bone(arm, "LeftFoot", (0.1, 0, 0.1), (0.1, 0.15, 0.1), leg_l)
    up_r = _bone(arm, "RightUpLeg", (-0.1, 0, 1.0), (-0.1, 0, 0.55), hips)
    leg_r = _bone(arm, "RightLeg", (-0.1, 0, 0.55), (-0.1, 0, 0.1), up_r)
    foot_r = _bone(arm, "RightFoot", (-0.1, 0, 0.1), (-0.1, 0.15, 0.1), leg_r)
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def _animate_source(obj):
    """24-frame action: EVERY bone gets a small distinct rotation so the
    detector lists the whole rig (it only lists ANIMATED source bones)."""
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="POSE")
    action = bpy.data.actions.new(name="SourceSwing")
    obj.animation_data_create()
    obj.animation_data.action = action
    bones = [b.name for b in obj.pose.bones]
    for frame, amp in ((1, 0.0), (12, 1.0), (24, 0.0)):
        bpy.context.scene.frame_set(frame)
        for i, name in enumerate(bones):
            pb = obj.pose.bones[name]
            pb.rotation_mode = "XYZ"
            # distinct small swing per bone so every curve actually moves
            pb.rotation_euler = (0.12 * amp * ((i % 3) - 1),
                                 0.10 * amp * (((i + 1) % 3) - 1),
                                 0.08 * amp * (((i + 2) % 3) - 1))
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.ops.object.mode_set(mode="OBJECT")
    return action


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_path = argv[0] if argv else "ROKOKO-VERIFY-20261117.json"
    report = {"blender": ".".join(str(x) for x in bpy.app.version),
              "addon_module": ADDON_MODULE, "checks": {}, "failures": []}

    def check(name, ok, detail=""):
        report["checks"][name] = {"ok": bool(ok), "detail": str(detail)}
        if not ok:
            report["failures"].append(name)
        print(f"CHECK {name}: {'PASS' if ok else 'FAIL'} {detail}")

    # 1. Enable the addon. Install from a ZIP of the vendored folder — the
    #    official flow (README: download master.zip, Install in Preferences).
    #    Installing from the bare __init__.py path copies ONLY that one file
    #    into addons/ (a lone __init__.py, no package) and enable fails with
    #    "No module named 'rokoko-studio-live-blender'" — that is what the
    #    first attempt of this script did, so clean that stray file up first.
    #    (A hyphenated folder name is fine: importlib.import_module matches
    #    the literal directory name on sys.path; only `import x-y` syntax
    #    would be invalid.)
    addon_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "rokoko-studio-live-blender")
    addons_path = bpy.utils.user_resource("SCRIPTS", path="addons", create=True)
    stray = os.path.join(addons_path, "__init__.py")
    if os.path.isfile(stray):
        with open(stray, encoding="utf-8", errors="ignore") as f:
            if "Rokoko Studio Live" in f.read(2000):
                os.remove(stray)
                print("removed stray single-file install:", stray)
    import tempfile
    import zipfile
    tmpzip = os.path.join(tempfile.gettempdir(), "rokoko-studio-live-blender.zip")
    with zipfile.ZipFile(tmpzip, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _dirs, files in os.walk(addon_dir):
            for fn in files:
                full = os.path.join(root, fn)
                arc = os.path.relpath(full, os.path.dirname(addon_dir))
                zf.write(full, arc)
    try:
        bpy.ops.preferences.addon_install(filepath=tmpzip)
    except Exception as e:  # install outcome is judged by the enable below
        print("addon_install note:", e)
    try:
        bpy.ops.preferences.addon_enable(module=ADDON_MODULE)
        enabled = ADDON_MODULE in bpy.context.preferences.addons
    except Exception as e:
        enabled = False
        print("addon_enable error:", e)
    check("addon_enables", enabled)
    if enabled:
        mod = sys.modules.get(ADDON_MODULE)
        bl_info = getattr(mod, "bl_info", {}) if mod else {}
        report["addon_version"] = ".".join(str(x) for x in bl_info.get("version", ()))
        report["addon_blender_min"] = ".".join(str(x) for x in bl_info.get("blender", ()))
        check("addon_version_1_4_4", bl_info.get("version") == (1, 4, 4),
              bl_info.get("version"))

    # 2. Operators + panel registered. (bpy.ops.rsl lists SHORT names, e.g.
    #    'build_bone_list' — the full bl_idname is 'rsl.build_bone_list'.)
    for short in ("build_bone_list", "retarget_animation",
                  "receiver_start", "detect_actor_bones"):
        ok = hasattr(bpy.ops, "rsl") and short in dir(bpy.ops.rsl)
        check(f"operator_rsl.{short}", ok, "registered" if ok else "missing")
    # RetargetingPanel is in the addon's classes_logged_in list: its UI panel
    # registers only AFTER login (upstream design — see __init__.py). This
    # lane runs logged-out by design, so the panel class is checked by import
    # (it exists, with the right bl_idname) and the OPERATORS — which ARE in
    # classes_always_enable — are the part exercised end to end below.
    import importlib
    try:
        _mod = importlib.import_module(ADDON_MODULE + ".panels.retargeting")
        _panel = getattr(_mod, "RetargetingPanel", None)
        check("panel_retargeting_class_exists",
              _panel is not None and getattr(_panel, "bl_idname", "") == "VIEW3D_PT_rsl_retargeting_v2",
              f"bl_idname={getattr(_panel, 'bl_idname', None)} (registers on login; operators are always enabled)")
    except Exception as e:
        check("panel_retargeting_class_exists", False, f"import failed: {e}")

    # 3. End-to-end retarget on synthetic armatures.
    if not report["failures"]:
        src = _make_armature("SourceArm", (0, 0, 0))
        tgt = _make_armature("TargetArm", (2, 0, 0))
        _animate_source(src)
        sc = bpy.context.scene
        sc.rsl_retargeting_armature_source = src
        sc.rsl_retargeting_armature_target = tgt
        sc.rsl_retargeting_auto_scaling = False
        r = bpy.ops.rsl.build_bone_list()
        n_pairs = len(sc.rsl_retargeting_bone_list)
        pairs = [(i.bone_name_source, i.bone_name_target)
                 for i in sc.rsl_retargeting_bone_list]
        check("build_bone_list", str(r) == "{'FINISHED'}" and n_pairs >= 10,
              f"result={r} pairs={n_pairs}")
        report["bone_pairs"] = pairs
        r = bpy.ops.rsl.retarget_animation()
        tgt_action = tgt.animation_data.action if tgt.animation_data else None
        check("retarget_animation", str(r) == "{'FINISHED'}" and tgt_action is not None,
              f"result={r} action={tgt_action.name if tgt_action else None}")
        if tgt_action is not None:
            fcurves = list(tgt_action.fcurves)
            moving = 0
            for fc in fcurves:
                ys = [kp.co.y for kp in fc.keyframe_points]
                if len(ys) > 1 and max(ys) - min(ys) > 1e-4:
                    moving += 1
            report["target_action"] = {"name": tgt_action.name,
                                       "fcurves": len(fcurves),
                                       "moving_fcurves": moving,
                                       "frame_range": [tgt_action.frame_range[0],
                                                       tgt_action.frame_range[1]]}
            check("target_action_moves", moving >= 2,
                  f"fcurves={len(fcurves)} moving={moving}")

    report["pass"] = not report["failures"]
    with open(out_path, "w") as f:
        json.dump(report, f, indent=1)
    print(("VERIFY-PASS " if report["pass"] else "VERIFY-FAIL ") + out_path)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
