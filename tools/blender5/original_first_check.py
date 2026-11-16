"""Original-first intake check for Physique Lab. Run INSIDE Blender 5.2 only.

Usage:
    blender --background --python tools/blender5/original_first_check.py \
        -- <blend-file> <outdir>

Order matters, and this script does NOT break the original first:
  1. Open the original .blend as-is. No objects deleted, no decimation,
     no mesh stripping before the check. The .blend Rigify rig is the
     main rig lane; a GLB is only ever a phone copy made after this.
  2. Count rig, clips, images, meshes, shapekeys. Pack textures and
     recount. A missing texture is a counted fact, never hidden.
  3. Only then export a phone GLB (animations on, force sampling on,
     frame range on, image format AUTO so textures embed when present).

Output: <outdir>/original_first_check.json, also printed as
ORIGINAL_FIRST_JSON:<json>. Gates are in the report, not in prose:
  rig_pass: an armature exists
  clip_pass: at least one action exists (else movement must be a
    labelled retarget, never claimed as embedded)
  texture_pass: missing images == 0 after packing. If False, the phone
    copy MUST be labelled clay/procedural, never "textured".
"""
import bpy
import json
import os
import sys


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) < 2:
        raise SystemExit("usage: original_first_check.py <blend> <outdir>")
    src, outdir = argv[0], argv[1]
    os.makedirs(outdir, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=src)

    armatures = []
    meshes = []
    total_verts = 0
    total_tris = 0
    shapekey_count = 0
    for ob in bpy.data.objects:
        if ob.type == "ARMATURE":
            bones = ob.data.bones
            groups = {"DEF-": 0, "CTRL-": 0, "MCH-": 0, "other": 0}
            for b in bones:
                if b.name.startswith("DEF-"):
                    groups["DEF-"] += 1
                elif b.name.startswith("CTRL-"):
                    groups["CTRL-"] += 1
                elif b.name.startswith("MCH-"):
                    groups["MCH-"] += 1
                else:
                    groups["other"] += 1
            armatures.append({"name": ob.name, "bones": len(bones),
                              "bone_groups": groups})
        elif ob.type == "MESH":
            me = ob.data
            verts = len(me.vertices)
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            total_verts += verts
            total_tris += tris
            if me.shape_keys:
                shapekey_count += len(me.shape_keys.key_blocks)
            meshes.append({"name": ob.name, "verts": verts, "tris": tris,
                           "materials": len(me.materials)})

    actions = [{"name": a.name, "frame_range": list(a.frame_range)}
               for a in bpy.data.actions]

    def image_counts():
        packed = missing = present = 0
        missing_names = []
        for img in bpy.data.images:
            if img.packed_file is not None:
                packed += 1
            elif img.filepath:
                path = bpy.path.abspath(img.filepath)
                if os.path.exists(path):
                    present += 1
                else:
                    missing += 1
                    missing_names.append(img.name)
            else:
                missing += 1
                missing_names.append(img.name)
        return packed, present, missing, missing_names

    packed_before, present_before, missing_before, _ = image_counts()
    try:
        bpy.ops.file.pack_all()
    except Exception as exc:  # packing is best-effort; recount honestly
        print("PACK_ALL_FAILED: %s" % exc)
    packed_after, present_after, missing_after, missing_names = image_counts()

    report = {
        "source": src,
        "source_bytes": os.path.getsize(src) if os.path.exists(src) else 0,
        "original_opened_as_is": True,
        "objects_deleted_before_check": 0,
        "decimated_before_check": False,
        "armatures": armatures,
        "total_armature_bones": sum(a["bones"] for a in armatures),
        "actions": actions,
        "images_before_pack": {"packed": packed_before,
                               "present": present_before,
                               "missing": missing_before},
        "images_after_pack": {"packed": packed_after,
                              "present": present_after,
                              "missing": missing_after,
                              "missing_names": missing_names},
        "meshes": meshes,
        "total_mesh_verts": total_verts,
        "total_mesh_tris": total_tris,
        "shapekey_blocks": shapekey_count,
        "gates": {
            "rig_pass": bool(armatures),
            "clip_pass": bool(actions),
            "texture_pass": missing_after == 0,
        },
    }

    glb = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + ".glb")
    if report["gates"]["rig_pass"]:
        # Phone copy only, after the original is proven. Deform rig +
        # baked clip + embedded textures when present. The .blend
        # remains the main rig; this GLB must never be presented as it.
        bpy.ops.export_scene.gltf(
            filepath=glb, export_format="GLB",
            export_animations=True, export_force_sampling=True,
            export_frame_range=True, export_image_format="AUTO")
        report["glb"] = glb
        report["glb_bytes"] = os.path.getsize(glb) if os.path.exists(glb) else 0
        report["glb_is_phone_copy_only"] = True
    else:
        report["glb"] = None
        report["glb_bytes"] = 0
        report["glb_is_phone_copy_only"] = True

    out = os.path.join(outdir, "original_first_check.json")
    with open(out, "w") as f:
        json.dump(report, f, indent=2)
    print("ORIGINAL_FIRST_JSON:" + json.dumps(report))


if __name__ == "__main__":
    main()
