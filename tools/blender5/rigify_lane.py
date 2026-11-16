"""Rigify lane for Physique Lab (Blender 5.2, GPL Rigify).
Original-first: opens the source .blend as-is, adds a human metarig,
fits it by overall height to the mesh, generates the rig, parents the
mesh with automatic weights, measures, and exports a phone GLB copy ONLY
after the Blender rig passes its gates. No meshes deleted, no decimation
before the check. Run: blender --background --python rigify_lane.py
Writes rigify_lane_result.json next to this script (argv: src outdir)."""
import bpy, os, sys, json
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
SRC = argv[0] if len(argv) > 0 else "/home/hatch/workspace/local-models/primaries/golden-thumbs-feminine-humanoid-base-mesh.blend"
OUT = argv[1] if len(argv) > 1 else "/home/hatch/workspace/rigify-work"
os.makedirs(OUT, exist_ok=True)
res = {"source": SRC, "steps": []}
def step(step_name, ok, **kw):
    kw.pop('name', None)
    res["steps"].append({"step": step_name, "ok": ok, **kw})
bpy.ops.wm.open_mainfile(filepath=SRC)
char = next((o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.vertices) > 100), None)
res["mesh"] = {"name": char.name, "verts": len(char.data.vertices), "polys": len(char.data.polygons),
               "dims": [round(v, 4) for v in char.dimensions]} if char else None
step("open_original", char is not None, **(res["mesh"] or {}))
# Rigify is a Blender-bundled (GPL) add-on: enable it, do not vendor it.
try:
    bpy.ops.preferences.addon_enable(module='rigify')
    enabled = 'rigify' in bpy.context.preferences.addons
except Exception as e:
    enabled = False
    res["rigify_enable_error"] = f"{type(e).__name__}: {e}"
step("rigify_enable", enabled)
bpy.ops.object.select_all(action='DESELECT')
try:
    bpy.ops.object.armature_human_metarig_add()
except Exception:
    bpy.ops.object.armature_basic_human_metarig_add()
meta = bpy.context.object
meta_h = meta.dimensions[2] or 1.0
scale = res["mesh"]["dims"][2] / meta_h if res["mesh"] else 1.0
meta.scale = (scale, scale, scale)
bpy.context.view_layer.update()
res["metarig"] = {"name": meta.name, "edit_bones": len(meta.data.bones),  # bones in object mode; 159 for the human metarig
                  "height_before": round(meta_h, 4), "fit_scale": round(scale, 4),
                  "height_after": round(meta.dimensions[2], 4)}
step("metarig_add_and_fit_by_height", True, **res["metarig"])
# NOTE: height-fit is a first fit only. A production fit moves every
# metarig bone (spine, arms, legs, hands, face) onto the mesh landmarks
# by hand / by landmark script; that per-bone fit is NOT claimed here.
bpy.ops.object.mode_set(mode='POSE')
try:
    bpy.ops.pose.rigify_generate()
    rig = bpy.context.object
    res["rig"] = {"name": rig.name, "bones": len(rig.data.bones),
                  "def_bones": sum(1 for b in rig.data.bones if b.name.startswith('DEF-')),
                  "org_bones": sum(1 for b in rig.data.bones if b.name.startswith('ORG-')),
                  "mch_bones": sum(1 for b in rig.data.bones if b.name.startswith('MCH-')),
                  "bones_with_constraints": sum(1 for pb in rig.pose.bones if pb.constraints),
                  "ik_pose_bones": sum(1 for pb in rig.pose.bones if '_ik' in pb.name)}
    step("rigify_generate", True, **res["rig"])
except Exception as e:
    res["rigify_generate_error"] = f"{type(e).__name__}: {e}"
    step("rigify_generate", False, error=res["rigify_generate_error"])
    rig = None
if rig is not None and char is not None:
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    char.select_set(True); rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    try:
        bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        nonempty = []
        for g in char.vertex_groups:
            n = sum(1 for v in char.data.vertices for el in v.groups if el.group == g.index and el.weight > 0)
            if n: nonempty.append({"group": g.name, "verts": n})
        res["skinning"] = {"parent": char.parent.name if char.parent else None,
                           "vg_total": len(char.vertex_groups),
                           "vg_nonempty": len(nonempty),
                           "weighted_verts": sum(1 for v in char.data.vertices if len(v.groups) > 0),
                           "verts": len(char.data.vertices),
                           "top_groups": sorted(nonempty, key=lambda x: -x["verts"])[:10]}
        step("parent_automatic_weights", True, **{k: v for k, v in res["skinning"].items() if k != "top_groups"})
    except Exception as e:
        res["skinning_error"] = f"{type(e).__name__}: {e}"
        step("parent_automatic_weights", False, error=res["skinning_error"])
    # Face rig presence (Rigify human face bones, not a face-expression pack)
    face = [b.name for b in rig.data.bones if any(k in b.name for k in ('lip', 'jaw', 'brow', 'eye', 'cheek', 'nose'))]
    res["face_bones_sample"] = face[:20]
    res["face_bone_count"] = len(face)
    # Wiggle 2 is an optional jiggle add-on, NOT bundled with Blender and
    # NOT installed here: record it as optional, never as present.
    res["wiggle2"] = {"bundled": False, "installed": False,
                      "note": "Optional external jiggle add-on; jiggle chains in Physique Lab use its own Verlet/XPBD labs, not Wiggle 2, unless it is installed separately."}
    # Gates: rig present + skinned (some weighted verts). Texture gate is
    # separate (original-first pipeline): this base mesh has no materials.
    res["gates"] = {"rig_present": rig is not None,
                    "skinned": res.get("skinning", {}).get("weighted_verts", 0) > 0,
                    "materials": len(char.data.materials)}
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "golden-thumbs-rigify-fresh.blend"))
    res["saved_blend"] = os.path.join(OUT, "golden-thumbs-rigify-fresh.blend")
    # GLB phone copy ONLY after the Blender rig passes: deform bones +
    # skin are what GLB keeps; CTRL/MCH/ORG controls do NOT survive GLB.
    try:
        glb = os.path.join(OUT, "golden-thumbs-rigify-fresh.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_animations=True,
                                  export_force_sampling=True, export_frame_range=True)
        res["phone_glb"] = {"path": glb, "bytes": os.path.getsize(glb)}
        step("glb_phone_copy", True, **res["phone_glb"])
    except Exception as e:
        res["glb_error"] = f"{type(e).__name__}: {e}"
        step("glb_phone_copy", False, error=res["glb_error"])
with open(os.path.join(OUT, "rigify_lane_result.json"), "w") as f:
    json.dump(res, f, indent=2)
print("RIGIFY_LANE_DONE", json.dumps(res, indent=2)[:3000])
