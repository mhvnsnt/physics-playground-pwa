"""Fix the elbow + belly after the first verification round FAILED.

ROOT CAUSE (elbow, proven by probe): an NLA strip CANNOT override the active
action for bones the active action drives. In this blend the v7 action is the
active action and it keys the arm bones; the ElbowFix REPLACE strip (correct
values, correct slot, influence 1.0, right frame range) evaluates to exactly
the v7 pose - 0.0 deg from v7 at every sampled frame. With the active action
set to None the same strip applies exactly (0.0 deg from the correction).
The existing strips (WiggleBake, LifeBreath, JiggleBake_BreastHair) only ever
worked because they touch bones NOT keyed in the v7 action. The sit-up
precedent in this project is the fix: the life agent keyed the sit-up
correction DIRECTLY into the active action's fcurves, not a strip.

FIX (Option B, follows the sit-up precedent):
  1. Copy the v7 action -> RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_elbow.
     The ORIGINAL v7 action datablock is left untouched (371 fcurves).
  2. In the copy, replace the 4 arm-bone rotation_quaternion fcurve values in
     the W1 window (f1868-2103) with the corrected quaternions (read from the
     ElbowFixAction's fcurves, which the build script keyed). Insert a key
     where the v7 fcurve has a gap in the window. Interpolation LINEAR in the
     window. Outside the window the copy is v7-exact.
  3. Remove the ElbowFix NLA track/strip and the ElbowFixAction (the
     correction now lives in the active action; the build script
     build_pond_elbow_belly.py remains the reproducible source).
  4. Set the new action as the active action.

BELLY (proven by probe): a shape key's value is clamped to
[slider_min, slider_max] = [0, 1] by default, so the BellyJiggle driver's
negative half (value -1 at the thrust peaks) was clamped to 0 - the belly
only ever moved out, never in, and read 0.0 at every peak. FIX: set
BellyJiggle.slider_min = -1.0 on tsuyu and on the suit.

Run on the elbow blend (distinct output file; the life blend is untouched).
Saves in place. Writes fix_elbow_belly_v2_report.json.
"""
import bpy, json, math
import numpy as np
from mathutils import Quaternion

WS = "/home/hatch/workspace"
BLEND = WS + "/models-do-top15/out/v471-pond-v10-repivot-elbow.blend"
REPORT = WS + "/pond-boots-work/w1-smoothing/repivot/fix_repivot_elbow_v2_report.json"
V7 = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot"
ELB = "ElbowFixAction"
NEW_NAME = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth_repivot_elbow"
CS, CE = 1868, 2103
ARM_BONES = ("upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R")

def log(msg):
    print("REPIVOT_ELBOW_FIX2 " + msg)

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = bpy.data.objects.get("tsuyu rig")
tsuyu = bpy.data.objects.get("tsuyu")
suit = bpy.data.objects.get("suit")
arm.data.pose_position = "POSE"
v7 = bpy.data.actions.get(V7)
elb = bpy.data.actions.get(ELB)
assert v7 is not None and elb is not None, "v7 or ElbowFixAction missing"

def get_fc(action, dp, idx):
    for layer in action.layers:
        for strip in layer.strips:
            for ch in strip.channelbags:
                for fc in ch.fcurves:
                    if fc.data_path == dp and fc.array_index == idx:
                        return fc
    return None

def quat_from_action(action, bn, f):
    return Quaternion(tuple(
        get_fc(action, 'pose.bones["%s"].rotation_quaternion' % bn, i).evaluate(f)
        for i in range(4)))

# --- 1. copy v7 ---
new_act = v7.copy()
new_act.name = NEW_NAME
log("copied v7 -> %s (original v7 datablock untouched)" % NEW_NAME)

# --- 2. replace the arm fcurve values in the window ---
stats = {}
for bn in ARM_BONES:
    n_replaced, n_inserted = 0, 0
    for i in range(4):
        fc = get_fc(new_act, 'pose.bones["%s"].rotation_quaternion' % bn, i)
        assert fc is not None, "no fcurve for %s[%d] in the v7 copy" % (bn, i)
        keys = {int(round(kp.co.x)): kp for kp in fc.keyframe_points}
        for f in range(CS, CE + 1):
            val = quat_from_action(elb, bn, f)[i]
            if f in keys:
                kp = keys[f]
                kp.co.y = val
                kp.interpolation = "LINEAR"
                n_replaced += 1
            else:
                kp = fc.keyframe_points.insert(f, val, options={"FAST"})
                kp.interpolation = "LINEAR"
                n_inserted += 1
        fc.update()
    stats[bn] = {"replaced": n_replaced, "inserted": n_inserted}
    log("arm %s: %d keys replaced, %d inserted (window %d-%d)" % (bn, n_replaced, n_inserted, CS, CE))

# --- 3. remove the ElbowFix strip + action ---
for tr in list(arm.animation_data.nla_tracks):
    if tr.name == "ElbowFix":
        arm.animation_data.nla_tracks.remove(tr)
        log("removed NLA track ElbowFix")
bpy.data.actions.remove(elb)
log("removed action ElbowFixAction (correction now baked into %s)" % NEW_NAME)

# --- 4. set the new action active ---
arm.animation_data.action = new_act
log("active action = %s" % NEW_NAME)

# --- 5. belly slider_min = -1 (so the driver can go negative) ---
for obj in (tsuyu, suit):
    if obj is None or obj.data.shape_keys is None:
        continue
    kb = obj.data.shape_keys.key_blocks.get("BellyJiggle")
    if kb is not None:
        kb.slider_min = -1.0
        log("BellyJiggle slider_min=-1.0 on %s (was 0.0)" % obj.name)

# --- 6. save + report ---
def count_action_fcurves(act):
    n = 0
    for layer in act.layers:
        for strip in layer.strips:
            if strip.type == "KEYFRAME":
                for cb in strip.channelbags:
                    n += len(cb.fcurves)
    return n

bpy.ops.wm.save_mainfile(filepath=BLEND)
report = {
    "blend": BLEND,
    "active_action": NEW_NAME,
    "v7_action_intact_fcurves": count_action_fcurves(v7),
    "new_action_fcurves": count_action_fcurves(new_act),
    "arm_key_stats": stats,
    "window": [CS, CE],
    "elbow_fix_strip_removed": True,
    "elbow_fix_action_removed": True,
    "belly_slider_min": -1.0,
    "nla_tracks": [t.name for t in arm.animation_data.nla_tracks],
    "note": ("ElbowFix NLA strip could not override the active v7 action for "
             "bones v7 keys; the correction is now baked into a copy of the v7 "
             "action set as the active action (sit-up precedent). Original v7 "
             "datablock untouched. BellyJiggle slider_min=-1 so the driver "
             "reaches -1 at the thrust peaks."),
}
json.dump(report, open(REPORT, "w"), indent=1)
log("SAVED %s" % BLEND)
log("REPORT %s" % REPORT)
print("FIX_ELBOW_BELLY_V2 DONE")
