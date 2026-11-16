#!/usr/bin/env python3
"""Headless Genesis 8 Female import via Diffeomorphic DAZ Importer v5.2.0.

CEILING W0 — original script written for mhvnsnt/physics-playground-pwa
(docs/build-a-bitch/diffeomorphic/). No code copied from the add-on itself;
it only *drives* the add-on through its public operator + scripting API.

Usage (Blender 5.2.3, headless):
    xvfb-run -a env -u PYTHONPATH blender -b --python import_g8f_headless.py -- \
        --duf "/path/to/My DAZ 3D Library/People/Genesis 8 Female/Genesis 8 Female.duf" \
        --out-dir /path/to/out

What it does:
  1. Enables the import_daz add-on (fails loudly if it cannot load).
  2. Pre-flights that the .duf file exists. This check is mandatory:
     the Easy Import operator silently returns FINISHED and imports
     NOTHING when the file is missing (verified W0), so the operator's
     return value alone proves nothing.
  3. Runs daz.easy_import_daz with directory+files (the headless-correct
     call shape — a bare filepath= argument is ignored by the
     MultiFile operator).
  4. Verifies objects were actually added; exits non-zero if not.
  5. Counts, per imported mesh object: shape keys, morphs per set
     (Units / Expressions / Visemes / Facs / Facsexpr / Body / Custom /
     Jcms / Flexions via import_daz.api.get_morphs), drivers, bones,
     verts. Writes the counts to import_report.json.
  6. Saves the imported scene as g8f_import.blend and renders a
     Workbench front view to g8f_import_front.png (own-eyes proof).

Exit codes: 0 = import + counts written; 1 = usage/pre-flight failure;
2 = import ran but produced no new objects; 3 = add-on failed to enable.
"""
import argparse
import json
import os
import sys

import bpy


MORPH_SETS = ["Units", "Expressions", "Visemes", "Facs", "Facsexpr",
              "Body", "Custom", "Jcms", "Flexions"]


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser(description="Headless G8F import via import_daz")
    p.add_argument("--duf", required=True, help="Path to the Genesis 8 Female .duf file")
    p.add_argument("--out-dir", required=True, help="Directory for report/blend/render")
    return p.parse_args(argv)


def count_drivers(obj):
    n = 0
    for block in (getattr(obj, "animation_data", None),
                  getattr(getattr(obj, "data", None), "animation_data", None)):
        if block is not None and block.drivers is not None:
            n += len(block.drivers)
    if obj.type == "ARMATURE" and obj.pose is not None:
        for pb in obj.pose.bones:
            for c in pb.constraints:
                if getattr(c, "animation_data", None) is not None:
                    n += len(c.animation_data.drivers)
    return n


def main():
    args = parse_args()
    duf = os.path.abspath(os.path.expanduser(args.duf))
    out_dir = os.path.abspath(os.path.expanduser(args.out_dir))
    os.makedirs(out_dir, exist_ok=True)

    # 1. Enable the add-on.
    try:
        bpy.ops.preferences.addon_enable(module="import_daz")
    except Exception as exc:  # noqa: BLE001 - report and exit
        print("FATAL: could not enable import_daz: %r" % (exc,))
        return 3
    if "import_daz" not in bpy.context.preferences.addons:
        print("FATAL: import_daz not in enabled add-ons after enable call")
        return 3
    import import_daz
    print("import_daz version: %s (blender %s)" %
          (import_daz.bl_info.get("version"), import_daz.bl_info.get("blender")))

    # 2. Pre-flight: the file must exist on disk. Do NOT trust the
    #    operator to tell us — it returns FINISHED on a missing file.
    if not os.path.isfile(duf):
        print("FATAL: .duf file not found: %s" % duf)
        print("The free G8F base ships with DAZ Studio (free DAZ account + "
              "DAZ Install Manager / Daz Connect). See USAGE.md.")
        return 1
    if os.path.splitext(duf)[1].lower() not in (".duf", ".dsf", ".dbz"):
        print("FATAL: not a DAZ file (need .duf/.dsf/.dbz): %s" % duf)
        return 1

    before = set(bpy.data.objects)

    # 3. Easy Import — headless-correct call shape: directory + files.
    directory, fname = os.path.split(duf)
    result = bpy.ops.daz.easy_import_daz(directory=directory + os.sep,
                                         files=[{"name": fname}])
    print("easy_import_daz result: %s" % (result,))

    # 4. Verify something was actually imported.
    new_objects = [ob for ob in bpy.data.objects if ob not in before]
    if not new_objects:
        from import_daz import api
        print("FATAL: import produced no new objects. Add-on error: %r"
              % (api.get_error_message(),))
        return 2
    print("Imported %d new objects" % len(new_objects))

    # 5. Count morphs / shape keys / drivers / bones / verts.
    from import_daz import api
    report = {"duf": duf,
              "import_daz_version": list(import_daz.bl_info.get("version")),
              "blender": bpy.app.version_string,
              "objects": [],
              "totals": {"objects": 0, "meshes": 0, "shape_keys": 0,
                         "drivers": 0, "bones": 0, "verts": 0,
                         "morphs_by_set": {s: 0 for s in MORPH_SETS}}}
    for ob in new_objects:
        entry = {"name": ob.name, "type": ob.type, "shape_keys": 0,
                 "drivers": count_drivers(ob), "bones": 0, "verts": 0,
                 "morphs_by_set": {}}
        if ob.type == "MESH":
            entry["verts"] = len(ob.data.vertices)
            if ob.data.shape_keys is not None:
                entry["shape_keys"] = max(0, len(ob.data.shape_keys.key_blocks) - 1)
            for mset in MORPH_SETS:
                try:
                    morphs = api.get_morphs(ob, mset)
                except Exception:  # noqa: BLE001 - a set may not apply
                    morphs = {}
                entry["morphs_by_set"][mset] = len(morphs) if morphs else 0
        if ob.type == "ARMATURE":
            entry["bones"] = len(ob.data.bones)
        report["objects"].append(entry)
        report["totals"]["objects"] += 1
        if ob.type == "MESH":
            report["totals"]["meshes"] += 1
        report["totals"]["shape_keys"] += entry["shape_keys"]
        report["totals"]["drivers"] += entry["drivers"]
        report["totals"]["bones"] += entry["bones"]
        report["totals"]["verts"] += entry["verts"]
        for mset in MORPH_SETS:
            report["totals"]["morphs_by_set"][mset] += entry["morphs_by_set"].get(mset, 0)

    report_path = os.path.join(out_dir, "import_report.json")
    with open(report_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("Report written: %s" % report_path)
    print(json.dumps(report["totals"], indent=2))

    # 6. Save .blend + Workbench front render (own-eyes proof).
    blend_path = os.path.join(out_dir, "g8f_import.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("Blend saved: %s" % blend_path)

    meshes = [ob for ob in new_objects if ob.type == "MESH"]
    if meshes:
        bpy.ops.object.select_all(action="DESELECT")
        for ob in meshes:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.view3d.view_selected(use_all_regions=False)
        scene = bpy.context.scene
        scene.render.engine = "BLENDER_WORKBENCH"
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 1024
        scene.render.filepath = os.path.join(out_dir, "g8f_import_front.png")
        bpy.ops.render.render(write_still=True)
        print("Render written: %s" % scene.render.filepath)

    return 0


if __name__ == "__main__":
    sys.exit(main())
