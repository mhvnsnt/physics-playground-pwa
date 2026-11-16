"""Restore the original v7 action datablock into the elbow blend.

What happened: the fix script copied v7 -> the new elbow action and set the
copy as the active action. The original v7 action then had ZERO users, and
Blender dropped it on save/reload (it is not in the file anymore - only the
..._SHAPE shape-key action and the ..._elbow copy remain). The fix report
counted 371 fcurves for v7 BEFORE the save, so the copy is v7-exact; the
datablock itself was lost to the zero-user purge.

Fix: append the v7 action from the untouched life blend (SHA-verified) and
give it a fake user so it survives future saves with no active user. The
v7 action is the preserved base; the ..._elbow action is the current motion.
"""
import bpy

WS = "/home/hatch/workspace"
BLEND = WS + "/models-do-top15/out/v471-pond-v10-life-elbow.blend"
LIFE = WS + "/models-do-top15/out/v471-pond-v10-life.blend"
V7 = "RETARGETED_TOP15_v471_pond_v10_sharefix_smooth"

def log(msg):
    print("RESTORE_V7 " + msg)

bpy.ops.wm.open_mainfile(filepath=BLEND)
assert bpy.data.actions.get(V7) is None, "v7 action already present (nothing to restore)"
with bpy.data.libraries.load(LIFE, link=False) as (data_from, data_to):
    data_to.actions = [a for a in data_from.actions if a == V7]
v7 = bpy.data.actions.get(V7)
assert v7 is not None, "failed to append the v7 action from the life blend"
v7.use_fake_user = True
nfc = 0
for layer in v7.layers:
    for strip in layer.strips:
        if strip.type == "KEYFRAME":
            for cb in strip.channelbags:
                nfc += len(cb.fcurves)
log("restored v7 action from the life blend: %d fcurves (expect 371), fake_user=%s" % (nfc, v7.use_fake_user))
assert nfc == 371, "restored v7 action does not have 371 fcurves"
bpy.ops.wm.save_mainfile(filepath=BLEND)
log("SAVED %s" % BLEND)
print("RESTORE_V7 DONE")
