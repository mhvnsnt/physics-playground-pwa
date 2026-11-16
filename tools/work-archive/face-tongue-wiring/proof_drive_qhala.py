"""Blender 5.2 headless proof: drive Qhala's REAL face rig from the recorded
52-value timeline (synthetic test data) via her verified mapping.

Source file (read-only, never saved back):
  ~/workspace/all-models-fix/qhala/qhala_work.blend  (work copy, 116 MB)
Output (this job only, private, nothing pushed):
  ~/workspace/face-tongue-wiring/proof/qhala_face_proof.blend
  ~/workspace/face-tongue-wiring/proof/measurements.json
  stills + frame sequences rendered from the proof blend.

Usage (one Blender job at a time):
  blender -b --python proof_drive_qhala.py -- drive
  blender -b --python proof_drive_qhala.py -- stills   (frames 7/22/37/52/69)
  blender -b --python proof_drive_qhala.py -- still <timeline_frame>
  blender -b --python proof_drive_qhala.py -- seq <start> <step> <end>  (timeline frames)

Timeline: recorded_52_test.json, 90 frames, ARKit order (ark52.json).
Only 5 shapes are nonzero in this timeline: jawOpen (17), mouthPucker (20),
browInnerUp (43), browOuterUpLeft (44), browOuterUpRight (45), tongueOut (51).
All other 46 shapes are 0.0 on every frame, so no other bone is driven.

DRIVE TABLE (all amounts measured by deformation probes on this exact rig,
/tmp/probe.py + /tmp/probe2.py, before this script was written):
Pose-bone location is BONE-LOCAL, not world space. The probes established:
  * tongue chain local +Y = forward, out of the mouth (world -Y).
    Local -Y was tested first and drove the tongue BACKWARD (+0.77 world Y
    on a graded test) -- that wrong direction was caught by the probe and
    is NOT used here.
  * lip_corner local +Y = inward toward the mouth centre (left corner
    moved -X, right corner +X). That is the pucker direction.
  * lip segment local +Y = inward/back along the lip line.
  * brow local +Z = upward on the face (world +Z is up in this file).
  * jaw rotation about local X, positive = mouth opens: lower lip moves
    down (world -Z) and slightly back (world +Y), as a hinged jaw should.

  jawOpen v:      jaw rotation X = 0.65 * v rad (quaternion axis-angle).
                  Probe: 0.65 rad -> lower-lip mean -10.4 mm Z, max vert
                  -62 mm Z / +68 mm Y (chin swings down and back).
  mouthPucker v:  lip_corner.l/r location local Y = +0.030 * v;
                  lip_upper_01-05.l/r + lip_lower_01-05.l/r location
                  local Y = +0.015 * v.
                  Probe: full pucker at v=1 -> corner mean inward 29.8 mm,
                  max 41.8 mm; mouth visibly narrows.
  browInnerUp v:  eyebrow_01.l/r + eyebrow_lower.L/R location Z = +0.050 * v.
                  Probe (all four at 0.06): brow-region mean +6.1 mm Z,
                  max +46 mm Z.
  browOuterUp v:  eyebrow_outer.l/r + eyebrow_04.l/r location Z = +0.050 * v.
  tongueOut v:    tongue00..tongue14 location local Y = +0.004 * v EACH.
                  Per-segment amounts accumulate down the chain, so the
                  tip moves most -- that IS the extension. Probe: 0.004
                  per segment -> tongue-tip mean -52.7 mm world Y
                  (forward, out of the mouth) and -12.3 mm Z (slightly down).
                  Extension amount only: no shape, direction or curl is
                  invented -- the chain simply extends forward.
  cheekPuff:      NOT driven. It is a candidate only in the mapping
                  (cheek_forward is a forward control, not a puff control)
                  and the timeline value is 0.0 on every frame anyway.

DEF bones are NOT driven directly: DEF-jaw / DEF-lip_* / DEF-tongue_* carry
COPY_TRANSFORMS constraints from these control bones, so driving the
controls deforms the meshes. Verified in the probe (mesh verts moved).

Camera / light / render (proof floor):
  Own camera "ProofCam", head close-up, face forward (-Y in this file).
  Render pass reframes it to 0.85 m from the head (verified on test
  renders); the saved blend keeps the original 1.0 m position.
  File's own lights kept (KeySun 3.0, Front area 600, Fill 400, RimSun 1.5).
  World = plain light grey (0.9) so the background is bright and plain.
  Cycles, CPU, 720x720, denoising ON (OpenImageDenoise). No dark renders.
  Widget meshes (WGT-*) hidden from render; metarig + curves hidden too.
"""

import bpy
import json
import math
import os
import sys
from mathutils import Vector, Quaternion

PROOF_DIR = "/home/hatch/workspace/face-tongue-wiring/proof"
SRC_BLEND = "/home/hatch/workspace/all-models-fix/qhala/qhala_work.blend"
TIMELINE = "/home/hatch/workspace/face-tongue-wiring/recorded_52_test.json"
PROOF_BLEND = os.path.join(PROOF_DIR, "qhala_face_proof.blend")

# ARKit indices in the timeline (ark52.json order)
IDX = {"jawOpen": 17, "mouthPucker": 20, "browInnerUp": 43,
       "browOuterUpLeft": 44, "browOuterUpRight": 45, "tongueOut": 51}

UPPER = [f"lip_upper_0{i}.{s}" for i in range(1, 6) for s in ("l", "r")]
LOWER = [f"lip_lower_0{i}.{s}" for i in range(1, 6) for s in ("l", "r")]
BROW_INNER = ["eyebrow_01.l", "eyebrow_01.r", "eyebrow_lower.L", "eyebrow_lower.R"]
BROW_OUTER_L = ["eyebrow_outer.l", "eyebrow_04.l"]
BROW_OUTER_R = ["eyebrow_outer.r", "eyebrow_04.r"]
TONGUE = [f"tongue{i:02d}" for i in range(15)]

DRIVEN = (["jaw"] + ["lip_corner.l", "lip_corner.r"] + UPPER + LOWER
          + BROW_INNER + BROW_OUTER_L + BROW_OUTER_R + TONGUE)


def reset_pose(rig):
    for b in rig.pose.bones:
        b.location = (0, 0, 0)
        b.rotation_quaternion = (1, 0, 0, 0)
        b.rotation_euler = (0, 0, 0)
        b.scale = (1, 1, 1)


def apply_frame(rig, vals):
    """Set pose for one timeline frame from its 52 values. No keyframes."""
    reset_pose(rig)
    pb = rig.pose.bones
    jaw = vals[IDX["jawOpen"]]
    if jaw:
        pb["jaw"].rotation_quaternion = Quaternion((1, 0, 0), 0.65 * jaw)
    pucker = vals[IDX["mouthPucker"]]
    if pucker:
        for name in ("lip_corner.l", "lip_corner.r"):
            pb[name].location = (0, 0.030 * pucker, 0)
        for name in UPPER + LOWER:
            pb[name].location = (0, 0.015 * pucker, 0)
    inner = vals[IDX["browInnerUp"]]
    if inner:
        for name in BROW_INNER:
            pb[name].location = (0, 0, 0.050 * inner)
    outer_l = vals[IDX["browOuterUpLeft"]]
    if outer_l:
        for name in BROW_OUTER_L:
            pb[name].location = (0, 0, 0.050 * outer_l)
    outer_r = vals[IDX["browOuterUpRight"]]
    if outer_r:
        for name in BROW_OUTER_R:
            pb[name].location = (0, 0, 0.050 * outer_r)
    tongue = vals[IDX["tongueOut"]]
    if tongue:
        for name in TONGUE:
            pb[name].location = (0, 0.004 * tongue, 0)


def keyframe_driven(rig, frame):
    for name in DRIVEN:
        b = rig.pose.bones[name]
        b.keyframe_insert(data_path="location", frame=frame)
        b.keyframe_insert(data_path="rotation_quaternion", frame=frame)


def setup_scene():
    scene = bpy.context.scene
    # Bright plain background + file's own front lights (kept as-is).
    world = bpy.data.worlds["World"]
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    # Hide rig widgets / metarig / curves from the render.
    for ob in bpy.data.objects:
        if ob.name.startswith("WGT-") or ob.type == "CURVE":
            ob.hide_render = True
        if ob.type == "ARMATURE" and ob.name != "qhala_rig":
            ob.hide_render = True
    # Own head close-up camera: face looks toward -Y, head centre ~(0,0,1.52).
    cam_data = bpy.data.cameras.new("ProofCamData")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("ProofCam", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (0.0, -1.0, 1.56)
    target = Vector((0.0, 0.0, 1.52))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    # Cycles proof floor.
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    return scene


def world_verts(ob):
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(deps)
    return [eo.matrix_world @ v.co for v in eo.data.vertices]


def measure(scene, rig, timeline_frames, ref_verts):
    """Measured mesh movement per still frame, vs neutral timeline frame 7."""
    head = bpy.data.objects["qhala_head"]
    tongue = bpy.data.objects["qhala_tongue"]
    out = {}
    for tf in timeline_frames:
        scene.frame_set(tf + 1)
        hw = world_verts(head)
        tw = world_verts(tongue)
        rh, rt = ref_verts
        def mean_delta(cur, ref, idx):
            d = Vector((0, 0, 0))
            for i in idx:
                d += cur[i] - ref[i]
            return [round(c / len(idx), 5) for c in d] if idx else None
        def mean_pos(cur, idx):
            d = Vector((0, 0, 0))
            for i in idx:
                d += cur[i]
            return d / len(idx) if idx else None
        idx_lower = [i for i, v in enumerate(rh)
                     if abs(v.x) < 0.05 and -0.15 < v.y < -0.10 and 1.58 < v.z < 1.63]
        idx_corner_l = [i for i, v in enumerate(rh)
                        if 0.04 < v.x < 0.075 and -0.09 < v.y < -0.04 and 1.61 < v.z < 1.65]
        idx_corner_r = [i for i, v in enumerate(rh)
                        if -0.075 < v.x < -0.04 and -0.09 < v.y < -0.04 and 1.61 < v.z < 1.65]
        idx_brow = [i for i, v in enumerate(rh)
                    if 0.0 < v.x < 0.09 and -0.13 < v.y < -0.05 and 1.69 < v.z < 1.72]
        idx_tip = [i for i, v in enumerate(rt) if v.y < -0.08]
        brow_d = [hw[i] - rh[i] for i in idx_brow]
        brow_max = max((d.length for d in brow_d), default=0.0)
        cl = mean_pos(hw, idx_corner_l)
        cr = mean_pos(hw, idx_corner_r)
        out[str(tf)] = {
            "lowerlip_mean_delta_m": mean_delta(hw, rh, idx_lower),
            "browL_mean_delta_m": mean_delta(hw, rh, idx_brow),
            "browL_max_delta_m": round(brow_max, 5),
            "tongue_tip_mean_delta_m": mean_delta(tw, rt, idx_tip),
            "mouth_corner_width_m": round((cl - cr).x, 5) if cl is not None else None,
            "n_lowerlip": len(idx_lower), "n_brow": len(idx_brow),
            "n_tip": len(idx_tip),
        }
        print(f"MEASURE frame {tf}: {out[str(tf)]}")
    return out


def do_drive():
    with open(TIMELINE) as f:
        tl = json.load(f)
    frames = tl["frames"]
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
    rig = bpy.data.objects["qhala_rig"]
    assert rig.animation_data is None or rig.animation_data.action is None, \
        "rig already has an action; refusing to overwrite"
    scene = setup_scene()
    scene.frame_start = 1
    scene.frame_end = 90
    for fr in frames:
        scene.frame_set(fr["frame"] + 1)
        apply_frame(rig, fr["values"])
        keyframe_driven(rig, fr["frame"] + 1)
    # Measurements vs neutral (timeline frame 7, all values 0).
    scene.frame_set(8)
    ref = (world_verts(bpy.data.objects["qhala_head"]),
           world_verts(bpy.data.objects["qhala_tongue"]))
    stills = [7, 22, 37, 52, 69]
    meas = measure(scene, rig, stills, ref)
    with open(os.path.join(PROOF_DIR, "measurements.json"), "w") as f:
        json.dump({"still_timeline_frames": stills, "per_frame": meas,
                   "neutral_reference": 7,
                   "units": "metres in file space; character height ~1.78"},
                  f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=PROOF_BLEND)
    print("DRIVE_DONE saved", PROOF_BLEND)


def render_prep():
    """Render-only memory reductions (never saved back to the proof blend).
    The camera frames the head only, so the body and claws -- which carry
    five more packed 4K textures -- are hidden from the render. The head,
    tongue, eyes, lashes and brows keep full textures and modifiers, and
    the driven pose is untouched. Threads fixed to 2 to share the VM with
    sibling jobs. Reported honestly in PROOF-REPORT.md."""
    for name in ("qhala_body", "qhala_feet_claws", "qhala_hand_claws"):
        ob = bpy.data.objects.get(name)
        if ob:
            ob.hide_render = True
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    # Tighter head framing than the saved -1.0 m camera: verified on a
    # 180px test render, -0.85 m puts the whole head in frame with the
    # face large enough to read at 720px. Horn tips sit near the top edge.
    cam = scene.camera
    if cam is not None:
        cam.location = (0.0, -0.85, 1.56)
        cam.rotation_euler = (Vector((0.0, 0.0, 1.52)) - cam.location
                              ).to_track_quat("-Z", "Y").to_euler()
    # 32 samples + OpenImageDenoise (set in setup_scene): the 64-sample
    # setting is kept in the saved blend, but 32 + denoising is the
    # render pass used here -- the VM is shared and heavily loaded, and
    # 64 samples would roughly double an already long CPU render.
    scene.cycles.samples = 32
    # Built-in Cycles texture cap, render-only: the head's six packed 4K
    # textures blow up the shared VM's RAM during Cycles sync (the VM is
    # also running a large sibling video batch; load average ~59 on 4
    # cores). 1024 keeps the face fully textured, just softer. The pose,
    # deformation and saved proof blend are untouched.
    scene.cycles.texture_limit_render = "1024"
    print("RENDER_PREP texture_limit_render =", scene.cycles.texture_limit_render)


def do_still(tf):
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    scene.frame_set(tf + 1)
    scene.render.filepath = os.path.join(PROOF_DIR, f"still_{tf:02d}.png")
    bpy.ops.render.render(write_still=True)
    print("STILL_DONE", scene.render.filepath)


def do_stills():
    """All five stills in one Blender process (one job, five renders)."""
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    for tf in (7, 22, 37, 52, 69):
        scene.frame_set(tf + 1)
        scene.render.filepath = os.path.join(PROOF_DIR, f"still_{tf:02d}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL_DONE", tf, scene.render.filepath, flush=True)


def do_combo():
    """EXTRA still, NOT a timeline frame (labelled as such everywhere):
    tongueOut 1.0 + jawOpen 0.35 together. The timeline's tongue segment
    runs with a closed mouth, so the extending tongue has no opening to
    exit through and only presses at the lip line (see still_69). This
    combined pose uses the exact same tongue drive, plus a parted jaw,
    so the extended tongue can actually be seen. No shape, direction or
    curl is invented; the pose is not saved back to the blend."""
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    scene.frame_set(1)
    rig = bpy.data.objects["qhala_rig"]
    reset_pose(rig)
    rig.pose.bones["jaw"].rotation_quaternion = Quaternion((1, 0, 0), 0.65 * 0.35)
    for name in TONGUE:
        rig.pose.bones[name].location = (0, 0.004 * 1.0, 0)
    # Keyframe the pose: an unkeyframed pose is overwritten by the action
    # when the render evaluates the frame (the first combo attempt came
    # out looking neutral for exactly this reason -- caught by eye).
    # Memory only; the blend is never saved from this mode.
    for name in ["jaw"] + TONGUE:
        b = rig.pose.bones[name]
        b.keyframe_insert(data_path="location", frame=1)
        b.keyframe_insert(data_path="rotation_quaternion", frame=1)
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(PROOF_DIR, "still_combo_tongue_jaw.png")
    bpy.ops.render.render(write_still=True)
    print("COMBO_DONE", scene.render.filepath, flush=True)


def do_seq(start, step, end):
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    # Clip-only lighter settings (stills keep 32 samples / full bounces):
    # the first 30-frame attempt at 32 samples ran ~5-8 min/frame under
    # the shared VM's load and was restarted with these settings.
    # Motion readability does not need stills-grade sampling, and the
    # denoiser stays ON. Documented in PROOF-REPORT.md.
    scene.cycles.samples = 16
    # 4 render threads for the clip (stills used 2): thread count does
    # not change the image, it only buys a bigger CPU share on this
    # heavily loaded shared VM. f00/f03 from the 2-thread run are reused
    # via the skip-existing logic below (same samples, same bounces).
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    outdir = os.path.join(PROOF_DIR, "seq")
    os.makedirs(outdir, exist_ok=True)
    rendered = []
    for tf in range(start, end + 1, step):
        outpath = os.path.join(outdir, f"f{tf:02d}.png")
        if os.path.exists(outpath) and os.path.getsize(outpath) > 0:
            print("SEQ_FRAME_SKIP_EXISTS", tf, flush=True)
            rendered.append(tf)
            continue
        scene.frame_set(tf + 1)
        scene.render.filepath = outpath
        bpy.ops.render.render(write_still=True)
        rendered.append(tf)
        print("SEQ_FRAME_DONE", tf, flush=True)
    print("SEQ_DONE", rendered)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        print("usage: drive | still <tf> | seq <start> <step> <end>")
        return
    if argv[0] == "drive":
        do_drive()
    elif argv[0] == "stills":
        do_stills()
    elif argv[0] == "combo":
        do_combo()
    elif argv[0] == "still":
        do_still(int(argv[1]))
    elif argv[0] == "seq":
        do_seq(int(argv[1]), int(argv[2]), int(argv[3]))
    else:
        print("unknown mode", argv[0])


main()
