#!/usr/bin/env python3
# Resume the Adri 301 motion proof AFTER an OOM kill.
# Opens the SAVED adri_motion.blend (action set, constraints muted,
# rotation modes fixed to XYZ, hidden meshes set) and renders ONLY the
# missing motion frames (skips existing), then encodes front/back mp4s.
# Does NOT re-export the GLB and does NOT re-render the stills.
# Run under the guarded claim (run_resume_301.sh), solo Blender only.
import bpy, os, sys, time, subprocess

OUT = "/home/hatch/workspace/favorites-source-fix/proof/adri301"
BLEND = os.path.join(OUT, "adri_motion.blend")
RS, RE = 398, 421

# motion_proof.py calls main() at import time, so it cannot be imported.
# Exec only its function definitions (everything before "def main(").
_mp = "/home/hatch/workspace/favorites-source-fix/exports/motion_proof.py"
_src = open(_mp).read()
_src = _src[:_src.index("def main(")]
exec(compile(_src, _mp, "exec"), globals())

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("Adri Rig")
print("RESUME action=", arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None, flush=True)
# sanity: rotation modes must already be XYZ on the keyed bones
bad = [b.name for b in arm.pose.bones if b.name.startswith("DEF-") and b.rotation_mode == "QUATERNION"]
print("RESUME DEF bones still QUATERNION (expect [] or only unkeyed):", bad[:10], flush=True)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 523
setup_bright_scene(scene, 480, 640, 128)
scene.render.fps = 30
scene.render.image_settings.file_format = "PNG"
mins, maxs = bbox_at(400)
print("RESUME bbox", [round(v, 3) for v in mins], [round(v, 3) for v in maxs], flush=True)
scene.cycles.samples = 32
for view, az in (("front", 0), ("back", 180)):
    place_camera("ProofCam_" + view, mins, maxs, az)
    d = os.path.join(OUT, "motion_" + view)
    os.makedirs(d, exist_ok=True)
    t0 = time.time()
    done = 0
    for fr in range(RS, RE + 1):
        path = os.path.join(d, "frame_%04d.png" % fr)
        if os.path.exists(path):
            continue
        scene.frame_set(fr)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
    print("RESUME_MOTION_DONE", view, "frames", done,
          "elapsed_s", round(time.time() - t0, 1), flush=True)
print("RESUME_DONE", flush=True)
