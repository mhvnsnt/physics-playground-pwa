#!/usr/bin/env python3
"""Walk-only OLD-vs-NEW side-by-side proof shooter (Stream C).

Runs INSIDE Blender (headless):
  blender -b --factory-startup -noaudio --python shoot_walk_sbs.py -- \
      <MODEL> <OLD_GLB> <OLD_SUBSTR> <NEW_GLB> <NEW_SUBSTR> <OUT_DIR>
      [--frames N] [--test]

Renders OLD and NEW clips on the SAME model with the SAME camera (placed
once from the UNION of both clips' posed mesh points, so the framing is
identical and the comparison is fair), 640x720 per side (hstack -> 1280x720
@ 30fps by ffmpeg afterwards).

Render setup + gates are copied VERBATIM from the proof harness
docs/build-a-bitch/proof-harness/shoot_proof.py (Workbench TEXTURE with the
models' real embedded textures, neutral grey world, framing gate on
evaluated-mesh points, clean-frame gate) — walk segment only. The harness
itself cannot run here: it imports corrective_toolkit from a
_ceiling-100-20261116 workdir path and needs TOOLS_BLEND/TOOLS_JSON/HANDS_GLB
for its knee/elbow/hand segments, which this lane does not use. No EEVEE
(the harness measured 53.7 s/frame vs 6.3 s Workbench, no visible gain).

Writes OUT_DIR/{old,new}/f%04d.png + OUT_DIR/shoot.json (gates record).
"""
import bpy, json, sys, os, math, time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
MODEL, OLD_GLB, OLD_SUB, NEW_GLB, NEW_SUB, OUT_DIR = argv[:6]
N_FRAMES = 180
TEST = False
# --yaw OLD NEW: armature Z-rotation (deg) per clip. LAFAN1 takes face
# different ways in the studio (BVH pelvis yaw: walk1 +3, walk3s1 -4,
# walk3s4 +180, walk3s2 -176, walk4s1 +167); a half-turn is a half-turn
# either way, so 180 fixes the opposite-facing takes. Presentation only:
# the action (joint angles) is untouched, the character just faces the camera.
YAW = {"old": 0.0, "new": 0.0}
RANGE = None  # (start, end) action-frame indices; None = full action
if "--frames" in argv:
    N_FRAMES = int(argv[argv.index("--frames") + 1])
if "--yaw" in argv:
    i = argv.index("--yaw")
    YAW = {"old": float(argv[i + 1]), "new": float(argv[i + 2])}
if "--range" in argv:
    i = argv.index("--range")
    RANGE = (int(argv[i + 1]), int(argv[i + 2]))
if "--test" in argv:
    TEST = True
    N_FRAMES = 6
os.makedirs(os.path.join(OUT_DIR, "old"), exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "new"), exist_ok=True)

W, H, FPS = 640, 720, 30
GATES = {"model": MODEL, "resolution": [W, H], "fps": FPS,
         "framing": {}, "textured_materials": {}, "removed_helpers": []}
T0 = time.time()


def log(msg):
    print("WALK-SBS [%s] %s (%.0fs)" % (MODEL, msg, time.time() - T0))


def setup_render():
    s = bpy.context.scene
    s.render.resolution_x = W
    s.render.resolution_y = H
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.film_transparent = False
    w = bpy.data.worlds.new("ProofGrey")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.45, 0.48, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    s.world = w
    s.render.engine = "BLENDER_WORKBENCH"
    s.display.shading.light = 'STUDIO'
    s.display.shading.color_type = 'TEXTURE'
    return s


def count_textured_materials(tag):
    ntex = 0
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image is not None:
                    ntex += 1
                    break
    GATES["textured_materials"][tag] = "%d/%d" % (ntex, len(bpy.data.materials))
    log("textured materials %s: %s" % (tag, GATES["textured_materials"][tag]))


def clean_frame_gate():
    removed = []
    for ob in list(bpy.data.objects):
        if ob.type != 'MESH':
            continue
        name = ob.name
        if (name.startswith("cs_") or name.startswith("Icosphere")) \
                and not any(m.type == 'ARMATURE' for m in ob.modifiers):
            bpy.data.objects.remove(ob, do_unlink=True)
            removed.append(name)
        elif len(ob.data.vertices) > 100000 \
                and not any(m.type == 'ARMATURE' for m in ob.modifiers) \
                and not ob.data.materials:
            bpy.data.objects.remove(ob, do_unlink=True)
            removed.append(name + " (>100k, no armature, no materials)")
    GATES["removed_helpers"].extend(removed)
    if removed:
        log("clean-frame gate removed: %s" % removed)
    return removed


def add_lights():
    bpy.ops.object.light_add(type='SUN', location=(2, -3, 5))
    sun = bpy.context.active_object
    sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    bpy.ops.object.light_add(type='AREA', location=(-2, 2, 3))
    a = bpy.context.active_object
    a.data.energy = 400
    a.data.shape = 'DISK'
    a.data.size = 2.0
    bpy.ops.object.light_add(type='AREA', location=(2, 2, 2))
    r = bpy.context.active_object
    r.data.energy = 200
    r.data.shape = 'DISK'
    r.data.size = 1.5


def aim_camera(cam, target):
    d = target - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def frame_camera(target, dist, side=1.0, front=False, profile=False):
    ys = 1.0 if front else -1.0
    if profile:
        loc = (target.x + side * dist * 0.95,
               target.y + dist * 0.1,
               target.z + dist * 0.25)
    else:
        loc = (target.x + side * dist * 0.7,
               target.y + ys * dist * 0.7,
               target.z + dist * 0.25)
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object
    aim_camera(cam, target)
    bpy.context.scene.camera = cam
    return cam


def framing_gate(cam, target, points, tag, dist0):
    scene = bpy.context.scene
    dist = dist0
    for it in range(15):
        bpy.context.view_layer.update()
        worst = 0.0
        ok = True
        for p in points:
            v = world_to_camera_view(scene, cam, p)
            m = max(0.06 - v.x, v.x - 0.94, 0.06 - v.y, v.y - 0.94,
                    -v.z)
            worst = max(worst, m)
            if m > 0:
                ok = False
        if ok:
            break
        direction = (cam.location - target)
        direction.normalize()
        dist *= 1.15
        cam.location = target + direction * dist
        aim_camera(cam, target)
    GATES["framing"][tag] = {"dist_start": round(dist0, 3),
                             "dist_final": round(dist, 3),
                             "iterations": it + 1,
                             "worst_margin_overflow": round(worst, 4),
                             "pass": ok}
    log("framing gate %s: dist %.2f -> %.2f in %d iters, pass=%s"
        % (tag, dist0, dist, it + 1, ok))
    return dist


def posed_mesh_points(frames, step=50):
    meshes = [o for o in bpy.data.objects if o.type == 'MESH'
              and any(m.type == 'ARMATURE' for m in o.modifiers)]
    pts = []
    for f in frames:
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for o in meshes:
            ev = o.evaluated_get(dg)
            vs = ev.data.vertices
            for i in range(0, len(vs), step):
                pts.append(ev.matrix_world @ vs[i].co)
    return pts


def render_frame(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load_clip(glb, substr, yaw_deg=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_render()
    bpy.ops.import_scene.gltf(filepath=glb)
    clean_frame_gate()
    count_textured_materials(os.path.basename(glb))
    add_lights()
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    if yaw_deg:
        # Presentation-only facing turn: rotates the whole character to face
        # the camera. The action's joint angles are untouched.
        # BUGFIX 2026-11-17 (Stream C #8): glTF-imported armatures have
        # rotation_mode QUATERNION, so setting rotation_euler was a SILENT
        # NO-OP (probe: quat stayed identity, facing unchanged) and every
        # --yaw render showed the model's back. Force XYZ first.
        arm.rotation_mode = 'XYZ'
        arm.rotation_euler[2] = math.radians(yaw_deg)
        log("armature yaw %.1f deg applied (%s) mode=%s" % (yaw_deg, glb, arm.rotation_mode))
    acts = [a for a in bpy.data.actions if substr in a.name]
    if not acts:
        acts = list(bpy.data.actions)
    act = acts[0]
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    f_start, f_end = int(act.frame_range[0]), int(act.frame_range[1])
    log("clip %s action %s frames %d..%d" % (glb, act.name, f_start, f_end))
    return arm, act, f_start, f_end


def sample_points(glb, substr, yaw_deg=0.0):
    arm, act, fs, fe = load_clip(glb, substr, yaw_deg)
    sample = [fs + (fe - fs) * k // 7 for k in range(8)]
    pts = posed_mesh_points(sample)
    return pts, (fs, fe), act.name


# ---- Phase A: union framing points from BOTH clips ----
pts_old, range_old, name_old = sample_points(OLD_GLB, OLD_SUB, YAW["old"])
pts_new, range_new, name_new = sample_points(NEW_GLB, NEW_SUB, YAW["new"])
pts = pts_old + pts_new
xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
centre = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
                 (min(zs) + max(zs)) / 2))
height = max(zs) - min(zs)
log("union centre %s height %.2f old %s %s new %s %s"
    % (tuple(round(v, 2) for v in centre), height, name_old, range_old,
       name_new, range_new))
GATES["clips"] = {"old": {"file": OLD_GLB, "action": name_old,
                          "frames": list(range_old), "yaw_deg": YAW["old"]},
                  "new": {"file": NEW_GLB, "action": name_new,
                          "frames": list(range_new), "yaw_deg": YAW["new"]},
                  "range": list(RANGE) if RANGE else None,
                  "n_frames_per_side": N_FRAMES}
GATES["union_centre"] = [round(v, 3) for v in centre]
GATES["union_height"] = round(height, 3)

# ---- Phase B: render each clip with the IDENTICAL camera ----
for tag, glb, substr, frange in (("old", OLD_GLB, OLD_SUB, range_old),
                                 ("new", NEW_GLB, NEW_SUB, range_new)):
    arm, act, fs, fe = load_clip(glb, substr, YAW[tag])
    cam = frame_camera(centre, dist=height * 1.7)
    framing_gate(cam, centre, pts, "sbs-" + tag, height * 1.7)
    # Excerpt window: --range S E is action-frame indices; default = full action.
    rs, re_ = RANGE if RANGE is not None else (fs, fe + 1)
    rs = max(fs, rs); re_ = min(fe + 1, re_)
    n = min(N_FRAMES, re_ - rs) if not TEST else N_FRAMES
    t_render = time.time()
    n_skip = 0
    for k in range(n):
        f = rs + (re_ - 1 - rs) * k // max(1, n - 1)
        out_path = os.path.join(OUT_DIR, tag, "f%04d.png" % k)
        if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
            n_skip += 1  # resume: restart-safe, never re-render a landed frame
            continue
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        render_frame(out_path)
    log("%s rendered %d frames (%d resumed-skipped) in %.0fs (%.1fs/frame)"
        % (tag, n - n_skip, n_skip, time.time() - t_render,
           (time.time() - t_render) / max(1, n - n_skip)))

json.dump(GATES, open(os.path.join(OUT_DIR, "shoot.json"), "w"), indent=1)
print("WALK-SBS-DONE", MODEL, OUT_DIR)
