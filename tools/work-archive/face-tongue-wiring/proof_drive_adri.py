"""Adri face proof — drive Adri's REAL original-blend morphs.

Source (read-only, NEVER saved back):
  ~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend
  object "Adri Mesh" (verify in inspect mode), armature "Adri Rig".
Output (this job only, private, nothing pushed):
  ~/workspace/face-tongue-wiring/proof-adri/adri_face_proof.blend
  ~/workspace/face-tongue-wiring/proof-adri/measurements.json
  stills + seq frames + adri_face_proof_clip.mp4 (ffmpeg, outside Blender).

Modes:
  probe   — shape-key displacement stats per driven key (no render, no save).
            Tests div2 keys at 0.5 / 1.0 / 2.0 to settle the amplitude scale.
  drive   — build the proof blend: keyframed morph timeline, camera, lights,
            bright plain world, Cycles denoising ON. Saves proof blend only.
  still <frame> | stills | seq <start> <step> <end> — renders from proof blend.

Timeline (scene frames, 24 fps, 132 frames = 5.5 s):
   1-14  neutral + TRACKED blink A (v143 frames 141-150 -> proof 6-15)
  15-29  jaw open, ramp 15-20 to 0.95, hold 21-29
  30-44  pucker, ramp 30-35 to 0.90, hold 36-44
  45-59  brow raise, ramp 45-50 to 0.85, hold 51-59
  60-74  smile, ramp 60-65 to 0.90, hold 66-74
  75-89  tongueOut 1.8 + jawOpen 0.50 (Qhala lesson: tongue needs a parted
         jaw to read on camera; closed-mouth tongue only presses the lip.
         Adri calibration on top of that, measured in probes: TongueOut
         at 1.0 only brings the tip TO the lip line (tip mean y -0.090
         vs lip front ~-0.092), so 1.8 is used to get a visible
         protrusion past the lips — see PROOF-REPORT.md. Jaw 0.50 gives
         a taller opening for the tongue to show through.)
  90-104 eye-look: look left hold 90-96, look right hold 98-104
 105-119 neutral + TRACKED blink B (v143 frames 330-343 -> proof 106-119)
 120-132 neutral hold
No authored blinks anywhere: the two tracked events are the only blinks.
Blink keys are driven per-side from the tracked L/R channels (not averaged).

Amplitude rule (SETTLED by probe 2, drivers removed in-memory first):
  _div2 keys are half-strength morphs: value sticks at 0.5/1.0/2.0 and
  displacement scales linearly (jaw 2.13/4.27/8.53 mm max), so div2 keys
  are driven at 2.0 * arkit_value (cap 2.0). Non-div2 keys at arkit value.
Jaw ALSO drives the lowerJaw bone (probe 3, eulerX + opens; morph alone
is only ~8 mm, bone + morph together is the real open mouth). Eye-look
drives the eye bones (probe 3), not the <1.8 mm look morphs.
facs_bs_TongueOut has no _div2 suffix: driven at arkit_value directly.

Daz driver rule (proof copy only): the original's shape keys carry drivers
that override keyframes, so drivers for the driven keys are removed in the
proof copy (never in the source). Same as the prior 143 job.
"""
import bpy
import json
import math
import os
import sys
from mathutils import Vector

PROOF_DIR = "/home/hatch/workspace/face-tongue-wiring/proof-adri"
SRC_BLEND = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
PROOF_BLEND = os.path.join(PROOF_DIR, "adri_face_proof.blend")
MESH_NAME = "Adri Mesh"
RIG_NAME = "Adri Rig"

# --- probe result goes here before drive (see probe output) ---
DIV2_SCALE = 2.0      # 2.0 if probe shows value 2.0 sticks & doubles displacement
DIV2_CAP = 2.0        # cap when DIV2_SCALE == 2.0; use 1.0 with min(1,2v) rule

KEYS = {
    "jawOpen": ["facs_cbs_JawOpen_div2"],
    "mouthPucker": ["facs_bs_MouthPucker_div2"],
    "browInnerUp": ["facs_bs_BrowInnerUpLeft_div2", "facs_bs_BrowInnerUpRight_div2"],
    "browOuterUpLeft": ["facs_BrowOuterUpLeft"],
    "browOuterUpRight": ["facs_BrowOuterUpRight"],
    "mouthSmileLeft": ["facs_bs_MouthSmileLeft_div2"],
    "mouthSmileRight": ["facs_bs_MouthSmileRight_div2"],
    "tongueOut": ["facs_bs_TongueOut"],
    "eyeBlinkLeft": ["facs_cbs_EyeBlinkLeft_div2"],
    "eyeBlinkRight": ["facs_cbs_EyeBlinkRight_div2"],
    # Eye-look morphs exist but move the iris <1.8 mm at value 1.0
    # (probe 1); the eye BONES move it ~5.7 mm at 0.3 rad (probe 2/3)
    # and are the readable route, so look is driven by bone below and
    # these morph keys are deliberately NOT keyframed (no double move).
    # Kept here for reference only:
    # "eyeLookOutLeft": ["facs_bs_EyeLookOutLeft_div2"],
    # "eyeLookInRight": ["facs_bs_EyeLookInRight_div2"],
    # "eyeLookInLeft": ["facs_bs_EyeLookInLeft_div2"],
    # "eyeLookOutRight": ["facs_bs_EyeLookOutRight_div2"],
}
ALL_KEYS = sorted({k for v in KEYS.values() for k in v})


def div2(v):
    return min(DIV2_CAP, DIV2_SCALE * v)


def key_value(keyname, ark):
    if keyname.endswith("_div2"):
        return div2(ark)
    return ark


def ramp_hold(frames_out, start, ramp_end, hold_end, peak):
    """Fill frames_out[start..hold_end] with 0->peak ramp then hold."""
    for f in range(start, ramp_end + 1):
        t = (f - start + 1) / (ramp_end - start + 1)
        frames_out[f] = peak * t
    for f in range(ramp_end + 1, hold_end + 1):
        frames_out[f] = peak


# Tracked blink values, copied verbatim from v143_face_blendshapes.csv.
# Blink A: csv rows 141-150 (fast close, peak 0.80 L @143, eye_open dip @145).
BLINK_A_L = [0.25, 0.59, 0.80, 0.77, 0.77, 0.74, 0.65, 0.57, 0.49, 0.49]
BLINK_A_R = [0.08, 0.22, 0.41, 0.44, 0.48, 0.41, 0.36, 0.38, 0.37, 0.39]
# Blink B: csv rows 330-343 (slower close, peak 0.75 L @338-339).
BLINK_B_L = [0.24, 0.32, 0.55, 0.65, 0.67, 0.71, 0.70, 0.72, 0.75, 0.75, 0.73, 0.66, 0.57, 0.49]
BLINK_B_R = [0.08, 0.11, 0.11, 0.19, 0.27, 0.29, 0.31, 0.34, 0.31, 0.29, 0.26, 0.20, 0.11, 0.11]


def build_timeline():
    """Return dict frame -> {channel: arkit_value} for scene frames 1..132."""
    tl = {}
    for f in range(1, 133):
        tl[f] = {}
    jaw = {}; ramp_hold(jaw, 15, 20, 29, 0.95)
    jaw_t = {}; ramp_hold(jaw_t, 75, 80, 89, 0.50)
    for f, v in jaw.items():
        tl[f]["jawOpen"] = v
    for f, v in jaw_t.items():
        tl[f]["jawOpen"] = v
    puck = {}; ramp_hold(puck, 30, 35, 44, 0.90)
    for f, v in puck.items():
        tl[f]["mouthPucker"] = v
    brow = {}; ramp_hold(brow, 45, 50, 59, 0.85)
    for f, v in brow.items():
        tl[f]["browInnerUp"] = v
        tl[f]["browOuterUpLeft"] = v
        tl[f]["browOuterUpRight"] = v
    smile = {}; ramp_hold(smile, 60, 65, 74, 0.90)
    for f, v in smile.items():
        tl[f]["mouthSmileLeft"] = v
        tl[f]["mouthSmileRight"] = v
    tong = {}; ramp_hold(tong, 75, 80, 89, 1.8)
    for f, v in tong.items():
        tl[f]["tongueOut"] = v
    look_l = {}; ramp_hold(look_l, 90, 92, 96, 0.5)
    for f, v in look_l.items():
        tl[f]["eyeLookOutLeft"] = v
        tl[f]["eyeLookInRight"] = v
    look_r = {}; ramp_hold(look_r, 98, 100, 104, 0.5)
    for f, v in look_r.items():
        tl[f]["eyeLookInLeft"] = v
        tl[f]["eyeLookOutRight"] = v
    for i, (lv, rv) in enumerate(zip(BLINK_A_L, BLINK_A_R)):
        tl[6 + i]["eyeBlinkLeft"] = lv
        tl[6 + i]["eyeBlinkRight"] = rv
    for i, (lv, rv) in enumerate(zip(BLINK_B_L, BLINK_B_R)):
        tl[106 + i]["eyeBlinkLeft"] = lv
        tl[106 + i]["eyeBlinkRight"] = rv
    return tl


def shape_key_disp(ob, keyname):
    """Per-vertex displacement of one shape key vs Basis (rest pose)."""
    sk = ob.data.shape_keys
    basis = sk.key_blocks["Basis"]
    kb = sk.key_blocks[keyname]
    out = []
    for i, v in enumerate(ob.data.vertices):
        d = kb.data[i].co - basis.data[i].co
        out.append(d)
    return out


def disp_stats(disp):
    mags = sorted((d.length for d in disp), reverse=True)
    nz = [m for m in mags if m > 1e-6]
    mean_top = sum(mags[:100]) / min(100, len(mags)) if mags else 0.0
    return {"max": round(mags[0], 5) if mags else 0.0,
            "mean_top100": round(mean_top, 5),
            "n_nonzero": len(nz)}


def do_probe():
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
    ob = bpy.data.objects[MESH_NAME]
    sk = ob.data.shape_keys
    keys = {k.name: k for k in sk.key_blocks}
    print("PROBE mesh:", MESH_NAME, "verts:", len(ob.data.vertices),
          "keys:", len(sk.key_blocks))
    for kn in ALL_KEYS:
        if kn not in keys:
            print(f"PROBE MISSING {kn}")
            continue
        k = keys[kn]
        print(f"PROBE KEY {kn} slider=({k.slider_min},{k.slider_max}) "
              f"drivers={'yes' if sk.animation_data and any(d.data_path == f'key_blocks[\"{kn}\"].value' for d in sk.animation_data.drivers) else 'no'}")
        d = shape_key_disp(ob, kn)
        st = disp_stats(d)
        print(f"  shape-data displacement (value-independent): {st}")
        # Where does it move? mean displaced-vert position (face region check).
        moved = [ob.data.vertices[i].co for i, v in enumerate(d) if v.length > 0.01]
        if moved:
            mx = sum(v.x for v in moved) / len(moved)
            my = sum(v.y for v in moved) / len(moved)
            mz = sum(v.z for v in moved) / len(moved)
            print(f"  moved-vert mean pos (rest): ({mx:.3f},{my:.3f},{mz:.3f}) n={len(moved)}")
    # Does a key value above 1.0 stick + scale on the evaluated mesh?
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    for kn, testvals in (("facs_cbs_JawOpen_div2", (0.5, 1.0, 2.0)),
                         ("facs_cbs_EyeBlinkLeft_div2", (0.5, 1.0, 2.0))):
        if kn not in keys:
            continue
        for tv in testvals:
            for k2 in keys.values():
                k2.value = 0.0
            keys[kn].value = tv
            bpy.context.view_layer.update()
            eo = ob.evaluated_get(deps)
            # Re-evaluate depsgraph properly per value:
            deps = bpy.context.evaluated_depsgraph_get()
            eo = ob.evaluated_get(deps)
            mw = eo.matrix_world
            base = None
            # Compare against rest evaluated positions captured at 0.0:
            keys[kn].value = 0.0
            bpy.context.view_layer.update()
            deps0 = bpy.context.evaluated_depsgraph_get()
            eo0 = ob.evaluated_get(deps0)
            rest = [mw @ v.co for v in eo0.data.vertices]
            keys[kn].value = tv
            bpy.context.view_layer.update()
            deps = bpy.context.evaluated_depsgraph_get()
            eo = ob.evaluated_get(deps)
            cur = [eo.matrix_world @ v.co for v in eo.data.vertices]
            deltas = [(c - r).length for c, r in zip(cur, rest)]
            deltas_sorted = sorted(deltas, reverse=True)
            print(f"PROBE EVAL {kn} value={tv} -> stored={keys[kn].value} "
                  f"max_delta={deltas_sorted[0]:.5f} mean_top100="
                  f"{sum(deltas_sorted[:100]) / 100:.5f}")
    print("PROBE_DONE (no save)")


def setup_scene(ob, rig):
    scene = bpy.context.scene
    # Inspect proved the file's world is "World.001", not "World" —
    # use the scene's own world, never a hardcoded name. Its node tree
    # feeds the Background colour from an HDRI chain (Environment
    # Texture -> Hue/Sat -> RGB Curves), so merely setting the colour
    # socket does NOTHING (the tiny test render came out black for
    # exactly this reason). Rebuild the tree as plain white Background
    # -> World Output, so the proof background is bright and plain.
    world = scene.world or (bpy.data.worlds[0] if bpy.data.worlds else None)
    world.use_nodes = True
    nt = world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    # Head centre from the head bone; face-front from pucker displacement
    # (lips sit on the front of the face) so the camera never frames the
    # back of the head on a first guess.
    head_pos = None
    if rig is not None and "head" in rig.pose.bones:
        head_pos = rig.matrix_world @ rig.pose.bones["head"].head
    if head_pos is None:
        mw = ob.matrix_world
        vs = [mw @ Vector(c) for c in ob.bound_box]
        head_pos = Vector((sum(v.x for v in vs) / len(vs),
                           sum(v.y for v in vs) / len(vs),
                           max(v.z for v in vs) - 0.08))
    d = shape_key_disp(ob, "facs_bs_MouthPucker_div2")
    moved = [ob.data.vertices[i].co for i, v in enumerate(d) if v.length > 0.01]
    lip_mean = Vector((sum(v.x for v in moved) / len(moved),
                       sum(v.y for v in moved) / len(moved),
                       sum(v.z for v in moved) / len(moved)))
    lip_world = ob.matrix_world @ lip_mean
    front = lip_world - head_pos
    front.z = 0.0
    if front.length < 1e-6:
        front = Vector((0, -1, 0))
    front.normalize()
    print("SETUP head_pos:", tuple(round(c, 4) for c in head_pos),
          "front:", tuple(round(c, 3) for c in front))
    cam_data = bpy.data.cameras.new("ProofCamData")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("ProofCam", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (head_pos + Vector((0, 0, 0.025))) + front * 0.65
    # Hide rig widget meshes and gizmo meshes from the render (they are
    # visible mesh objects in this file; armatures themselves do not
    # render). Hair, clothing and the body stay as-is, textured.
    for ob in bpy.data.objects:
        if ob.name.startswith("WGT-") or ob.name.startswith("GZM_"):
            ob.hide_render = True
    # Face centre sits ~25 mm above the head-bone origin (eyes 1.684,
    # lips 1.609); aim there — the 0.85 m test framing left the head at
    # ~40% of frame height, too loose for a face proof.
    face_centre = head_pos + Vector((0, 0, 0.025))
    cam.rotation_euler = (face_centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    # Added sun (file lights kept as-is) + bright plain world.
    sun = bpy.data.lights.new("ProofSun", "SUN")
    sun.energy = 3.0
    so = bpy.data.objects.new("ProofSun", sun)
    scene.collection.objects.link(so)
    so.rotation_euler = (0.6, 0.2, 0.5)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.resolution_x = 720
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 132
    return scene, head_pos


def do_drive():
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
    ob = bpy.data.objects[MESH_NAME]
    rig = bpy.data.objects.get(RIG_NAME)
    sk = ob.data.shape_keys
    keys = {k.name: k for k in sk.key_blocks}
    missing = [k for k in ALL_KEYS if k not in keys]
    print("DRIVE missing keys:", missing)
    # Rig action: the source must not carry a stray pose animation into
    # the proof. Report it, then clear it in THIS proof copy only, so
    # the proof pose is exactly the keyframes written below.
    old_action = None
    if rig is not None and rig.animation_data is not None:
        old_action = rig.animation_data.action.name if rig.animation_data.action else None
    print("DRIVE rig pre-existing action:", old_action)
    if rig is not None and rig.animation_data is not None:
        rig.animation_data.action = None
    # Reset every pose bone to rest in the proof copy.
    if rig is not None:
        for b in rig.pose.bones:
            b.location = (0, 0, 0)
            b.rotation_quaternion = (1, 0, 0, 0)
            b.rotation_euler = (0, 0, 0)
            b.scale = (1, 1, 1)
    # Remove drivers for driven keys in THIS proof copy only.
    if sk.animation_data and sk.animation_data.drivers:
        targets = {f'key_blocks["{n}"].value' for n in ALL_KEYS if n in keys}
        for dr in list(sk.animation_data.drivers):
            if dr.data_path in targets:
                sk.animation_data.drivers.remove(dr)
        print("DRIVE drivers removed for driven keys")
    scene, head_pos = setup_scene(ob, rig)
    tl = build_timeline()
    driven = [k for k in ALL_KEYS if k in keys]
    for f in range(1, 133):
        scene.frame_set(f)
        for k in driven:
            keys[k].value = 0.0
        for ch, ark in tl[f].items():
            for kn in KEYS.get(ch, []):  # look channels are bone-only, no morph keys
                if kn in keys:
                    keys[kn].value = key_value(kn, ark)
        for kn in driven:
            keys[kn].keyframe_insert("value", frame=f)
        # Bone drives (probe 3): jaw bone eulerX + opens (0.35 rad ->
        # chin mean -20 mm, morph adds ~8 mm at peak); eye bones eulerZ
        # +0.3 -> gaze toward +X (character's left, probe 3). Keyframed
        # every frame so the proof pose is fully determined.
        if rig is not None:
            jaw_v = tl[f].get("jawOpen", 0.0)
            rig.pose.bones["lowerJaw"].rotation_euler = (0.35 * jaw_v, 0, 0)
            rig.pose.bones["lowerJaw"].keyframe_insert("rotation_euler", frame=f)
            look_l = max(tl[f].get("eyeLookOutLeft", 0.0),
                         tl[f].get("eyeLookInRight", 0.0))
            look_r = max(tl[f].get("eyeLookInLeft", 0.0),
                         tl[f].get("eyeLookOutRight", 0.0))
            rz = 0.5 * (look_l - look_r)
            for bn in ("eye.L", "eye.R"):
                rig.pose.bones[bn].rotation_euler = (0, 0, rz)
                rig.pose.bones[bn].keyframe_insert("rotation_euler", frame=f)
    # Measurements: evaluated-mesh deltas vs neutral frame 3, per still.
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(deps)
    scene.frame_set(3)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eo = ob.evaluated_get(deps)
    ref = [eo.matrix_world @ v.co for v in eo.data.vertices]
    still_frames = {"neutral": 3, "jaw": 25, "pucker": 40, "brow": 52,
                    "smile": 67, "tongue_jaw": 82, "look_left": 94,
                    "blink_closed": 114}
    meas = {}
    for name, f in still_frames.items():
        scene.frame_set(f)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        eo = ob.evaluated_get(deps)
        cur = [eo.matrix_world @ v.co for v in eo.data.vertices]
        deltas = [(c - r) for c, r in zip(cur, ref)]
        mags = sorted((d.length for d in deltas), reverse=True)
        moved = [i for i, d in enumerate(deltas) if d.length > 0.005]
        mean_d = Vector((0, 0, 0))
        for i in moved:
            mean_d += deltas[i]
        if moved:
            mean_d /= len(moved)
        meas[name] = {"frame": f, "n_moved_gt5mm": len(moved),
                      "max_delta_m": round(mags[0], 5) if mags else 0.0,
                      "mean_delta_moved": [round(c, 5) for c in mean_d]}
        print(f"MEASURE {name} frame {f}: {meas[name]}")
    with open(os.path.join(PROOF_DIR, "measurements.json"), "w") as fh:
        json.dump({"still_frames": still_frames, "per_state": meas,
                   "missing_keys": missing, "div2_scale": DIV2_SCALE,
                   "div2_cap": DIV2_CAP, "head_pos": [round(c, 4) for c in head_pos],
                   "rig_pre_existing_action": old_action,
                   "jaw_bone": "lowerJaw eulerX 0.35*arkit (probe 3: +0.35 rad -> chin mean -20.2 mm Z)",
                   "eye_look_bone": "eye.L/eye.R eulerZ 0.5*(lookL-lookR) (probe 3: +0.3 rad -> gaze +X/left)"},
                  fh, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=PROOF_BLEND)
    print("DRIVE_DONE saved", PROOF_BLEND)


def render_prep():
    """Render-only memory reductions (never saved back to the proof blend):
    strip Subsurf modifiers, downscale packed images >1024, 2 threads.
    The pose and the saved proof blend are untouched.
    HEAD-ONLY render: clothing/accessory meshes are hidden from the
    render (they sit below the head close-up, but their SurfaceDeform
    modifiers bind to Adri Mesh and cost a full depsgraph re-eval plus
    texture sync — the failed first still attempt died before its first
    render tile with those modifiers evaluating). Hair and eyelashes
    stay: they frame the face."""
    for name in ("Bottom", "Bottom.001", "Bra", "Dress", "Top", "Pantie",
                 "Pastie", "Necklace", "Plane"):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            ob.hide_render = True
            # Their SurfaceDeform modifiers bind to Adri Mesh with a
            # mismatched vertex count (81700 -> 20525) and cost minutes
            # of depsgraph evaluation per render invocation even while
            # hidden; removing them render-only (never saved) is what
            # makes the render pass tractable at all.
            for m in list(ob.modifiers):
                if m.type == "SURFACE_DEFORM":
                    ob.modifiers.remove(m)
    for ob in bpy.data.objects:
        if ob.type == "MESH":
            for m in list(ob.modifiers):
                if m.type == "SUBSURF":
                    ob.modifiers.remove(m)
    for img in bpy.data.images:
        try:
            if img.size[0] > 1024 or img.size[1] > 1024:
                img.scale(min(1024, img.size[0]), min(1024, img.size[1]))
        except Exception:
            pass
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    # 4 threads (not 2): thread count does not change the image, and
    # the earlier 2-thread run starved under this VM's load (nice 10,
    # ~27% of one core over 17 min, first still unfinished). The
    # sibling jobs are untouched; this only sizes my own render.
    scene.render.threads = 4
    # Cost cuts for the render pass (image content unchanged in kind,
    # reported honestly in PROOF-REPORT.md): the saved blend keeps 32
    # samples / full bounces, but a 720px 32-sample full-bounce still
    # did not finish in 17 min on this shared VM (4 threads, ~10 CPU
    # min, still in its first frame). 16 samples + OpenImageDenoise +
    # the Qhala-clip bounce caps (6/3/3/2/4, no caustics) is the same
    # recipe the Qhala clip used, and keeps all 8 stills + the clip
    # finishable in this session.
    scene.cycles.samples = 16
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.cycles.texture_limit_render = "1024"
    print("RENDER_PREP done")


def do_still(f):
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    scene.frame_set(f)
    scene.render.filepath = os.path.join(PROOF_DIR, f"still_f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
    print("STILL_DONE", scene.render.filepath, flush=True)


def do_stills():
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    for name, f in (("neutral", 3), ("jaw", 25), ("pucker", 40), ("brow", 52),
                    ("smile", 67), ("tongue_jaw", 82), ("look_left", 94),
                    ("blink_closed", 114)):
        scene.frame_set(f)
        scene.render.filepath = os.path.join(PROOF_DIR, f"still_{name}.png")
        bpy.ops.render.render(write_still=True)
        print("STILL_DONE", name, f, scene.render.filepath, flush=True)


def do_seq(start, step, end):
    bpy.ops.wm.open_mainfile(filepath=PROOF_BLEND)
    scene = bpy.context.scene
    render_prep()
    scene.cycles.samples = 16
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    outdir = os.path.join(PROOF_DIR, "seq")
    os.makedirs(outdir, exist_ok=True)
    for f in range(start, end + 1, step):
        outpath = os.path.join(outdir, f"f{f:03d}.png")
        if os.path.exists(outpath) and os.path.getsize(outpath) > 0:
            print("SEQ_FRAME_SKIP_EXISTS", f, flush=True)
            continue
        scene.frame_set(f)
        scene.render.filepath = outpath
        bpy.ops.render.render(write_still=True)
        print("SEQ_FRAME_DONE", f, flush=True)
    print("SEQ_DONE")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not argv:
        print("usage: probe | drive | still <frame> | stills | seq <start> <step> <end>")
        return
    if argv[0] == "probe":
        do_probe()
    elif argv[0] == "drive":
        do_drive()
    elif argv[0] == "stills":
        do_stills()
    elif argv[0] == "still":
        do_still(int(argv[1]))
    elif argv[0] == "seq":
        do_seq(int(argv[1]), int(argv[2]), int(argv[3]))
    else:
        print("unknown mode", argv[0])


main()
