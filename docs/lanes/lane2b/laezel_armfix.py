"""Lane 2B Lae'zel arm fix (Jay 2026-11-03 ~12:05).
Step 1 — CONFIRM pinning (evaluated pose, constraints ON): sample Hand.L/R
  and hip world-head positions at frames 1/75/150/250/400/501 with the
  Scene action assigned. If hand world travel is ~0 while hip travel is
  large, the static-Hand.FK IK pinning is confirmed in evaluation, not
  just on paper.
Step 2 — FIX in a NEW working copy only: mute (not delete) 4 constraints:
  ForearmBend.L 'IK', ForearmBend.R 'IK', Hand.L 'Copy Rotation',
  Hand.R 'Copy Rotation'. Original + first working copy untouched.
Step 3 — RE-MEASURE with constraints muted: same frames, same bones.
  Hands should now travel with the body (hand range comparable to hip
  range in the travelling segment) instead of staying world-fixed.
Step 4 — Wiggle Bones availability check (report only, never fatal):
  try enabling the addon module and report success/failure.
Output: laezel_working_armfix.blend + laezel_armfix.json.
The fixed GLB is labelled 'REAL clip 1-501 with working-copy
arm-constraint fix' — never pure REAL, never hidden.
"""
import bpy, os, json, mathutils

W = "/home/hatch/workspace/lane2b-work/laezel_working.blend"
OUT = "/home/hatch/workspace/lane2b-work/laezel_working_armfix.blend"
bpy.ops.wm.open_mainfile(filepath=W)
rig = bpy.data.objects["BG3 Female Rig"]
if rig.animation_data is None: rig.animation_data_create()
rig.animation_data.action = bpy.data.actions["BG3 Female Rig.001|Scene"]
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 501
sc.render.fps = 30
FRAMES = [1, 75, 150, 250, 400, 501]
BONES = ["Hand.L", "Hand.R", "hip", "ShldrBend.L", "ForearmBend.L"]

def sample(label):
    res = {}
    for fr in FRAMES:
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        row = {}
        for name in BONES:
            pb = rig.pose.bones.get(name)
            if pb is None: row[name] = None; continue
            w = rig.matrix_world @ pb.matrix.translation
            row[name] = [round(w.x, 4), round(w.y, 4), round(w.z, 4)]
        res[str(fr)] = row
        print("SAMPLE", label, fr, row, flush=True)
    # travel = max pairwise distance per bone across frames
    travel = {}
    for name in BONES:
        pts = [res[str(fr)][name] for fr in FRAMES if res[str(fr)][name]]
        best = 0.0
        for i in range(len(pts)):
            for k in range(i + 1, len(pts)):
                d = sum((pts[i][t] - pts[k][t]) ** 2 for t in range(3)) ** 0.5
                best = max(best, d)
        travel[name] = round(best, 4)
    print("TRAVEL", label, travel, flush=True)
    return {"samples": res, "travel_m": travel}

before = sample("CONSTRAINTS_ON")
# Mute (do not delete) the 4 pinning constraints, recorded by name
muted = []
for bone, cname in [("ForearmBend.L", "IK"), ("ForearmBend.R", "IK"),
                    ("Hand.L", "Copy Rotation"), ("Hand.R", "Copy Rotation")]:
    pb = rig.pose.bones.get(bone)
    if pb is None:
        print("MUTE_MISSING_BONE", bone, flush=True); continue
    c = pb.constraints.get(cname)
    if c is None:
        print("MUTE_MISSING_CONSTRAINT", bone, cname, flush=True); continue
    c.mute = True
    muted.append((bone, cname, c.type))
    print("MUTED", bone, cname, c.type, flush=True)
after = sample("CONSTRAINTS_MUTED")
# Wiggle Bones availability check (report only)
wiggle = {}
try:
    bpy.ops.preferences.addon_enable(module='wiggle_bones')
    wiggle = {"module": "wiggle_bones", "enabled": True}
    print("WIGGLE_ENABLED", wiggle, flush=True)
except Exception as e:
    wiggle = {"module": "wiggle_bones", "enabled": False, "error": str(e)}
    print("WIGGLE_NOT_ENABLED", wiggle, flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
res = {"before_constraints_on": before, "after_constraints_muted": after,
       "muted_constraints": muted, "wiggle_bones": wiggle,
       "fixed_copy": OUT, "fixed_copy_bytes": os.path.getsize(OUT)}
json.dump(res, open("/home/hatch/workspace/lane2b-work/laezel_armfix.json", "w"), indent=1)
print("ARMFIX_DONE", json.dumps(res), flush=True)
