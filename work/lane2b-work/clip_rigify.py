"""Lane 2B AUTHORED clip for a Rigify 706 rig (GoldenThumbs canonical / Blender Studio female).
Industry-standard route: Blender 5.2.0 LTS + Rigify FK controls, in-memory only.
Source .blend is NEVER saved. Output: phone GLB + JSON report, both in lane2b-work/.
Usage: blender -b --python clip_rigify.py -- <src.blend> <out.glb> <out.json>
Clip: AUTHORED step-sway loop, 85 frames @30fps (2.83s), poses at 1/22/43/64/85
where frame 85 is an exact copy of frame 1 (loop by construction).
Gate: evaluated skinned-mesh displacement vs frame 1 must exceed 0.01 m at a
step frame, otherwise the script reports CLIP_FAIL and the GLB must not ship
as a real clip (a pose block / idle bob does not count).
Rigify note (from the prior finish script, verified in that job): limbs default
to IK (IK_FK=0); FK keys only drive the mesh with IK_FK=1 on the *_parent
bones, so this script sets IK_FK=1 in-memory and records it.
"""
import bpy, os, sys, json, math
from mathutils import Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SRC, OUTGLB, OUTJSON = argv[0], argv[1], argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
print("CLIP_SRC", SRC, flush=True)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
print("CLIP_MESHES", [(m.name, len(m.data.vertices)) for m in meshes], flush=True)
# Rig = the armature the skinned mesh's modifier actually points to (NOT
# the first armature in the file — finished Rigify files also contain the
# 159-bone metarig, which must never be used as the driving rig).
rig = None
for m in meshes:
    for mod in m.modifiers:
        if mod.type == 'ARMATURE' and mod.object is not None:
            rig = mod.object; break
    if rig is not None: break
if rig is None:
    rig = bpy.data.objects.get('rig')
if rig is None:
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    rig = max(arms, key=lambda o: len(o.data.bones)) if arms else None
assert rig, "no armature found"
print("CLIP_RIG", rig.name, "bones", len(rig.data.bones), flush=True)
# In-memory only: drop Rigify widget meshes and a leftover metarig from the
# export scene (they are not skinned; the generated rig drives the mesh).
removed = []
for o in list(bpy.data.objects):
    oname = o.name
    if oname.startswith('WGT-') or (oname == 'metarig' and o is not rig):
        try:
            bpy.data.objects.remove(o, do_unlink=True); removed.append(oname)
        except Exception as e:
            print("RMERR", oname, e, flush=True)
print("CLIP_REMOVED_WIDGETS", removed, flush=True)
# IK_FK = 1 so FK keys drive the limbs (in-memory only, source never saved)
ikfk = {}
for pb in rig.pose.bones:
    if 'IK_FK' in pb:
        ikfk[pb.name] = pb['IK_FK']
        pb['IK_FK'] = 1.0
print("CLIP_IKFK_SET", list(ikfk.keys()), flush=True)
# Zero all pose rotations first (pose space; rest pose is the zero delta)
for pb in rig.pose.bones:
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = (1, 0, 0, 0)
    else:
        pb.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()

# Pose table: bone -> (rx, ry, rz) radians. A = neutral, B = left step,
# A2 = neutral passing, C = right step (mirror of B), 85 = A again.
A = {
    'hips': (0, 0, 0), 'spine_fk': (0, 0, 0), 'spine_fk.001': (0, 0, 0),
    'spine_fk.002': (0, 0, 0), 'spine_fk.003': (0, 0, 0),
    'thigh_fk.L': (0, 0, 0), 'thigh_fk.R': (0, 0, 0),
    'shin_fk.L': (0.05, 0, 0), 'shin_fk.R': (0.05, 0, 0),
    'foot_fk.L': (0, 0, 0), 'foot_fk.R': (0, 0, 0),
    'upper_arm_fk.L': (0, 0, 0), 'upper_arm_fk.R': (0, 0, 0),
    'forearm_fk.L': (0, 0.15, 0), 'forearm_fk.R': (0, 0.15, 0),
    'head': (0, 0, 0),
}
B = {
    'hips': (0, 0, 0.03), 'spine_fk': (0.04, 0, 0.05), 'spine_fk.001': (0.03, 0, 0.04),
    'spine_fk.002': (0.02, 0, 0.03), 'spine_fk.003': (0.01, 0, 0.02),
    'thigh_fk.L': (-0.45, 0, 0), 'thigh_fk.R': (0.30, 0, 0),
    'shin_fk.L': (0.25, 0, 0), 'shin_fk.R': (0.65, 0, 0),
    'foot_fk.L': (-0.10, 0, 0), 'foot_fk.R': (-0.30, 0, 0),
    'upper_arm_fk.L': (0, 0, 0.25), 'upper_arm_fk.R': (0, 0, -0.25),
    'forearm_fk.L': (0, 0.30, 0), 'forearm_fk.R': (0, 0.30, 0),
    'head': (0, 0, -0.04),
}
C = {
    'hips': (0, 0, -0.03), 'spine_fk': (0.04, 0, -0.05), 'spine_fk.001': (0.03, 0, -0.04),
    'spine_fk.002': (0.02, 0, -0.03), 'spine_fk.003': (0.01, 0, -0.02),
    'thigh_fk.L': (0.30, 0, 0), 'thigh_fk.R': (-0.45, 0, 0),
    'shin_fk.L': (0.65, 0, 0), 'shin_fk.R': (0.25, 0, 0),
    'foot_fk.L': (-0.30, 0, 0), 'foot_fk.R': (-0.10, 0, 0),
    'upper_arm_fk.L': (0, 0, -0.25), 'upper_arm_fk.R': (0, 0, 0.25),
    'forearm_fk.L': (0, 0.30, 0), 'forearm_fk.R': (0, 0.30, 0),
    'head': (0, 0, 0.04),
}
HIPLOC = {1: (0.0, 0.0, 0.0), 22: (0.02, 0.0, 0.01), 43: (0.0, 0.0, 0.0),
          64: (-0.02, 0.0, 0.01), 85: (0.0, 0.0, 0.0)}
POSES = {1: A, 22: B, 43: A, 64: C, 85: A}

act = bpy.data.actions.new(name="AUTHORED_step_sway_loop")
if rig.animation_data is None:
    rig.animation_data_create()
rig.animation_data.action = act
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 85
sc.render.fps = 30
keyed, missing = [], []
hips_pb = rig.pose.bones.get('hips')
hips_rest = hips_pb.location.copy() if hips_pb is not None else None
for frame, pose in POSES.items():
    sc.frame_set(frame)
    for name, rot in pose.items():
        pb = rig.pose.bones.get(name)
        if pb is None:
            if name not in missing: missing.append(name)
            continue
        if pb.rotation_mode == 'QUATERNION':
            pb.rotation_quaternion = Euler(rot, 'XYZ').to_quaternion()
            pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        else:
            pb.rotation_mode = 'XYZ'
            pb.rotation_euler = rot
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        if name not in keyed: keyed.append(name)
    hips = rig.pose.bones.get('hips')
    if hips is not None and hips_rest is not None:
        hips.location = (hips_rest.x + HIPLOC[frame][0], hips_rest.y + HIPLOC[frame][1], hips_rest.z + HIPLOC[frame][2])
        hips.keyframe_insert(data_path="location", frame=frame)
        if 'hips_loc' not in keyed: keyed.append('hips_loc')
    bpy.context.view_layer.update()
print("CLIP_KEYED", keyed, "MISSING", missing, flush=True)

# Displacement gate on the evaluated skinned mesh
def eval_verts(mesh):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = mesh.evaluated_get(dg)
    return [ev.matrix_world @ v.co for v in ev.data.vertices]

gate = {}
main = meshes[0] if meshes else None
if main is not None:
    sc.frame_set(1); bpy.context.view_layer.update(); rest = eval_verts(main)
    for fr in (22, 64):
        sc.frame_set(fr); bpy.context.view_layer.update(); cur = eval_verts(main)
        disp = [(cur[i] - rest[i]).length for i in range(min(len(rest), len(cur)))]
        gate[str(fr)] = {"max_m": round(max(disp), 4), "mean_m": round(sum(disp) / len(disp), 5),
                         "moved_gt_0.01": sum(1 for d in disp if d > 0.01), "verts": len(disp)}
    print("CLIP_GATE", gate, flush=True)
gate_ok = all(g["max_m"] > 0.01 for g in gate.values()) if gate else False
print("CLIP_GATE_OK", gate_ok, flush=True)
bpy.ops.export_scene.gltf(filepath=OUTGLB, export_format='GLB', export_animations=True,
                          export_force_sampling=True, export_frame_range=True,
                          export_optimize_animation_size=True, export_morph=False,
                          export_morph_normal=False, export_morph_tangent=False)
res = {"source": SRC, "rig": rig.name, "rig_bones": len(rig.data.bones),
       "meshes": [(m.name, len(m.data.vertices)) for m in meshes],
       "widgets_removed": removed, "ikfk_set": list(ikfk.keys()),
       "clip": {"label": "AUTHORED", "name": "AUTHORED_step_sway_loop", "frames": "1-85",
               "fps": 30, "seconds": 85 / 30, "poses_at_frames": [1, 22, 43, 64, 85],
               "loop": "frame 85 pose is an exact copy of frame 1 pose (same table values); loop check on the exported GLB is done by the verifier, not assumed here"},
       "keyed_bones": keyed, "missing_bones": missing, "gate": gate, "gate_ok": gate_ok,
       "out_glb": OUTGLB, "out_glb_bytes": os.path.getsize(OUTGLB)}
json.dump(res, open(OUTJSON, 'w'), indent=1)
print("CLIP_DONE", json.dumps(res), flush=True)
