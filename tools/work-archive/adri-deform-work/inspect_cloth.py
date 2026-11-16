"""Read-only inspection of work3 cloth settings + sim-object transforms.
Writes to inspect_cloth.txt with explicit flush.
Usage: blender -b -t 1 -noaudio --python inspect_cloth.py"""
import bpy, os

W = "/home/hatch/workspace/adri-deform-work"
PROG = open(os.path.join(W, "inspect_cloth.txt"), "w")

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    PROG.write(s + "\n"); PROG.flush()

log("START inspect_cloth")
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, "adri_deform_work3.blend"),
                         load_ui=False)
log("OPENED")
for o in bpy.data.objects:
    if o.name.endswith("_sim"):
        log("OBJ", o.name, "parent=", o.parent.name if o.parent else None,
            "loc=", tuple(round(v, 3) for v in o.location),
            "scale=", tuple(round(v, 3) for v in o.scale),
            "mods=", [(m.type, m.name, getattr(m, "show_viewport", "?")) for m in o.modifiers])
        for m in o.modifiers:
            if m.type == "CLOTH":
                s = m.settings
                log("CLOTH", o.name,
                    "structural=", round(s.tensile_stiffness, 4) if hasattr(s, "tensile_stiffness") else "n/a",
                    "shear=", round(s.shear_stiffness, 4) if hasattr(s, "shear_stiffness") else "n/a",
                    "bending=", round(s.bending_stiffness, 4) if hasattr(s, "bending_stiffness") else "n/a",
                    "mass=", s.mass, "gravity=", s.effector_weights.gravity if hasattr(s, "effector_weights") else "n/a",
                    "damping=", s.shrink_min if False else "",
                    "air=", s.air_damping if hasattr(s, "air_damping") else "n/a",
                    "steps=", s.time_scale if hasattr(s, "time_scale") else "n/a",
                    "quality=", s.quality if hasattr(s, "quality") else "n/a",
                    "pin_group=", repr(s.vertex_group_mass))
                try:
                    cs = m.collision_settings
                    log("CLOTH_COLL", o.name, "self=", cs.use_self_collision,
                        "dist=", round(cs.distance, 4), "friction=", round(cs.friction, 3))
                except Exception as e:
                    log("CLOTH_COLL", o.name, "ERR", e)
                # dump all numeric cloth settings for the record
                for attr in ["tensile_stiffness", "shear_stiffness",
                             "bending_stiffness", "compression_stiffness",
                             "damping", "air_damping", "mass",
                             "time_scale", "quality", "steps_per_frame",
                             "pin_stiffness", "sewing_force"]:
                    if hasattr(s, attr):
                        try:
                            log("  SET", attr, "=", getattr(s, attr))
                        except Exception:
                            pass
                log("  CACHE", "frame_start=", m.point_cache.frame_start,
                    "frame_end=", m.point_cache.frame_end,
                    "baked=", m.point_cache.is_baked if hasattr(m.point_cache, "is_baked") else "n/a")
body = bpy.data.objects.get("Adri Mesh")
if body:
    log("BODY", "loc=", tuple(round(v, 3) for v in body.location),
        "scale=", tuple(round(v, 3) for v in body.scale))
scene = bpy.context.scene
log("SCENE", "gravity=", tuple(scene.gravity), "fps=", scene.render.fps,
    "frame=", scene.frame_current)
log("INSPECT_CLOTH_DONE")
PROG.close()
