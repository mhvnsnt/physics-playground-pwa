# gpu_render.py — Blender render driver for the free-GPU pipeline (Physique Lab)
#
# Plain words: this script opens a working-copy .blend, sets up a bright
# render (never dark lighting unless asked), picks GPU if one is present
# and falls back to CPU otherwise, renders a frame range, and writes a
# small JSON log so the caller can prove what actually rendered.
#
# Run inside Blender, NOT with system python:
#   blender -b job.blend --python gpu_render.py -- \
#     --out /kaggle/working/frames/frame_####.png \
#     --start 1 --end 144 --step 2 \
#     --engine CYCLES --device GPU --res-x 480 --res-y 640 \
#     --samples 64 --denoise --log /kaggle/working/render_log.json
#
# Safety rules baked in:
#   * Never opens the ORIGINAL download for writing — only working copies.
#   * Never uploads anything itself. Upload/download is done by the human
#     in the notebook UI, in a PRIVATE notebook/dataset only.
#   * If the scene has no camera, it adds a simple framing camera.
#   * If the scene has no lights, it adds 4 bright studio lights + a
#     plain light-grey world background (bright, never dark/moody).
#   * Cycles GPU needs CUDA/OptiX (NVIDIA) or HIP (AMD) or Metal (Apple).
#     If no GPU device is found, it logs "device: CPU (fallback)" and
#     still renders — the caller must NOT claim a GPU render in that case.
import argparse
import json
import os
import sys

import bpy


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    p = argparse.ArgumentParser(description="Physique Lab GPU render driver")
    p.add_argument("--out", required=True, help="Output pattern, e.g. frames/frame_####.png")
    p.add_argument("--start", type=int, default=1)
    p.add_argument("--end", type=int, default=1)
    p.add_argument("--step", type=int, default=1)
    p.add_argument("--engine", default="CYCLES", choices=["CYCLES", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"])
    p.add_argument("--device", default="GPU", choices=["GPU", "CPU"])
    p.add_argument("--res-x", type=int, default=480)
    p.add_argument("--res-y", type=int, default=640)
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--denoise", action="store_true")
    p.add_argument("--log", default="render_log.json")
    return p.parse_args(argv)


def ensure_camera_and_lights():
    scene = bpy.context.scene
    if not scene.camera:
        bpy.ops.object.camera_add(location=(0.0, -6.0, 1.6), rotation=(1.3962634, 0.0, 0.0))
        scene.camera = bpy.context.active_object
        scene.camera.data.lens = 50.0
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    if not lights:
        # 4 bright studio lights, plain light-grey world — bright by default.
        for name, loc, energy in [
            ("Key", (3.0, -4.0, 4.0), 1000.0),
            ("Fill", (-3.0, -4.0, 3.0), 600.0),
            ("Rim", (0.0, 4.0, 4.0), 800.0),
            ("Top", (0.0, 0.0, 6.0), 500.0),
        ]:
            bpy.ops.object.light_add(type="SUN", location=loc)
            light = bpy.context.active_object
            light.name = "GPU_" + name
            light.data.energy = energy
        world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
        scene.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs[0].default_value = (0.85, 0.85, 0.85, 1.0)
            bg.inputs[1].default_value = 1.0


def pick_device(scene, want):
    """Return the device actually used: 'GPU' or 'CPU' (never lie about it)."""
    if want != "GPU":
        return "CPU"
    try:
        prefs = bpy.context.preferences
        cprefs = prefs.addons["cycles"].preferences
        # Try each GPU backend Blender knows; first one with a device wins.
        for backend in ("CUDA", "OPTIX", "HIP", "METAL", "ONEAPI"):
            try:
                cprefs.compute_device_type = backend
            except Exception:
                continue
            try:
                cprefs.get_devices()
            except Exception:
                continue
            gpus = [d for d in cprefs.devices if d.type != "CPU"]
            if gpus:
                for d in gpus:
                    d.use = True
                scene.cycles.device = "GPU"
                return "GPU"
    except Exception as exc:  # noqa: BLE001 - report, don't crash the render
        print("GPU probe failed, falling back to CPU:", exc)
    scene.cycles.device = "CPU"
    return "CPU"


def main():
    args = parse_args()
    scene = bpy.context.scene
    scene.render.engine = args.engine
    scene.render.resolution_x = args.res_x
    scene.render.resolution_y = args.res_y
    scene.render.resolution_percentage = 100
    scene.frame_start = args.start
    scene.frame_end = args.end
    scene.frame_step = args.step
    scene.render.filepath = args.out
    scene.render.image_settings.file_format = "PNG"
    if args.engine == "CYCLES":
        scene.cycles.samples = args.samples
        scene.cycles.use_denoising = bool(args.denoise)
    ensure_camera_and_lights()
    used = pick_device(scene, args.device) if args.engine == "CYCLES" else "GPU-or-CPU (Eevee/Workbench)"
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    rendered = []
    for frame in range(args.start, args.end + 1, args.step):
        scene.frame_set(frame)
        scene.render.filepath = args.out
        bpy.ops.render.render(write_still=True)
        rendered.append(scene.render.filepath)
    log = {
        "blend": bpy.data.filepath,
        "engine": args.engine,
        "device_requested": args.device,
        "device_used": used,
        "frames_requested": f"{args.start}-{args.end} step {args.step}",
        "frames_rendered": len(rendered),
        "resolution": [args.res_x, args.res_y],
        "samples": args.samples,
        "denoise": bool(args.denoise),
        "output_pattern": args.out,
    }
    with open(args.log, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)
    print("GPU_RENDER_LOG:", json.dumps(log))


if __name__ == "__main__":
    main()
