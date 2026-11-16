import bpy, json, math, os, traceback
from mathutils import Vector

W = "/home/hatch/workspace/blender-top3-work"
OUT = os.path.join(W, "wiggle_swing_result.json")
log = []

def tip_pos(arm):
    pb = arm.pose.bones["tail_05"]
    return Vector(arm.matrix_world @ pb.tail)

def run_case(wiggle_on):
    try:
        bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
    bpy.ops.object.armature_add(enter_editmode=True)
    arm = bpy.context.object; arm.name = "TestChain"
    eb = arm.data.edit_bones
    eb[0].name = "tail_01"; eb[0].head = (0,0,0); eb[0].tail = (0,0,0.3)
    for i in range(2,6):
        b = eb.new(f"tail_0{i}"); b.head = (0,0,0.3*(i-1)); b.tail = (0,0,0.3*i)
        b.parent = eb[f"tail_0{i-1}"]; b.use_connect = True
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    # recipe (same file as prior run); exec into its own namespace so its
    # helper chain_root_to_tip is visible to main()
    setup_ns = {}
    exec(open(os.path.join(W, "setup_jiggle_bones.py")).read(), setup_ns)
    vals = {}
    try:
        setup_ns['main']()
        for pb in arm.pose.bones:
            vals[pb.name] = {"stiff": round(pb.wiggle_stiff,1), "damp": round(pb.wiggle_damp,2)}
    except Exception as e:
        log.append(f"SETUP_FAILED {type(e).__name__} {e}")
    # wiggle on/off AFTER setup (setup sets scene+arm wiggle_enable True)
    bpy.context.scene.wiggle_enable = wiggle_on
    arm.wiggle_enable = wiggle_on
    # animate root: 0 deg frame 1 -> 40 deg about X frame 20, hold to 60
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, 60, 24
    root = arm.pose.bones["tail_01"]
    root.rotation_mode = 'XYZ'
    for fr, ang in ((1, 0.0), (20, math.radians(40))):
        sc.frame_set(fr)
        root.rotation_euler.x = ang
        root.keyframe_insert(data_path="rotation_euler", frame=fr)
    # scrub and record
    traj = {}
    for fr in list(range(1, 61)):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        p = tip_pos(arm)
        traj[fr] = [round(v,4) for v in p]
    return vals, traj

# install + enable addon (same file as prior pull-in run)
try:
    bpy.ops.preferences.addon_install(filepath=os.path.join(W, "wiggle_2_ultimate.py"))
    print("ADDON_INSTALLED")
except Exception as e:
    print("ADDON_INSTALL_NOTE", type(e).__name__, e)
try:
    bpy.ops.preferences.addon_enable(module='wiggle_2_ultimate')
    print("ADDON_ENABLED", 'wiggle_2_ultimate' in bpy.context.preferences.addons)
except Exception as e:
    print("ADDON_ENABLE_FAILED", type(e).__name__, e)
    traceback.print_exc()

rigid_vals, rigid = run_case(False)
wig_vals, wig = run_case(True)
# compare: max distance between wiggle tip and rigid tip after root stops (frames 21-60)
import math as _m
diffs = {}
for fr in range(21, 61):
    a, b = wig[fr], rigid[fr]
    diffs[fr] = round(_m.sqrt(sum((x-y)**2 for x,y in zip(a,b))),4)
maxdiff = max(diffs.values()) if diffs else 0
print("RIGID_TIP_F20", rigid[20], "F60", rigid[60])
print("WIG_TIP_F20", wig[20], "F30", wig[30], "F45", wig[45], "F60", wig[60])
print("MAXDIFF_AFTER_STOP", maxdiff)
print("DIFFS", {k: diffs[k] for k in (21,25,30,35,40,45,50,55,60)})
result = {"recipe_values": wig_vals, "rigid_tip_f20": rigid[20], "rigid_tip_f60": rigid[60],
          "wig_tip": {str(k): wig[k] for k in (20,25,30,35,40,45,50,55,60)},
          "max_tip_diff_after_stop_m": maxdiff,
          "swings": maxdiff > 0.01,
          "log": log}
with open(OUT, "w") as f: json.dump(result, f, indent=2)
print("SWING_VERDICT", "SWINGS" if result["swings"] else "NO_SWING_DETECTED")
