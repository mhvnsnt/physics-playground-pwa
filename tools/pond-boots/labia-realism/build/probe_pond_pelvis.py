#!/usr/bin/env python3
"""Probe Pond's pelvic region — READ-ONLY (never saves).
Runs inside Blender: blender -b <blend> --python probe_pond_pelvis.py -- <out.json>
Probes the ORIGINAL blend (rest pose, legs together) AND the v7 bake blend
(W1 clip pose f1868, legs apart) in one run.

Measures (all in Blender units; 1 unit = 1 m assumed, mm = units*1000):
- tsuyu/suit meshes: verts, shape keys + values, drivers (FULL expression +
  variables + targets), modifiers, vertex groups on the crotch.
- PussySpread / AnusSpread delta sets: which verts move, how far, direction.
- Midline gap (labia + anus) at rest legs-together AND in the W1 pose.
- "properties" bone custom props + which are keyframed in the v7 action.
- Pelvis / thigh / chest / belly bone names; thigh rotation at f1868.
- Which v7 pose bones pull the crotch open (thigh rotation numbers).
"""
import bpy, json, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/home/hatch/workspace/pond-boots-work/labia-realism/build/probe_pond_pelvis.json"
ORIG = "/home/hatch/workspace/pond-boots-work/wh-source/intake/Tsuyu Asui IK.blend"
V7 = "/home/hatch/workspace/models-do-top15/out/v471-pond-v7smooth.blend"
MM = 1000.0
report = {"original": ORIG, "v7": V7, "unit_note": "1 Blender unit assumed = 1 m; mm = units*1000"}


def mesh_info(obj):
    me = obj.data
    keys = {}
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            keys[kb.name] = {"value": round(kb.value, 4)}
    drivers = []
    if me.shape_keys and me.shape_keys.animation_data:
        for d in me.shape_keys.animation_data.drivers:
            dd = {"data_path": d.data_path, "expression": d.driver.expression,
                  "variables": []}
            for v in d.driver.variables:
                for t in v.targets:
                    dd["variables"].append({
                        "name": v.name, "type": v.type,
                        "id": t.id.name if t.id else None,
                        "data_path": t.data_path,
                        "bone": getattr(t, "bone_target", "")})
            drivers.append(dd)
    mods = [{"name": m.name, "type": m.type,
             "vertex_group": getattr(m, "vertex_group", ""),
             "show_render": getattr(m, "show_render", None)}
            for m in obj.modifiers]
    return {"verts": len(me.vertices),
            "shape_keys": keys,
            "drivers": drivers,
            "modifiers": mods,
            "vertex_groups": [g.name for g in obj.vertex_groups]}


def key_deltas(obj, key_name, thresh=0.0005):
    """Verts moved by a shape key vs Basis. Returns dict with count, max delta
    (mm), mean delta (mm), and the vert indices + deltas (local coords)."""
    me = obj.data
    if not me.shape_keys or key_name not in me.shape_keys.key_blocks:
        return {"key": key_name, "found": False}
    basis = me.shape_keys.key_blocks[0]
    kb = me.shape_keys.key_blocks[key_name]
    moved = []
    for i, v in enumerate(me.vertices):
        d = Vector(kb.data[i].co) - Vector(basis.data[i].co)
        L = d.length
        if L > thresh:
            moved.append({"i": i, "co": [round(c, 5) for c in v.co],
                          "delta": [round(c, 5) for c in d],
                          "len_mm": round(L * MM, 3)})
    lens = [m["len_mm"] for m in moved]
    return {"key": key_name, "found": True, "n_moved": len(moved),
            "max_delta_mm": round(max(lens), 3) if lens else 0.0,
            "mean_delta_mm": round(sum(lens) / len(lens), 3) if lens else 0.0,
            "verts": moved}


def evaluated_gap(obj, arm, frame, label):
    """Midline gap of the labia/anus regions in the EVALUATED mesh at a frame.
    Labia verts = PussySpread delta set; anus verts = AnusSpread delta set.
    Gap = min distance between the closest L-side and R-side verts (x sign
    split in the mesh's evaluated world coords is wrong — use ARMATURE-space
    coords: transform evaluated verts by inverse armature matrix)."""
    scene = bpy.context.scene
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    ev = obj.evaluated_get(deps)
    mesh = ev.to_mesh()
    inv = arm.matrix_world.inverted()
    res = {}
    for key_name, tag in (("PussySpread", "labia"), ("AnusSpread", "anus")):
        kd = key_deltas(obj, key_name)
        if not kd.get("found") or not kd["verts"]:
            res[tag] = {"n": 0}
            continue
        idxs = {v["i"] for v in kd["verts"]}
        pts = []
        for v in mesh.vertices:
            if v.index in idxs:
                p = inv @ (arm.matrix_world @ Vector(v.co)) if False else None
                # evaluated mesh verts are already in object space; object
                # space == armature space here (mesh is parented to armature
                # with identity-ish transform) — use object-space coords.
                pts.append(Vector(v.co))
        left = [p for p in pts if p.x < 0]
        right = [p for p in pts if p.x >= 0]
        best = None
        for a in left:
            for b in right:
                d = (a - b).length
                if best is None or d < best:
                    best = d
        xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
        res[tag] = {
            "n": len(pts),
            "min_LR_gap_mm": round(best * MM, 3) if best is not None else None,
            "x_range_mm": [round(min(xs) * MM, 2), round(max(xs) * MM, 2)],
            "y_range_mm": [round(min(ys) * MM, 2), round(max(ys) * MM, 2)],
            "z_range_mm": [round(min(zs) * MM, 2), round(max(zs) * MM, 2)],
        }
    ev.to_mesh_clear()
    return {label: res}


def probe_file(path, which):
    bpy.ops.wm.open_mainfile(filepath=path)
    scene = bpy.context.scene
    out = {"path": path}
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    out["armatures"] = [{"name": a.name, "bones": len(a.data.bones),
                         "pose_position": a.data.pose_position} for a in arms]
    arm = arms[0] if arms else None
    if arm:
        pb = arm.pose.bones.get("properties")
        if pb:
            out["properties_bone_props"] = {
                k: (round(v, 4) if isinstance(v, float) else v)
                for k, v in pb.items() if not k.startswith("_")}
        # bone name hunt
        names = [b.name for b in arm.data.bones]
        out["bone_hunt"] = {
            "pelvis": [n for n in names if "pelvis" in n.lower() or n.lower() in ("hips", "hip")],
            "thigh": [n for n in names if "thigh" in n.lower() or "upperleg" in n.lower() or "upper_leg" in n.lower()],
            "chest": [n for n in names if "chest" in n.lower() or "spine" in n.lower()],
            "belly": [n for n in names if "belly" in n.lower() or "abdomen" in n.lower()],
            "all_pelvic_area": [n for n in names if any(s in n.lower() for s in ("pelv", "hip", "thigh", "upperleg", "butt", "glute", "crotch"))],
        }
    meshes = {}
    for name in ("tsuyu", "suit"):
        o = bpy.data.objects.get(name)
        if o is None:
            meshes[name] = {"found": False}
            continue
        info = mesh_info(o)
        info["PussySpread_deltas"] = key_deltas(o, "PussySpread")
        info["AnusSpread_deltas"] = key_deltas(o, "AnusSpread")
        # expose-vagina vertex group stats
        vg = o.vertex_groups.get("expose vagina")
        if vg:
            idxs = [v.index for v in o.data.vertices
                    if any(g.group == vg.index and g.weight > 0.5 for g in v.groups)]
            cos = [Vector(o.data.vertices[i].co) for i in idxs]
            if cos:
                xs = [c.x for c in cos]; ys = [c.y for c in cos]; zs = [c.z for c in cos]
                info["expose_vagina_group"] = {
                    "n_verts": len(idxs),
                    "x_range_mm": [round(min(xs) * MM, 2), round(max(xs) * MM, 2)],
                    "y_range_mm": [round(min(ys) * MM, 2), round(max(ys) * MM, 2)],
                    "z_range_mm": [round(min(zs) * MM, 2), round(max(zs) * MM, 2)],
                    "centroid_mm": [round(sum(xs) / len(xs) * MM, 2),
                                    round(sum(ys) / len(ys) * MM, 2),
                                    round(sum(zs) / len(zs) * MM, 2)],
                }
            else:
                info["expose_vagina_group"] = {"n_verts": 0}
        else:
            info["expose_vagina_group"] = {"found": False}
        # skin weights on labia verts: which vertex groups weight them
        labia_idx = {v["i"] for v in info["PussySpread_deltas"].get("verts", [])}
        wsum = {}
        for v in o.data.vertices:
            if v.index in labia_idx:
                for g in v.groups:
                    wsum[o.vertex_groups[g.group].name] = \
                        wsum.get(o.vertex_groups[g.group].name, 0.0) + g.weight
        info["labia_vert_skin_weights"] = dict(sorted(
            wsum.items(), key=lambda kv: -kv[1])[:12])
        meshes[name] = info
    out["meshes"] = meshes
    # v7-only: action + pose numbers
    if which == "v7" and arm:
        ad = arm.animation_data
        out["action"] = {"name": ad.action.name if ad and ad.action else None,
                         "frame_range": [scene.frame_start, scene.frame_end]}
        if ad and ad.action:
            fcs = []
            for fc in ad.action.fcurves if hasattr(ad.action, "fcurves") else []:
                fcs.append(fc.data_path)
            out["action"]["fcurve_data_paths_sample"] = sorted(set(fcs))[:40]
            out["action"]["n_fcurves"] = len(fcs)
        out["thigh_pose_f1868"] = {}
        scene.frame_set(1868)
        bpy.context.view_layer.update()
        for bn in out["bone_hunt"]["thigh"]:
            pb = arm.pose.bones.get(bn)
            if pb:
                e = pb.rotation_euler
                out["thigh_pose_f1868"][bn] = {
                    "rotation_euler_deg": [round(math.degrees(a), 2) for a in e],
                    "rotation_mode": pb.rotation_mode}
        # evaluated gaps in the W1 pose
        tsuyu = bpy.data.objects.get("tsuyu")
        if tsuyu:
            out["gaps_w1_pose_f1868"] = evaluated_gap(tsuyu, arm, 1868, "f1868")
        # evaluated PussySpread value + spread prop at f1868
        if tsuyu and tsuyu.data.shape_keys:
            kb = tsuyu.data.shape_keys.key_blocks.get("PussySpread")
            out["PussySpread_evaluated_f1868"] = round(kb.value, 4) if kb else None
        pb = arm.pose.bones.get("properties")
        if pb:
            out["props_at_f1868"] = {
                k: (round(v, 4) if isinstance(v, float) else v)
                for k, v in pb.items() if not k.startswith("_")}
    if which == "original" and arm:
        # rest pose: force REST position, measure gaps legs-together
        arm.data.pose_position = "REST"
        scene.frame_set(1)
        bpy.context.view_layer.update()
        tsuyu = bpy.data.objects.get("tsuyu")
        if tsuyu:
            out["gaps_rest_pose"] = evaluated_gap(tsuyu, arm, 1, "rest")
        arm.data.pose_position = "POSE"
    return out


report["original_probe"] = probe_file(ORIG, "original")
report["v7_probe"] = probe_file(V7, "v7")

with open(OUT, "w") as f:
    json.dump(report, f, indent=2)
print("PROBE_DONE", OUT)
# short human summary
op = report["original_probe"]; vp = report["v7_probe"]
print("ORIG tsuyu verts:", op["meshes"].get("tsuyu", {}).get("verts"),
      "suit verts:", op["meshes"].get("suit", {}).get("verts"))
print("ORIG PussySpread moved:", op["meshes"].get("tsuyu", {}).get("PussySpread_deltas", {}).get("n_moved"),
      "max mm:", op["meshes"].get("tsuyu", {}).get("PussySpread_deltas", {}).get("max_delta_mm"))
print("ORIG AnusSpread moved:", op["meshes"].get("tsuyu", {}).get("AnusSpread_deltas", {}).get("n_moved"),
      "max mm:", op["meshes"].get("tsuyu", {}).get("AnusSpread_deltas", {}).get("max_delta_mm"))
print("GAPS REST:", json.dumps(op.get("gaps_rest_pose")))
print("GAPS W1 f1868:", json.dumps(vp.get("gaps_w1_pose_f1868")))
print("THIGH f1868:", json.dumps(vp.get("thigh_pose_f1868")))
print("DRIVERS tsuyu:", json.dumps(op["meshes"].get("tsuyu", {}).get("drivers")))
print("BONE HUNT:", json.dumps(op.get("bone_hunt")))
