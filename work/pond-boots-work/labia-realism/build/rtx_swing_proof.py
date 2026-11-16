#!/usr/bin/env python3
"""Prove Wiggle 2 RTX actually simulates on Blender 5.2.0 headless.
Prior evidence (blender-top3-work/wiggle_swing_result.json): the OLD
Wiggle 2 Ultimate (v3.2.0, Blender 4.0-targeted) set values fine but the tip
NEVER moved (max diff 0.0 m) — values are not proof of a sim. This test
measures MOTION, three ways:
  A. live scrub: scene.frame_set() 1..60 with the sim on vs off.
  B. bake operator: bpy.ops.wiggle.bake() over 1..60, read baked tip keys.
  C. render eval: one tiny Workbench render, tip pos before/after.
Chain: 2 bones x 0.05 m (labium scale), root swung 40 deg about X f1->f20.
Wiggle values = the fat-pad starting tune (root stiff 300 damp 8 mass 0.3;
tip stiff 150 damp 6 mass 0.2; gravity 1). PASS bar: tip deviates from the
rigid path by > 1 mm after the root stops (f21..60) in A or B.
Writes rtx_swing_proof.json next to this script. No model files touched.
"""
import bpy, json, math, os, traceback
from mathutils import Vector

W = "/home/hatch/workspace/pond-boots-work/labia-realism/build"
OUT = os.path.join(W, "rtx_swing_proof.json")
BLENDER_ZIP = "/tmp/w2rtx.zip"
log = []
result = {"addon": "wiggle_2-rtx 2.4.0", "blender": bpy.app.version_string}


def tip(arm):
    pb = arm.pose.bones["wig_tip"]
    return Vector(arm.matrix_world @ pb.tail)


def build_chain():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.ops.object.armature_add(enter_editmode=True)
    arm = bpy.context.object
    arm.name = "ProofChain"
    eb = arm.data.edit_bones
    eb[0].name = "wig_root"
    eb[0].head = (0, 0, 0)
    eb[0].tail = (0, 0, 0.05)
    tip_b = eb.new("wig_tip")
    tip_b.head = (0, 0, 0.05)
    tip_b.tail = (0, 0, 0.10)
    tip_b.parent = eb["wig_root"]
    tip_b.use_connect = True
    bpy.ops.object.mode_set(mode="POSE")
    return arm


def set_wiggle(arm, on):
    sc = bpy.context.scene
    sc.wiggle_enable = on
    arm.wiggle_enable = on
    for pb in arm.pose.bones:
        try:
            pb.wiggle_enable = on
        except Exception:
            pass
        pb.wiggle_tail = True
        pb.wiggle_head = False
    r, t = arm.pose.bones["wig_root"], arm.pose.bones["wig_tip"]
    r.wiggle_stiff, r.wiggle_damp, r.wiggle_mass = 300.0, 8.0, 0.3
    t.wiggle_stiff, t.wiggle_damp, t.wiggle_mass = 150.0, 6.0, 0.2
    for pb in (r, t):
        pb.wiggle_gravity = 1.0
        pb.wiggle_stretch = 0.0
    sc.wiggle.preroll = 10


def animate_root(arm):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, 60, 30
    root = arm.pose.bones["wig_root"]
    root.rotation_mode = "XYZ"
    for fr, ang in ((1, 0.0), (20, math.radians(40))):
        sc.frame_set(fr)
        root.rotation_euler.x = ang
        root.keyframe_insert(data_path="rotation_euler", frame=fr)


# --- install + enable RTX ---
try:
    bpy.ops.extensions.package_install_files(filepath=BLENDER_ZIP, repo="user_default")
    log.append("rtx zip install: ok (or already installed)")
except Exception as e:
    log.append("rtx zip install note: %s %s" % (type(e).__name__, e))
try:
    enabled = False
    enabled_mod = None
    for mod in ("bl_ext.user_default.wiggle_2", "wiggle_2"):
        try:
            bpy.ops.preferences.addon_enable(module=mod)
            if mod in bpy.context.preferences.addons:
                enabled, enabled_mod = True, mod
                break
        except Exception:
            continue
    log.append("rtx enable: %s (%s)" % (enabled, enabled_mod))
    result["addon_enabled"] = enabled
    result["addon_module"] = enabled_mod
    try:
        import bl_ext.user_default.wiggle_2 as _w
        result["addon_file"] = _w.__file__
        log.append("rtx file: %s" % _w.__file__)
    except Exception:
        pass
except Exception:
    log.append("rtx enable FAILED")
    traceback.print_exc()
    result["addon_enabled"] = False

arm = build_chain()
animate_root(arm)

# --- Test A0: rigid control (sim off) ---
set_wiggle(arm, False)
sc = bpy.context.scene
rigid = {}
for fr in range(1, 61):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    rigid[fr] = [round(v, 5) for v in tip(arm)]

# --- Test A: live scrub (sim on) ---
set_wiggle(arm, True)
live = {}
for fr in range(1, 61):
    sc.frame_set(fr)
    bpy.context.view_layer.update()
    live[fr] = [round(v, 5) for v in tip(arm)]

def maxdiff(a, b, lo=21, hi=60):
    return max(math.sqrt(sum((x - y) ** 2 for x, y in zip(a[f], b[f])))
               for f in range(lo, hi + 1))

d_live = maxdiff(live, rigid)
result["live_scrub"] = {
    "max_tip_diff_after_stop_m": round(d_live, 5),
    "max_tip_diff_after_stop_mm": round(d_live * 1000, 3),
    "tip_f20": live[20], "tip_f30": live[30], "tip_f45": live[45],
    "tip_f60": live[60], "rigid_f60": rigid[60],
    "swings": d_live > 0.001}
print("LIVE_SCRUB maxdiff_mm=%.3f swings=%s" % (d_live * 1000, result["live_scrub"]["swings"]))

# --- Test B: bake operator ---
try:
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.context.view_layer.objects.active = arm
    sc.frame_start, sc.frame_end = 1, 60
    sc.wiggle.preroll = 10
    res = bpy.ops.wiggle.bake()
    log.append("bake op returned: %s" % (res,))
    baked_action = arm.animation_data.action if arm.animation_data else None
    result["bake"] = {"op_result": list(res),
                      "baked_action": baked_action.name if baked_action else None}
    # read baked tip keys: evaluate tip bone tail from the baked action
    # (bake writes loc/rot/scale keys per bone; evaluate via frame_set)
    baked = {}
    if baked_action:
        for fr in range(1, 61):
            sc.frame_set(fr)
            bpy.context.view_layer.update()
            baked[fr] = [round(v, 5) for v in tip(arm)]
        d_bake = maxdiff(baked, rigid)
        result["bake"].update({
            "max_tip_diff_after_stop_mm": round(d_bake * 1000, 3),
            "tip_f30": baked[30], "tip_f60": baked[60],
            "swings": d_bake > 0.001})
        print("BAKE maxdiff_mm=%.3f swings=%s" % (d_bake * 1000, result["bake"]["swings"]))
    else:
        result["bake"]["swings"] = False
except Exception:
    log.append("bake FAILED")
    traceback.print_exc()
    result["bake"] = {"swings": False, "error": "exception, see log"}

# --- Test C: render eval (one tiny workbench frame) ---
try:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = 16, 16
    sc.frame_set(40)
    bpy.context.view_layer.update()
    before = [round(v, 5) for v in tip(arm)]
    bpy.ops.render.render(write_still=False)
    after = [round(v, 5) for v in tip(arm)]
    result["render_eval"] = {"tip_before_render_f40": before,
                             "tip_after_render_f40": after,
                             "moved_mm": round(math.sqrt(sum((x - y) ** 2 for x, y in zip(before, after))) * 1000, 3)}
    print("RENDER_EVAL moved_mm=%.3f" % result["render_eval"]["moved_mm"])
except Exception:
    log.append("render eval FAILED")
    traceback.print_exc()
    result["render_eval"] = {"error": "exception, see log"}

result["log"] = log
result["verdict"] = ("SWINGS" if (result["live_scrub"]["swings"] or
                                  result.get("bake", {}).get("swings"))
                     else "NO_SWING_DETECTED")
with open(OUT, "w") as f:
    json.dump(result, f, indent=2)
print("RTX_PROOF_VERDICT", result["verdict"])
print("PROOF_DONE", OUT)
