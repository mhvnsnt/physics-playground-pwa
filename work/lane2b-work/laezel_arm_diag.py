"""Lane 2B Lae'zel arm-lock diagnosis (Jay 2026-11-03 ~12:05).
Opens laezel_working.blend (NOT the original), in-memory only, NEVER saves.
No render, no depsgraph pose evaluation: all motion numbers come from
fcurve evaluation (cheap) + constraint listings (structural, not evaluated).
Questions answered:
 1. Which arm bones/channels actually move in the source clip, in frames
    1-151 (old excerpt) vs 151-501 (new phone range)?
 2. Are hand/foot IK targets keyed at all, or frozen (world-locked)?
 3. Which constraints sit on the arm chain (type/target/influence)?
Output: lane2b-work/laezel_arm_diag.json + printed summary.
A bone counts as MOVING in a range if its fcurve value range across that
range exceeds 0.001 (rotation in radians, translation in metres, scale unitless).
"""
import bpy, json, re

W = "/home/hatch/workspace/lane2b-work/laezel_working.blend"
bpy.ops.wm.open_mainfile(filepath=W)
rig = bpy.data.objects["BG3 Female Rig"]
act = bpy.data.actions.get("BG3 Female Rig.001|Scene")
print("DIAG_RIG", rig.name, "bones", len(rig.data.bones), flush=True)
print("DIAG_ACTION", act.name if act else None, list(act.frame_range) if act else None, flush=True)
print("DIAG_RIG_ACTION", rig.animation_data.action.name if rig.animation_data and rig.animation_data.action else None, flush=True)
if rig.animation_data:
    print("DIAG_NLA_TRACKS", len(rig.animation_data.nla_tracks) if rig.animation_data.nla_tracks else 0, flush=True)
    for tr in rig.animation_data.nla_tracks:
        for st in tr.strips:
            print("DIAG_NLA_STRIP", tr.name, st.name, st.frame_start, st.frame_end, st.action.name if st.action else None, flush=True)

bone_curves = {}
for layer in act.layers:
    for strip in layer.strips:
        for cb in strip.channelbags:
            for fc in cb.fcurves:
                m = re.search(r'pose\.bones\["([^"]+)"\]\.(\w+)', fc.data_path)
                bone = m.group(1) if m else fc.data_path
                chan = m.group(2) if m else "?"
                bone_curves.setdefault(bone, []).append((chan, fc))

def frange(fc, f0, f1, step=5):
    vals = []
    f = f0
    while f <= f1:
        try: vals.append(fc.evaluate(f))
        except Exception: pass
        f += step
    return (max(vals) - min(vals)) if vals else 0.0

ARM_KEYS = ['shldr', 'forearm', 'hand', 'collar', 'finger', 'thumb', 'carpal']
LEG_KEYS = ['thigh', 'shin', 'foot', 'toe']
res = {"bones": {}, "arm_constraints": {}, "ik_targets": {}}
for bone, curves in sorted(bone_curves.items()):
    entry = {}
    for chan, fc in curves:
        entry[chan] = {
            "range_1_151": round(frange(fc, 1, 151), 5),
            "range_151_501": round(frange(fc, 151, 501), 5),
            "range_1_501": round(frange(fc, 1, 501), 5),
        }
    res["bones"][bone] = entry
    low = bone.lower()
    if any(k in low for k in ARM_KEYS + ['ik']) or 'hand' in low:
        print("DIAG_BONE", bone, entry, flush=True)

# Constraints on arm-chain pose bones + IK targets
for pb in rig.pose.bones:
    low = pb.name.lower()
    if any(k in low for k in ARM_KEYS) or 'ik' in low:
        cons = []
        for c in pb.constraints:
            cons.append({"type": c.type, "name": c.name,
                         "target": c.target.name if getattr(c, 'target', None) else None,
                         "subtarget": getattr(c, 'subtarget', ''),
                         "influence": round(c.influence, 3) if hasattr(c, 'influence') else None})
        if cons:
            res["arm_constraints"][pb.name] = cons
            print("DIAG_CONSTRAINT", pb.name, cons, flush=True)
        # Is this bone itself keyed?
        print("DIAG_IKCHECK", pb.name, "keyed:", pb.name in bone_curves, flush=True)
json.dump(res, open("/home/hatch/workspace/lane2b-work/laezel_arm_diag.json", "w"), indent=1)
# Summary counts: moving arm bones per range
for label, f0, f1 in [("1_151", 1, 151), ("151_501", 151, 501)]:
    moving = []
    for bone, curves in bone_curves.items():
        if any(k in bone.lower() for k in ARM_KEYS):
            if any(frange(fc, f0, f1) > 0.001 for _, fc in curves):
                moving.append(bone)
    print("DIAG_SUMMARY moving arm bones", label, len(moving), sorted(moving), flush=True)
print("DIAG_DONE", flush=True)
