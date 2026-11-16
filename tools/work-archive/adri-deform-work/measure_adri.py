"""Step 1: Adri's own measured landmark/bone table. READ-ONLY on the original.
Opens Adrii_v5.2.blend, prints (never saves): mesh bbox/vert count, bone heads
for pelvis/spine/neck/head/jaw/eyes/tongue/thighs/arms, front direction from the
eye bones' offset from the head centre, and surface points for throat + rear.
Run: blender -b --python measure_adri.py  (no save)"""
import bpy, json
from mathutils import Vector

SRC = "/home/hatch/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend"
bpy.ops.wm.open_mainfile(filepath=SRC)
body = bpy.data.objects.get("Adri Mesh")
rig = bpy.data.objects.get("Adri Rig")
print("OBJECTS:", [o.name for o in bpy.data.objects if o.type in ("MESH", "ARMATURE")][:40])
print("BODY:", body.name if body else None, "verts:", len(body.data.vertices) if body else 0)
print("RIG:", rig.name if rig else None, "bones:", len(rig.data.bones) if rig else 0)
mw = body.matrix_world
world = [mw @ v.co for v in body.data.vertices]
xs = [c.x for c in world]; ys = [c.y for c in world]; zs = [c.z for c in world]
print("BBOX x", round(min(xs), 4), round(max(xs), 4),
      "y", round(min(ys), 4), round(max(ys), 4),
      "z", round(min(zs), 4), round(max(zs), 4))

want = ["pelvis", "hip", "spine", "spine1", "spine2", "abdomen", "abdomenLower",
        "chest", "neck", "neckLower", "head", "lowerJaw", "jaw",
        "eye.L", "eye.R", "lEye", "rEye",
        "tongue01", "tongue_root", "tongue_parent",
        "lThigh", "rThigh", "lThighBend", "rThighBend",
        "lShldr", "rShldr", "lUpperArm", "rUpperArm", "lForeArm", "rForeArm",
        "lBreast", "rBreast", "lButt", "rButt", "lGlute", "rGlute"]
bones = rig.data.bones
for name in bones:
    if name.name in want or any(k in name.name.lower() for k in
        ("pelvis", "spine", "neck", "head", "jaw", "thigh", "shoulder", "upperarm", "forearm")):
        print("BONE", name.name, "head", [round(v, 4) for v in name.head_local],
              "tail", [round(v, 4) for v in name.tail_local])
# front direction: eye midpoint minus head bone head (eyes sit on the face side)
try:
    head = Vector(bones["head"].head_local)
    eye = (Vector(bones["eye.L"].head_local) + Vector(bones["eye.R"].head_local)) / 2
    print("FRONT_VEC eye-head:", [round(v, 4) for v in (eye - head)])
    print("HEAD", [round(v, 4) for v in head], "EYE_MID", [round(v, 4) for v in eye])
except Exception as e:
    print("FRONT_VEC failed:", e)
# pose check: rest arm direction (upper arm head->tail)
for bname in ("lUpperArm", "rUpperArm", "lForeArm", "rForeArm"):
    b = bones.get(bname)
    if b:
        d = Vector(b.tail_local) - Vector(b.head_local)
        print("ARMREST", bname, [round(v, 4) for v in d], "len", round(d.length, 4))
# shape keys present?
sk = body.data.shape_keys
print("SHAPE_KEYS:", len(sk.key_blocks) if sk else 0)
keynames = [k.name for k in sk.key_blocks] if sk else []
for want_key in ("facs_cbs_JawOpen_div2", "facs_bs_MouthPucker_div2",
                 "facs_bs_BrowInnerUpLeft_div2", "facs_bs_BrowInnerUpRight_div2",
                 "facs_cbs_EyeBlinkLeft_div2", "facs_cbs_EyeBlinkRight_div2",
                 "facs_bs_TongueOut"):
    print("KEY", want_key, want_key in keynames)
# --- landmarks JSON (measured, never guessed)
def nearest_vert(point):
    best, bd = None, 1e9
    for i, co in enumerate(world):
        d = (co - point).length
        if d < bd:
            bd, best = d, i
    return world[best], bd
try:
    head = Vector(bones["head"].head_local)
    eye = (Vector(bones["eye.L"].head_local) + Vector(bones["eye.R"].head_local)) / 2
    front = (eye - head); front.z = 0
    front.normalize()
    fsign = 1 if front.y >= 0 else -1
    jaw = Vector(bones["lowerJaw"].head_local)
    neck = Vector(bones["neck"].head_local)
    pelvis = (Vector(bones["ORG-pelvis.L"].head_local)
              + Vector(bones["ORG-pelvis.R"].head_local)) / 2
    throat_pt, _ = nearest_vert(jaw + front * 0.18)
    neck_pt, _ = nearest_vert(neck + front * 0.15)
    # throat area centre: between mouth surface and neck front surface
    throat_c = (throat_pt + neck_pt) / 2
    rear_pt, _ = nearest_vert(pelvis - front * 0.25)
    spine_name = next((b.name for b in bones if b.name.lower() in
                       ("spine", "spine1", "spine2", "abdomen")), "spine")
    lm = {"front_axis": "+y" if fsign > 0 else "-y", "front_sign": fsign,
          "front_vec": [round(v, 4) for v in front],
          "head": [round(v, 4) for v in head],
          "pelvis": [round(v, 4) for v in pelvis],
          "throat_surface": [round(v, 4) for v in throat_pt],
          "neck_surface": [round(v, 4) for v in neck_pt],
          "rear_surface": [round(v, 4) for v in rear_pt],
          "areas": [
              {"name": "throat", "centre": [round(v, 4) for v in throat_c],
               "radius": 0.13, "side": "front"},
              {"name": "rear", "centre": [round(v, 4) for v in rear_pt],
               "radius": 0.16, "side": "rear"}],
          "jaw_open_key": "facs_cbs_JawOpen_div2",
          "pucker_key": "facs_bs_MouthPucker_div2",
          "brow_key": "facs_bs_BrowInnerUpLeft_div2",
          "brow_key_r": "facs_bs_BrowInnerUpRight_div2",
          "blink_key_l": "facs_cbs_EyeBlinkLeft_div2",
          "blink_key_r": "facs_cbs_EyeBlinkRight_div2",
          "lowerjaw_bone": "lowerJaw", "spine_bone": spine_name}
    json.dump(lm, open("/home/hatch/workspace/adri-deform-work/landmarks.json", "w"), indent=1)
    print("LANDMARKS", json.dumps(lm))
except Exception as e:
    print("LANDMARKS_FAILED", repr(e))
print("MEASURE_DONE")
