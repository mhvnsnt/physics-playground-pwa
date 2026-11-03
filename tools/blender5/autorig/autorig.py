"""Physique Lab auto-rig pipeline — in-house ARP-class workflow.

Behavior spec studied from Auto-Rig Pro's PUBLIC documentation and
tutorial descriptions (guided placement -> one-click rig generation ->
skinning with corrective options -> retargeting between rigs ->
game-ready export). Re-implemented from free components; no code,
assets, or names from the paid tool are used. Components combined:

  - the ecosystem's own 52-joint template (bone_spec.json — names
    measured off a production fighter GLB: Hips/Spine/.../LeftHand...,
    the same names lab/core/humanoid.js maps and WH movesets target)
  - Blender's automatic (bone-heat) skinning + weight smoothing /
    limit-total as the corrective skinning options (Rigify/CATS-class
    cleanup steps are the same bpy operators those tools wrap)
  - a world-space rotation-transfer retargeter (rest-pose compensated)
    that bakes a source clip onto the generated rig
  - game-ready export: deform bones only (the template IS deform-only
    by construction — there are no control bones to strip), morphs and
    animations preserved, Draco off (PWA loader contract)

Stages (CLI):
  characterize  report meshes/bones/morphs/proportions as JSON
  rig           build the 52-joint rig on the (unrigged) mesh + skin it
  retarget      bake --source-clip from a source GLB onto the rig
  all           rig + retarget + export

  blender -b --python tools/blender5/autorig/autorig.py -- \
    --input model.glb --out model_rigged.glb --stage all \
    --source-anim ual.glb --clip Dance_Loop

Front detection: feet protrude toward the facing direction; measured
from the lowest verts. Override with --front x|-x|y|-y if a model lies.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))

# Rigify DEF- (Quaternius UAL) -> template 52 names, for retargeting.
DEF_TO_TEMPLATE = {
    "DEF-spine": "Hips", "DEF-spine.001": "Spine",
    "DEF-spine.002": "Spine1", "DEF-spine.003": "Spine2",
    "DEF-neck": "Neck", "DEF-head": "Head",
    "DEF-shoulder.L": "LeftShoulder", "DEF-upper_arm.L": "LeftArm",
    "DEF-forearm.L": "LeftForeArm", "DEF-hand.L": "LeftHand",
    "DEF-shoulder.R": "RightShoulder", "DEF-upper_arm.R": "RightArm",
    "DEF-forearm.R": "RightForeArm", "DEF-hand.R": "RightHand",
    "DEF-thigh.L": "LeftUpLeg", "DEF-shin.L": "LeftLeg",
    "DEF-foot.L": "LeftFoot", "DEF-toe.L": "LeftToeBase",
    "DEF-thigh.R": "RightUpLeg", "DEF-shin.R": "RightLeg",
    "DEF-foot.R": "RightFoot", "DEF-toe.R": "RightToeBase",
}
for _f, _n in (("thumb", "Thumb"), ("index", "Index"), ("middle", "Middle"),
               ("ring", "Ring"), ("pinky", "Pinky")):
    for _s, _S in (("L", "Left"), ("R", "Right")):
        for _i in (1, 2, 3):
            DEF_TO_TEMPLATE["DEF-f_%s.0%d.%s" % (_f, _i, _s)] = \
                "%sHand%s%d" % (_S, _n, _i)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", default="")
    p.add_argument("--stage", default="all",
                   choices=["characterize", "rig", "retarget", "all"])
    p.add_argument("--source-anim", default="")
    p.add_argument("--clip", default="")
    p.add_argument("--front", default="auto")
    p.add_argument("--smooth-weights", type=int, default=2,
                   help="weight-smoothing iterations (corrective option)")
    p.add_argument("--report", default="")
    return p.parse_args(argv)


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise RuntimeError("unsupported input " + ext)
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def measure(meshes):
    deps = bpy.context.evaluated_depsgraph_get()
    lo = Vector((1e18, 1e18, 1e18))
    hi = Vector((-1e18, -1e18, -1e18))
    total_verts = 0
    low_verts = []
    for o in meshes:
        ev = o.evaluated_get(deps)
        m = ev.to_mesh()
        total_verts += len(m.vertices)
        for v in m.vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
            if w.z < 0.10 * (hi.z if hi.z > -1e17 else 1.8):
                low_verts.append(w)
        ev.to_mesh_clear()
    return lo, hi, total_verts, low_verts


def detect_front(lo, hi, low_verts, override):
    if override != "auto":
        return {"x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0)),
                "y": Vector((0, 1, 0)), "-y": Vector((0, -1, 0))}[override]
    cx, cy = (lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0
    # Primary signal (v2): a T/A-pose humanoid's ARM SPAN is the wide
    # horizontal axis — that axis is the side axis, so the front axis is
    # the other one. The old mean-of-lowest-verts signal was too weak
    # (toe protrusion ~8 cm vs foot placement noise) and yawed one
    # rig 90 degrees, which then poisoned skinning and the weight
    # audit. Sign: toes extend the low band FARTHER from the center
    # than heels do — compare max extents, not means.
    ex, ey = hi.x - lo.x, hi.y - lo.y
    if low_verts and max(ex, ey) > 1.1 * min(ex, ey):
        if ex > ey:   # span along X -> front along Y
            fwd = max((v.y - cy) for v in low_verts)
            back = max((cy - v.y) for v in low_verts)
            return Vector((0, 1, 0)) if fwd >= back else Vector((0, -1, 0))
        else:         # span along Y -> front along X
            fwd = max((v.x - cx) for v in low_verts)
            back = max((cx - v.x) for v in low_verts)
            return Vector((1, 0, 0)) if fwd >= back else Vector((-1, 0, 0))
    # fallback: mean offset of the lowest verts (non-spread poses)
    if low_verts:
        mx = sum(v.x - cx for v in low_verts) / len(low_verts)
        my = sum(v.y - cy for v in low_verts) / len(low_verts)
        if abs(mx) + abs(my) > 1e-6:
            return Vector((mx, my, 0)).normalized()
    return Vector((0, -1, 0))


def characterize(meshes, lo, hi):
    arms = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    morphs = 0
    for o in meshes:
        if o.data.shape_keys:
            morphs += len(o.data.shape_keys.key_blocks) - 1
    return {
        "meshes": [o.name for o in meshes],
        "armatures": [a.name for a in arms],
        "bones_existing": sum(len(a.data.bones) for a in arms),
        "morphs": morphs,
        "height": round(hi.z - lo.z, 4),
        "width": round(hi.x - lo.x, 4),
        "depth": round(hi.y - lo.y, 4),
        "verdict": "unrigged" if not arms else "already-rigged",
    }


def build_rig(meshes, lo, hi, front):
    """Create the 52-joint template armature fitted to the mesh."""
    with open(os.path.join(HERE, "bone_spec.json")) as fh:
        spec = json.load(fh)
    H = hi.z - lo.z
    cx, cy = (lo.x + hi.x) / 2.0, (lo.y + hi.y) / 2.0
    side = Vector((-front.y, front.x, 0.0))  # character's left

    def place(sfu):
        s, f, u = sfu
        return (Vector((cx, cy, lo.z)) + side * (s * H)
                + front * (f * H) + Vector((0, 0, 1)) * (u * H))

    arm_data = bpy.data.armatures.new("AutoRig52")
    arm = bpy.data.objects.new("AutoRig52", arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bones = {}
    defs = list(spec["bones"])
    for b in defs:  # generate Right mirrors
        if b["name"].startswith("Left"):
            m = dict(b)
            m["name"] = "Right" + b["name"][4:]
            m["parent"] = (b["parent"].replace("Left", "Right")
                           if b["parent"] and
                           b["parent"].startswith("Left") else b["parent"])
            m["head"] = [-b["head"][0], b["head"][1], b["head"][2]]
            m["tail"] = [-b["tail"][0], b["tail"][1], b["tail"][2]]
            defs.append(m)
    for b in defs:
        eb = arm_data.edit_bones.new(b["name"])
        eb.head = place(b["head"])
        eb.tail = place(b["tail"])
        eb.use_deform = True
        bones[b["name"]] = (eb, b.get("parent"))
    for name, (eb, parent) in bones.items():
        if parent and parent in bones:
            eb.parent = bones[parent][0]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm


def skin(meshes, arm, smooth_iters):
    """Parent meshes to the rig with automatic weights + correctives."""
    method_used = {}
    for mesh in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        mesh.select_set(True)
        arm.select_set(True)
        bpy.context.view_layer.objects.active = arm
        try:
            bpy.ops.object.parent_set(type="ARMATURE_AUTO")
            method = "bone-heat automatic weights"
        except RuntimeError:
            bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")
            method = "envelope fallback (bone heat found no solution)"
        # corrective options: limit to 4 influences (game contract) and
        # smooth the weight gradients so joints bend without spikes
        bpy.context.view_layer.objects.active = mesh
        for _ in range(max(0, smooth_iters)):
            try:
                bpy.ops.object.vertex_group_smooth(
                    group_select_mode="ALL", factor=0.5, repeat=1)
            except RuntimeError:
                break
        try:
            bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL",
                                                    limit=4)
        except RuntimeError:
            pass
        method_used[mesh.name] = method
    return method_used


def audit_weights(meshes, arm):
    """Skinning corrective (the ARP-class 'cleanup' step), orphan
    repair only: verts that bone-heat left with NO deform influence
    would export bound to the exporter's neutral_bone and render as
    floating shards once posed — reassign each to its nearest bone
    segment at full weight.

    Deliberately NOT done here: distance-based influence pruning.
    Two attempts (head-distance, then segment-distance thresholds)
    were built and measured: with the rig correctly placed, bone-heat
    weights are geographically sound, while stylized anatomy (a
    mannequin's mitten hands sit 12-19 cm from the template's finger
    segments) makes absolute thresholds misfire on most legitimate
    influences — the pruned render was visibly worse (long spikes).
    The real fix for the original shard bug was upstream: front
    detection (a 90-degree-yawed rig had poisoned the skinning)."""
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    heads = {}
    for b in arm.data.bones:
        heads[b.name] = (arm.matrix_world @ b.head_local,
                         arm.matrix_world @ b.tail_local)

    def seg_dist(p, a, b):
        ab = b - a
        t = 0.0
        if ab.length_squared > 0:
            t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return (p - (a + ab * t)).length

    stats = {"orphans_reassigned": 0}
    for mesh in meshes:
        ev = mesh.evaluated_get(deps)
        em = ev.to_mesh()
        mw = ev.matrix_world
        name_of = {g.index: g.name for g in mesh.vertex_groups}
        for v in em.vertices:
            src = mesh.data.vertices[v.index]
            has = any(name_of.get(ge.group) in heads and ge.weight > 0.001
                      for ge in src.groups)
            if has:
                continue
            wpos = mw @ v.co
            best = min(heads, key=lambda n: seg_dist(
                wpos, heads[n][0], heads[n][1]))
            mesh.vertex_groups[best].add([v.index], 1.0, 'REPLACE')
            stats["orphans_reassigned"] += 1
        ev.to_mesh_clear()
    return stats


def world_mats(arm):
    return {b.name: arm.matrix_world @ b.matrix for b in arm.pose.bones}


def retarget(dst_arm, src_path, clip_name):
    """Bake a clip from a source GLB onto dst_arm (world-space transfer)."""
    src_meshes = import_append(src_path)
    src_arm = next((o for o in src_meshes if o.type == "ARMATURE"), None)
    if src_arm is None:
        raise RuntimeError("source has no armature")
    action = None
    for act in bpy.data.actions:
        if not clip_name or act.name.startswith(clip_name):
            action = act
            break
    if action is None:
        raise RuntimeError("clip %r not found in source" % clip_name)
    f0, f1 = (int(action.frame_range[0]), int(action.frame_range[1]))
    scene = bpy.context.scene
    # rest worlds: capture with NO action applied (v2 captured frame 0
    # of the clip itself — a mid-dance pose, not rest).
    src_arm.animation_data_create().action = None
    scene.frame_set(f0)
    bpy.context.view_layer.update()
    src_rest = world_mats(src_arm)
    dst_rest = world_mats(dst_arm)
    src_arm.animation_data.action = action
    pairs = [(s, t) for s, t in DEF_TO_TEMPLATE.items()
             if s in src_rest and t in dst_rest]
    if not pairs:
        raise RuntimeError("no mappable bone pairs (source rig unknown)")
    dst_arm.animation_data_create()
    new_act = bpy.data.actions.new("retarget_" + action.name)
    dst_arm.animation_data.action = new_act
    order = sorted(pairs, key=lambda st: len(
        [a for a in dst_arm.pose.bones[st[1]].parent_recursive]))
    src_h = height_of(src_arm)
    dst_h = height_of(dst_arm)
    scale = (dst_h / src_h) if src_h else 1.0
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        src_now = world_mats(src_arm)
        for s_name, t_name in order:
            pb = dst_arm.pose.bones[t_name]
            if pb.rotation_mode != "QUATERNION":
                pb.rotation_mode = "QUATERNION"
            delta = src_now[s_name] @ src_rest[s_name].inverted()
            desired = delta @ dst_rest[t_name]
            # PoseBone.matrix is the bone's ARMATURE-space matrix:
            # assign the desired armature-space matrix directly and let
            # Blender back-solve matrix_basis (parents are posed first).
            # v2 assigned a parent-relative matrix here instead, which
            # double-transformed every child bone — the pose exploded.
            arm_desired = dst_arm.matrix_world.inverted() @ desired
            if pb.parent is None and t_name == "Hips":
                # root motion: height-scaled translation delta from rest
                trans = (src_now[s_name].translation
                         - src_rest[s_name].translation) * scale
                base = (dst_arm.matrix_world.inverted()
                        @ dst_rest[t_name]).translation
                arm_desired.translation = base + trans
            pb.matrix = arm_desired
            bpy.context.view_layer.update()
            pb.keyframe_insert("location", frame=f)
            pb.keyframe_insert("rotation_quaternion", frame=f)
            pb.keyframe_insert("scale", frame=f)
    scene.frame_set(f0)
    src_name = action.name
    # cleanliness: the source rig/mesh and its own actions must not leak
    # into the game export — only the baked retarget action ships.
    for obj in src_meshes:
        bpy.data.objects.remove(obj, do_unlink=True)
    for act in list(bpy.data.actions):
        if act is not new_act:
            bpy.data.actions.remove(act)
    return {"clip": new_act.name, "source_clip": src_name,
            "frames": [f0, f1], "pairs": len(pairs)}


def height_of(arm):
    zs = []
    for b in arm.data.bones:
        w = arm.matrix_world @ b.head_local
        zs.append(w.z)
        w = arm.matrix_world @ b.tail_local
        zs.append(w.z)
    return (max(zs) - min(zs)) if zs else 0.0


def import_append(path):
    before = set(bpy.context.scene.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.context.scene.objects if o not in before]


def export_glb(path, arm, meshes):
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    kwargs = dict(filepath=path, export_format="GLB", export_yup=True,
                  export_apply=False, export_animations=True,
                  export_morph=True, export_cameras=False,
                  export_lights=False, use_selection=True,
                  export_draco_mesh_compression_enable=False)
    props = bpy.ops.export_scene.gltf.get_rna_type().properties
    kwargs = {k: v for k, v in kwargs.items() if k in props}
    bpy.ops.export_scene.gltf(**kwargs)
    return os.path.getsize(path) if os.path.exists(path) else -1


def main():
    args = parse_args()
    meshes = import_model(args.input)
    lo, hi, _verts, low = measure(meshes)
    front = detect_front(lo, hi, low, args.front)
    report = {"input": os.path.basename(args.input),
              "characterize": characterize(meshes, lo, hi),
              "front": [round(c, 3) for c in front]}
    print("autorig characterize:", json.dumps(report["characterize"]))
    out = args.out or os.path.splitext(args.input)[0] + "_rigged.glb"
    if args.stage in ("rig", "all"):
        arm = build_rig(meshes, lo, hi, front)
        report["skin"] = skin(meshes, arm, args.smooth_weights)
        report["skin_audit"] = audit_weights(meshes, arm)
        print("autorig skin audit:", json.dumps(report["skin_audit"]))
        report["rig"] = {"bones": len(arm.data.bones),
                         "names": sorted(b.name for b in arm.data.bones)}
        print("autorig rig: %d bones, skin %s"
              % (len(arm.data.bones), report["skin"]))
    else:
        arm = next((o for o in bpy.context.scene.objects
                    if o.type == "ARMATURE"), None)
    if args.stage in ("retarget", "all") and args.source_anim:
        report["retarget"] = retarget(arm, args.source_anim, args.clip)
        print("autorig retarget:", json.dumps(report["retarget"]))
    if args.stage != "characterize":
        report["export_bytes"] = export_glb(out, arm, meshes)
        print("autorig export: %s (%d bytes)" % (out, report["export_bytes"]))
    if args.report:
        with open(args.report, "w") as fh:
            json.dump(report, fh, indent=1)
    print("autorig DONE")


if __name__ == "__main__":
    main()
