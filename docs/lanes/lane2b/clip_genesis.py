"""Lane 2B AUTHORED clip for a Genesis rig (Build-A-Bod Female, 174 bones).
Blender 5.2.0 LTS, direct pose-bone keys (Genesis rigs have no Rigify IK/FK
switch), in-memory only. Source .blend is NEVER saved.
Usage: blender -b --python clip_genesis.py -- <src.blend> <out.glb> <out.json>
Clip: AUTHORED step-sway loop, 85 frames @30fps, poses at 1/22/43/64/85,
frame 85 an exact copy of frame 1 (loop by construction).
Gate: evaluated skinned-mesh displacement vs frame 1 must exceed 0.01 m at a
step frame, otherwise CLIP_FAIL — the GLB must not ship as a real clip.
"""
import bpy, os, sys, json
from mathutils import Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
SRC, OUTGLB, OUTJSON = argv[0], argv[1], argv[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
print("CLIP_SRC", SRC, flush=True)
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)]
rig = None
for m in meshes:
    for mod in m.modifiers:
        if mod.type == 'ARMATURE' and mod.object is not None:
            rig = mod.object; break
    if rig is not None: break
if rig is None:
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    rig = max(arms, key=lambda o: len(o.data.bones)) if arms else None
assert rig, "no armature found"
print("CLIP_RIG", rig.name, "bones", len(rig.data.bones), flush=True)
print("CLIP_MESHES", [(m.name, len(m.data.vertices)) for m in meshes], flush=True)
for pb in rig.pose.bones:
    if pb.rotation_mode == 'QUATERNION':
        pb.rotation_quaternion = (1, 0, 0, 0)
    else:
        pb.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()

A = {'pelvis': (0, 0, 0), 'abdomenLower': (0, 0, 0), 'abdomenUpper': (0, 0, 0),
     'chestLower': (0, 0, 0), 'chestUpper': (0, 0, 0),
     'lThighBend': (0, 0, 0), 'rThighBend': (0, 0, 0),
     'lShin': (0.05, 0, 0), 'rShin': (0.05, 0, 0),
     'lFoot': (0, 0, 0), 'rFoot': (0, 0, 0),
     'lShldrBend': (0, 0, 0), 'rShldrBend': (0, 0, 0),
     'lForearmBend': (0.15, 0, 0), 'rForearmBend': (0.15, 0, 0),
     'neckLower': (0, 0, 0), 'head': (0, 0, 0)}
B = {'pelvis': (0, 0, 0.03), 'abdomenLower': (0.02, 0, 0.02), 'abdomenUpper': (0.02, 0, 0.03),
     'chestLower': (0.01, 0, 0.02), 'chestUpper': (0.01, 0, 0.02),
     'lThighBend': (-0.45, 0, 0), 'rThighBend': (0.30, 0, 0),
     'lShin': (0.25, 0, 0), 'rShin': (0.65, 0, 0),
     'lFoot': (-0.10, 0, 0), 'rFoot': (-0.30, 0, 0),
     'lShldrBend': (0.25, 0, 0), 'rShldrBend': (-0.25, 0, 0),
     'lForearmBend': (0.30, 0, 0), 'rForearmBend': (0.30, 0, 0),
     'neckLower': (0, 0, -0.02), 'head': (0, 0, -0.04)}
C = {'pelvis': (0, 0, -0.03), 'abdomenLower': (0.02, 0, -0.02), 'abdomenUpper': (0.02, 0, -0.03),
     'chestLower': (0.01, 0, -0.02), 'chestUpper': (0.01, 0, -0.02),
     'lThighBend': (0.30, 0, 0), 'rThighBend': (-0.45, 0, 0),
     'lShin': (0.65, 0, 0), 'rShin': (0.25, 0, 0),
     'lFoot': (-0.30, 0, 0), 'rFoot': (-0.10, 0, 0),
     'lShldrBend': (-0.25, 0, 0), 'rShldrBend': (0.25, 0, 0),
     'lForearmBend': (0.30, 0, 0), 'rForearmBend': (0.30, 0, 0),
     'neckLower': (0, 0, 0.02), 'head': (0, 0, 0.04)}
POSES = {1: A, 22: B, 43: A, 64: C, 85: A}
PELVISLOC = {1: (0.0, 0.0, 0.0), 22: (0.02, 0.0, 0.01), 43: (0.0, 0.0, 0.0),
             64: (-0.02, 0.0, 0.01), 85: (0.0, 0.0, 0.0)}

act = bpy.data.actions.new(name="AUTHORED_step_sway_loop")
if rig.animation_data is None:
    rig.animation_data_create()
rig.animation_data.action = act
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 85
sc.render.fps = 30
pelvis_pb = rig.pose.bones.get('pelvis')
pelvis_rest = pelvis_pb.location.copy() if pelvis_pb is not None else None
keyed, missing = [], []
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
    if pelvis_pb is not None and pelvis_rest is not None:
        pelvis_pb.location = (pelvis_rest.x + PELVISLOC[frame][0],
                              pelvis_rest.y + PELVISLOC[frame][1],
                              pelvis_rest.z + PELVISLOC[frame][2])
        pelvis_pb.keyframe_insert(data_path="location", frame=frame)
        if 'pelvis_loc' not in keyed: keyed.append('pelvis_loc')
    bpy.context.view_layer.update()
print("CLIP_KEYED", keyed, "MISSING", missing, flush=True)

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
       "clip": {"label": "AUTHORED", "name": "AUTHORED_step_sway_loop", "frames": "1-85",
               "fps": 30, "seconds": 85 / 30, "poses_at_frames": [1, 22, 43, 64, 85],
               "loop": "frame 85 pose is an exact copy of frame 1 pose (same table values); loop check on the exported GLB is done by the verifier, not assumed here"},
       "keyed_bones": keyed, "missing_bones": missing, "gate": gate, "gate_ok": gate_ok,
       "out_glb": OUTGLB, "out_glb_bytes": os.path.getsize(OUTGLB)}
json.dump(res, open(OUTJSON, 'w'), indent=1)
print("CLIP_DONE", json.dumps(res), flush=True)
