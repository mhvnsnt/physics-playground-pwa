"""retarget_vision_fbx.py — Rokoko Spec A step 5 (Blender-side leg).

Takes a Vision FBX (Mixamo skeleton preset, exported from Rokoko Studio)
and a Mixamo-rigged target character FBX, retargets the motion onto the
target through the vendored Rokoko Studio Live addon, and exports a GLB
with the animation embedded for the three.js PWA.

Run headless under Blender (no sign-in, no Studio, no hardware):
  blender --background --python retarget_vision_fbx.py -- \\
      --fbx <vision-mixamo.fbx> --target <mixamo-character.fbx> \\
      --out <clip.glb> [--report <report.json>]

What it proves (when run):
  1. The vendored addon ENABLES under this Blender (same ZIP-install flow
     as tools/blender/verify_rokoko_addon.py, PR #245).
  2. Build Bone List + Retarget Animation WORK on a REAL Vision clip:
     the target owns a baked action whose fcurves move (keys > 1, value
     range > 0 on the swung bones) — measured the same way the verify
     script measured its synthetic armatures (19 pairs, 79 fcurves,
     76 moving, frames 1-24).
  3. The output GLB carries the animation (exported with
     export_animations=True) and is hashed + sized into the report.

What it does NOT prove (stated, not faked): steps 1-4 of Spec A (account,
phone takes, Create Vision processing, Studio cleanup/export) happen
outside Blender and must already be done — this script needs the Vision
FBX to exist. No live Studio stream is run; the receiver operator is
registered but never exercised here.

Operator calls mirror tools/blender/verify_rokoko_addon.py EXACTLY —
no invented API:
  sc.rsl_retargeting_armature_source = <source armature object>
  sc.rsl_retargeting_armature_target = <target armature object>
  sc.rsl_retargeting_auto_scaling = False
  bpy.ops.rsl.build_bone_list()        -> sc.rsl_retargeting_bone_list
  bpy.ops.rsl.retarget_animation()     -> target.animation_data.action
The bone-pair threshold (>= 10) and the moving-fcurve measurement
(value range > 1e-4) are copied from the verify script.

Writes <report.json> (default: <out>.report.json next to the output GLB)
and prints RETARGET-PASS / RETARGET-FAIL. Exit 0 = pass, 1 = fail.
"""

import argparse
import hashlib
import json
import os
import sys

import bpy

ADDON_MODULE = "rokoko-studio-live-blender"
ADDON_REL_PATH = os.path.join("tools", "blender", ADDON_MODULE)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _file_info(path):
    return {"path": path, "bytes": os.path.getsize(path),
            "sha256": _sha256(path)}


def _find_repo_root(start):
    """Walk up from start until tools/blender/rokoko-studio-live-blender
    exists; that directory is the repo root."""
    cur = os.path.abspath(start)
    while True:
        if os.path.isdir(os.path.join(cur, ADDON_REL_PATH)):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def _enable_addon(repo_root):
    """ZIP-install + enable, the official flow (verify script, PR #245).
    Installing from a bare __init__.py copies ONLY that file and enable
    fails — so the folder is zipped first, exactly as the verify script
    does."""
    addon_dir = os.path.join(repo_root, ADDON_REL_PATH)
    addons_path = bpy.utils.user_resource("SCRIPTS", path="addons",
                                          create=True)
    stray = os.path.join(addons_path, "__init__.py")
    if os.path.isfile(stray):
        with open(stray, encoding="utf-8", errors="ignore") as f:
            if "Rokoko Studio Live" in f.read(2000):
                os.remove(stray)
                print("removed stray single-file install:", stray)
    import tempfile
    import zipfile
    tmpzip = os.path.join(tempfile.gettempdir(), ADDON_MODULE + ".zip")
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
    return enabled


def _import_fbx(path):
    """Import one FBX; return the list of NEW armature objects it added."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new_objs = [o for o in bpy.data.objects if o not in before]
    return [o for o in new_objs if o.type == "ARMATURE"]


def _animated_armature(armatures):
    """First armature that carries an action (the Vision motion)."""
    for arm in armatures:
        if arm.animation_data is not None and arm.animation_data.action:
            return arm
    return None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fbx", required=True,
                    help="Vision FBX (Mixamo preset, from Rokoko Studio)")
    ap.add_argument("--target", required=True,
                    help="Mixamo-rigged target character FBX")
    ap.add_argument("--out", required=True,
                    help="output GLB (animation embedded)")
    ap.add_argument("--report", default=None,
                    help="report JSON (default: <out>.report.json)")
    args = ap.parse_args(argv)

    out_path = os.path.abspath(args.out)
    report_path = (os.path.abspath(args.report) if args.report
                   else out_path + ".report.json")
    report = {"blender": ".".join(str(x) for x in bpy.app.version),
              "addon_module": ADDON_MODULE,
              "inputs": {}, "checks": {}, "failures": []}

    def check(name, ok, detail=""):
        report["checks"][name] = {"ok": bool(ok), "detail": str(detail)}
        if not ok:
            report["failures"].append(name)
        print(f"CHECK {name}: {'PASS' if ok else 'FAIL'} {detail}")

    for key, path in (("vision_fbx", args.fbx), ("target_fbx", args.target)):
        exists = os.path.isfile(path)
        check(f"input_{key}_exists", exists, path)
        if exists:
            report["inputs"][key] = _file_info(os.path.abspath(path))
    if report["failures"]:
        return _finish(report, report_path)

    repo_root = _find_repo_root(os.path.dirname(os.path.abspath(__file__)))
    check("repo_root_found", repo_root is not None,
          repo_root or "tools/blender/rokoko-studio-live-blender not found "
          "above this script")
    if repo_root is None:
        return _finish(report, report_path)

    enabled = _enable_addon(repo_root)
    check("addon_enables", enabled)
    if enabled:
        mod = sys.modules.get(ADDON_MODULE)
        bl_info = getattr(mod, "bl_info", {}) if mod else {}
        report["addon_version"] = ".".join(
            str(x) for x in bl_info.get("version", ()))
        check("addon_version_1_4_4",
              bl_info.get("version") == (1, 4, 4),
              bl_info.get("version"))
    for short in ("build_bone_list", "retarget_animation"):
        ok = hasattr(bpy.ops, "rsl") and short in dir(bpy.ops.rsl)
        check(f"operator_rsl.{short}", ok,
              "registered" if ok else "missing")
    if report["failures"]:
        return _finish(report, report_path)

    # Import source (Vision motion) and target (Mixamo character).
    src_arms = _import_fbx(args.fbx)
    src = _animated_armature(src_arms)
    check("source_armature_with_action", src is not None,
          f"armatures={len(src_arms)} "
          f"action={src.animation_data.action.name if src else None}")
    tgt_arms = _import_fbx(args.target)
    tgt = tgt_arms[0] if tgt_arms else None
    check("target_armature", tgt is not None,
          f"armatures={len(tgt_arms)}")
    if report["failures"]:
        return _finish(report, report_path)

    # Retarget — the exact calls from tools/blender/verify_rokoko_addon.py.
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
    if report["failures"]:
        return _finish(report, report_path)

    r = bpy.ops.rsl.retarget_animation()
    tgt_action = tgt.animation_data.action if tgt.animation_data else None
    check("retarget_animation",
          str(r) == "{'FINISHED'}" and tgt_action is not None,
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

    # Export the target (and only the target) as a GLB with animation.
    if not report["failures"]:
        bpy.ops.object.select_all(action="DESELECT")
        for obj in list(bpy.data.objects):
            if obj not in (tgt,) and obj not in tgt.children_recursive:
                bpy.data.objects.remove(obj, do_unlink=True)
        tgt.select_set(True)
        for child in tgt.children_recursive:
            child.select_set(True)
        bpy.ops.export_scene.gltf(filepath=out_path,
                                  export_format="GLB",
                                  export_selected=True,
                                  export_animations=True)
        ok = os.path.isfile(out_path) and os.path.getsize(out_path) > 0
        check("glb_exported", ok, out_path)
        if ok:
            report["output"] = _file_info(out_path)
            report["output"]["source_label"] = "RETARGETED"
    return _finish(report, report_path)


def _finish(report, report_path):
    report["pass"] = not report["failures"]
    with open(report_path, "w") as f:
        json.dump(report, f, indent=1)
    print(("RETARGET-PASS " if report["pass"] else "RETARGET-FAIL ")
          + report_path)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    raise SystemExit(main(argv))
